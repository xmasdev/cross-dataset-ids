"""Infographics for the consolidated project report: project journey, the evaluation leak, and a comparison of every
approach tried.    python experiments/16_report_figures.py   ->  reports/figures/r_*.png"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from xids.config import OUT, ROOT

FIG = os.path.join(ROOT, "reports", "figures")
NAVY, TEAL, TEAL_L, RED, RED_L, AMBER, AMBER_L, SLATE, CARD, INK2 = "#0B1F33", "#0E7C86", "#DDF0F1", "#D9482B", "#FBE6E0", "#E99A1F", "#FDF1DC", "#8492A6", "#F3F6F9", "#52514e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "savefig.dpi": 200, "savefig.bbox": "tight"})


def box(ax, x, y, w, h, title, body, fc=CARD, ec=SLATE, fs=8, tc=NAVY):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1.0", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h - 1.0, title, ha="center", va="top", fontsize=fs + 0.5, weight="bold", color=tc, linespacing=1.15)
    nt = title.count("\n") + 1
    ax.text(x + w / 2, y + h - 1.6 - nt * 2.9, body, ha="center", va="top", fontsize=fs - 0.5, color=INK2, linespacing=1.4)


def arrow(ax, x1, y1, x2, y2, col=INK2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.3))


# ---------------------------------------------------------------- 1. project journey
fig, ax = plt.subplots(figsize=(12, 2.8)); ax.axis("off"); ax.set_xlim(0, 120); ax.set_ylim(4, 33)
stages = [("Mid-semester\n(Sept 2026)", "DA-MFS: alignment\n+ GA/PSO selection\nreported balanced\naccuracy 0.465 → 0.569", AMBER_L, AMBER),
          ("Audit", "re-read our own code\n7 problems found\nfeatures were chosen\non the test pairs", RED_L, RED),
          ("Rebuild and\nbenchmark", "4 datasets, 30 features\n13 models, 6 adaptation\nmethods: cross-dataset\nAUC 0.42–0.49", CARD, SLATE),
          ("Diagnosis", "11 of 30 features\nflip meaning between\ndatasets; benign traffic\ndoes not overlap", CARD, SLATE),
          ("BRACE", "calibrate on the new\nnetwork, no attack labels\nAUC 0.979 / 0.972 / 0.998\nwithin 0.02 of ceiling", TEAL_L, TEAL),
          ("Validation", "held-out dataset:\n0.969 AUC\n14 optimisers compared\nlimit: day-to-day drift", TEAL_L, TEAL)]
w, gap = 17.4, 2.9
for i, (hd, bd, fc, ec) in enumerate(stages):
    x = 0.8 + i * (w + gap); box(ax, x, 6, w, 21, hd, bd, fc=fc, ec=ec, fs=8)
    ax.text(x + w / 2, 30.5, f"{i + 1}", ha="center", va="center", fontsize=10, weight="bold", color="white", bbox=dict(boxstyle="circle,pad=0.35", fc=ec, ec=ec))
    if i < len(stages) - 1:
        arrow(ax, x + w + 0.3, 16.5, x + w + gap - 0.3, 16.5)
plt.savefig(os.path.join(FIG, "r_journey.png")); plt.close(); print("wrote r_journey.png")

# ---------------------------------------------------------------- 2. the evaluation leak and its correction
fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
for ax in axs: ax.axis("off"); ax.set_xlim(0, 60); ax.set_ylim(0, 40)
ax = axs[0]; ax.set_title("Mid-semester protocol (leaks)", color=RED, weight="bold", fontsize=10)
box(ax, 1, 24, 23, 11, "GA / PSO", "proposes a\nfeature subset", fc=AMBER_L, ec=AMBER)
box(ax, 34, 24, 25, 11, "Fitness", "mean score on the 6\ntrain → test pairs", fc=CARD)
box(ax, 17, 3, 26, 11, "Reported result", "score on the SAME\n6 train → test pairs", fc=RED_L, ec=RED)
arrow(ax, 24.3, 29.5, 33.7, 29.5); ax.annotate("", xy=(24.3, 27), xytext=(33.7, 27), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.3, connectionstyle="arc3,rad=0.4"))
arrow(ax, 46, 23.7, 36, 14.3); ax.text(30, 38.5, "the test labels choose the features", ha="center", fontsize=8, color=RED, style="italic")
ax = axs[1]; ax.set_title("Corrected protocol (leak-free)", color=TEAL, weight="bold", fontsize=10)
box(ax, 1, 24, 27, 11, "Choose the subset", "on datasets A and B only\n(A → B and B → A)", fc=TEAL_L, ec=TEAL)
box(ax, 34, 24, 25, 11, "Freeze the subset", "no further changes", fc=CARD)
box(ax, 17, 3, 26, 11, "Report", "train on A or B,\ntest on unseen C", fc=TEAL_L, ec=TEAL)
arrow(ax, 28.3, 29.5, 33.7, 29.5); arrow(ax, 46, 23.7, 36, 14.3)
ax.text(30, 38.5, "all 4,095 subsets evaluated exactly: the gain disappears", ha="center", fontsize=8, color=TEAL, style="italic")
plt.savefig(os.path.join(FIG, "r_leak.png")); plt.close(); print("wrote r_leak.png")

# ---------------------------------------------------------------- 3. every approach, one axis
S = pd.read_csv(os.path.join(OUT, "supervised_benchmark.csv")); F = pd.read_csv(os.path.join(OUT, "final_methods.csv")); F["prev"] = F.prev.astype(str)
SF = pd.read_csv(os.path.join(OUT, "supfs_summary.csv")); SF = SF[SF.metric == "auc"]
nat = F[(F.n_cal == 6000) & (F.prev == "natural") & (F.protocol == "random")]
m = lambda meth: nat[nat.method == meth].groupby("target").auc.mean().mean()
pair = S[(S.protocol == "pair") & (S.model != "majority")]
rows = [("Supervised transfer, 13 models (mean)", pair[pair.rep == "raw"].auc.mean(), RED),
        ("Domain adaptation / alignment (best method)", pair[pair.rep != "raw"].groupby(["rep", "model"]).auc.mean().max(), RED),
        ("Mid-semester DA-MFS idea, chosen leak-free", SF.groupby("rep").leakfree_selected.mean().max(), RED),
        ("Mid-semester DA-MFS idea, chosen on test (leak)", SF.groupby("rep").oracle_selected.mean().max(), SLATE),
        ("Best transfer per target, picked with hindsight", np.mean([.870, .721, .846]), SLATE),
        ("kNN to the target's benign traffic", m("knn_all"), AMBER), ("kNN + golden jackal selection", m("knn_ga"), AMBER),
        ("Benign-vs-unlabelled classifier", m("pu"), TEAL), ("BRACE (fusion)", m("brace"), TEAL),
        ("Supervised with the target's own labels (ceiling)", m("sup_target"), NAVY)]
fig, ax = plt.subplots(figsize=(8.6, 4.2)); y = np.arange(len(rows))[::-1]
ax.barh(y, [r[1] for r in rows], color=[r[2] for r in rows], height=0.62)
for yi, r in zip(y, rows): ax.text(r[1] + 0.008, yi, f"{r[1]:.3f}", va="center", fontsize=8, color=INK2)
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=8.5); ax.set_xlim(0.4, 1.06); ax.axvline(0.5, color=SLATE, ls=(0, (3, 3)), lw=1)
ax.text(0.505, len(rows) - 0.45, "chance", fontsize=7.5, color=SLATE)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax.set_xlabel("ROC AUC on a network the method was not trained on (mean of CIC-IDS-2017, UNSW-NB15, TON_IoT)"); ax.grid(axis="x", color="#e5e5e5"); ax.set_axisbelow(True)
ax.set_title("red: transfer a trained model   grey: needs hindsight or test labels   amber/teal: calibrate on the target, no attack labels   navy: needs target labels",
             fontsize=7, color=INK2, loc="left")
plt.savefig(os.path.join(FIG, "r_approaches.png")); plt.close(); print("wrote r_approaches.png")
