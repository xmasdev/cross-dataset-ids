"""Add a stream-classifier slide after the formula slide and remove 'Every approach on one axis', reusing the deck's own elements."""
import copy, sys
from pptx import Presentation
from pptx.util import Inches, Emu
from lxml import etree

SRC, OUT = sys.argv[1], sys.argv[2]
p = Presentation(SRC)
slides = list(p.slides)
title_of = lambda s: next((sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.is_placeholder and sh.text_frame.text), "")
idx_formula = next(i for i, s in enumerate(slides) if title_of(s).startswith("The key formula"))
idx_every = next(i for i, s in enumerate(slides) if title_of(s).startswith("Every approach"))
src = slides[idx_formula]
by_name = {sh.name: sh for sh in src.shapes}

new = p.slides.add_slide(src.slide_layout)
for sh in list(new.shapes):                                   # drop the layout's empty placeholders; we copy the source's
    sh._element.getparent().remove(sh._element)
tree = new.shapes._spTree
for sh in src.shapes:                                         # title, formula line, muted line, table, body, takeaway, slide number
    tree.append(copy.deepcopy(sh._element))
shapes = {sh.name: sh for sh in new.shapes}


def set_text(sh, paras, keep_first_run=True):
    """Replace a text frame's paragraphs, reusing the first paragraph and run as the formatting template."""
    txBody = sh.text_frame._txBody; ps = txBody.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}p")
    proto = ps[0]
    for p_ in ps: txBody.remove(p_)
    for item in paras:
        runs = item if isinstance(item, list) else [(item, None)]
        pe = copy.deepcopy(proto); rs = pe.findall("{http://schemas.openxmlformats.org/drawingml/2006/main}r")
        rproto = rs[0]
        for r in rs: pe.remove(r)
        end = pe.find("{http://schemas.openxmlformats.org/drawingml/2006/main}endParaRPr")
        for text, bold in runs:
            r = copy.deepcopy(rproto); r.find("{http://schemas.openxmlformats.org/drawingml/2006/main}t").text = text
            rpr = r.find("{http://schemas.openxmlformats.org/drawingml/2006/main}rPr")
            if bold is not None and rpr is not None: rpr.set("b", "1" if bold else "0")
            if end is not None: end.addprevious(r)
            else: pe.append(r)
        txBody.append(pe)


def place(sh, x, y, w, h):
    sh.left, sh.top, sh.width, sh.height = Inches(x), Inches(y), Inches(w), Inches(h)


title = next(sh for sh in new.shapes if sh.is_placeholder and sh.text_frame.text.startswith("The key formula"))
set_text(title, ["Step 4: the stream classifier (LightGBM)"])
big, muted, body, take = shapes["Text 1"], shapes["Text 2"], shapes["Text 3"], shapes["Text 4"]
set_text(big, ["Live traffic = (1 − π) · normal + π · attack"]); place(big, 0.75, 1.45, 11.83, 0.7)
set_text(muted, ["Train a classifier to tell the clean sample from the live traffic. Both are mostly normal, so the only consistent difference is the hidden attacks."])
place(muted, 0.75, 2.15, 11.83, 0.6)

# table: copy of the formula slide's table, reshaped to 3 columns x 3 rows
tbl_sh = shapes["Table 0"]; place(tbl_sh, 0.75, 3.0, 6.6, 1.0)
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
tbl = tbl_sh._element.find(f".//{A}tbl"); grid = tbl.find(f"{A}tblGrid"); cols = grid.findall(f"{A}gridCol")
grid.remove(cols[-1])
for c, w in zip(grid.findall(f"{A}gridCol"), (3.6, 1.2, 1.8)): c.set("w", str(int(Inches(w))))
rows = tbl.findall(f"{A}tr")
for tr in rows:
    tcs = tr.findall(f"{A}tc"); tr.remove(tcs[-1])
data = [["Training data", "Class", "Flows"], ["Clean sample (believed attack-free)", "0", "≈ 4,200"], ["Live traffic (unlabelled)", "1", "30,000"]]
for tr, row in zip(rows, data):
    for tc, val in zip(tr.findall(f"{A}tc"), row):
        ts = tc.findall(f".//{A}t")
        if ts:
            ts[0].text = val
            for t in ts[1:]: t.text = ""
        else:
            raise SystemExit("empty cell template")

set_text(body, [[("Model. ", True), ("LightGBM: 5 bagged models of 100 trees, 7 leaves, at least 100 flows per leaf, each trained without one fifth of the data; scores averaged.", False)],
                [("Output. ", True), ("A conformal p-value against held-out clean flows, fused with the kNN p-value.", False)],
                [("Why LightGBM. ", True), ("Fast on tabular flow features; chosen over random forest, extra trees and logistic regression on development seeds.", False)]])
place(body, 0.75, 4.65, 6.6, 1.4)
for para in body.text_frame.paragraphs:
    for r in para.runs: r.font.size = Emu(Inches(13 / 72))

# right column: three figures in the style of the deck's large numbers (copies of the formula line, resized)
def figure(y, value, label, red=False):
    v = copy.deepcopy(big._element); tree.append(v); vs = new.shapes[-1]
    set_text(vs, [value]); place(vs, 8.0, y, 4.6, 0.55)
    r = vs.text_frame.paragraphs[0].runs[0]; r.font.size = Emu(Inches(0.36))
    if red:
        from pptx.dml.color import RGBColor
        r.font.color.rgb = RGBColor.from_string("B3261C")
    l = copy.deepcopy(muted._element); tree.append(l); ls = new.shapes[-1]
    set_text(ls, [label]); place(ls, 8.0, y + 0.55, 4.6, 0.55)
    ls.text_frame.paragraphs[0].runs[0].font.size = Emu(Inches(0.18))


figure(3.0, "0.988 / 0.973 / 0.998", "ROC AUC on its own (CIC-IDS-2017 / UNSW-NB15 / TON_IoT)")
figure(4.05, "0.02 → 0.94", "Port scans caught: distance score vs classifier", red=True)
figure(5.1, "0.973 → 0.768", "UNSW-NB15 AUC as attacks fall to 0.5% of the stream")
set_text(take, [[("Finds attacks that look normal one by one but are too frequent, like port scans. ", True), ("It needs some attacks in the stream; the kNN score covers the rest.", False)]])
place(take, 0.75, 6.12, 11.83, 0.6)

new.notes_slide.notes_text_frame.text = ("Step four of BRACE. We train LightGBM to tell flows from the clean sample, class zero, from flows in the live traffic, class one. "
    "Both are mostly normal traffic, so the only thing that consistently separates them is the attacks hidden in the live traffic; this is the principle of Blanchard 2010. "
    "We use five small bagged models so it does not overfit. On its own it reaches 0.97 to 0.998 AUC, and it catches port scans that the distance score misses entirely. "
    "Its weakness is rare attacks: with half a percent attacks it falls to 0.77 on UNSW-NB15, which is why BRACE fuses it with the kNN score.")

# order: move the new slide right after the formula slide; remove 'Every approach on one axis'
lst = p.slides._sldIdLst; ids = list(lst)
new_id = ids[-1]; lst.remove(new_id); lst.insert(idx_formula + 1, new_id)
every_id = list(lst)[idx_every + 1 if idx_every > idx_formula else idx_every]
assert title_of(p.slides.part.related_part(every_id.rId).slide).startswith("Every approach")
p.part.drop_rel(every_id.rId); lst.remove(every_id)
p.save(OUT); print("saved", OUT, len(p.slides), "slides")
