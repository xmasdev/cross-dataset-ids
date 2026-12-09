"""Small slide toolkit on top of python-pptx: every element is written to the .pptx AND drawn into a PNG
preview with metric-compatible fonts (Liberation Sans = Arial), so text fit and layout can be checked
without PowerPoint. Charts are native PowerPoint charts in the deck and matplotlib sketches in the preview.
"""
import os, re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

W, H, DPI, LH = 13.333, 7.5, 96, 1.2
FONT = "Arial"
_FD = "/usr/share/fonts/liberation/LiberationSans-%s.ttf"
_fc = {}


def font(pt, bold=False, italic=False):
    k = (round(pt * 4), bold, italic)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(_FD % ("BoldItalic" if bold and italic else "Bold" if bold else "Italic" if italic else "Regular"), max(1, round(pt * DPI / 72)))
    return _fc[k]


def rgb(h): return RGBColor.from_string(h)
def px(v): return int(round(v * DPI))
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tokens(text, bold):
    """'plain **bold** plain' -> [(word, bold, space_after)]."""
    words, b, buf = [], bold, ""
    i = 0
    while i < len(text):
        if text.startswith("**", i):
            if buf: words.append((buf, b, False)); buf = ""
            b = not b if not bold else True; i += 2; continue
        ch = text[i]
        if ch == " ":
            if buf: words.append((buf, b, True)); buf = ""
            elif words: words[-1] = (words[-1][0], words[-1][1], True)
        else:
            buf += ch
        i += 1
    if buf: words.append((buf, b, False))
    return words                                        # (word, bold, space_after)


def wrap(text, pt, width_in, bold=False, italic=False):
    """Greedy wrap; returns list of lines, each a list of (word, bold, space_after)."""
    maxw = width_in * DPI * 0.97; lines, cur, curw = [], [], 0.0
    for wd, b, sp in tokens(text, bold):
        f = font(pt, b, italic); ww = f.getlength(wd); sw = f.getlength(" ")
        if cur and curw + ww > maxw:
            lines.append(cur); cur, curw = [], 0.0
        cur.append((wd, b, sp)); curw += ww + (sw if sp else 0)
    if cur: lines.append(cur)
    return lines or [[]]


def _fmt(v, lfmt):
    core = lfmt.split('"')[0]; nd = len(core.split(".")[1]) if "." in core else 0
    return f"{v:.{nd}f}" + ("%" if "%" in lfmt else "")


class Slide:
    def __init__(self, deck, slide, dark):
        self.deck, self.s, self.dark = deck, slide, dark
        self.img = Image.new("RGB", (px(W), px(H)), hexrgb(deck.bg_dark if dark else "FFFFFF")); self.d = ImageDraw.Draw(self.img)
        self.n = len(deck.slides) + 1

    # ------------------------------------------------------------------ text
    def text(self, x, y, w, h, content, size=16, color=None, bold=False, italic=False, align="l", anchor="t", bullet=False, gap=6, name=None):
        color = color or (self.deck.ink_dark if self.dark else self.deck.ink)
        paras = content if isinstance(content, list) else [content]
        specs = []
        for p in paras:
            t, o = (p if isinstance(p, tuple) else (p, {}))
            specs.append(dict(text=t, size=o.get("size", size), color=o.get("color", color), bold=o.get("bold", bold), italic=o.get("italic", italic),
                              bullet=o.get("bullet", bullet), gap=o.get("gap", gap), align=o.get("align", align)))
        # measure
        total, laid = 0.0, []
        for i, sp in enumerate(specs):
            ind = 0.26 if sp["bullet"] else 0.0
            lines = wrap(sp["text"], sp["size"], w - ind, sp["bold"], sp["italic"])
            hh = len(lines) * LH * sp["size"] / 72; laid.append((sp, lines, ind, hh)); total += hh + (sp["gap"] / 72 if i < len(specs) - 1 else 0)
        if total > h + 0.03:
            self.deck.warn.append(f"slide {self.n}: text needs {total:.2f}in, box is {h:.2f}in: {specs[0]['text'][:50]!r}")
        # pptx
        tb = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
        if name: tb.name = name
        tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
        for i, sp in enumerate(specs):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[sp["align"]]
            p.space_after = Pt(sp["gap"]); p.space_before = Pt(0)
            if sp["bullet"]:
                pPr = p._p.get_or_add_pPr(); pPr.set("marL", str(int(Inches(0.26)))); pPr.set("indent", str(-int(Inches(0.26))))
                bf = etree.SubElement(pPr, qn("a:buFont")); bf.set("typeface", FONT)
                bc = etree.SubElement(pPr, qn("a:buChar")); bc.set("char", "•")
            b = sp["bold"]
            for j, part in enumerate(re.split(r"\*\*", sp["text"])):
                if part:
                    r = p.add_run(); r.text = part; r.font.size = Pt(sp["size"]); r.font.name = FONT
                    r.font.bold = True if (sp["bold"] or j % 2 == 1) else False; r.font.italic = sp["italic"]; r.font.color.rgb = rgb(sp["color"])
        # preview
        yy = y + ({"t": 0, "m": (h - total) / 2, "b": h - total}[anchor])
        for sp, lines, ind, hh in laid:
            for k, line in enumerate(lines):
                lw = sum(font(sp["size"], b, sp["italic"]).getlength(wd) + (font(sp["size"], b, sp["italic"]).getlength(" ") if s_ else 0) for wd, b, s_ in line) / DPI
                xx = x + ind + ({"l": 0, "c": (w - ind - lw) / 2, "r": w - ind - lw}[sp["align"]])
                if sp["bullet"] and k == 0:
                    self.d.text((px(x + 0.03), px(yy)), "•", font=font(sp["size"]), fill=hexrgb(sp["color"]))
                for wd, b, s_ in line:
                    f = font(sp["size"], b, sp["italic"]); self.d.text((px(xx), px(yy + 0.02 * sp["size"] / 16)), wd, font=f, fill=hexrgb(sp["color"]))
                    xx += (f.getlength(wd) + (f.getlength(" ") if s_ else 0)) / DPI
                yy += LH * sp["size"] / 72
            yy += sp["gap"] / 72
        return total

    # ------------------------------------------------------------------ shapes
    def rect(self, x, y, w, h, fill, radius=0.14, line=None, name=None, line_w=1.0):
        sh = self.s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        if radius: sh.adjustments[0] = min(0.5, radius / min(w, h))
        if fill is None: sh.fill.background()
        else: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        sh.shadow.inherit = False
        if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(line_w)
        else: sh.line.fill.background()
        if name: sh.name = name
        self.d.rounded_rectangle([px(x), px(y), px(x + w), px(y + h)], radius=px(radius), fill=hexrgb(fill) if fill else None,
                                 outline=hexrgb(line) if line else None, width=max(1, round(line_w * DPI / 72)) if line else 1)
        return sh

    def circle(self, x, y, dia, fill, label="", size=14, color="FFFFFF", line=None):
        sh = self.s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(dia), Inches(dia))
        if fill is None: sh.fill.background()
        else: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(1)
        else: sh.line.fill.background()
        sh.shadow.inherit = False
        tf = sh.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = label; r.font.size = Pt(size); r.font.bold = bool(fill); r.font.name = FONT; r.font.color.rgb = rgb(color)
        self.d.ellipse([px(x), px(y), px(x + dia), px(y + dia)], fill=hexrgb(fill) if fill else None, outline=hexrgb(line) if line else None, width=2 if line else 1)
        f = font(size, bool(fill)); tw = f.getlength(label) / DPI
        self.d.text((px(x + (dia - tw) / 2), px(y + dia / 2 - 0.6 * size / 72)), label, font=f, fill=hexrgb(color))

    def chevron(self, x, y, w, h, fill):
        sh = self.s.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill); sh.line.fill.background(); sh.shadow.inherit = False
        self.d.polygon([(px(x), px(y)), (px(x + w * 0.5), px(y)), (px(x + w), px(y + h / 2)), (px(x + w * 0.5), px(y + h)), (px(x), px(y + h)), (px(x + w * 0.5), px(y + h / 2))], fill=hexrgb(fill))

    def image(self, path, x, y, w, h, alt=""):
        im = Image.open(path); iw, ih = im.size; sc = min(w / iw, h / ih); pw, ph = iw * sc, ih * sc; x0, y0 = x + (w - pw) / 2, y + (h - ph) / 2
        pic = self.s.shapes.add_picture(path, Inches(x0), Inches(y0), Inches(pw), Inches(ph))
        pic._element.xpath(".//p:cNvPr")[0].set("descr", alt)
        im = im.convert("RGBA"); bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)   # transparent PNGs preview on white
        self.img.paste(bg.convert("RGB").resize((px(pw), px(ph))), (px(x0), px(y0)))

    # ------------------------------------------------------------------ charts
    def _style(self, chart, legend, lab_size):
        ink = self.deck.muted
        chart.font.size = Pt(lab_size); chart.font.name = FONT; chart.font.color.rgb = rgb(ink); chart.has_title = False
        chart.has_legend = bool(legend)
        if legend:
            chart.legend.position = XL_LEGEND_POSITION.BOTTOM; chart.legend.include_in_layout = False; chart.legend.font.size = Pt(lab_size); chart.legend.font.color.rgb = rgb(self.deck.ink)

    def _axes(self, chart, vmin, vmax, major, fmt, cross, lab_size):
        va, ca = chart.value_axis, chart.category_axis
        va.minimum_scale, va.maximum_scale = vmin, vmax
        if major: va.major_unit = major
        va.has_major_gridlines = True; va.major_gridlines.format.line.color.rgb = rgb(self.deck.grid); va.major_gridlines.format.line.width = Pt(0.75)
        va.format.line.fill.background(); va.tick_labels.font.size = Pt(lab_size); va.tick_labels.number_format = fmt; va.tick_labels.number_format_is_linked = False
        ca.format.line.color.rgb = rgb(self.deck.grid); ca.tick_labels.font.size = Pt(lab_size); ca.has_major_gridlines = False
        ca.tick_labels.font.color.rgb = rgb(self.deck.ink)
        if cross is not None:
            va.crosses_at = cross; ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW

    def bar(self, x, y, w, h, cats, series, horizontal=False, vmin=0.0, vmax=1.0, major=0.2, fmt="0.0", lfmt="0.00", legend=True, cross=None,
            point_colors=None, lab_size=11, gap=55, labels=True, alt=""):
        cd = CategoryChartData(); cd.categories = cats[::-1] if horizontal else cats      # bar charts plot the first category at the bottom
        for name, vals, _ in series: cd.add_series(name, vals[::-1] if horizontal else vals)
        gf = self.s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
        gf._element.xpath(".//p:cNvPr")[0].set("descr", alt); chart = gf.chart; self._style(chart, legend and len(series) > 1, lab_size)
        plot = chart.plots[0]; plot.gap_width = gap; plot.overlap = -8 if len(series) > 1 else 0; plot.vary_by_categories = False
        for i, (name, vals, col) in enumerate(series):
            ser = plot.series[i]; ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(col); ser.invert_if_negative = False
            if point_colors:
                for j, pc in enumerate(point_colors[::-1] if horizontal else point_colors):
                    pt = ser.points[j]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(pc)
        if labels:
            plot.has_data_labels = True; dl = plot.data_labels; dl.number_format = lfmt; dl.number_format_is_linked = False
            dl.font.size = Pt(lab_size - 1); dl.font.color.rgb = rgb(self.deck.ink); dl.position = XL_LABEL_POSITION.OUTSIDE_END
        self._axes(chart, vmin, vmax, major, fmt, cross, lab_size)
        # preview
        fig, ax = plt.subplots(figsize=(w, h), dpi=DPI); n = len(series); bw = 0.8 / n; base = cross if cross is not None else 0
        for i, (name, vals, col) in enumerate(series):
            pos = [c + (i - (n - 1) / 2) * bw for c in range(len(cats))]; v = [(vv if vv is not None else base) - base for vv in vals]
            cols = ["#" + c for c in point_colors] if point_colors else "#" + col
            (ax.barh if horizontal else ax.bar)(pos, v, bw * 0.9, **({"left": base} if horizontal else {"bottom": base}), color=cols, label=name)
            if labels:
                for p_, vv in zip(pos, vals):
                    if vv is None: continue
                    if horizontal: ax.text(vv + 0.01 * (vmax - vmin), p_, _fmt(vv, lfmt), va="center", fontsize=lab_size * 0.9)
                    else: ax.text(p_, vv + (0.01 if vv >= base else -0.05) * (vmax - vmin), _fmt(vv, lfmt), ha="center", fontsize=lab_size * 0.9)
        if horizontal: ax.set_yticks(range(len(cats))); ax.set_yticklabels(cats, fontsize=lab_size * 0.95); ax.set_xlim(vmin, vmax); ax.invert_yaxis()
        else: ax.set_xticks(range(len(cats))); ax.set_xticklabels(cats, fontsize=lab_size * 0.95); ax.set_ylim(vmin, vmax)
        self._paste(fig, ax, x, y, legend and n > 1, lab_size)

    def line(self, x, y, w, h, cats, series, vmin=0.0, vmax=1.0, major=0.1, fmt="0.0", legend=True, lab_size=11, alt=""):
        cd = CategoryChartData(); cd.categories = cats
        for name, vals, _ in series: cd.add_series(name, vals)
        gf = self.s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x), Inches(y), Inches(w), Inches(h), cd)
        gf._element.xpath(".//p:cNvPr")[0].set("descr", alt); chart = gf.chart; self._style(chart, legend, lab_size)
        for i, (name, vals, col) in enumerate(series):
            ser = chart.plots[0].series[i]; ser.format.line.color.rgb = rgb(col); ser.format.line.width = Pt(2.5); ser.smooth = False
            ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = rgb(col); ser.marker.format.line.color.rgb = rgb("FFFFFF"); ser.marker.size = 8
        self._axes(chart, vmin, vmax, major, fmt, None, lab_size)
        fig, ax = plt.subplots(figsize=(w, h), dpi=DPI)
        for name, vals, col in series: ax.plot(range(len(cats)), vals, color="#" + col, marker="o", lw=2, label=name)
        ax.set_xticks(range(len(cats))); ax.set_xticklabels(cats, fontsize=lab_size * 0.95); ax.set_ylim(vmin, vmax)
        self._paste(fig, ax, x, y, legend, lab_size)

    def _paste(self, fig, ax, x, y, legend, lab_size):
        for sp in ("top", "right"): ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=lab_size * 0.95); ax.grid(axis="both", color="#" + self.deck.grid, lw=0.5); ax.set_axisbelow(True)
        if legend: ax.legend(fontsize=lab_size * 0.9, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=5)
        fig.tight_layout(); fig.canvas.draw(); im = Image.frombytes("RGBA", fig.canvas.get_width_height(), bytes(fig.canvas.buffer_rgba())).convert("RGB"); plt.close(fig)
        self.img.paste(im, (px(x), px(y)))

    # ------------------------------------------------------------------ table
    def table(self, x, y, w, rows, colw, size=12, row_h=0.42, head_fill=None, head_color="FFFFFF", bold_rows=(), alt=""):
        head_fill = head_fill or self.deck.primary; nr, nc = len(rows), len(rows[0])
        gf = self.s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr)); gf._element.xpath(".//p:cNvPr")[0].set("descr", alt); tb = gf.table
        tot = sum(colw); xs = [x]
        for c in range(nc):
            tb.columns[c].width = Inches(w * colw[c] / tot); xs.append(xs[-1] + w * colw[c] / tot)
        for r in range(nr):
            tb.rows[r].height = Inches(row_h)
            for c in range(nc):
                cell = tb.cell(r, c); cell.margin_left = cell.margin_right = Inches(0.1); cell.margin_top = cell.margin_bottom = Inches(0.04); cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                fill = head_fill if r == 0 else (self.deck.card if r % 2 else "FFFFFF"); cell.fill.solid(); cell.fill.fore_color.rgb = rgb(fill)
                p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
                b = r == 0 or r in bold_rows; col = head_color if r == 0 else self.deck.ink
                for j, part in enumerate(re.split(r"\*\*", rows[r][c])):
                    if part:
                        run = p.add_run(); run.text = part; run.font.size = Pt(size); run.font.name = FONT; run.font.bold = b or j % 2 == 1; run.font.color.rgb = rgb(col)
                self.d.rectangle([px(xs[c]), px(y + r * row_h), px(xs[c + 1]), px(y + (r + 1) * row_h)], fill=hexrgb(fill))
                lines = wrap(rows[r][c], size, xs[c + 1] - xs[c] - 0.2, b)
                if len(lines) * LH * size / 72 > row_h - 0.04:
                    self.deck.warn.append(f"slide {self.n}: table cell too tall: {rows[r][c][:40]!r}")
                yy = y + r * row_h + (row_h - len(lines) * LH * size / 72) / 2
                for ln in lines:
                    lw = sum(font(size, bb).getlength(wd) + (font(size, bb).getlength(" ") if s_ else 0) for wd, bb, s_ in ln) / DPI
                    xx = xs[c] + 0.1 if c == 0 else xs[c] + (xs[c + 1] - xs[c] - lw) / 2
                    for wd, bb, s_ in ln:
                        f = font(size, b or bb); self.d.text((px(xx), px(yy)), wd, font=f, fill=hexrgb(col)); xx += (f.getlength(wd) + (f.getlength(" ") if s_ else 0)) / DPI
                    yy += LH * size / 72
        return y + nr * row_h

    def notes(self, text):
        self.s.notes_slide.notes_text_frame.text = text


class Deck:
    def __init__(self, primary, accent, ink="0B1F33", ink_dark="FFFFFF", bg_dark="0B1F33", card="F3F6F9", muted="5B6C7D", grid="DDE3EA", footer=""):
        self.prs = Presentation(); self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        self.primary, self.accent, self.ink, self.ink_dark, self.bg_dark, self.card, self.muted, self.grid, self.footer = primary, accent, ink, ink_dark, bg_dark, card, muted, grid, footer
        self.slides, self.warn = [], []

    def slide(self, title, tag="", dark=False, notes="", title_size=30, footer=True, ty=0.62, th=1.0, tw=12.13, tx=0.6, spacing=0, title_color=None, align="l", lh=None):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[5]); sl = Slide(self, s, dark)
        if dark:
            s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(self.bg_dark)
        t = s.shapes.title; t.left, t.top, t.width, t.height = Inches(tx), Inches(ty), Inches(tw), Inches(th)
        tf = t.text_frame; tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE; tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]; p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER}[align]
        if lh: p.line_spacing = lh
        col = title_color or (self.ink_dark if dark else self.ink)
        for k, part in enumerate(title.split("\n")):
            if k: p.add_line_break()
            r = p.add_run(); r.text = part; r.font.size = Pt(title_size); r.font.bold = True; r.font.name = FONT; r.font.color.rgb = rgb(col)
            if spacing: r._r.get_or_add_rPr().set("spc", str(int(spacing * 100)))
        lines = [l for part in title.split("\n") for l in wrap(part, title_size, tw, True)]
        lhh = (lh or LH) * title_size / 72
        if len(lines) * lhh > th + 0.03: self.warn.append(f"slide {sl.n}: title is {len(lines)} lines")
        yy = ty
        for ln in lines:
            lw = sum(font(title_size, True).getlength(wd) + (font(title_size, True).getlength(" ") if s_ else 0) for wd, b, s_ in ln) / DPI
            xx = tx + ((tw - lw) / 2 if align == "c" else 0)
            for wd, b, s_ in ln:
                f = font(title_size, True); sl.d.text((px(xx), px(yy)), wd, font=f, fill=hexrgb(col)); xx += (f.getlength(wd) + (f.getlength(" ") if s_ else 0)) / DPI
            yy += lhh
        sl.title_lines = len(lines)
        if tag: sl.text(0.6, 0.3, 9, 0.25, tag, size=11, color=self.accent if not dark else "8FD3D9", bold=True, name="Section tag")
        if footer:
            sl.text(0.6, 7.03, 8, 0.22, self.footer, size=10, color=self.muted if not dark else "9FB3C4", name="Footer")
            sl.text(11.73, 7.03, 1.0, 0.22, str(sl.n), size=10, color=self.muted if not dark else "9FB3C4", align="r", name="Slide number")
        if notes: sl.notes(notes)
        self.slides.append(sl); return sl

    def save(self, path, preview_dir):
        self.prs.save(path); os.makedirs(preview_dir, exist_ok=True)
        for sl in self.slides: sl.img.save(os.path.join(preview_dir, f"slide-{sl.n:02d}.png"))
        return self.warn

    def save_pdf(self, path):
        """A PDF of the previews, as a fallback when PowerPoint is not available (charts are redrawn, not the native ones)."""
        ims = [sl.img for sl in self.slides]; ims[0].save(path, save_all=True, append_images=ims[1:], resolution=DPI)
