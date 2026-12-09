"""Plain line diagrams for the final report (figures 1-3), drawn like textbook figures: thin black lines, square
boxes, a serif face, no fills or colour.    python experiments/17_report_diagrams.py  ->  reports/figures/d_*.png"""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports", "figures")
plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 10, "savefig.dpi": 220, "savefig.bbox": "tight", "savefig.pad_inches": 0.04})
K, G = "black", "#555555"


def box(ax, x, y, w, h, text, bold_first=False, dashed=False, fs=8):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=K, lw=0.8, ls=(0, (4, 2)) if dashed else "-"))
    lines = text.split("\n")
    if bold_first:
        ax.text(x + w / 2, y + h * 0.66, lines[0], ha="center", va="center", fontsize=fs, weight="bold")
        ax.text(x + w / 2, y + h * 0.3, "\n".join(lines[1:]), ha="center", va="center", fontsize=fs - 1, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, linespacing=1.25)


def arrow(ax, x1, y1, x2, y2, rad=0.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=K, lw=0.8, mutation_scale=9, shrinkA=0, shrinkB=0,
                                                                  connectionstyle=f"arc3,rad={rad}"))


def canvas(w, h, xl, yl):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, xl); ax.set_ylim(0, yl); ax.axis("off"); ax.set_aspect("equal"); return fig, ax


# ------------------------------------------------------------------ figure 1: the two phases
fig, ax = canvas(7.2, 1.75, 146, 35)
steps = [("DA-MFS", "alignment +\nGA/PSO selection"), ("Audit", "evaluation leak\nfound"), ("Benchmark", "13 models,\n6 adaptations"),
         ("Diagnosis", "why transfer\nfails"), ("BRACE", "label-free\ndetector"), ("Validation", "held-out dataset,\nother days")]
w, gap, y, h = 21.0, 3.5, 6, 17
for i, (a, b) in enumerate(steps):
    x = 1 + i * (w + gap); box(ax, x, y, w, h, a + "\n" + b, bold_first=True, fs=8.5)
    if i < len(steps) - 1:
        arrow(ax, x + w, y + h / 2, x + w + gap, y + h / 2)
for x1, x2, lab in ((1, 1 + w, "Phase I (mid-semester)"), (1 + (w + gap), 1 + 6 * w + 5 * gap, "Phase II (end-semester)")):
    ax.plot([x1, x1, x2, x2], [27, 29, 29, 27], color=G, lw=0.7); ax.text((x1 + x2) / 2, 31.5, lab, ha="center", fontsize=8.5, style="italic", color=G)
plt.savefig(os.path.join(FIG, "d_phases.png")); plt.close()

# ------------------------------------------------------------------ figure 2: the leak and its correction
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.4))
for ax in axs:
    ax.set_xlim(0, 70); ax.set_ylim(0, 40); ax.axis("off"); ax.set_aspect("equal")
ax = axs[0]
box(ax, 0, 25, 28, 10, "GA / PSO proposes\na feature subset"); box(ax, 41, 25, 28, 10, "fitness: score on the\n6 train → test pairs")
box(ax, 21, 3, 28, 10, "reported result: score\non the same 6 pairs")
arrow(ax, 28, 31.5, 41, 31.5); arrow(ax, 41, 28, 28, 28); arrow(ax, 55, 25, 42, 13)
ax.text(35, -4, "(a) mid-semester protocol", ha="center", fontsize=9)
ax = axs[1]
box(ax, 0, 25, 28, 10, "choose the subset on\ndatasets A and B only"); box(ax, 41, 25, 28, 10, "freeze the subset")
box(ax, 21, 3, 28, 10, "train on A or B,\ntest on unseen C")
arrow(ax, 28, 30, 41, 30); arrow(ax, 55, 25, 42, 13)
ax.text(35, -4, "(b) corrected protocol", ha="center", fontsize=9)
plt.subplots_adjust(wspace=0.08); plt.savefig(os.path.join(FIG, "d_leak.png")); plt.close()

# ------------------------------------------------------------------ figure 3: BRACE
fig, ax = canvas(7.2, 2.9, 144, 58)
box(ax, 1, 40, 24, 12, "clean sample\n(benign flows)"); box(ax, 1, 8, 24, 12, "live traffic\n(unlabelled)")
box(ax, 33, 24, 21, 12, "local scale\n(rank among\nclean flows)")
box(ax, 64, 40, 28, 12, "kNN distance to\nclean flows, on the\nselected features")
box(ax, 64, 8, 28, 12, "classifier: clean\nsample vs live\ntraffic")
box(ax, 64, 24, 28, 11, "feature selection\n(golden jackal,\nlabel-free fitness)", dashed=True)
box(ax, 101, 24, 20, 12, "p-values,\nFisher\ncombination")
box(ax, 126, 24, 18, 12, "alarm at a\nfixed false-\nalarm rate")
arrow(ax, 25, 46, 34, 33); arrow(ax, 25, 14, 34, 27); arrow(ax, 54, 32, 64, 44); arrow(ax, 54, 28, 64, 16)
arrow(ax, 78, 35, 78, 40); arrow(ax, 92, 46, 101, 33); arrow(ax, 92, 14, 101, 27); arrow(ax, 121, 30, 126, 30)
ax.text(72, 1.5, "No source dataset and no attack label is used.", ha="center", fontsize=8.5, style="italic", color=G)
plt.savefig(os.path.join(FIG, "d_brace.png")); plt.close()
print("wrote d_phases.png d_leak.png d_brace.png")
