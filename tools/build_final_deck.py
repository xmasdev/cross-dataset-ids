"""End-semester presentation: python tools/build_final_deck.py  ->  reports/10_final_presentation.pptx (+ slide previews)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import deckkit
deckkit.DPI = 144            # resolution of the preview images and of the PDF fallback
from deckkit import Deck

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); V2 = os.path.join(ROOT, "results", "v2")
NAVY, NAVY2, TEAL, TEAL_L, RED, RED_L, AMBER, AMBER_L = "0B1F33", "12344D", "0E7C86", "DDF0F1", "D9482B", "FBE6E0", "E99A1F", "FDF1DC"
SLATE, VIOLET, CARD, MUTED, KNN = "8492A6", "7B5BD6", "F3F6F9", "5B6C7D", "6FB7BD"
D3 = ["CIC-IDS-2017", "UNSW-NB15", "TON_IoT"]
from scipy.stats import wilcoxon


def load(f):
    X = pd.read_csv(os.path.join(V2, f)); X["prev"] = X.prev.astype(str); return X


FM, FX, FT, FG = load("final_methods.csv"), load("final_methods_external.csv"), load("final_methods_temporal.csv"), load("final_methods_ga.csv")


def val(m, t, met="auc", ncal=6000, prev="natural", src=None, proto="random"):
    src = FM if src is None else src
    return round(float(src[(src.method == m) & (src.target == t) & (src.n_cal == ncal) & (src.prev == prev) & (src.protocol == proto)][met].mean()), 3)


PI = {"CIC-IDS-2017": .197, "UNSW-NB15": .639, "TON_IoT": .763}          # attack share of each dataset (precision at its own mix)
prec = lambda m, t: round(PI[t] * val(m, t, "tpr@0.01") / (PI[t] * val(m, t, "tpr@0.01") + (1 - PI[t]) * val(m, t, "fpr@0.01")), 2)
f2 = lambda x: round(x, 2)
KEY = ["target", "n_cal", "prev", "seed"]; W = FM.pivot_table(index=KEY, columns="method", values=["auc", "tpr@0.01"])


def cmp(met, a, b, P=None):
    P = W if P is None else P; dd = (P[met][a] - P[met][b]).dropna(); return dd.mean(), int((dd > 0).sum()), int((dd < 0).sum()), wilcoxon(dd).pvalue


def fp(p):
    return f"{p:.0e}".replace("e-0", "e-") if p < 0.001 else f"{p:.3f}" if p < 0.01 else f"{p:.2f}"


BR = [val("brace", t) for t in D3]; BRX = val("brace", "CSE-CIC-IDS2018", src=FX); XFER = [.870, .721, .846]
SUP = [val("sup_target", t) for t in D3] + [val("sup_target", "CSE-CIC-IDS2018", src=FX)]
REC = [f2(val("brace", t, "tpr@0.01")) for t in D3]; PRE = [prec("brace", t) for t in D3]; F1 = [round(2 * p * r / (p + r), 2) for p, r in zip(PRE, REC)]
KA, KS, PU, SUPT = ([f2(val(m, t, "tpr@0.01")) for t in D3] for m in ("knn_all", "knn_ga", "pu", "sup_target"))
FPR1 = FM[FM.method == "brace"]["fpr@0.01"].mean() * 100
GA_GJO = W.join(FG.pivot_table(index=KEY, columns="method", values=["auc"]).rename(columns={m: m + "_ga" for m in FG.method.unique()}), how="inner")
P_SEL = cmp("auc", "brace", "brace_ga", GA_GJO)[3]
D_SEL = cmp("tpr@0.01", "knn_ga", "knn_all"); D_FUS = cmp("tpr@0.01", "brace", "fisher_all")
O = pd.read_csv(os.path.join(V2, "optimisers_all.csv")); O["gain"] = (O.best_fit / O.fit_all - 1) * 100
rank = O.groupby(["target", "algo"]).best_fit.mean().groupby("target").rank(ascending=False).groupby("algo").mean().sort_values()
og = O.groupby(["algo", "target"]).gain.mean().groupby("algo").mean().reindex(rank.index); RK = {a: i + 1 for i, a in enumerate(rank.index)}   # order: mean rank in fitness
deck = Deck(primary=NAVY2, accent=TEAL, ink=NAVY, card=CARD, muted=MUTED, footer="Cross-dataset generalization of ML-based intrusion detection  ·  B.Tech. Project – I  ·  NSUT")
X0, CW = 0.6, 12.13


def takeaway(s, text):
    s.rect(X0, 6.22, CW, 0.66, TEAL_L, name="Takeaway"); s.text(X0 + 0.25, 6.22, CW - 0.5, 0.66, text, size=15, color=NAVY, anchor="m")


def stat(s, x, y, w, value, label, color, h=1.55, size=44):
    s.rect(x, y, w, h, CARD); s.text(x + 0.25, y + 0.14, w - 0.5, 0.82, value, size=size, bold=True, color=color, anchor="m")
    s.text(x + 0.25, y + 1.0, w - 0.5, h - 1.1, label, size=13, color=MUTED)


def card(s, x, y, w, h, head, body, num=None, fill=CARD, size=14, head_size=16):
    s.rect(x, y, w, h, fill)
    if num is not None:
        s.circle(x + 0.22, y + 0.2, 0.44, TEAL, str(num), 14); s.text(x + 0.82, y + 0.2, w - 1.05, 0.44, head, size=head_size, bold=True, anchor="m")
    else:
        s.text(x + 0.25, y + 0.2, w - 0.5, 0.44, head, size=head_size, bold=True, anchor="m")
    s.text(x + 0.25, y + 0.78, w - 0.5, h - 0.9, body, size=size, color=NAVY2)


# ======================================================================================= 1. title
s = deck.slide("Evaluating and Improving Cross-Dataset Generalization of Machine-Learning-Based Intrusion Detection Systems",
               tag="B.TECH. PROJECT – I  ·  END-SEMESTER EVALUATION  ·  NOVEMBER 2026", dark=True, title_size=36, ty=1.2, th=1.95, tw=11.6, footer=False,
               notes="Good morning. Our project asks what happens when an intrusion detector trained on one network is used on another, why it fails, and what can be done about it without labelled attacks on the new network.")
s.text(0.6, 3.45, 11.6, 0.4, "Detecting attacks on a network the model has never seen, without attack labels", size=20, color="8FD3D9")
for i, (nm, roll) in enumerate([("Shivam Chauhan", "2023UIN3323"), ("Shantanu Agarwal", "2023UIN3330"), ("Deepesh", "2023UIN3358")]):
    s.rect(0.6 + i * 3.95, 4.5, 3.65, 1.1, NAVY2); s.text(0.85 + i * 3.95, 4.62, 3.2, 0.4, nm, size=18, bold=True, color="FFFFFF"); s.text(0.85 + i * 3.95, 5.07, 3.2, 0.3, roll, size=13, color="9FB3C4")
s.text(0.6, 6.05, 12, 0.6, ["**Supervisor:** Dr. Preeti Bansal", "Department of Information Technology  ·  Netaji Subhas University of Technology, New Delhi"], size=14, color="C9D6E2", gap=4)

# ======================================================================================= 2. problem
s = deck.slide("A detector that scores 99% fails on a new network", tag="THE PROBLEM",
               notes="Published intrusion detectors report above 99 percent, but they are trained and tested on the same capture. When we train on one dataset and test on another, every model drops to about 0.47 AUC, which is slightly worse than a coin toss. That gap is what the project is about.")
stat(s, 0.6, 1.85, 5.3, "0.995", "ROC AUC when a model is tested on the dataset it was trained on (5-fold cross-validation)", TEAL, h=1.9)
s.chevron(6.24, 2.5, 0.85, 0.6, SLATE)
stat(s, 7.43, 1.85, 5.3, "0.47", "ROC AUC when the same models are tested on a different dataset. 0.50 is a coin toss.", RED, h=1.9)
for i, (hd, bd) in enumerate([("The usual evaluation", "Train and test on random splits of the same capture. The model sees the same hosts, services and attack tools twice."),
                              ("The real situation", "A detector is built on one network and deployed on another: different hosts, traffic mix and attacks."),
                              ("Our test bed", "CIC-IDS-2017, UNSW-NB15 and TON_IoT, harmonised to 30 shared features. CSE-CIC-IDS2018 kept aside.")]):
    card(s, 0.6 + i * 4.145, 4.02, 3.84, 1.95, hd, bd)
takeaway(s, "**Two questions:** why does the performance disappear, and how do we get it back on a network where no attack has been labelled?")

# ======================================================================================= 3. deliverables
s = deck.slide("What this project delivers", tag="OVERVIEW",
               notes="Four things. A leak-free benchmark. A diagnosis of why transfer fails. An audit of our own mid-semester result, which we withdraw. And BRACE, a method that works on a new network without attack labels and uses a genetic algorithm with a label-free fitness.")
items = [("A leak-free benchmark", "13 supervised models and 6 alignment or domain-adaptation methods on 4 datasets, with proper cross-validation as the reference."),
         ("A diagnosis of the failure", "11 of 30 shared features reverse their meaning between datasets. Benign traffic and attack families differ too."),
         ("An audit of our mid-semester result", "The gain we reported came from choosing features on the test data. Evaluated exactly on all 4,095 subsets, it disappears."),
         ("BRACE: detection without attack labels", "Calibrate on the new network's own traffic. A modern metaheuristic (golden jackal, 2022) selects features with a label-free fitness.")]
for i, (hd, bd) in enumerate(items):
    card(s, 0.6 + (i % 2) * 6.215, 1.85 + (i // 2) * 2.13, 5.915, 1.95, hd, bd, num=i + 1)
takeaway(s, "**Since mid-semester:** pipeline rebuilt from scratch, 7 problems in the earlier code found and corrected, 14 experiments, a 4th dataset for external validation.")

# ======================================================================================= 4. supervised
models = [("Extra trees", .995, .493), ("Hist. gradient boosting", .995, .490), ("MLP", .993, .485), ("XGBoost", .995, .478), ("LightGBM", .995, .475), ("FT-Transformer", .991, .468),
          ("Random forest", .995, .466), ("Logistic regression", .967, .465), ("Linear SVM", .955, .464), ("k-nearest neighbours", .985, .462), ("Decision tree", .985, .460), ("Naive Bayes", .881, .421)]
s = deck.slide("Every supervised model collapses on another dataset", tag="EVALUATION  ·  SUPERVISED TRANSFER",
               notes="Thirteen models, from logistic regression to a transformer for tabular data. Teal is the score on the model's own dataset, red on a different dataset. The choice of model does not matter: the spread between models is 0.07, the drop is 0.5.")
s.bar(0.6, 1.8, 7.7, 4.3, [m[0] for m in models], [("Same dataset (5-fold CV)", [m[1] for m in models], TEAL), ("Different dataset", [m[2] for m in models], RED)],
      horizontal=True, vmax=1.1, lab_size=10, gap=40, alt="Bar chart: ROC AUC of 12 supervised models on their own dataset (0.88 to 0.995) and on a different dataset (0.42 to 0.49)")
stat(s, 8.6, 1.8, 4.13, "0.995", "ROC AUC on the model's own dataset", TEAL, h=1.5)
stat(s, 8.6, 3.45, 4.13, "0.42–0.49", "ROC AUC on a different dataset", RED, h=1.5, size=38)
s.text(8.6, 5.12, 4.13, 0.95, "13 models · 3 seeds · 6 train→test pairs. DANN and Deep CORAL (transfer-only methods) score 0.49 and 0.47.", size=13, color=MUTED)
takeaway(s, "The model family makes no difference: the spread between models (0.07) is small next to the drop (0.5).")

# ======================================================================================= 5. alignment
al = [("Raw", (.465 + .466 + .475 + .485) / 4), ("Standardise", (.516 + .524 + .486 + .492) / 4), ("Quantile align", (.443 + .535 + .515 + .501) / 4), ("CORAL", (.476 + .532 + .516 + .484) / 4),
      ("Benign anchor", (.462 + .599 + .554 + .525) / 4), ("DANN", .487), ("Deep CORAL", .465), ("Same dataset", .995)]
s = deck.slide("Alignment and domain adaptation do not repair it", tag="EVALUATION  ·  ADAPTATION BASELINES",
               notes="The obvious fix is to align the two datasets before transferring. We tried six methods. None lifts the average above 0.60. Individual pairs range from 0.91 down to 0.15, and 0.15 means the model is confidently wrong.")
s.bar(0.6, 1.8, 8.0, 4.3, [a[0] for a in al], [("ROC AUC", [round(a[1], 3) for a in al], SLATE)], vmax=1.1, legend=False, point_colors=[SLATE] * 7 + [TEAL],
      alt="Column chart: mean cross-dataset ROC AUC of seven alignment or domain adaptation methods (0.47 to 0.54) against the same-dataset reference 0.995")
card(s, 8.9, 1.8, 3.83, 2.35, "What the bars show", "Mean ROC AUC, one source dataset → one target, averaged over four models (logistic regression, random forest, LightGBM, MLP).", size=13)
card(s, 8.9, 4.3, 3.83, 1.8, "Pairs differ a lot", "From **0.906** (CIC-IDS-2017 → TON_IoT) to **0.151** (UNSW-NB15 → TON_IoT). Below 0.5 is confidently wrong.", size=13)
takeaway(s, "No alignment or adaptation method lifts average cross-dataset AUC above 0.60. Something deeper than scale is different.")

# ======================================================================================= 6. why 1
s = deck.slide("Why: the same feature means opposite things", tag="DIAGNOSIS  ·  1 OF 2",
               notes="For each feature we asked: do attacks have larger or smaller values than benign flows? Bars above 0.5 mean larger, below mean smaller. Eleven of the 30 features point in opposite directions in two datasets. For example, attacks get fewer reply packets in UNSW-NB15 and more in TON_IoT. A rule learned on one dataset is the wrong rule on the other.")
s.bar(0.6, 1.8, 7.6, 3.95, ["Reply packets", "No reply", "Reply bytes / s", "Byte ratio", "Is TCP"],
      [("UNSW-NB15", [.24, .76, .16, .81, .31], TEAL), ("TON_IoT", [.75, .25, .76, .36, .79], AMBER)], cross=0.5,
      alt="Diverging column chart: single-feature AUC of five features in UNSW-NB15 and TON_IoT, on opposite sides of 0.5")
s.text(0.6, 5.78, 7.6, 0.36, "Single-feature AUC, attack vs benign. Above 0.5: attacks have larger values. Below 0.5: smaller.", size=12, color=MUTED)
stat(s, 8.5, 1.8, 4.23, "11 of 30", "shared features flip direction between at least two datasets", RED, h=1.55)
card(s, 8.5, 3.5, 4.23, 2.6, "Example", "A flow that gets **no reply** is suspicious in UNSW-NB15 (0.76) and reassuring in TON_IoT (0.25). A model that learns “no reply = attack” on one is systematically wrong on the other.")
takeaway(s, "This is why transfer scores fall below chance: the model applies a rule that is reversed on the new network.")

# ======================================================================================= 7. why 2
s = deck.slide("Why: normal traffic and attack families differ too", tag="DIAGNOSIS  ·  2 OF 2",
               notes="Two more measurements. First, a classifier can tell which dataset a benign flow came from with AUC 1.0, even after alignment, so the networks themselves do not overlap. Second, we trained benign versus one attack family on one dataset and tested the same family elsewhere. Only web attacks transfer; DoS learned on UNSW scores 0.095 on TON_IoT.")
stat(s, 0.6, 1.8, 4.2, "1.000", "AUC of telling two datasets apart using benign flows only, before and after alignment", RED, h=1.75)
card(s, 0.6, 3.72, 4.2, 2.38, "What that means", "Normal traffic of two networks does not overlap. Aligning each feature separately cannot make two networks look alike.")
s.bar(5.1, 1.8, 7.63, 3.95, ["DoS U→T", "DoS T→U", "Brute force C→T", "Recon U→C", "Web T→C", "Web C→T"], [("ROC AUC", [.095, .204, .342, .409, .932, .953], RED)],
      cross=0.5, legend=False, point_colors=[RED] * 4 + [TEAL] * 2, alt="Diverging column chart: benign-vs-one-attack-family transfer AUC; DoS, brute force and recon below 0.5, web attacks 0.93 to 0.95")
s.text(5.1, 5.78, 7.63, 0.36, "Same family, train → test.  C = CIC-IDS-2017, U = UNSW-NB15, T = TON_IoT.", size=12, color=MUTED)
takeaway(s, "**“What an attack looks like” does not transfer. “What is unusual for this network” can be defined on any network.**")

# ======================================================================================= 8. audit
s = deck.slide("Our mid-semester gain was a selection effect", tag="AUDIT OF OUR OWN RESULT",
               notes="At mid-semester we reported that a genetic algorithm improved cross-dataset performance. Re-reading the code, the algorithm scored each feature subset on the same test pairs we then reported. The space has only 4,095 subsets, so we evaluated all of them. Chosen on the test pairs the gain is 0.15 to 0.18. Chosen without the target dataset it disappears. We withdraw that claim.")
s.bar(0.6, 1.8, 7.6, 4.3, ["Raw features", "Quantile alignment", "Benign-anchored"],
      [("All 12 features", [.490, .576, .471], SLATE), ("Best subset, chosen on the test pairs", [.651, .723, .650], RED), ("Best subset, chosen without the target", [.569, .582, .460], TEAL)],
      alt="Column chart: cross-dataset AUC with all features, with the subset chosen on the test pairs, and with the subset chosen without the target dataset")
for i, (hd, bd) in enumerate([("What the mid-semester code did", "The GA scored each subset on the same six test pairs that were then reported."),
                              ("What we did now", "Evaluated all 4,095 subsets exactly. No optimiser in the loop."),
                              ("Result", "Chosen properly, the gain disappears. **The mid-semester claim is withdrawn.**")]):
    s.rect(8.5, 1.8 + i * 1.47, 4.23, 1.36, CARD); s.circle(8.7, 1.98 + i * 1.47, 0.44, TEAL, str(i + 1), 14)
    s.text(9.3, 1.92 + i * 1.47, 3.3, 0.3, hd, size=14, bold=True); s.text(9.3, 2.26 + i * 1.47, 3.3, 0.85, bd, size=13, color=NAVY2)
takeaway(s, "No feature subset that can be chosen without the target dataset makes a source-trained classifier transfer.")

# ======================================================================================= 9. shift of approach
s = deck.slide("Change of approach: move the procedure, not the model", tag="PROPOSED METHOD  ·  IDEA",
               notes="So we stopped trying to move a trained model. Instead we move a procedure. On the new network we need two things that every operator has: traffic from a period believed to be clean, and the live unlabelled traffic. We need no labelled attacks and no other dataset.")
for k, (x, fill, col, hd, rows, res, lab) in enumerate([
        (0.6, RED_L, RED, "Transfer a trained model", [("NEEDS", "Labelled attacks from another network"), ("ASSUMES", "Features mean the same thing everywhere")], "0.47", "ROC AUC on the new network"),
        (6.83, TEAL_L, TEAL, "BRACE: calibrate on the new network", [("NEEDS", "A clean traffic sample and the unlabelled live traffic of the new network"), ("ASSUMES", "The clean sample resembles today's normal traffic")], "0.97–0.998", "ROC AUC on the new network")]):
    s.rect(x, 1.85, 5.9, 4.2, fill); s.text(x + 0.3, 2.02, 5.3, 0.4, hd, size=19, bold=True, color=col)
    for j, (lb, tx) in enumerate(rows):
        s.text(x + 0.3, 2.65 + j * 1.0, 5.3, 0.25, lb, size=11, bold=True, color=MUTED); s.text(x + 0.3, 2.9 + j * 1.0, 5.3, 0.6, tx, size=15)
    s.text(x + 0.3, 4.75, 5.3, 0.7, res, size=40, bold=True, color=col, anchor="m"); s.text(x + 0.3, 5.5, 5.3, 0.3, lab, size=13, color=MUTED)
takeaway(s, "**BRACE** = Benign-Relative Anomaly scoring with Calibrated Evolutionary selection. No source dataset. No attack labels.")

# ======================================================================================= 10. pipeline
s = deck.slide("BRACE in five steps", tag="PROPOSED METHOD  ·  PIPELINE",
               notes="Step one: express every feature relative to the clean sample, so zero means typical for this network. Step two: a distance score, how far a flow is from the clean flows. Step three: golden jackal optimisation, a 2022 metaheuristic, chooses the features for that score with a fitness that needs no labels. Step four: a classifier learns to separate the clean sample from the live traffic; the only systematic difference is the hidden attacks. Step five: both scores are combined and the false-alarm rate is fixed in advance.")
s.rect(0.6, 1.82, 5.915, 0.82, AMBER_L); s.text(0.85, 1.82, 5.4, 0.82, "**Input A · clean sample.** About 6,000 flows from a period known to be clean.", size=14, anchor="m")
s.rect(6.815, 1.82, 5.915, 0.82, AMBER_L); s.text(7.065, 1.82, 5.4, 0.82, "**Input B · live traffic.** 30,000 unlabelled flows: mostly normal, some attacks.", size=14, anchor="m")
steps = [("Local scale", "Each feature becomes its rank among the clean sample."), ("Distance score", "How far is a flow from its 5 nearest clean flows?"),
         ("Metaheuristic selection", "Golden jackal optimisation (2022) picks the features, label-free."), ("Stream classifier", "Learns “clean sample vs live traffic”. Attacks stand out."),
         ("Calibrated fusion", "Both scores combined. False-alarm rate fixed in advance.")]
for i, (hd, bd) in enumerate(steps):
    x = 0.6 + i * 2.495; s.rect(x, 2.9, 2.15, 3.05, CARD); s.circle(x + 0.2, 3.08, 0.5, TEAL, str(i + 1), 16)
    s.text(x + 0.2, 3.75, 1.75, 0.62, hd, size=15, bold=True); s.text(x + 0.2, 4.42, 1.75, 1.4, bd, size=13, color=NAVY2)
    if i < 4: s.chevron(x + 2.2, 4.25, 0.24, 0.36, SLATE)
takeaway(s, "**Output:** every flow ranked by suspicion, with alarms raised at a false-alarm rate the operator chooses (for example 1%).")

# ======================================================================================= 11. fitness
s = deck.slide("A fitness function that needs no attack labels", tag="PROPOSED METHOD  ·  METAHEURISTIC SELECTION",
               notes="This is the key idea for the metaheuristic part. Fix the alarm threshold on the clean sample so that a fraction alpha of clean flows would alarm. Then count how many live flows alarm. That count is pi times the true detection rate plus a constant. Pi and alpha are the same for every feature subset, so the subset with the most alarms is the subset that detects the most attacks. We never need to know which flows are attacks.")
s.rect(0.6, 1.82, 12.13, 1.72, CARD)
s.text(0.6, 1.98, 12.13, 0.75, "alarm rate(m)   =   π · TPR(m)   +   (1 − π) · α", size=36, bold=True, color=NAVY, align="c", anchor="m")
s.text(0.6, 2.85, 12.13, 0.5, "the share of live traffic that raises an alarm, for feature subset m, when the threshold is set on the clean sample", size=14, color=MUTED, align="c", anchor="m")
for i, (sym, hd, bd) in enumerate([("π", "Unknown, but constant", "The share of attacks hidden in the live traffic. The same for every feature subset."),
                                   ("α", "Chosen by us", "The false-alarm rate, fixed from the clean sample. The same for every feature subset."),
                                   ("TPR(m)", "Only this changes", "The true detection rate of subset m. More alarms can only come from more attacks caught.")]):
    x = 0.6 + i * 4.145; s.rect(x, 3.72, 3.84, 1.75, TEAL_L if i == 2 else CARD)
    s.text(x + 0.25, 3.82, 1.5, 0.55, sym, size=26, bold=True, color=TEAL, anchor="m"); s.text(x + 1.55, 3.82, 2.1, 0.55, hd, size=13, bold=True, anchor="m", align="r")
    s.text(x + 0.25, 4.45, 3.34, 0.95, bd, size=13, color=NAVY2)
s.text(0.6, 5.62, 12.13, 0.4, "Same argument for ranking:  AUC(live vs clean) = 0.5 + π · (AUC_true − 0.5).   Theory: Blanchard, Lee and Scott, JMLR 2010.", size=13, color=MUTED, align="c", anchor="m")
takeaway(s, "**The subset that raises the most alarms is the subset that catches the most attacks.** Any metaheuristic (golden jackal, grey wolf, PSO…) can maximise it with zero labels.")

# ======================================================================================= 12. headline result
s = deck.slide("Result: close to the labelled ceiling, with no attack labels", tag="RESULTS  ·  HEADLINE",
               notes="Grey is the best supervised transfer we could find with hindsight. Teal is BRACE with no attack labels. Navy is a supervised model that was handed every label of the target, which is the ceiling. BRACE is within 0.02 of the ceiling on all four datasets. The fourth dataset was not looked at until the method was frozen.")
s.bar(0.6, 1.8, 8.1, 4.3, ["CIC-IDS-2017", "UNSW-NB15", "TON_IoT", "CSE-CIC-IDS2018 (held out)"],
      [("Best supervised transfer", [.870, .721, .846, None], SLATE), ("BRACE (no attack labels)", BR + [BRX], TEAL), ("Supervised with the target's labels", SUP, NAVY2)],
      vmax=1.1, lfmt="0.000", lab_size=11, alt="Column chart: ROC AUC of best supervised transfer, BRACE and the labelled ceiling on four datasets")
stat(s, 9.0, 1.8, 3.73, f"{min(BR):.2f}–{max(BR):.3f}", "BRACE ROC AUC with zero attack labels and no source data", TEAL, h=1.55, size=34)
stat(s, 9.0, 3.5, 3.73, "≤ 0.02", "gap to a supervised model that was given every label of the target", NAVY2, h=1.55)
s.text(9.0, 5.2, 3.73, 0.9, f"5 seeds (3 on the held-out dataset). False alarms as requested: {FPR1:.1f}% at a 1% target, over 120 runs.", size=13, color=MUTED)
takeaway(s, f"BRACE beats the best possible supervised transfer by {min(b - x for b, x in zip(BR, XFER)):.2f}–{max(b - x for b, x in zip(BR, XFER)):.2f} AUC and holds on a dataset it was not designed on.")

# ======================================================================================= 13. precision / recall
s = deck.slide("Precision and recall at a 1% false-alarm setting", tag="RESULTS  ·  PRECISION AND RECALL",
               notes="AUC does not depend on the class mix, but precision does, so we report it separately. At 1 percent false alarms BRACE catches 78 to 96 percent of attacks and 95 to 100 percent of its alarms are real. One caveat we state ourselves: these datasets contain many attacks, which flatters precision.")
s.bar(0.6, 1.8, 7.4, 4.3, D3, [("Recall (attacks caught)", REC, TEAL), ("Precision (alarms that are real)", PRE, NAVY2), ("F1", F1, AMBER)], vmax=1.1,
      alt="Column chart: recall, precision and F1 of BRACE on three datasets at a 1% false-alarm threshold")
s.rect(8.3, 1.8, 4.43, 4.3, AMBER_L); s.text(8.55, 1.98, 3.93, 0.4, "Read this with care", size=17, bold=True)
s.text(8.55, 2.5, 3.93, 3.5, [("These datasets are 20–76% attacks, which flatters precision.", {"bullet": True}),
                              ("If attacks were 1% of traffic, precision at this setting would be **0.39–0.48**.", {"bullet": True}),
                              ("The model with all labels would be at **0.46–0.48** too: it is the 1% setting, not the method.", {"bullet": True}),
                              ("Rare attacks need a stricter false-alarm setting.", {"bullet": True})], size=14, gap=8)
takeaway(s, f"On CIC-IDS-2017: of every 100 attacks BRACE flags {REC[0] * 100:.0f}, and of every 100 alarms {PRE[0] * 100:.0f} are real attacks.")

# ======================================================================================= 14. components
s = deck.slide("What each part of BRACE contributes", tag="RESULTS  ·  ABLATION",
               notes="This is detection rate at one percent false alarms. The distance score alone is the floor. Golden jackal feature selection lifts it clearly. The stream classifier is the strongest single part when attacks are plentiful. The fusion is close to it here, and we will see on the next slide why we still fuse.")
s.bar(0.6, 1.8, 8.0, 4.3, D3, [("kNN, all features", KA, KNN), ("kNN + GJO selection", KS, AMBER), ("Stream classifier", PU, VIOLET),
                               ("BRACE (fusion)", REC, TEAL), ("Labelled ceiling", SUPT, NAVY2)], vmax=1.1, lab_size=10, gap=45,
      alt="Column chart: detection rate at 1% false alarms for the kNN score, kNN with golden jackal selection, the stream classifier, BRACE, and the labelled ceiling")
for i, (col, hd, bd) in enumerate([(KNN, "Distance score", "Needs only the clean sample."), (AMBER, "+ Golden jackal", f"{D_SEL[0]:+.2f} on average; better in {D_SEL[1]} of {D_SEL[1] + D_SEL[2]} runs."),
                                   (VIOLET, "Stream classifier", "Finds dense attacks such as port scans."), (TEAL, "Fusion", "The robust choice when attacks are rare.")]):
    s.rect(8.9, 1.8 + i * 1.09, 3.83, 0.98, CARD); s.circle(9.08, 2.07 + i * 1.09, 0.44, col, "", 12)
    s.text(9.7, 1.9 + i * 1.09, 2.9, 0.3, hd, size=14, bold=True); s.text(9.7, 2.22 + i * 1.09, 2.9, 0.5, bd, size=12, color=NAVY2)
takeaway(s, f"Detection rate at 1% false alarms. Golden jackal selection lifts the distance score on CIC-IDS-2017 from {KA[0]:.2f} to {KS[0]:.2f}.")

# ======================================================================================= 15. prevalence
s = deck.slide("When attacks are rare in the live traffic", tag="RESULTS  ·  ATTACK RARITY",
               notes="Real traffic has far fewer attacks than benchmark datasets, so we reduced the share of attacks in the live traffic down to half a percent. The classifier alone collapses because it has nothing to learn from. The distance score is flat because it never looks at the live traffic. BRACE follows the better of the two. At half a percent, plain kNN is slightly ahead: that is the limit of the method.")
for i, (col, lb) in enumerate([(KNN, "kNN, all features"), (VIOLET, "Stream classifier"), (TEAL, "BRACE (fusion)")]):
    s.circle(6.35 + i * 2.2, 1.86, 0.2, col, "", 8); s.text(6.62 + i * 2.2, 1.82, 1.9, 0.28, lb, size=12, anchor="m")
PV = ["natural", "0.1", "0.02", "0.005"]
prev = {t: ([val("knn_all", t, prev=p) for p in PV], [val("pu", t, prev=p) for p in PV], [val("brace", t, prev=p) for p in PV]) for t in D3}
for i, n in enumerate(D3):
    x = 0.6 + i * 4.14; s.text(x, 2.2, 3.85, 0.3, n, size=15, bold=True)
    s.line(x, 2.55, 3.85, 3.5, ["natural", "10%", "2%", "0.5%"], [("kNN", prev[n][0], KNN), ("Classifier", prev[n][1], VIOLET), ("BRACE", prev[n][2], TEAL)], vmin=0.7, vmax=1.0, major=0.1, fmt="0.0",
           legend=False, lab_size=10, alt=f"Line chart for {n}: ROC AUC against the attack share of the live traffic for kNN, the stream classifier and BRACE")
s.text(0.6, 1.82, 5.5, 0.28, "ROC AUC  vs  share of attacks in the live traffic", size=13, color=MUTED, anchor="m")
takeaway(s, "The classifier alone collapses when attacks are rare; kNN is unaffected; **BRACE follows the better of the two.** Below about 150 hidden attacks, kNN alone is slightly ahead.")

# ======================================================================================= 16. metaheuristics
on = {"rs": "Random search", "sfs": "Greedy forward (1971)", "sa": "Sim. annealing (1983)", "ga": "Genetic alg. (1975)", "pso": "Binary PSO (1997)", "de": "Binary DE (1997)",
      "gwo": "Grey wolf (2014)", "woa": "Whale (2016)", "nsga2": "NSGA-II (2002)", "hho": "Harris hawks (2019)", "mpa": "Marine predators (2020)", "sma": "Slime mould (2020)",
      "gjo": "Golden jackal (2022)", "rime": "RIME (2023)"}
s = deck.slide("Metaheuristics: 14 optimisers from 1975 to 2023", tag="RESULTS  ·  METAHEURISTIC OPTIMISATION",
               notes="Left: the detection rate of the distance score at one percent false alarms before and after label-free selection by golden jackal optimisation, a 2022 metaheuristic. Right: fourteen optimisers, including five published between 2019 and 2023, on the same fitness with the same budget of 300 evaluations. Every metaheuristic beats random search. Golden jackal is among the best and ahead of the classic genetic algorithm, which BRACE used originally; swapping it in leaves BRACE's accuracy unchanged. Honest note: inside the fused detector the selection step adds little.")
s.text(0.6, 1.82, 5.6, 0.3, "Detection at 1% false alarms (kNN detector)", size=14, bold=True)
s.bar(0.6, 2.18, 5.6, 3.92, D3, [("All 30 features", KA, KNN), ("Golden jackal subset", KS, AMBER)], vmax=1.0, lab_size=10,
      alt="Column chart: detection at 1% false alarms with all 30 features and with the golden-jackal-selected subset on three datasets")
s.text(6.6, 1.82, 6.13, 0.3, "Fitness gain over all 30 features (%), by mean rank", size=14, bold=True)
s.bar(6.6, 2.18, 6.13, 3.92, [on[a] for a in og.index], [("Gain %", [round(float(v), 1) for v in og.values], TEAL)], horizontal=True, vmin=0, vmax=20, major=5, fmt="0", lfmt="0.0", legend=False,
      point_colors=[SLATE if a == "rs" else AMBER if a == "gjo" else KNN if a == "ga" else TEAL for a in og.index], lab_size=9, gap=30,
      alt="Bar chart: fitness gain over all features for fourteen optimisers, mean of three datasets")
takeaway(s, f"Golden jackal (2022) ranks {RK['gjo']} of 14, ahead of the GA ({RK['ga']}); it is BRACE's selector now. BRACE with it vs with the GA: same AUC (p = {P_SEL:.2f}).")

# ======================================================================================= 17. pretrained
s = deck.slide("Does an already-trained model add anything? No", tag="RESULTS  ·  PRE-TRAINED MODELS",
               notes="A fair objection is that we throw away everything learned on other networks. So we tested it. A model trained on the two other datasets scores 0.65 to 0.71 alone. Added to BRACE as a third score it makes things slightly worse; given as extra input features it changes nothing.")
s.bar(0.6, 1.8, 7.8, 4.3, D3, [("Pre-trained model alone", [.714, .672, .648], SLATE), ("BRACE", [.980, .972, .998], TEAL), ("BRACE + pre-trained model", [.970, .961, .996], VIOLET)], vmax=1.1, lfmt="0.000",
      alt="Column chart: ROC AUC of a pre-trained model alone, BRACE, and BRACE combined with the pre-trained model")
card(s, 8.7, 1.8, 4.03, 2.05, "How we tested it", "Random forest trained with labels on the two other datasets, then used on the third: alone, as a third score, and as extra input features.", size=13)
card(s, 8.7, 4.0, 4.03, 2.1, "What we found", "Alone it catches **1–22%** of attacks at 1% false alarms. Added to BRACE: slightly worse or unchanged.", size=13)
takeaway(s, "It is not “retraining with labels”: BRACE uses zero attack labels. What carries over to a new network is the procedure, not the model.")

# ======================================================================================= 18. typing
s = deck.slide("Naming the attack type with a few labels", tag="RESULTS  ·  ATTACK TYPE",
               notes="BRACE says attack or benign. To name the type, an analyst labels a small number of alarms and the rest are typed from those. With 120 labels, 92 percent, 72 percent and 89 percent of detected attacks get the right type. A type classifier trained on other datasets names almost none. Frequent types are named well, rare ones are missed.")
s.bar(0.6, 1.8, 8.0, 4.3, ["0 (pre-trained)", "20 labels", "40 labels", "120 labels", "All labelled"],
      [("CIC-IDS-2017", [.09, .81, .88, .92, .99], NAVY2), ("UNSW-NB15", [.00, .63, .68, .72, .79], TEAL), ("TON_IoT", [.00, .64, .75, .89, .98], AMBER)], vmax=1.1, lab_size=10,
      alt="Column chart: share of detected attacks given the correct type, by number of analyst labels, on three datasets")
s.rect(8.9, 1.8, 3.83, 1.75, TEAL_L); s.text(9.15, 1.92, 3.33, 1.5, ["**0** attack labels to detect", "**~100** labels to name the type"], size=18, color=NAVY, anchor="m", gap=8)
card(s, 8.9, 3.7, 3.83, 2.4, "Named well / missed", "**Well:** DoS Hulk 93%, port scan 95%, ransomware 100%. **Missed:** bot, slow DoS, SSH brute force (rare types).", size=13)
takeaway(s, "Share of detected attacks given the correct type (10–12 classes). A type classifier trained on other datasets names 0–9%.")

# ======================================================================================= 19. validation
s = deck.slide("Validation: a held-out dataset, and a different day", tag="RESULTS  ·  VALIDATION AND LIMITS",
               notes="Two checks. On the held-out dataset with calibration and live traffic from the same period, BRACE reaches 0.968 and keeps the requested false-alarm rate. But when the clean sample comes from a different day than the monitored traffic, ranking drops and false alarms rise to 8 and 20 percent instead of one. Normal traffic drifts from day to day. We tried calibrating on two clean days; it did not fix it. This is the main open problem.")
s.text(0.6, 1.82, 5.9, 0.3, "ROC AUC of BRACE", size=14, bold=True)
s.bar(0.6, 2.18, 5.9, 3.92, ["CIC-IDS-2017", "CSE-CIC-IDS2018"], [("Clean sample from the same days", [BR[0], BRX], TEAL), ("Clean sample from another day", [val("brace", "CIC-IDS-2017", src=FT, proto="temporal"), val("brace", "CSE-CIC-IDS2018", src=FX, proto="temporal")], RED)], vmax=1.1, lfmt="0.000",
      alt="Column chart: BRACE ROC AUC when the clean sample is from the same days and from another day")
s.text(6.83, 1.82, 5.9, 0.3, "False alarms obtained when 1% was requested", size=14, bold=True)
s.bar(6.83, 2.18, 5.9, 3.92, ["CIC-IDS-2017", "CSE-CIC-IDS2018"], [("Clean sample from the same days", [round(val("brace", "CIC-IDS-2017", "fpr@0.01") * 100, 1), round(val("brace", "CSE-CIC-IDS2018", "fpr@0.01", src=FX) * 100, 1)], TEAL), ("Clean sample from another day", [round(val("brace", "CIC-IDS-2017", "fpr@0.01", src=FT, proto="temporal") * 100, 1), round(val("brace", "CSE-CIC-IDS2018", "fpr@0.01", src=FX, proto="temporal") * 100, 1)], RED)], vmin=0, vmax=25, major=5,
      fmt='0"%"', lfmt='0.0"%"', alt="Column chart: false-alarm rate obtained at a 1% target, same days versus another day")
takeaway(s, "**Holds on a dataset it was not designed on. Breaks when normal traffic drifts between days.** A second clean day did not fix it: the main open problem.")

# ======================================================================================= 20. limitations
s = deck.slide("Limitations we report ourselves", tag="LIMITATIONS",
               notes="We list these because they are measured, not guessed. Drift is the big one. The method needs a clean sample. The fusion needs some attacks in the stream. Web attacks and botnet traffic are mostly missed. The genetic algorithm's role inside the final detector is modest. And these are public testbed datasets with 30 flow-level features.")
lim = [("Benign drift", "Clean sample from another day: false alarms 6–23% at a 1% target."), ("Needs a clean sample", "Not tested with attacks inside the calibration traffic."),
       ("Few hidden attacks", "Below about 150 attacks in the stream, kNN alone is better."), ("Missed attack types", "Web attacks (7%) and botnet (34%) on CIC-IDS-2017."),
       ("Modest role of selection", f"Clear for the kNN score; {D_FUS[0]:+.3f} inside the fusion."), ("Scope", "30 flow features, public testbeds, reduced runs for some studies.")]
for i, (hd, bd) in enumerate(lim):
    x, y = 0.6 + (i % 3) * 4.145, 1.85 + (i // 3) * 2.13; s.rect(x, y, 3.84, 1.95, RED_L if i == 0 else CARD)
    s.circle(x + 0.22, y + 0.2, 0.44, RED if i == 0 else SLATE, str(i + 1), 14); s.text(x + 0.82, y + 0.2, 2.8, 0.44, hd, size=16, bold=True, anchor="m")
    s.text(x + 0.25, y + 0.82, 3.34, 1.0, bd, size=14, color=NAVY2)
takeaway(s, "Stating the limits is part of the result: every number here comes from an experiment in the report.")

# ======================================================================================= 21. novelty
s = deck.slide("What is new in this work", tag="CONTRIBUTION",
               notes="The building blocks come from the statistics literature and are cited. What we did not find in prior work is their use for the cross-dataset intrusion problem together with metaheuristic feature selection driven by a label-free fitness. The closest related project, RIFT, still transfers a source classifier and reports that transfer is not repaired, which agrees with our findings. We say to our knowledge.")
for i, (hd, bd) in enumerate([("A label-free fitness for metaheuristic selection", "Feature selection on the deployment network itself, with no attack labels."),
                              ("Label-free detection for the cross-dataset problem", "kNN score + stream classifier + calibrated fusion, set up on the target only."),
                              ("Knowledge from other datasets helped at no stage", "Not for detecting (0.33–0.71 AUC), not for naming attack types (0–9%).")]):
    s.rect(0.6, 1.85 + i * 1.42, 6.2, 1.3, CARD); s.circle(0.8, 2.05 + i * 1.42, 0.44, TEAL, str(i + 1), 14)
    s.text(1.4, 1.95 + i * 1.42, 5.2, 0.34, hd, size=15, bold=True); s.text(1.4, 2.36 + i * 1.42, 5.2, 0.7, bd, size=13, color=NAVY2)
s.table(7.1, 1.85, 5.63, [["Line of work", "Target attack labels", "Source data", "Selects features on target"], ["Supervised cross-dataset studies", "no", "yes", "no"], ["Domain adaptation", "no", "yes", "no"],
                          ["Metaheuristic feature selection", "yes", "–", "–"], ["**BRACE (this work)**", "**no**", "**no**", "**yes, label-free**"]], [2.4, 1.15, 0.95, 1.4], size=11, row_h=0.72,
        alt="Table positioning BRACE against supervised cross-dataset studies, domain adaptation and metaheuristic feature selection")
s.text(7.1, 5.55, 5.63, 0.55, "Building blocks (semi-supervised novelty detection, conformal p-values) are from prior work and are cited.", size=12, color=MUTED)
takeaway(s, "**To our knowledge**, the first use of label-free metaheuristic feature selection on the target network for cross-dataset intrusion detection.")

# ======================================================================================= 22. conclusion
s = deck.slide("Conclusion", tag="CONCLUSION AND FUTURE WORK", dark=True,
               notes="To conclude. Supervised detectors do not transfer on these datasets and we showed why. Our mid-semester selection result was a selection effect. Scoring flows against the new network's own normal traffic works without attack labels, within 0.02 of the labelled ceiling. And a label-free fitness makes metaheuristic selection possible on the deployment network. Future work is mainly about drift.")
for i, tx in enumerate(["Supervised detectors do not transfer: **0.995 → 0.47 AUC**, for 13 models and 6 adaptation methods.", "The cause is structural: **11 of 30 features reverse their meaning** between networks.",
                        "Our mid-semester selection gain was a selection effect; the corrected result is negative.", f"**BRACE** detects without attack labels: **{min(BR):.2f}–{max(BR):.3f} AUC**, within 0.02 of the labelled ceiling.",
                        "A **label-free fitness** lets modern metaheuristics (golden jackal, grey wolf) select features on the new network."]):
    s.circle(0.6, 1.9 + i * 0.86, 0.46, TEAL, str(i + 1), 14); s.text(1.3, 1.86 + i * 0.86, 6.6, 0.6, tx, size=15, color="FFFFFF", anchor="m")
s.rect(8.4, 1.85, 4.33, 4.2, NAVY2); s.text(8.65, 2.02, 3.83, 0.4, "Future work", size=18, bold=True, color="8FD3D9")
s.text(8.65, 2.6, 3.83, 3.3, [("Drift detection and rolling recalibration", {"bullet": True}), ("A test that rejects a selected subset when the gain is within noise", {"bullet": True}),
                              ("Robustness to attacks inside the clean sample", {"bullet": True}), ("Richer features for web, botnet and rare attack types", {"bullet": True}), ("Write the results up as a paper", {"bullet": True})],
       size=14, color="E6EEF5", gap=8)

# ======================================================================================= 23. thanks
s = deck.slide("Thank you", tag="QUESTIONS", dark=True, title_size=44, ty=1.5, th=0.9, footer=False,
               notes="Thank you. We are happy to take questions. Backup slides follow with the datasets and features, the statistical tests and the references.")
s.text(0.6, 2.55, 11, 0.5, "Questions?", size=24, color="8FD3D9")
for i, (v, lb) in enumerate([("0.47 → 0.98", "ROC AUC on a new network"), ("0", "attack labels used to detect"), ("4", "datasets, one held out")]):
    s.rect(0.6 + i * 4.145, 3.9, 3.84, 1.9, NAVY2); s.text(0.85 + i * 4.145, 4.05, 3.34, 0.9, v, size=40, bold=True, color="FFFFFF", anchor="m"); s.text(0.85 + i * 4.145, 5.05, 3.34, 0.5, lb, size=14, color="9FB3C4")
s.text(0.6, 6.3, 12, 0.5, "Code, results and report:  github.com/xmasdev/cross-dataset-ids  (branch endsem)", size=14, color="C9D6E2")

# ======================================================================================= A1. datasets
s = deck.slide("Backup: datasets and the 30 harmonised features", tag="BACKUP  ·  A1", notes="Backup slide: the four datasets after harmonisation and the seven feature families.")
s.table(0.6, 1.85, 12.13, [["Dataset", "Flows", "Attack share", "Attack types", "Role"], ["CIC-IDS-2017", "2,830,743", "19.7%", "14", "Main"], ["UNSW-NB15", "257,673", "63.9%", "9", "Main"],
                           ["TON_IoT", "211,043", "76.3%", "9", "Main"], ["CSE-CIC-IDS2018", "8,284,195", "26.2%", "–", "Held out for external validation"]], [2.4, 1.6, 1.5, 1.5, 3.2], size=13, row_h=0.44,
        alt="Table of the four datasets: flows, attack share, attack types and role")
s.table(0.6, 4.3, 12.13, [["Feature family", "Features"], ["Volume (7)", "duration, packets and bytes in each direction, totals"], ["Packet size (4) · Ratio (2)", "bytes per packet, size asymmetry, packet and byte ratio"],
                          ["Rate (7) · Shape (1)", "packets/s and bytes/s in each direction, mean inter-arrival time, no reply"], ["Protocol (2) · Service (7)", "TCP, UDP; DNS, HTTP, SSL, SSH, FTP, mail, other"]],
        [3.0, 9.13], size=13, row_h=0.44, alt="Table of the seven feature families")

# ======================================================================================= A2. statistics
s = deck.slide("Backup: paired statistical comparisons", tag="BACKUP  ·  A2", notes="Backup slide: Wilcoxon signed-rank tests over all 120 runs. The fusion is significantly better than either part; the two parts are not different from each other on average, which is the case for combining them.")
s.table(0.6, 1.85, 12.13, [["Comparison (120 paired runs)", "Metric", "Mean difference", "Wins / losses", "p (Wilcoxon)"]] + [[nm, lab, f"{c[0]:+.3f}", f"{c[1]} / {c[2]}", fp(c[3])] for nm, lab, c in (
    ("BRACE vs kNN, all features", "AUC", cmp("auc", "brace", "knn_all")),
    ("BRACE vs stream classifier alone", "AUC", cmp("auc", "brace", "pu")),
    ("Stream classifier vs kNN", "AUC", cmp("auc", "pu", "knn_all")),
    ("kNN + golden jackal vs kNN, all features", "Detection at 1% FA", cmp("tpr@0.01", "knn_ga", "knn_all")),
    ("BRACE vs fusion without selection", "Detection at 1% FA", cmp("tpr@0.01", "brace", "fisher_all")))],
        [3.6, 2.0, 1.7, 1.6, 1.6], size=13, row_h=0.5, alt="Table of paired statistical comparisons")
takeaway(s, f"Each part wins where the other fails (classifier vs kNN: p = {fp(cmp('auc', 'pu', 'knn_all')[3])}), which is the reason to fuse them.")

# ======================================================================================= A3. references
s = deck.slide("Backup: selected references", tag="BACKUP  ·  A3", notes="Backup slide: the full list of references is in the report.")
refs = ["Cantone, Marrocco, Bria. Machine learning in network intrusion detection: a cross-dataset generalization study. IEEE Access, 2024.",
        "Apruzzese, Pajola, Conti. The cross-evaluation of machine learning-based network intrusion detection systems. 2022.",
        "Layeghy, Baktashmotlagh, Portmann. DI-NIDS: domain invariant network intrusion detection system. Knowledge-Based Systems, 2023.",
        "Blanchard, Lee, Scott. Semi-supervised novelty detection. Journal of Machine Learning Research, 2010.",
        "Bates, Candès, Lei, Romano, Sesia. Testing for outliers with conformal p-values. Annals of Statistics, 2023.",
        "Marandon, Lei, Mary, Roquain. Adaptive novelty detection with false discovery rate guarantee. Annals of Statistics, 2024.",
        "Golchin et al. SSCL-IDS: enhancing generalization of intrusion detection with self-supervised contrastive learning. IFIP Networking, 2024.",
        "Arp et al. Dos and don'ts of machine learning in computer security. USENIX Security, 2022.",
        "Chopra, Ansari. Golden jackal optimization. Expert Systems with Applications, 2022.   ·   Liu, Xie. Cauchy combination test. JASA, 2020.",
        "Dang. cross_ids (RIFT). GitHub repository, 2026.   ·   Ziai. Active learning for network intrusion detection. arXiv:1904.01555, 2019."]
s.text(0.6, 1.85, 12.13, 4.9, [(r, {"bullet": True}) for r in refs], size=14, gap=7)

out = os.path.join(ROOT, "reports", "10_final_presentation.pptx"); prev_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results", "v2", "_deck_preview")
warn = deck.save(out, prev_dir); deck.save_pdf(out.replace(".pptx", ".pdf")); print("built", out, len(deck.slides), "slides; previews in", prev_dir)
print("\n".join(["WARNINGS:"] + warn) if warn else "no fit warnings")
