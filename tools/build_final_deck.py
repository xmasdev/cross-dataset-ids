"""End-semester presentation (20 slides, 15 minutes): python tools/build_final_deck.py  ->  reports/10_final_presentation.pptx

Design rules: one accent colour (our result) and neutral greys for everything else; no small-capital labels or dot-joined
meta lines; about 80 words a slide; chart axes start at zero unless the slide says where they start; every number is
read from results/v2 or copied from a table in the report.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
from scipy.stats import wilcoxon
import deckkit
deckkit.DPI = 144
from deckkit import Deck

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); V2 = os.path.join(ROOT, "results", "v2"); FIGS = os.path.join(ROOT, "reports", "figures")
INK, INK2, MUTED, RULE = "1B1F24", "3B4048", "6B7280", "DADDE1"
ACC, ACC_L, GREY, GREY_D, CARD = "C2410C", "F7E3D6", "B8BEC6", "5B6470", "F3F3F1"
D3 = ["CIC-IDS-2017", "UNSW-NB15", "TON_IoT"]
deck = Deck(primary=INK, accent=ACC, ink=INK, ink_dark="FFFFFF", bg_dark=INK, card=CARD, muted=MUTED, grid=RULE,
            footer="Cross-dataset intrusion detection, B.Tech. Project I, NSUT")
X0, CW = 0.6, 12.13


# ------------------------------------------------------------------ data
def load(f):
    X = pd.read_csv(os.path.join(V2, f)); X["prev"] = X.prev.astype(str); return X


FM, FX, FT = load("final_methods.csv"), load("final_methods_external.csv"), load("final_methods_temporal.csv")


def val(m, t, met="auc", ncal=6000, prev="natural", src=None, proto="random"):
    src = FM if src is None else src
    return round(float(src[(src.method == m) & (src.target == t) & (src.n_cal == ncal) & (src.prev == prev) & (src.protocol == proto)][met].mean()), 3)


KEY = ["target", "n_cal", "prev", "seed"]; W = FM.pivot_table(index=KEY, columns="method", values=["auc", "tpr@0.01"])


def cmp(met, a, b):
    d = (W[met][a] - W[met][b]).dropna(); return d.mean(), int((d > 0).sum()), int((d < 0).sum()), wilcoxon(d).pvalue


f2 = lambda x: round(x, 2)
BR = [val("brace", t) for t in D3]; BRX = val("brace", "CSE-CIC-IDS2018", src=FX); XFER = [.870, .721, .846]
SUP = [val("sup_target", t) for t in D3] + [val("sup_target", "CSE-CIC-IDS2018", src=FX)]
KA, KS, PU, BT, SUPT = ([f2(val(m, t, "tpr@0.01")) for t in D3] for m in ("knn_all", "knn_ga", "pu", "brace", "sup_target"))
FPR1 = FM[FM.method == "brace"]["fpr@0.01"].mean() * 100
D_SEL = cmp("tpr@0.01", "knn_ga", "knn_all")
O = pd.read_csv(os.path.join(V2, "optimisers_all.csv")); O["gain"] = (O.best_fit / O.fit_all - 1) * 100
rank = O.groupby(["target", "algo"]).best_fit.mean().groupby("target").rank(ascending=False).groupby("algo").mean().sort_values()
og = O.groupby(["algo", "target"]).gain.mean().groupby("algo").mean().reindex(rank.index); RK = {a: i + 1 for i, a in enumerate(rank.index)}
S = pd.read_csv(os.path.join(V2, "supervised_benchmark.csv")); SF = pd.read_csv(os.path.join(V2, "supfs_summary.csv")); SF = SF[SF.metric == "auc"]
pair = S[(S.protocol == "pair") & (S.model != "majority")]
mean_nat = lambda m: round(float(FM[(FM.method == m) & (FM.n_cal == 6000) & (FM.prev == "natural") & (FM.protocol == "random")].groupby("target").auc.mean().mean()), 3)


# ------------------------------------------------------------------ helpers
def lead(s, text, y=6.25):
    """The slide's one-line conclusion, set as plain text (no box)."""
    s.text(X0, y, CW, 0.62, text, size=17, color=INK, anchor="m")


def figure(s, x, y, w, value, label, color=INK, size=48, h=1.6):
    s.text(x, y, w, 0.95, value, size=size, bold=True, color=color, anchor="b")
    s.text(x, y + 1.02, w, h - 1.02, label, size=14, color=MUTED)


def panel(s, x, y, w, h, head, body, fill=CARD, size=14):
    s.rect(x, y, w, h, fill, radius=0.08)
    s.text(x + 0.25, y + 0.2, w - 0.5, 0.36, head, size=16, bold=True)
    s.text(x + 0.25, y + 0.66, w - 0.5, h - 0.8, body.split("\n\n") if isinstance(body, str) else body, size=size, color=INK2, gap=10)


def step(s, x, y, w, n, head, body, fill=CARD, ncol=GREY_D, h=2.5):
    s.rect(x, y, w, h, fill, radius=0.08); s.circle(x + 0.2, y + 0.2, 0.42, ncol, str(n), 13)
    s.text(x + 0.2, y + 0.78, w - 0.4, 0.62, head, size=15, bold=True)
    s.text(x + 0.2, y + 1.42, w - 0.4, h - 1.5, body, size=12.5, color=INK2)


# ======================================================================= 1. title
s = deck.slide("Evaluating and Improving Cross-Dataset Generalization of Machine-Learning-Based Intrusion Detection Systems",
               title_size=30, ty=2.1, th=2.0, tw=8.2, footer=False,
               notes="Good morning. Our project asks what happens when an intrusion detector trained on one network is used on another, why it fails, and how to detect attacks on a new network without labelled attacks.")
s.image(os.path.join(FIGS, "nsut_logo.png"), 0.6, 0.55, 1.25, 1.25, alt="NSUT logo")
s.text(2.05, 0.75, 7, 0.9, ["Netaji Subhas University of Technology", "Department of Information Technology"], size=14, color=MUTED, gap=2)
s.text(0.6, 4.55, 8.2, 0.4, "B.Tech. Project I, end-semester evaluation, 10 December 2026", size=16, color=INK2)
s.rect(9.05, 2.1, 3.68, 2.85, CARD, radius=0.08)
s.text(9.3, 2.3, 3.25, 3.6, [("Presented by", {"color": MUTED, "size": 13}), ("Shivam Chauhan, 2023UIN3323", {"size": 14}), ("Shantanu Agarwal, 2023UIN3330", {"size": 14}),
                             ("Deepesh, 2023UIN3358", {"size": 14, "gap": 18}), ("Supervisor", {"color": MUTED, "size": 13}), ("Dr. Priti Bansal", {"size": 14, "bold": True})], gap=5)

# ======================================================================= 2. problem
s = deck.slide("A detector that scores 0.995 fails on a new network",
               notes="Published detectors are trained and tested on the same capture. When we train on one dataset and test on another, every model we tried falls to about 0.47 AUC, slightly worse than a coin toss. That gap is the subject of the project.")
figure(s, 0.6, 1.9, 5.6, "0.995", "ROC AUC on the dataset a model was trained on (5-fold cross-validation)")
figure(s, 6.8, 1.9, 5.9, "0.47", "ROC AUC when the same model is used on a different dataset; 0.5 is a coin toss", color=ACC)
s.text(0.6, 3.95, 12.1, 1.6, ["We train on one public dataset and test on another: CIC-IDS-2017, UNSW-NB15 and TON_IoT, harmonised to 30 shared flow features. A fourth, CSE-CIC-IDS2018, was kept aside until the end."],
       size=16, color=INK2)
lead(s, "**Two questions:** why does performance disappear, and how do we detect attacks on a network where none are labelled?")

# ======================================================================= 3. journey
s = deck.slide("What we did, in six steps",
               notes="This is the whole project on one slide. At mid-semester we proposed DA-MFS. When we audited it, we found the gain came from choosing features on the test data. We rebuilt the benchmark, diagnosed why transfer fails, built BRACE, and validated it on a dataset we had kept aside.")
J = [("Mid-semester", "DA-MFS: alignment plus GA feature selection", False), ("Audit", "Features were chosen on the test pairs; the gain was not real", False),
     ("Benchmark", "13 models, 6 adaptation methods: 0.42–0.49 across datasets", False), ("Diagnosis", "11 of 30 features mean opposite things on different networks", False),
     ("BRACE", "Detect on the new network itself, with no attack labels", True), ("Validation", "0.969 on a held-out dataset; drift is the open problem", True)]
for i, (hd, bd, ours) in enumerate(J):
    x = 0.6 + i * 2.05; step(s, x, 1.95, 1.85, i + 1, hd, bd, fill=ACC_L if ours else CARD, ncol=ACC if ours else GREY_D, h=3.2)
lead(s, "Steps 1–4 explain the failure, including our own mistake. Steps 5–6 are the contribution.", y=5.6)

# ======================================================================= 4. phase I
s = deck.slide("Phase I: what we proposed at mid-semester",
               notes="At mid-semester we harmonised five raw counters into 12 shared features. DA-MFS aligned every feature of every dataset to a normal distribution, then a genetic algorithm and particle swarm chose a feature subset, scored by the mean cross-dataset score over the six train-test pairs. It reported balanced accuracy rising from 0.465 to 0.569.")
panel(s, 0.6, 1.9, 5.7, 1.75, "1. Align", "Map each feature of each dataset to a standard normal distribution.")
panel(s, 0.6, 3.85, 5.7, 1.75, "2. Select", "GA and binary PSO search the 4,095 subsets of 12 features, scored on the six train → test pairs.")
s.table(6.7, 1.9, 6.03, [["Configuration", "Balanced acc.", "Macro-F1"], ["Raw, 12 features", "0.465", "0.308"], ["Aligned, 12 features", "0.530", "0.385"],
                         ["DA-MFS, 4 features", "0.569", "0.460"]], [2.8, 1.5, 1.2], size=14, row_h=0.55, head_fill=INK, alt="Table of mid-semester DA-MFS results")
s.text(6.7, 4.25, 6.03, 1.3, "Mean over the six cross-dataset pairs, as reported in September.", size=13, color=MUTED)
lead(s, "We read this as proof that alignment plus feature selection fixes transfer. It was not.")

# ======================================================================= 5. audit
s = deck.slide("The audit: the test labels were choosing the features",
               notes="Before extending DA-MFS we re-read our own code, asking which data each decision sees. The fitness function scored every subset on exactly the six pairs we then reported. Our accuracy was also below a constant guess. And with only 4,095 subsets we could check every one exactly. Arp et al. call this data snooping, one of the commonest pitfalls in security machine learning.")
for i, (hd, bd) in enumerate([("GA proposes a subset", "a mask over 12 features"), ("Fitness", "score on the 6 train → test pairs"), ("Reported result", "score on the same 6 pairs")]):
    x = 0.6 + i * 2.5; s.rect(x, 1.95, 2.1, 1.5, ACC_L if i == 2 else CARD, radius=0.08)
    s.text(x + 0.15, 2.05, 1.8, 0.6, hd, size=14, bold=True); s.text(x + 0.15, 2.7, 1.8, 0.7, bd, size=12.5, color=INK2)
    if i < 2: s.chevron(x + 2.13, 2.5, 0.3, 0.4, GREY)
s.text(0.6, 3.65, 7.1, 0.4, "The same pairs chose the features and graded them.", size=14, color=ACC, bold=True)
s.text(0.6, 4.25, 7.1, 1.7, [("How we found it", {"bold": True, "size": 15}), ("Re-read the fitness loop: it evaluated on the reported pairs", {"bullet": True}),
                             ("Accuracy 0.508 was below a constant guess (about 0.74)", {"bullet": True}), ("4,095 subsets: small enough to test every one", {"bullet": True})], size=14, gap=4)
s.table(8.1, 1.95, 4.63, [["Also corrected", ""], ["Same-dataset score", "was training accuracy"], ["Byte counts", "defined differently"], ["TCP flags (CIC)", "unreliable"],
                          ["Accuracy as metric", "hid chance level"]], [1.9, 2.0], size=12.5, row_h=0.5, head_fill=INK, alt="Other problems corrected")
lead(s, "7 problems found in our own pipeline; each one corrected before any new result.")

# ======================================================================= 6. exact re-check
s = deck.slide("Re-checked exactly, the mid-semester gain disappears",
               notes="We trained a model on every one of the 4,095 subsets and every dataset. Choosing the subset on the test pairs lifts AUC by 0.15 to 0.18. Choosing it without the target dataset gives no reliable gain and stays near chance. We withdrew the mid-semester claim.")
s.bar(0.6, 1.8, 7.9, 4.2, ["Raw", "Quantile-aligned", "Benign-anchored"],
      [("All 12 features", [.490, .576, .471], GREY), ("Chosen on the test pairs (mid-semester)", [.651, .723, .650], GREY_D), ("Chosen without the target dataset", [.569, .582, .460], ACC)],
      vmax=1.0, lfmt="0.00", alt="Column chart: cross-dataset AUC with all features, subset chosen on test pairs, subset chosen without the target")
figure(s, 8.9, 1.9, 3.8, "+0.17", "average gain when the test pairs choose the features", color=GREY_D)
figure(s, 8.9, 3.75, 3.8, "≈ 0", "gain when they cannot; AUC stays near 0.5", color=ACC)
lead(s, "**The mid-semester claim is withdrawn.** No subset chosen honestly makes transfer work.")

# ======================================================================= 7. benchmark
models = [("Extra trees", .995, .493), ("Hist. gradient boosting", .995, .490), ("MLP", .993, .485), ("XGBoost", .995, .478), ("LightGBM", .995, .475), ("FT-Transformer", .991, .468),
          ("Random forest", .995, .466), ("Logistic regression", .967, .465), ("Linear SVM", .955, .464), ("k-nearest neighbours", .985, .462), ("Decision tree", .985, .460), ("Naive Bayes", .881, .421)]
s = deck.slide("Rebuilt benchmark: every model collapses",
               notes="Thirteen models, from logistic regression to a tabular transformer, three seeds. Grey is the score on the model's own dataset, orange on a different one. The model family does not matter. Six alignment and domain-adaptation methods, including DANN, do not lift the average above 0.60.")
s.bar(0.6, 1.8, 7.9, 4.3, [m[0] for m in models], [("Own dataset (5-fold CV)", [m[1] for m in models], GREY), ("Different dataset", [m[2] for m in models], ACC)],
      horizontal=True, vmax=1.1, lab_size=10, gap=40, alt="Bar chart: ROC AUC of 12 supervised models on their own and on a different dataset")
figure(s, 8.9, 1.9, 3.8, "0.42–0.49", "ROC AUC across datasets, for every model", color=ACC, size=40)
figure(s, 8.9, 3.75, 3.8, "≤ 0.60", "best of 6 alignment and domain-adaptation methods", color=GREY_D, size=40)
lead(s, "Model choice changes cross-dataset AUC by 0.07. Changing the network costs 0.5.")

# ======================================================================= 8. why
s = deck.slide("Why: the same feature means opposite things",
               notes="For every feature we asked whether attacks have larger or smaller values than normal flows. Bars above 0.5 mean larger. Eleven of thirty features flip between datasets. A flow with no reply is suspicious in UNSW-NB15 and normal in TON_IoT. A rule learned on one network is the wrong rule on the next, which is why transfer falls below chance.")
s.bar(0.6, 1.8, 7.9, 4.2, ["Reply packets", "No reply", "Reply bytes/s", "Byte ratio", "Is TCP"], [("UNSW-NB15", [.24, .76, .16, .81, .31], GREY_D), ("TON_IoT", [.75, .25, .76, .36, .79], ACC)],
      cross=0.5, alt="Diverging column chart: single-feature AUC of five features in UNSW-NB15 and TON_IoT on opposite sides of 0.5")
figure(s, 8.9, 1.9, 3.8, "11 of 30", "features flip direction between two datasets", color=ACC)
s.text(8.9, 3.8, 3.8, 2.2, ["Benign flows of two datasets are told apart with AUC 1.000, even after alignment.", "DoS learned on UNSW-NB15 scores 0.095 on TON_IoT."], size=14, color=INK2, gap=10)
lead(s, "What an attack looks like does not transfer. **What is unusual for this network** can be measured anywhere.")

# ======================================================================= 9. papers
s = deck.slide("Three papers this work stands on",
               notes="Cantone and colleagues showed that every standard model falls to chance across datasets, but offer no method that works without the target's labels. Blanchard, Lee and Scott proved in 2010 that a classifier separating a clean sample from an unlabelled sample is a detector of the anomalies inside it, with a false-alarm rate that can be fixed in advance. Marandon and colleagues, in 2024, are the modern form of that idea with conformal p-values, which BRACE also uses.")
for i, (hd, body, fill) in enumerate([("The problem", ["Cantone et al., IEEE Access, 2024", "Models above 0.99 within a dataset fall to chance across datasets.", "Left open: a method that needs no target labels."], CARD),
                                      ("The foundation", ["Blanchard, Lee, Scott, JMLR, 2010", "A classifier that separates a clean sample from an unlabelled sample detects the anomalies inside it, at a chosen false-alarm rate."], ACC_L),
                                      ("The modern form", ["Marandon et al., Ann. Statistics, 2024", "The same idea with conformal p-values and a guaranteed error rate. BRACE uses both."], CARD)]):
    x = 0.6 + i * 4.145; s.rect(x, 1.9, 3.84, 3.0, fill, radius=0.08)
    s.text(x + 0.25, 2.05, 3.34, 0.35, hd, size=13, color=MUTED)
    s.text(x + 0.25, 2.45, 3.34, 0.75, body[0], size=16, bold=True)
    s.text(x + 0.25, 3.3, 3.34, 1.5, body[1:], size=13.5, color=INK2, gap=8)
lead(s, "The problem from 2024, the principle from 2010, its current form from 2024. **We apply it to intrusion detection.**")

# ======================================================================= 10. idea
s = deck.slide("Change of approach: move the procedure, not the model",
               notes="So we stop moving a trained model. We move a procedure. On the new network we need two things every operator already has: traffic from a period believed clean, and the live unlabelled traffic. No labelled attacks and no other dataset.")
for k, (x, fill, col, hd, rows, res) in enumerate([(0.6, CARD, GREY_D, "Transfer a trained model", [("Needs", "labelled attacks from another network"), ("Assumes", "features mean the same everywhere")], "0.47"),
                                                   (6.83, ACC_L, ACC, "BRACE: calibrate on the new network", [("Needs", "a clean traffic sample and the unlabelled live traffic"), ("Assumes", "the clean sample resembles today's traffic")], f"{min(BR):.2f}–{max(BR):.3f}")]):
    s.rect(x, 1.85, 5.9, 4.1, fill, radius=0.08); s.text(x + 0.3, 2.0, 5.3, 0.4, hd, size=19, bold=True, color=col)
    for j, (lb, tx) in enumerate(rows):
        s.text(x + 0.3, 2.65 + j * 0.95, 5.3, 0.28, lb, size=13, color=MUTED); s.text(x + 0.3, 2.95 + j * 0.95, 5.3, 0.55, tx, size=15)
    s.text(x + 0.3, 4.75, 5.3, 0.75, res, size=40, bold=True, color=col, anchor="m"); s.text(x + 0.3, 5.5, 5.3, 0.3, "ROC AUC on the new network", size=13, color=MUTED)
lead(s, "**BRACE**: Benign-Relative Anomaly scoring with Calibrated Evolutionary selection.")

# ======================================================================= 11. pipeline
s = deck.slide("BRACE in five steps",
               notes="Step one rewrites every feature relative to the clean sample. Step two scores a flow by its distance to the five nearest clean flows. Step three picks the features with golden jackal optimisation and a label-free fitness. Step four trains a classifier to tell clean flows from live flows; the only consistent difference is the hidden attacks. Step five converts both scores to p-values, combines them, and fixes the false-alarm rate in advance.")
for i, (hd, bd) in enumerate([("Local scale", "Each feature becomes its rank among the clean sample."), ("Distance score", "Distance to the 5 nearest clean flows."),
                              ("Feature selection", "Golden jackal optimisation (2022), label-free fitness."), ("Stream classifier", "Clean sample vs live traffic; attacks stand out."),
                              ("Calibrated fusion", "p-values combined; false-alarm rate fixed in advance.")]):
    x = 0.6 + i * 2.47; step(s, x, 1.95, 2.2, i + 1, hd, bd, fill=ACC_L if i == 2 else CARD, ncol=ACC if i == 2 else GREY_D, h=2.85)
s.text(0.6, 5.05, 12.13, 0.5, "Input: about 6,000 clean flows and 30,000 unlabelled live flows. Output: every flow ranked, alarms at 1% false alarms.", size=14, color=MUTED)
lead(s, "No source dataset and no attack label is used at any step.")

# ======================================================================= 12. formula
s = deck.slide("The key formula: a fitness that needs no attack labels",
               notes="Fix the alarm threshold on the clean sample, so a fraction alpha of normal flows would alarm. Count alarms in the live traffic. That count is pi times the true detection rate plus a constant. Pi and alpha are the same for every feature subset, so the subset with more alarms catches more attacks. In the example, both subsets produce 1,470 false alarms; the extra 180 alarms of subset B can only be caught attacks.")
s.rect(0.6, 1.85, 12.13, 1.35, CARD, radius=0.08)
s.text(0.6, 1.9, 12.13, 0.8, "alarm rate(m)  =  π · TPR(m)  +  (1 − π) · α", size=36, bold=True, align="c", anchor="m")
s.text(0.6, 2.7, 12.13, 0.4, "π: unknown share of attacks.   α: false-alarm rate, fixed.   Only TPR(m) changes with the subset m.", size=14, color=MUTED, align="c")
s.table(0.6, 3.5, 7.4, [["30,000 live flows, 2% attacks", "Attacks caught", "False alarms", "Total alarms"], ["Feature subset A", "300 (50%)", "1,470", "1,770"],
                        ["Feature subset B", "480 (80%)", "1,470", "**1,950**"]], [2.9, 1.5, 1.4, 1.4], size=13, row_h=0.55, head_fill=INK, alt="Worked example of the label-free fitness")
s.text(8.3, 3.5, 4.43, 1.0, "False alarms are equal by construction, so more alarms can only mean more attacks caught.", size=15, color=INK2)
s.text(8.3, 4.6, 4.43, 1.2, "The live traffic is the mixture (1 − π)·normal + π·attack: the model of Blanchard et al. (2010) and Du et al. (ICLR 2024).", size=13, color=MUTED)
lead(s, "**The subset that raises the most alarms catches the most attacks.** Any metaheuristic can maximise it.")

# ======================================================================= 13. headline
s = deck.slide("Result: close to the labelled ceiling, with zero attack labels",
               notes="Grey is the best supervised transfer we could find with hindsight. Orange is BRACE, with no attack labels. Dark is a supervised model handed every label of the target, the ceiling. BRACE is within 0.02 of the ceiling on all four datasets, including CSE-CIC-IDS2018, which we did not touch until the method was fixed.")
s.bar(0.6, 1.8, 8.2, 4.3, ["CIC-IDS-2017", "UNSW-NB15", "TON_IoT", "CSE-CIC-IDS2018 (held out)"],
      [("Best supervised transfer", XFER + [None], GREY), ("BRACE, no attack labels", BR + [BRX], ACC), ("Supervised with the target's labels", SUP, INK)],
      vmax=1.1, lfmt="0.000", lab_size=10, alt="Column chart: ROC AUC of best transfer, BRACE and the labelled ceiling on four datasets")
figure(s, 9.15, 1.9, 3.58, f"{min(BR):.2f}–{max(BR):.3f}", "BRACE ROC AUC, three main datasets", color=ACC, size=34)
figure(s, 9.15, 3.75, 3.58, "≤ 0.02", "below a model given every label", size=40)
lead(s, f"False alarms as requested: {FPR1:.1f}% at a 1% target, over 120 runs.")

# ======================================================================= 15. rare attacks
s = deck.slide("When attacks are rare in the live traffic",
               notes="Real traffic has far fewer attacks than these datasets. As we lower the attack share to half a percent, the classifier alone collapses because it has nothing to learn from. The distance score is flat because it never looks at the live traffic. BRACE follows the better of the two. At half a percent, plain kNN is slightly ahead; that is the method's limit.")
PV = ["natural", "0.1", "0.02", "0.005"]
for i, t in enumerate(D3):
    x = 0.6 + i * 4.14; s.text(x, 1.85, 3.85, 0.3, t, size=15, bold=True)
    s.line(x, 2.2, 3.85, 3.55, ["own share", "10%", "2%", "0.5%"], [("kNN", [val("knn_all", t, prev=p) for p in PV], GREY), ("Classifier", [val("pu", t, prev=p) for p in PV], GREY_D),
                                                                   ("BRACE", [val("brace", t, prev=p) for p in PV], ACC)], vmin=0.7, vmax=1.0, major=0.1, legend=False, lab_size=10,
           alt=f"Line chart for {t}: ROC AUC as the attack share falls, for kNN, the classifier and BRACE")
s.text(0.6, 5.78, 12.13, 0.3, "ROC AUC, axis starts at 0.70.   Grey: kNN.   Dark grey: classifier alone.   Orange: BRACE.", size=12, color=MUTED)
lead(s, "The classifier collapses when attacks are rare; **BRACE follows the better of the two.**")

# ======================================================================= 16. optimisers
on = {"rs": "Random search", "sfs": "Greedy forward (1971)", "sa": "Sim. annealing (1983)", "ga": "Genetic algorithm (1975)", "pso": "Binary PSO (1997)", "de": "Binary DE (1997)",
      "gwo": "Grey wolf (2014)", "woa": "Whale (2016)", "nsga2": "NSGA-II (2002)", "hho": "Harris hawks (2019)", "mpa": "Marine predators (2020)", "sma": "Slime mould (2020)",
      "gjo": "Golden jackal (2022)", "rime": "RIME (2023)"}
s = deck.slide("Fourteen optimisers, from 1975 to 2023",
               notes="We ran fourteen optimisers on the same label-free fitness, with the same budget of 300 evaluations, including five published between 2019 and 2023. All beat random search. Golden jackal optimisation, from 2022, ranks third and ahead of the genetic algorithm, so BRACE uses it. Swapping one for the other leaves BRACE's accuracy unchanged, so the method does not depend on one optimiser.")
s.bar(0.6, 1.8, 7.6, 4.35, [on[a] for a in og.index], [("Gain %", [round(float(v), 1) for v in og.values], GREY)], horizontal=True, vmin=0, vmax=20, major=5, fmt="0", lfmt="0.0",
      legend=False, point_colors=[ACC if a == "gjo" else GREY_D if a == "ga" else GREY for a in og.index], lab_size=10, gap=30,
      alt="Bar chart: fitness gain over all 30 features for 14 optimisers, ordered by mean rank")
figure(s, 8.6, 1.9, 4.13, f"#{RK['gjo']} of 14", "golden jackal (2022), now BRACE's optimiser", color=ACC, size=40)
s.text(8.6, 3.75, 4.13, 2.3, [f"Genetic algorithm ranks #{RK['ga']}; swapping them changes BRACE's AUC by 0.001 (p = 0.20).", f"Selection lifts kNN detection at 1% false alarms from {KA[0]:.2f} to {KS[0]:.2f} on CIC-IDS-2017 ({D_SEL[1]} of {D_SEL[1] + D_SEL[2]} runs better).", "Newer is not automatically better: four recent methods rank lower."], size=13.5, color=INK2, gap=8)
lead(s, "Fitness gain over using all 30 features, by mean rank. The result does not hinge on the optimiser.")

# ======================================================================= 17. validation
s = deck.slide("Validation: a held-out dataset, and a different day",
               notes="On CSE-CIC-IDS2018, run once with unchanged settings, BRACE reaches 0.969 and keeps the requested one percent false-alarm rate. When the clean sample comes from a different day, normal traffic has changed in between and false alarms rise to 8 and 20 percent. A second clean day did not fix it. This is the main open problem.")
s.bar(0.6, 1.95, 5.9, 3.9, ["CIC-IDS-2017", "CSE-CIC-IDS2018"], [("Clean sample, same days", [BR[0], BRX], ACC), ("Clean sample, another day", [val("brace", "CIC-IDS-2017", src=FT, proto="temporal"), val("brace", "CSE-CIC-IDS2018", src=FX, proto="temporal")], GREY)],
      vmax=1.1, lfmt="0.000", alt="Column chart: BRACE ROC AUC with the clean sample from the same days and from another day")
s.bar(6.83, 1.95, 5.9, 3.9, ["CIC-IDS-2017", "CSE-CIC-IDS2018"], [("Same days", [round(val("brace", "CIC-IDS-2017", "fpr@0.01") * 100, 1), round(val("brace", "CSE-CIC-IDS2018", "fpr@0.01", src=FX) * 100, 1)], ACC),
                                                                  ("Another day", [round(val("brace", "CIC-IDS-2017", "fpr@0.01", src=FT, proto="temporal") * 100, 1), round(val("brace", "CSE-CIC-IDS2018", "fpr@0.01", src=FX, proto="temporal") * 100, 1)], GREY)],
      vmin=0, vmax=25, major=5, fmt='0"%"', lfmt='0.0"%"', alt="Column chart: false-alarm rate obtained at a 1% target")
s.text(0.6, 1.62, 5.9, 0.3, "ROC AUC", size=14, bold=True); s.text(6.83, 1.62, 5.9, 0.3, "False alarms when 1% was requested", size=14, bold=True)
lead(s, "**Holds on a dataset it was not designed on. Breaks when normal traffic drifts between days.**")

# ======================================================================= 18. all approaches
rows = [("Supervised transfer, 13 models", pair[pair.rep == "raw"].auc.mean(), GREY), ("Best adaptation method", pair[pair.rep != "raw"].groupby(["rep", "model"]).auc.mean().max(), GREY),
        ("Mid-semester DA-MFS, chosen honestly", SF.groupby("rep").leakfree_selected.mean().max(), GREY), ("kNN to the target's own traffic", mean_nat("knn_all"), GREY_D),
        ("Stream classifier", mean_nat("pu"), GREY_D), ("BRACE", mean_nat("brace"), ACC), ("Ceiling: target's own labels", mean_nat("sup_target"), INK)]
s = deck.slide("Every approach on one axis",
               notes="This collects the project. Every way of carrying a trained model across stays between 0.47 and 0.60. Everything that calibrates on the target's own traffic, with no attack labels, is above 0.91, and BRACE is within about 0.01 of the ceiling. A model pre-trained on other datasets adds nothing when combined with BRACE.")
s.bar(0.6, 1.8, 8.4, 4.3, [r[0] for r in rows], [("ROC AUC", [round(float(r[1]), 3) for r in rows], GREY)], horizontal=True, vmin=0, vmax=1.0, major=0.2, lfmt="0.000", legend=False,
      point_colors=[r[2] for r in rows], lab_size=11, gap=35, alt="Bar chart: mean ROC AUC on an unseen network for every approach in the project")
s.text(9.35, 1.9, 3.38, 4.1, ["Mean ROC AUC on a network the method was not trained on.", "Carrying a model across: 0.47–0.60.", "Calibrating on the target: above 0.91.",
                             "A model pre-trained elsewhere adds nothing to BRACE."], size=14, color=INK2, gap=10)
lead(s, "The gain comes from where the detector learns, not from a better model.")

# ======================================================================= 19. conclusion
s = deck.slide("Conclusion, limits and next steps",
               notes="To conclude. Supervised detectors do not transfer, because features change meaning between networks. Our mid-semester gain was an evaluation leak, and we corrected it. BRACE detects attacks on a new network without labels, near the labelled ceiling. Its limits: it needs a recent clean sample, it adds little when attacks are extremely rare, and it misses low-volume web and botnet attacks. Naming the attack type needs about a hundred labelled alarms.")
s.text(0.6, 1.9, 6.6, 4.2, [("Supervised detectors do not transfer: 0.995 → 0.47.", {"bullet": True}), ("Cause: 11 of 30 features reverse meaning between networks.", {"bullet": True}),
                            ("Our mid-semester gain was a leak; corrected and withdrawn.", {"bullet": True}), (f"BRACE: {min(BR):.2f}–{max(BR):.3f} AUC, no attack labels, 0.969 held out.", {"bullet": True}),
                            ("A label-free fitness makes metaheuristic selection possible on the new network.", {"bullet": True})], size=16, gap=12)
panel(s, 7.6, 1.9, 5.13, 1.95, "Limits", "Needs a recent clean sample (8–20% false alarms across days). Misses low-volume web and botnet attacks.", fill=CARD, size=13.5)
panel(s, 7.6, 4.05, 5.13, 1.95, "Next", "Drift detection and automatic recalibration. Richer features. Naming attack types: ~100 labels give 72–92%.", fill=ACC_L, size=13.5)

# ======================================================================= 19b. the foundation is current
s = deck.slide("The 2010 foundation is active research today",
               notes="A fair question is why we rely on a 2010 paper. It is the original proof of the idea, the way one uses a foundational theorem, and the same framework is still being extended at the top venues: ICML 2022, ICLR 2024 and the Annals of Statistics in 2024. What has not been done is to apply it to intrusion detection across networks, or to use it as a label-free fitness for feature selection. That is our contribution.")
s.table(0.6, 1.85, 12.13, [["Year", "Paper", "Venue", "What it does with the clean-plus-unlabelled setting"],
                           ["2010", "Blanchard, Lee, Scott: Semi-supervised novelty detection", "JMLR", "Proves the classifier detects the anomalies; false-alarm rate set in advance"],
                           ["2022", "Katz-Samuels et al.: Training OOD detectors in their natural habitats", "ICML", "Deep out-of-distribution detection from labelled normal plus unlabelled wild data"],
                           ["2024", "Du et al.: How does unlabeled data provably help OOD detection?", "ICLR", "Proves when the mixture (1 − π)·normal + π·anomaly helps"],
                           ["2024", "Marandon et al.: Adaptive novelty detection with FDR guarantee", "Ann. Statistics", "Builds on it directly (AdaDetect), with conformal p-values"],
                           ["2026", "This work: BRACE", "–", "**To our knowledge, first use for cross-network intrusion detection and as a label-free fitness for feature selection**"]],
        [0.7, 4.6, 1.5, 5.3], size=12.5, row_h=0.62, head_fill=INK, bold_rows=(5,), alt="Table of recent papers working in the 2010 clean-plus-unlabelled framework")
lead(s, "Old foundation, current research. Unlabelled traffic is abundant and free; labelled attacks are not.")

# ======================================================================= 20. thanks
s = deck.slide("Thank you", dark=True, title_size=48, ty=2.2, th=1.0, footer=False,
               notes="Thank you. We are happy to take questions.")
s.text(0.6, 3.4, 11, 0.5, "Questions are welcome.", size=24, color="F2B48C")
s.text(0.6, 4.4, 11, 1.2, ["Shivam Chauhan, Shantanu Agarwal, Deepesh", "Supervisor: Dr. Priti Bansal", "Code and report: github.com/xmasdev/cross-dataset-ids"], size=15, color="C9CDD3", gap=6)

out = os.path.join(ROOT, "reports", "10_final_presentation.pptx"); prev_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results", "v2", "_deck_preview")
warn = deck.save(out, prev_dir); deck.save_pdf(out.replace(".pptx", ".pdf")); print("built", out, len(deck.slides), "slides; previews in", prev_dir)
print("\n".join(["WARNINGS:"] + warn) if warn else "no fit warnings")
