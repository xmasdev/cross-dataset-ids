"""End-semester presentation (20 slides, 15 minutes) in the monochrome research-proposal template the team chose:
display titles with a rule beneath, a small header line, outlined boxes, framed charts.
    python tools/build_final_deck.py  ->  reports/10_final_presentation.pptx (+ .pdf of the previews)
Every number is read from results/v2 or copied from a table in the report."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
from scipy.stats import wilcoxon
import deckkit
deckkit.DPI = 144
from deckkit import Deck

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); V2 = os.path.join(ROOT, "results", "v2"); FIGS = os.path.join(ROOT, "reports", "figures")
INK, INK2, MUTED = "424242", "4A4A4A", "7A7A7A"
DARK, MID, LIGHT, FAINT = "2B2B2B", "8C8C8C", "C6C6C6", "F2F2F2"
D3 = ["CIC-IDS-2017", "UNSW-NB15", "TON_IoT"]
deck = Deck(primary=DARK, accent=DARK, ink=INK, ink_dark="FFFFFF", bg_dark=DARK, card=FAINT, muted=MUTED, grid="E3E3E3", footer="")
X0, CW, R = 0.6, 12.13, 12.73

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
# ------------------------------------------------------------------ template pieces
def page(title, notes, tx=X0, ty=1.15, tw=6.0, size=54, lines=1, align="l", cover=False):
    """A slide in the template: header line, display title, and the page number."""
    th = lines * 0.92 * size / 72 + 0.1
    s = deck.slide(title, notes=notes, title_size=size, footer=False, tx=tx, ty=ty, th=th, tw=tw, spacing=-1.5, lh=0.92, align=align)
    s.image(os.path.join(FIGS, "nsut_logo.png"), X0, 0.34, 0.3, 0.3, alt="NSUT logo")
    s.text(X0 + 0.38, 0.36, 5, 0.26, "NSUT, Department of IT", size=11, bold=True, color=INK, anchor="m")
    s.text(R - 6, 0.36, 6, 0.26, "December 2026" if cover else "B.Tech. Project I, End-Semester Evaluation", size=11, color=INK, align="r", anchor="m")
    if not cover:
        s.text(R - 1, 7.05, 1, 0.24, str(len(deck.slides)), size=10, color=MUTED, align="r")
    return s


def rule(s, x, y, w):
    s.rect(x, y, w, 0.018, INK, radius=0)


def frame(s, x, y, w, h):
    s.rect(x, y, w, h, None, radius=0, line=INK, line_w=0.75)


def nbox(s, x, y, w, h, n, head, body, size=12.5):
    """Outlined box with an '01.' number, a heading and a short italic body (template 'scope' boxes)."""
    frame(s, x, y, w, h)
    s.text(x + 0.2, y + 0.18, w - 0.4, 0.42, n, size=20, bold=True, color=INK)
    s.text(x + 0.2, y + 0.62, w - 0.4, 0.62, head, size=15, bold=True, color=INK)
    s.text(x + 0.2, y + 1.25, w - 0.4, h - 1.35, body, size=size, italic=True, color=INK2)


def para(s, x, y, w, h, text, size=14):
    s.text(x, y, w, h, text, size=size, color=INK2)


def stat(s, x, y, w, value, label, size=40):
    s.text(x, y, w, 0.8, value, size=size, bold=True, color=DARK, anchor="b")
    s.text(x, y + 0.86, w, 0.6, label, size=12.5, color=MUTED)


# ======================================================================= 1. cover
s = page("Cross-Dataset\nIntrusion\nDetection", lines=3, ty=1.15, tw=7.2, size=60, cover=True,
         notes="Good morning. Our project asks what happens when an intrusion detector trained on one network is used on another, why it fails, and how to detect attacks on a new network without any labelled attacks.")
rule(s, X0, 4.25, 6.9)
s.text(X0, 4.45, 2.9, 0.9, ["B.Tech. Project I", "End-semester evaluation"], size=13, color=INK2, gap=2)
s.text(3.9, 4.45, 3.6, 1.2, "Evaluating and Improving Cross-Dataset Generalization of ML-Based Intrusion Detection Systems", size=13, color=INK2)
s.text(X0, 6.05, 3.3, 0.9, [("Presented by:", {"size": 12}), ("Shivam Chauhan, Shantanu Agarwal, Deepesh", {"size": 12.5, "bold": True})], gap=2)
s.text(3.9, 6.05, 3.6, 0.9, [("Supervisor:", {"size": 12}), ("Dr. Priti Bansal", {"size": 12.5, "bold": True})], gap=2)
frame(s, 8.35, 1.15, 4.38, 5.8)
s.image(os.path.join(FIGS, "nsut_logo.png"), 9.15, 2.05, 2.8, 2.8, alt="NSUT logo")
s.text(8.55, 5.35, 3.98, 1.2, ["Netaji Subhas University of Technology", "Department of Information Technology"], size=12.5, color=INK2, align="c", gap=3)

# ======================================================================= 2. agenda
s = page("Agenda Overview", tx=X0, tw=CW, size=50, align="c",
         notes="Here is the plan for the next fifteen minutes.")
rule(s, 3.2, 2.15, 6.93)
items = ["The problem", "What we did", "Phase I and the audit", "Why transfer fails", "Literature", "BRACE, our method", "Results and validation", "Conclusion"]
for i, it in enumerate(items):
    x = 2.3 + (i // 4) * 4.7; y = 2.65 + (i % 4) * 0.9
    s.circle(x, y, 0.5, None, f"{i + 1:02d}", 13, color=INK, line=INK)
    s.text(x + 0.75, y, 3.6, 0.5, it, size=19, color=INK, anchor="m")

# ======================================================================= 3. problem statement
s = page("Problem\nStatement", lines=2, tw=5.0,
         notes="Published detectors are trained and tested on the same recording. When we train on one dataset and test on another, every model we tried falls to about 0.47 AUC, slightly worse than a coin toss. Our goal is a detector that works on a new network without any labelled attacks from it.")
para(s, 6.3, 1.25, 6.43, 1.6, "Intrusion detectors report near-perfect scores on the dataset they were trained on. Deployed on a different network, they fail. We test this across CIC-IDS-2017, UNSW-NB15 and TON_IoT, with CSE-CIC-IDS2018 held out.")
rule(s, X0, 3.3, CW)
for i, (n, hd, bd) in enumerate([("01.", "0.995 ROC AUC", "On the dataset a model was trained on (5-fold cross-validation)."),
                                 ("02.", "0.47 ROC AUC", "On a different dataset, for every model; 0.5 is a coin toss."),
                                 ("03.", "Our goal", "Detect attacks on a new network without any of its attack labels.")]):
    nbox(s, X0 + i * 4.11, 3.75, 3.9, 2.75, n, hd, bd, size=14)

# ======================================================================= 4. what we did
s = page("What We Did", tw=5.4,
         notes="This is the whole project. At mid-semester we proposed DA-MFS. Our audit found that its gain came from choosing features on the test data. We rebuilt the benchmark, found why transfer fails, built BRACE, and validated it on a dataset we had kept aside.")
para(s, 6.3, 1.2, 6.43, 1.2, "Two phases. Phase I proposed a fix that turned out to rest on an evaluation leak; Phase II corrected it, explained the failure and built a detector that needs no attack labels.")
rule(s, X0, 2.55, CW)
frame(s, X0, 2.9, CW, 2.55)
cols = [("Mid-semester", ["DA-MFS: alignment + GA feature selection", "Reported +0.10 balanced accuracy"]), ("Audit", ["Features chosen on the test pairs", "7 problems corrected"]),
        ("Benchmark", ["13 models, 6 adaptation methods", "0.42–0.49 across datasets"]), ("Diagnosis", ["11 of 30 features flip meaning", "Normal traffic does not overlap"]),
        ("BRACE", ["Detect on the new network itself", "No attack labels, no source data"]), ("Validation", ["0.969 on a held-out dataset", "Limit: day-to-day drift"])]
for i, (hd, bl) in enumerate(cols):
    x = X0 + 0.25 + i * 1.98
    s.text(x, 3.1, 1.85, 0.4, hd, size=16, bold=True, color=INK)
    s.text(x, 3.65, 1.8, 2.7, [(b, {"bullet": True}) for b in bl], size=12, italic=True, color=INK2, gap=8)

# ======================================================================= 5. phase I
s = page("Phase I: DA-MFS", tw=CW, size=50,
         notes="At mid-semester we harmonised five raw counters into twelve shared features. DA-MFS aligned every feature of every dataset to a normal distribution, then a genetic algorithm and particle swarm chose a feature subset, scored by the mean cross-dataset score over the six train-test pairs. It reported balanced accuracy rising from 0.465 to 0.569.")
rule(s, X0, 2.15, 7.4)
para(s, X0, 2.5, 3.5, 3.4, "Five raw flow counters were mapped across the three datasets and seven ratios derived, giving 12 shared features. Each dataset's features were mapped to a normal distribution.", size=13.5)
para(s, 4.4, 2.5, 3.6, 3.4, "A genetic algorithm and binary particle swarm then searched the 4,095 feature subsets, scored on the six source → target pairs. We read the result as proof that transfer could be fixed.", size=13.5)
frame(s, 8.45, 1.2, 4.28, 3.75)
s.table(8.65, 1.45, 3.88, [["Configuration", "Bal. acc."], ["Raw, 12 features", "0.465"], ["Aligned, 12 features", "0.530"], ["DA-MFS, 4 features", "0.569"]], [2.6, 1.28],
        size=13, row_h=0.6, head_fill=DARK, alt="Mid-semester DA-MFS results")
s.text(8.65, 4.1, 3.88, 1.6, "Mean over the six cross-dataset pairs, as reported in September.", size=12, italic=True, color=MUTED)

# ======================================================================= 6. audit
s = page("The Audit", ty=3.15, tw=7.3, size=54,
         notes="Before extending DA-MFS we re-read our own code, asking which data each decision sees. The fitness function scored every subset on exactly the six pairs we then reported, so the test labels chose the features. Our accuracy was also below a constant guess. And with only 4,095 subsets we could check every one exactly. Arp and colleagues call this data snooping.")
frame(s, X0, 1.0, 7.3, 2.0); s.image(os.path.join(FIGS, "d_leak.png"), X0 + 0.1, 1.05, 7.1, 1.9, alt="Diagram of the leaky and corrected protocols")
rule(s, X0, 4.25, 7.3)
para(s, X0, 4.5, 7.3, 2.0, "The fitness that chose the features was computed on the same six train → test pairs we then reported. The test labels were choosing the features. Every problem was corrected before any new result.", size=14)
frame(s, 8.35, 1.0, 4.38, 2.75)
s.text(8.55, 1.15, 4.0, 0.4, "How we found it", size=15, bold=True)
s.text(8.55, 1.65, 4.0, 2.0, [("Re-read the fitness loop", {"bullet": True}), ("Accuracy 0.508 was below a constant guess (0.74)", {"bullet": True}),
                              ("4,095 subsets: we checked every one", {"bullet": True})], size=12.5, italic=True, color=INK2, gap=5)
frame(s, 8.35, 4.0, 4.38, 2.75)
s.text(8.55, 4.15, 4.0, 0.4, "Also corrected", size=15, bold=True)
s.text(8.55, 4.65, 4.0, 2.0, [("Same-dataset score was training accuracy", {"bullet": True}), ("Byte counts defined differently", {"bullet": True}),
                              ("Accuracy hid chance-level models", {"bullet": True})], size=12.5, italic=True, color=INK2, gap=5)

# ======================================================================= 7. exact re-check
s = page("Re-checked\nExactly", lines=2, tw=5.0,
         notes="We trained a model on every one of the 4,095 subsets. Choosing the subset on the test pairs lifts AUC by 0.15 to 0.18. Choosing it without the target dataset gives no reliable gain and stays near chance. We withdrew the mid-semester claim.")
rule(s, X0, 3.0, 4.9)
para(s, X0, 3.3, 4.9, 1.6, "Chosen on the test pairs, a subset gains 0.15–0.18 AUC. Chosen without the target dataset, the gain disappears.")
frame(s, X0, 5.0, 4.9, 1.5)
s.text(X0 + 0.25, 5.15, 4.4, 1.2, [("Mid-semester claim withdrawn.", {"bold": True, "size": 16}), ("No honestly chosen subset makes transfer work.", {"italic": True})], size=13.5, color=INK, gap=4)
s.rect(5.95, 0.95, 0.012, 6.0, INK, radius=0)
s.bar(6.3, 1.2, 6.43, 5.3, ["Raw", "Quantile-aligned", "Benign-anchored"],
      [("All 12 features", [.490, .576, .471], LIGHT), ("Chosen on the test pairs", [.651, .723, .650], MID), ("Chosen without the target", [.569, .582, .460], DARK)],
      vmax=1.0, lfmt="0.00", alt="Column chart: cross-dataset AUC for all features, subset chosen on test pairs, subset chosen without target")

# ======================================================================= 8. benchmark
models = [("Extra trees", .995, .493), ("Hist. gradient boosting", .995, .490), ("MLP", .993, .485), ("XGBoost", .995, .478), ("LightGBM", .995, .475), ("FT-Transformer", .991, .468),
          ("Random forest", .995, .466), ("Logistic regression", .967, .465), ("Linear SVM", .955, .464), ("k-nearest neighbours", .985, .462), ("Decision tree", .985, .460), ("Naive Bayes", .881, .421)]
s = page("Every Model\nCollapses", lines=2, tx=7.85, tw=4.88,
         notes="Thirteen models from logistic regression to a tabular transformer, three seeds. Light grey is the score on the model's own dataset, dark on a different one. Model choice does not matter. Six alignment and domain-adaptation methods, including DANN, do not lift the average above 0.60.")
frame(s, X0, 1.0, 6.9, 5.95)
s.bar(X0 + 0.1, 1.1, 6.7, 5.75, [m[0] for m in models], [("Own dataset", [m[1] for m in models], LIGHT), ("Different dataset", [m[2] for m in models], DARK)],
      horizontal=True, vmax=1.1, lab_size=10, gap=40, alt="Bar chart: ROC AUC of 12 models on their own dataset and on a different dataset")
rule(s, 7.85, 3.0, 4.88)
para(s, 7.85, 3.3, 4.88, 1.3, "13 models, 3 seeds, 6 train → test pairs. The model family changes the result by 0.07; changing the network costs 0.5.")
stat(s, 7.85, 4.75, 2.3, "0.42–0.49", "AUC across datasets", size=30)
stat(s, 10.35, 4.75, 2.38, "≤ 0.60", "best of 6 adaptation methods", size=30)

# ======================================================================= 9. why
s = page("Features Flip\nMeaning", lines=2, tw=5.0,
         notes="For every feature we asked whether attacks have larger or smaller values than normal flows. Above 0.5 means larger. Eleven of thirty features flip between datasets. A flow with no reply is suspicious in UNSW-NB15 and normal in TON_IoT. A rule learned on one network is the wrong rule on the next.")
rule(s, X0, 3.0, 4.9)
para(s, X0, 3.3, 4.9, 1.7, "A flow with no reply is suspicious in UNSW-NB15 and normal in TON_IoT. Normal traffic of two datasets is told apart perfectly (AUC 1.000), even after alignment.")
stat(s, X0, 5.15, 4.9, "11 of 30", "features point in opposite directions in two datasets", size=34)
frame(s, 5.95, 1.0, 6.78, 5.95)
s.bar(6.05, 1.1, 6.58, 5.75, ["Reply packets", "No reply", "Reply bytes/s", "Byte ratio", "Is TCP"], [("UNSW-NB15", [.24, .76, .16, .81, .31], LIGHT), ("TON_IoT", [.75, .25, .76, .36, .79], DARK)],
      cross=0.5, alt="Diverging chart: single-feature AUC of five features in UNSW-NB15 and TON_IoT on opposite sides of 0.5")

# ======================================================================= 10. literature
s = page("Literature", ty=4.2, tx=X0, tw=CW, size=50, align="c",
         notes="Three papers carry the project. Cantone and colleagues showed the problem: models fall to chance across datasets. Blanchard, Lee and Scott proved in 2010 that a classifier separating a clean sample from an unlabelled sample detects the anomalies in it, at a chosen false-alarm rate. Marandon and colleagues in 2024 are the modern form of that idea with conformal p-values, which BRACE also uses.")
for i, (yr, who, venue, role) in enumerate([("2024", "Cantone et al.", "IEEE Access", "The problem: models fall to chance across datasets"),
                                            ("2010", "Blanchard, Lee, Scott", "JMLR", "The foundation: a clean-vs-unlabelled classifier detects anomalies"),
                                            ("2024", "Marandon et al.", "Annals of Statistics", "The modern form, with conformal p-values")]):
    x = X0 + 0.45 + i * 3.95; frame(s, x, 1.0, 3.35, 2.1)
    s.text(x, 1.1, 3.35, 1.9, yr, size=54, bold=True, color=DARK if i == 1 else MID, align="c", anchor="m")
    s.text(x, 3.2, 3.35, 0.35, who, size=15, bold=True, align="c")
    s.text(x, 3.55, 3.35, 0.3, venue, size=12, color=MUTED, align="c")
rule(s, 3.2, 5.15, 6.93)
s.text(X0, 5.4, CW, 0.9, "The problem from Cantone, the principle from Blanchard, its current form from Marandon. We apply it to intrusion detection across networks.", size=14, color=INK2, align="c")

# ======================================================================= 11. idea
s = page("Change of\nApproach", lines=2, tw=5.0,
         notes="So we stop moving a trained model and move a procedure. On the new network we need two things every operator already has: traffic from a period believed clean, and the live unlabelled traffic. No labelled attacks and no other dataset.")
para(s, 6.3, 1.25, 6.43, 1.6, "Do not move a trained model between networks. Move a procedure, and learn on the new network from what every operator already has.")
rule(s, X0, 3.0, CW)
for i, (hd, rows, res) in enumerate([("Transfer a trained model", ["Needs labelled attacks from another network", "Assumes features mean the same everywhere"], "0.47"),
                                     ("BRACE: calibrate on the new network", ["Needs a clean traffic sample and the live, unlabelled traffic", "Assumes the clean sample resembles today's traffic"], f"{min(BR):.2f}–{max(BR):.3f}")]):
    x = X0 + i * 6.215; frame(s, x, 3.35, 5.915, 2.45)
    s.text(x + 0.25, 3.5, 5.4, 0.4, hd, size=17, bold=True)
    s.text(x + 0.25, 4.05, 3.6, 1.9, [(r, {"bullet": True}) for r in rows], size=13, italic=True, color=INK2, gap=6)
    s.text(x + 3.9, 4.15, 1.85, 0.8, res, size=30 if i else 40, bold=True, color=DARK if i else MID, align="r", anchor="m")
    s.text(x + 3.9, 5.0, 1.85, 0.5, "ROC AUC", size=12, color=MUTED, align="r")

# ======================================================================= 12. BRACE
s = page("BRACE", tw=4.5,
         notes="Step one rewrites every feature relative to the clean sample. Step two scores a flow by its distance to the five nearest clean flows. Step three picks the features with golden jackal optimisation and a label-free fitness. Step four trains a classifier to tell clean flows from live flows; the only consistent difference is the hidden attacks. Step five combines both scores and fixes the false-alarm rate in advance.")
para(s, 5.4, 1.2, 7.33, 1.3, "Benign-Relative Anomaly scoring with Calibrated Evolutionary selection. Input: about 6,000 clean flows and the unlabelled live traffic. No source dataset, no attack labels.")
rule(s, X0, 2.65, CW)
for i, (hd, bd) in enumerate([("Local scale", "Each feature becomes its rank among the clean flows."), ("Distance score", "Distance to the 5 nearest clean flows."),
                              ("Feature selection", "Golden jackal optimisation with a label-free fitness."), ("Stream classifier", "Clean vs live traffic: the hidden attacks stand out."),
                              ("Fusion", "p-values combined; false-alarm rate fixed in advance.")]):
    nbox(s, X0 + i * 2.47, 3.0, 2.2, 2.75, f"0{i + 1}.", hd, bd, size=12.5)

# ======================================================================= 13. formula
s = page("The Key Formula", tx=X0, tw=CW, size=50, align="c",
         notes="Fix the alarm threshold on the clean sample, so a fraction alpha of normal flows would alarm. Count alarms in the live traffic. That count is pi times the true detection rate plus a constant, the same mixture model as Blanchard 2010. So the feature subset with more alarms catches more attacks. In the example both subsets give 1,470 false alarms; the extra 180 alarms of subset B can only be caught attacks.")
rule(s, 3.2, 2.15, 6.93)
s.text(X0, 2.4, CW, 0.9, "alarm rate(m)  =  π · TPR(m)  +  (1 − π) · α", size=38, bold=True, color=DARK, align="c", anchor="m")
s.text(X0, 3.3, CW, 0.4, "π: unknown share of attacks.   α: false-alarm rate, fixed.   Only TPR(m) changes with the feature subset m.", size=13.5, color=MUTED, align="c")
frame(s, X0, 4.0, CW, 2.5)
s.table(X0 + 0.3, 4.3, 7.3, [["30,000 live flows, 2% attacks", "Caught", "False alarms", "Alarms"], ["Feature subset A", "300 (50%)", "1,470", "1,770"],
                             ["Feature subset B", "480 (80%)", "1,470", "**1,950**"]], [2.9, 1.4, 1.5, 1.2], size=13, row_h=0.55, head_fill=DARK, alt="Worked example of the label-free fitness")
s.text(8.3, 4.3, 4.13, 2.0, [("More alarms means more attacks caught,", {"bold": True}), ("because false alarms are equal by construction. Any metaheuristic can maximise it, with zero labels.", {})],
       size=13.5, color=INK2, gap=4)

# ======================================================================= 14. results
s = page("Results", tw=5.0,
         notes="Light grey is the best supervised transfer we could find with hindsight. Dark is BRACE with no attack labels. Mid grey is a supervised model handed every label of the target, the ceiling. BRACE is within 0.02 of the ceiling on all four datasets, including CSE-CIC-IDS2018, which we did not touch until the method was fixed.")
rule(s, X0, 2.15, 4.9)
para(s, X0, 2.45, 4.9, 1.6, "With zero attack labels and no source data, BRACE comes within 0.02 of a model trained with the target's own labels, on four datasets.")
stat(s, X0, 4.05, 4.9, f"{min(BR):.2f}–{max(BR):.3f}", "BRACE ROC AUC on the three main datasets", size=36)
s.text(X0, 5.6, 4.9, 0.9, f"0.969 on the held-out dataset. False alarms as requested: {FPR1:.1f}% at a 1% target, over 120 runs.", size=12.5, italic=True, color=MUTED)
s.rect(5.95, 0.95, 0.012, 6.0, INK, radius=0)
s.bar(6.3, 1.1, 6.43, 5.6, ["CIC-IDS-2017", "UNSW-NB15", "TON_IoT", "CSE-CIC-IDS2018"],
      [("Best supervised transfer", XFER + [None], LIGHT), ("BRACE, no attack labels", BR + [BRX], DARK), ("With the target's labels", SUP, MID)],
      vmax=1.1, lfmt="0.00", lab_size=10, alt="Column chart: ROC AUC of best transfer, BRACE and the labelled ceiling on four datasets")

# ======================================================================= 15. rare attacks
PV = ["natural", "0.1", "0.02", "0.005"]
s = page("Rare Attacks", tw=6.0,
         notes="Real traffic has far fewer attacks than these datasets. As we lower the attack share to half a percent, the classifier alone collapses because it has nothing to learn from. The distance score is flat because it never looks at the live traffic. BRACE follows the better of the two. At half a percent, plain kNN is slightly ahead; that is the limit.")
para(s, 6.9, 1.2, 5.83, 1.3, "As attacks become rare in the live traffic, the classifier alone collapses, the distance score stays flat, and BRACE follows the better of the two.")
rule(s, X0, 2.55, CW)
frame(s, X0, 2.85, CW, 3.85)
for i, t in enumerate(D3):
    x = X0 + 0.15 + i * 4.0; s.text(x + 0.1, 2.95, 3.7, 0.3, t, size=13, bold=True)
    s.line(x, 3.3, 3.85, 3.0, ["own", "10%", "2%", "0.5%"], [("kNN", [val("knn_all", t, prev=p) for p in PV], LIGHT), ("Classifier", [val("pu", t, prev=p) for p in PV], MID),
                                                           ("BRACE", [val("brace", t, prev=p) for p in PV], DARK)], vmin=0.7, vmax=1.0, major=0.1, legend=False, lab_size=10,
           alt=f"Line chart for {t}: ROC AUC as the attack share falls")
s.text(X0 + 0.25, 6.33, 11.6, 0.3, "ROC AUC, axis starts at 0.70.  Light: kNN.  Mid grey: classifier alone.  Dark: BRACE.", size=11.5, italic=True, color=MUTED)

# ======================================================================= 16. optimisers
on = {"rs": "Random search", "sfs": "Greedy forward (1971)", "sa": "Sim. annealing (1983)", "ga": "Genetic algorithm (1975)", "pso": "Binary PSO (1997)", "de": "Binary DE (1997)",
      "gwo": "Grey wolf (2014)", "woa": "Whale (2016)", "nsga2": "NSGA-II (2002)", "hho": "Harris hawks (2019)", "mpa": "Marine predators (2020)", "sma": "Slime mould (2020)",
      "gjo": "Golden jackal (2022)", "rime": "RIME (2023)"}
s = page("14 Optimisers", tx=7.85, tw=4.88, size=50,
         notes="We ran fourteen optimisers on the same label-free fitness with the same budget, including five from 2019 to 2023. All beat random search. Golden jackal optimisation from 2022 ranks third and ahead of the genetic algorithm, so BRACE uses it. Swapping one for the other leaves BRACE's accuracy unchanged.")
frame(s, X0, 1.0, 6.9, 5.95)
s.bar(X0 + 0.1, 1.1, 6.7, 5.75, [on[a] for a in og.index], [("Gain %", [round(float(v), 1) for v in og.values], LIGHT)], horizontal=True, vmin=0, vmax=20, major=5, fmt="0", lfmt="0.0",
      legend=False, point_colors=[DARK if a == "gjo" else MID if a == "ga" else LIGHT for a in og.index], lab_size=10, gap=30,
      alt="Bar chart: fitness gain over all 30 features for 14 optimisers, by mean rank")
rule(s, 7.85, 2.15, 4.88)
para(s, 7.85, 2.45, 4.88, 1.6, "Fitness gain over all 30 features, same label-free fitness and 300 evaluations each, ordered by mean rank.")
stat(s, 7.85, 3.95, 4.88, f"#{RK['gjo']} of 14", "golden jackal (2022), BRACE's optimiser", size=36)
s.text(7.85, 5.45, 4.88, 1.3, f"The genetic algorithm ranks #{RK['ga']}. Selection lifts kNN detection from {KA[0]:.2f} to {KS[0]:.2f} on CIC-IDS-2017; swapping optimisers changes BRACE's AUC by 0.001.",
       size=12.5, italic=True, color=MUTED)

# ======================================================================= 17. validation
s = page("Validation", tw=5.0,
         notes="On CSE-CIC-IDS2018, run once with unchanged settings, BRACE reaches 0.969 and keeps the requested one percent false-alarm rate. When the clean sample comes from a different day, normal traffic has changed in between and false alarms rise to 8 and 20 percent. A second clean day did not fix it. This is the main open problem.")
rule(s, X0, 2.15, 4.9)
para(s, X0, 2.45, 4.9, 2.0, "On the held-out CSE-CIC-IDS2018, BRACE reaches 0.969 with the requested false-alarm rate. When the clean sample is from another day, normal traffic has drifted and false alarms rise.")
frame(s, X0, 4.6, 4.9, 1.35)
s.text(X0 + 0.25, 4.75, 4.4, 1.6, [("Open problem: drift.", {"bold": True, "size": 16}), ("A second clean day did not fix it. Recalibration is future work.", {"italic": True})], size=13.5, color=INK, gap=4)
for k, (ttl, ser, kw) in enumerate([("ROC AUC", [("Same days", [BR[0], BRX], DARK), ("Another day", [val("brace", "CIC-IDS-2017", src=FT, proto="temporal"), val("brace", "CSE-CIC-IDS2018", src=FX, proto="temporal")], LIGHT)],
                                     dict(vmax=1.1, lfmt="0.000")),
                                    ("False alarms at a 1% target", [("Same days", [round(val("brace", "CIC-IDS-2017", "fpr@0.01") * 100, 1), round(val("brace", "CSE-CIC-IDS2018", "fpr@0.01", src=FX) * 100, 1)], DARK),
                                                                     ("Another day", [round(val("brace", "CIC-IDS-2017", "fpr@0.01", src=FT, proto="temporal") * 100, 1), round(val("brace", "CSE-CIC-IDS2018", "fpr@0.01", src=FX, proto="temporal") * 100, 1)], LIGHT)],
                                     dict(vmin=0, vmax=25, major=5, fmt='0"%"', lfmt='0.0"%"'))]):
    x = 5.95 + k * 3.45; frame(s, x, 1.0, 3.33, 5.95)
    s.text(x + 0.15, 1.1, 3.0, 0.35, ttl, size=13, bold=True)
    s.bar(x + 0.05, 1.5, 3.23, 5.35, ["CIC-17", "CIC-18"], ser, lab_size=10, alt=f"Column chart: {ttl}, same days versus another day", **kw)

# ======================================================================= 18. conclusion
s = page("Conclusion", tw=5.0,
         notes="To conclude. Supervised detectors do not transfer, because features change meaning between networks. Our mid-semester gain was an evaluation leak, and we corrected it. BRACE detects attacks on a new network without labels, near the labelled ceiling. Its limits: it needs a recent clean sample, it adds little when attacks are extremely rare, and it misses low-volume web and botnet attacks.")
para(s, 6.3, 1.2, 6.43, 1.3, "Moving a trained model between networks fails for a structural reason. Learning on the new network, from its own traffic, works without a single attack label.")
rule(s, X0, 2.55, CW)
for i, (n, hd, bd) in enumerate([("01.", "Findings", f"Transfer: 0.995 → 0.47. Cause: 11 of 30 features flip. BRACE: {min(BR):.2f}–{max(BR):.3f} AUC, no attack labels."),
                                 ("02.", "Limits", "Needs a recent clean sample (8–20% false alarms across days). Misses low-volume web and botnet attacks."),
                                 ("03.", "Next", "Drift detection and recalibration. Richer features. Naming attack types: ~100 labels give 72–92%.")]):
    nbox(s, X0 + i * 4.11, 2.9, 3.9, 2.75, n, hd, bd, size=13.5)

# ======================================================================= 19. the foundation is current
s = page("Still Current", tw=5.4,
         notes="A fair question is why we rely on a 2010 paper. It is the original proof of the idea, used the way one uses a foundational theorem, and the same framework is still being extended at ICML 2022, ICLR 2024 and the Annals of Statistics in 2024. To our knowledge it has not been applied to intrusion detection across networks, or used as a label-free fitness for feature selection. That is our contribution.")
para(s, 6.3, 1.2, 6.43, 1.3, "Blanchard et al. (2010) is the foundation of an active research line. Recent work in top venues builds on the same clean-plus-unlabelled setting.")
rule(s, X0, 2.55, CW)
for i, (yr, ttl, ven, txt) in enumerate([("2022", "Katz-Samuels et al.", "ICML", "Out-of-distribution detection from labelled normal data plus unlabelled wild data"),
                                         ("2024", "Du et al.", "ICLR", "Proves when the mixture (1 − π)·normal + π·anomaly helps detection"),
                                         ("2024", "Marandon et al.", "Annals of Statistics", "Builds on Blanchard directly: AdaDetect, with conformal p-values"),
                                         ("2026", "This work, BRACE", "B.Tech. Project I", "To our knowledge, the first use for cross-network intrusion detection")]):
    x = X0 + (i % 2) * 6.215; y = 2.9 + (i // 2) * 1.85; frame(s, x, y, 5.915, 1.65)
    s.text(x + 0.2, y + 0.15, 1.3, 1.35, yr, size=30, bold=True, color=DARK if i == 3 else MID, anchor="m")
    s.text(x + 1.6, y + 0.18, 4.1, 0.36, f"{ttl}, {ven}", size=14, bold=True)
    s.text(x + 1.6, y + 0.6, 4.1, 0.95, txt, size=12.5, italic=True, color=INK2)

# ======================================================================= 20. thank you
s = page("Thank You", ty=1.6, tw=7.3, size=72, cover=True, notes="Thank you. We are happy to take questions.")
rule(s, X0, 3.0, 7.0)
s.text(X0, 3.25, 3.3, 1.0, ["Questions are welcome."], size=15, color=INK2)
s.text(4.0, 3.25, 3.6, 1.0, "Code and report: github.com/xmasdev/cross-dataset-ids", size=13, color=INK2)
s.text(X0, 6.05, 3.3, 0.9, [("Presented by:", {"size": 12}), ("Shivam Chauhan, Shantanu Agarwal, Deepesh", {"size": 12.5, "bold": True})], gap=2)
s.text(4.0, 6.05, 3.6, 0.9, [("Supervisor:", {"size": 12}), ("Dr. Priti Bansal", {"size": 12.5, "bold": True})], gap=2)
frame(s, 8.35, 1.15, 4.38, 5.8)
s.image(os.path.join(FIGS, "nsut_logo.png"), 9.15, 2.05, 2.8, 2.8, alt="NSUT logo")
s.text(8.55, 5.35, 3.98, 1.2, ["Netaji Subhas University of Technology", "Department of Information Technology"], size=12.5, color=INK2, align="c", gap=3)

out = os.path.join(ROOT, "reports", "10_final_presentation.pptx"); prev_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results", "v2", "_deck_preview")
warn = deck.save(out, prev_dir); deck.save_pdf(out.replace(".pptx", ".pdf")); print("built", out, len(deck.slides), "slides; previews in", prev_dir)
print("\n".join(["WARNINGS:"] + warn) if warn else "no fit warnings")
