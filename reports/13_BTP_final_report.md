```{=typst}
#set page(paper: "a4", margin: (x: 2.2cm, y: 2.2cm), numbering: none)
#set text(size: 11pt, font: "Libertinus Serif")
#set par(justify: true, leading: 0.72em, spacing: 1.1em)
#set heading(numbering: none)
#show heading.where(level: 2): it => { v(0.6em); text(size: 13pt, it); v(0.2em) }
#show heading.where(level: 3): it => { v(0.4em); text(size: 11pt, it); v(0.1em) }
#show figure.caption: set text(size: 9.5pt)
#show table: set text(size: 9.5pt)
#set table(stroke: (x, y) => (top: if y == 0 { 0.8pt } else { 0pt }, bottom: if y == 0 { 0.6pt } else { 0.3pt + luma(200) }), fill: (x, y) => if y == 0 { luma(235) } else { none }, inset: 5pt)
#show table.cell.where(y: 0): set text(weight: "bold")
#align(center)[
  #v(0.8cm)
  #text(size: 13pt, weight: "bold")[NETAJI SUBHAS UNIVERSITY OF TECHNOLOGY] \
  #text(size: 11pt)[Department of Information Technology] \
  #v(0.9cm)
  #image("figures/nsut_logo.png", width: 3.6cm)
  #v(0.9cm)
  #text(size: 17pt, weight: "bold")[Evaluating and Improving Cross-Dataset Generalization \ of Machine-Learning-Based Intrusion Detection Systems]
  #v(0.5cm)
  #text(size: 12pt)[B.Tech. Project – I: End-Semester Report]
  #v(1.4cm)
  #text(size: 11.5pt)[*Supervisor:* Dr. Priti Bansal] \
  #v(0.2cm)
  #text(size: 10.5pt)[Signature: #box(width: 5cm, repeat[.])]
  #v(1.3cm)
  #text(size: 11.5pt, weight: "bold")[Submitted by]
  #v(0.3cm)
  #table(columns: (5cm, 3.6cm, 4.2cm), stroke: none, align: left, inset: 6pt,
    [*Name*], [*Roll number*], [*Signature*],
    [Shivam Chauhan], [2023UIN3323], [#box(width: 3.6cm, repeat[.])],
    [Shantanu Agarwal], [2023UIN3330], [#box(width: 3.6cm, repeat[.])],
    [Deepesh], [2023UIN3358], [#box(width: 3.6cm, repeat[.])])
  #v(1.3cm)
  #text(size: 11pt)[Date of submission: 10 December 2026]
]
#pagebreak()
#set page(numbering: "1")
#counter(page).update(1)
#outline(title: [Table of Contents], depth: 2, indent: 1em)
#pagebreak()
```

## 1. Abstract

Machine-learning intrusion detectors score above 99% when they are trained and tested on the same
dataset, but a deployed detector must work on a network it was never trained on. This project
measures that gap on CIC-IDS-2017, UNSW-NB15 and TON_IoT, explains why it occurs, and proposes a
method that does not rely on transferring a trained model.

In the first phase we harmonised the three datasets and proposed Domain-Aligned Metaheuristic
Feature Selection (DA-MFS), which reported a rise in cross-dataset balanced accuracy from 0.465 to
0.569. An audit of that work showed that the feature subsets had been chosen on the same
train–test pairs that were then reported; evaluated exactly over all 4,095 subsets without that
leak, the gain disappears. In the second phase we rebuilt the evaluation: 13 supervised models and
6 alignment and domain-adaptation methods all reach about 0.995 ROC AUC within a dataset and only
0.42–0.49 across datasets, because 11 of 30 shared features point in opposite directions in
different networks.

We therefore propose **BRACE** (Benign-Relative Anomaly scoring with Calibrated Evolutionary
selection), which is set up on the target network from a clean traffic sample and its unlabelled
live traffic, with no attack labels and no source dataset. It combines a nearest-neighbour
distance to the network's own normal traffic, a classifier that separates the clean sample from
the live traffic, and a calibrated fusion of the two; golden jackal optimisation selects features
with a fitness that needs no attack labels. BRACE reaches 0.979 / 0.972 / 0.998 ROC AUC on the
three datasets and 0.969 on a held-out fourth dataset, within 0.02 of a model trained with the
target's own labels.

**Keywords:** intrusion detection, cross-dataset generalisation, dataset shift, metaheuristic
feature selection, golden jackal optimisation, novelty detection.

## 2. Introduction

A network intrusion detection system (NIDS) watches network traffic and raises an alarm when a
flow (one conversation between two hosts) looks malicious. Machine-learning NIDS learn this from
public benchmark datasets [2]–[4] and routinely report accuracies above 99%. Those numbers come
from training and testing on random splits of the *same* recording. In practice a detector is
built on one network and used on another, with different hosts, services, traffic and attack
tools. This project asks how much of the reported performance survives that move, why the rest is
lost, and what can be done about it, with metaheuristic optimisation as one of the tools.

The work ran in two phases (Figure 1). Phase I, presented at mid-semester, harmonised three
datasets, measured the gap and proposed DA-MFS. Phase II began by auditing Phase I, found that the
DA-MFS gain came from an evaluation leak, rebuilt the evaluation, diagnosed the failure and
developed BRACE.

![The two phases of the project.](figures/r_journey.png){width=100%}

The main contributions are: (i) a leak-free cross-dataset benchmark of 13 models and 6
adaptation methods; (ii) a diagnosis of why transfer fails; (iii) an exact audit of our own
mid-semester result; (iv) BRACE, a detector that needs no attack labels and no source data, with a
label-free fitness that lets metaheuristics select features on the deployment network; and (v) a
comparison of 14 optimisers from 1975 to 2023 and validation on a held-out dataset.

## 3. Motivation

**The headline numbers do not describe deployment.** Cantone et al. [1] showed that models scoring
above 0.99 within a dataset drop to near chance on another dataset. Our mid-semester baseline
reproduced this.

**Labelled attacks are exactly what a new network lacks.** An operator does have two things: traffic
recorded while the network was believed to be clean, and an endless stream of unlabelled live
traffic. A detector that needs only these can be set up on any network.

**Feature selection is usually evaluated in the wrong setting.** Metaheuristic feature selection for
NIDS [7] optimises accuracy inside one labelled dataset. A subset chosen that way was never required
to work elsewhere, and its fitness needs labels the new network does not have.

**Evaluation mistakes are easy to make.** Arp et al. [14] list *data snooping*, letting test
information influence design choices, among the most common pitfalls in security machine learning.
We found an instance of it in our own Phase I pipeline, and correcting it shaped Phase II.

## 4. Literature Survey

**Datasets.** CIC-IDS-2017 and its larger successor CSE-CIC-IDS2018 [2] record enterprise traffic
with brute-force, DoS, web, botnet and port-scan attacks. UNSW-NB15 [3] was generated with a
commercial traffic tool and has nine attack categories. TON_IoT [4] comes from an IoT testbed with
nine attack types. The three main datasets share no column names; only five flow counters (duration,
bytes and packets in each direction) map cleanly between them.

**Cross-dataset generalisation.** Cantone et al. [1] trained standard models on one dataset and
tested on others, found near-chance performance for every model, and attributed it to differences in
feature distributions. They do not propose a method that works without target data.

**Domain adaptation.** DANN [6] learns features that a domain classifier cannot tell apart, and
DI-NIDS [5] applies the idea to intrusion detection with several source datasets. Both still carry a
decision boundary learned on the source over to the target.

**Metaheuristic feature selection.** Genetic algorithms, particle swarm, whale and grey wolf
optimisers are widely used to select NIDS features; Mojtahedi et al. [7] combine a genetic algorithm
with the whale optimiser. The search and evaluation happen inside one labelled dataset. Golden
jackal optimisation [8] (2022) models the cooperative hunting of a jackal pair, with a male and a
female leader guiding the population.

**Detection from clean and unlabelled data.** The method foundation of BRACE is the
semi-supervised novelty detection framework of Blanchard, Lee and Scott [9]. They showed that when a
clean sample of normal data and an unlabelled, possibly contaminated sample are both available, a
classifier trained to separate the two is a detector of the unknown anomalies, and that its
false-alarm rate can be fixed in advance. The unlabelled sample is modelled as a mixture
$(1-\pi)\,P_{\text{normal}} + \pi\,P_{\text{anomaly}}$ with unknown $\pi$, which is exactly the model
behind BRACE's label-free fitness (Section 7.4).

**Why a 2010 paper is still the right foundation.** The framework is the basis of an active line of
research. Katz-Samuels et al. [10] (ICML 2022) apply the same setting, labelled normal data plus
unlabelled "wild" data, to out-of-distribution detection in deep networks; Du et al. [11] (ICLR 2024)
analyse the same mixture model and prove when unlabelled data helps; and Marandon et al. [12]
(Annals of Statistics 2024) build directly on it with AdaDetect, which pairs a clean-vs-unlabelled
classifier with conformal p-values for finite-sample error control. The idea is more useful now than
in 2010, because unlabelled operational data is abundant and almost free while labelled anomalies
remain scarce, which is precisely the position of an intrusion detector on a new network. We
therefore use Blanchard et al. as the theoretical foundation and Marandon et al. as its closest
modern formulation. Bates et al. [13] convert any detector's scores into conformal p-values with a
guaranteed false-alarm rate, and Liu and Xie [15] combine p-values in a way that remains valid when
they are correlated.

**Table 1. Positioning of this work.**

| Line of work | Needs target attack labels | Needs source data | Selects features on the target |
|---|---|---|---|
| Cross-dataset studies [1] | no | yes | no |
| Domain adaptation [5], [6] | no | yes | no |
| Metaheuristic feature selection [7] | yes (same dataset) | – | – |
| Clean-vs-unlabelled detection [9], [12] | no | no | no |
| **BRACE (this work)** | **no** | **no** | **yes, without labels** |

**Gap.** To our knowledge, the clean-vs-unlabelled framework [9], [12] has not been applied to
cross-dataset intrusion detection, and no prior work uses it as a label-free fitness for
metaheuristic feature selection on the target network. Applying and extending it to that setting
is the contribution of this work.

## 5. Problem Statement

Given a new network for which only (a) a sample of benign flows and (b) an unlabelled stream of live
flows are available, build a detector that separates attacks from benign flows at a chosen
false-alarm rate, without any labelled attack from that network and without assuming that a model
trained on another dataset transfers. Measure how far supervised transfer, domain adaptation and
feature selection fall short in the same setting, and explain why.

## 6. Objectives

1. Harmonise CIC-IDS-2017, UNSW-NB15 and TON_IoT (plus CSE-CIC-IDS2018 for external validation)
   into one feature space with consistent definitions.
2. Benchmark supervised models and adaptation methods across datasets without evaluation leaks.
3. Diagnose the cause of cross-dataset failure.
4. Re-examine the mid-semester DA-MFS method under a leak-free protocol.
5. Design a detector that needs no attack labels, with label-free metaheuristic feature selection,
   and compare optimisers for it.
6. Validate on a held-out dataset and across capture days, and report its limits.

## 7. Proposed Methodology

### 7.1 Phase I: DA-MFS (mid-semester)

Five raw counters were mapped across the three datasets and seven ratios derived from them, giving
12 shared features. Five ensemble models were trained on each dataset and tested on the others.
DA-MFS then (1) mapped every feature of every dataset separately to a standard normal distribution
and (2) searched the $2^{12}$ feature subsets with a genetic algorithm and binary particle swarm,
using as fitness the mean balanced accuracy and macro-F1 over the six source → target pairs.

**Table 2. Phase I results as reported at mid-semester (mean over the six cross-dataset pairs).**

| Configuration | Accuracy | Balanced accuracy | Macro-F1 | Attack recall |
|---|---|---|---|---|
| Same-dataset reference (random forest) | 0.967 | 0.960 | 0.958 | – |
| Cross-dataset, raw 12 features | 0.373 | 0.465 | 0.308 | 0.479 |
| Cross-dataset, aligned 12 features | 0.478 | 0.530 | 0.385 | 0.661 |
| Cross-dataset, DA-MFS (aligned, 4 selected) | 0.508 | 0.569 | 0.460 | 0.607 |

At mid-semester this was read as evidence that alignment plus metaheuristic selection improves
cross-dataset generalisation. Section 7.2 shows why that reading does not hold.

### 7.2 Audit of Phase I

Before extending DA-MFS we re-read the code asking, for every decision, which data it sees. Three
observations pointed to the same problem. The fitness function scored each subset on exactly the
six pairs that were then reported, so the test labels chose the features. Cross-dataset accuracy
after DA-MFS (0.508) was still below what a constant guess achieves on these datasets (about 0.74).
And twelve features give only 4,095 subsets, small enough to evaluate every one and test the
suspicion exactly (Figure 2).

![How the mid-semester protocol leaked, and how it was corrected.](figures/r_leak.png){width=100%}

**Table 3. Problems found in Phase I and their corrections.**

| # | Problem | Correction |
|---|---|---|
| 1 | Feature subsets chosen on the reported test pairs | Selection never sees the target dataset |
| 2 | "Same-dataset" scores measured on training rows | Stratified 5-fold cross-validation |
| 3 | Accuracy below the majority-class rate hid chance-level models | ROC AUC, balanced accuracy, detection at a fixed false-alarm rate |
| 4 | Payload bytes in two datasets, header-inclusive bytes in the third | One byte definition for all |
| 5 | CIC-IDS-2017 TCP-flag counters unreliable (SYN = 0 in 94% of TCP flows) | Replaced by a "no reply" flag |
| 6 | Only 12 features; a metaheuristic is unnecessary at that size | 30-feature pool for the search |
| 7 | Report text described models the code did not use | Report describes only what runs |

### 7.3 Phase II evaluation design

**Features.** Every dataset is reduced to duration, packets and bytes in each direction, protocol
and a coarse service class, from which 30 features in seven families are derived (Table 4). Bytes
are counted the same way (headers included) in every dataset.

**Table 4. The 30 harmonised features.**

| Family | Features |
|---|---|
| Volume (7) | duration; source and destination packets and bytes; total packets; total bytes |
| Packet size (4) | bytes per packet (source, destination, both); packet-size asymmetry |
| Direction ratio (2) | packet ratio; byte ratio |
| Rate (7) | packets and bytes per second (total, source, destination); mean inter-arrival time |
| Connection shape (1) | no reply (no packets from the destination) |
| Protocol (2) | TCP; UDP |
| Service (7) | DNS, HTTP, SSL, SSH, FTP, mail, other |

**Supervised protocols.** *Same*: 5-fold cross-validation within a dataset. *Pair*: train on one
dataset, test on another. *LODO*: train on two, test on the third. Three seeds each.

**Deployment protocol for BRACE.** For each target dataset, three disjoint parts are drawn: a
*clean sample* of benign flows (6,000 or 20,000, split into reference, selection and threshold
sets), an *unlabelled stream* of 30,000 flows whose labels are hidden, and a *test stream* used
only for the reported numbers. The attack share of the stream is varied from the dataset's own down
to 0.5%. In a *different-day* variant the clean sample comes from another capture day.

### 7.4 BRACE

![BRACE: detection on the target network without source data or attack labels.](figures/v2_pipeline.png){width=100%}

**Step 1 – local scale.** Each feature value is replaced by its rank among the clean sample,
expressed as a normal score: 0 means "typical for this network", a large value means "rare here".

**Step 2 – distance score.** A flow's score is its mean distance to its five nearest clean flows on
the selected features (kNN). It needs only the clean sample.

**Step 3 – label-free feature selection.** Let the live stream contain an unknown fraction $\pi$ of
attacks. For a feature subset $m$, set the threshold so that a fraction $\alpha$ of the clean
selection set would alarm, and count the alarms in the stream:

$$\text{alarm rate}(m) \;=\; \pi \cdot \mathrm{TPR}(m) \;+\; (1-\pi)\cdot \alpha .$$

$\pi$ and $\alpha$ are the same for every subset, so **the subset that raises the most alarms is the
subset that catches the most attacks**, and it can be found without a single attack label. This
is the same mixture model as [9] and [11]. The fitness averages this alarm rate over thresholds between 0.5% and 5%. Golden jackal optimisation
[8] (population 30, 300 evaluations) maximises it; a feature is selected when its continuous
position in $[-1, 1]$ is positive.

**Step 4 – stream classifier.** Five small gradient-boosting models learn to separate clean-sample
flows from live-stream flows. Both are mostly normal traffic, so the only consistent difference is
the hidden attacks; the classifier's score therefore ranks flows by how attack-like they are [9], [12].
It catches attacks that look normal one by one but are unusually frequent, such as port scans.

**Step 5 – calibrated fusion.** Each score is turned into a conformal p-value against the clean
threshold set [13], the two are combined with Fisher's method ($-\log p_1 - \log p_2$), and the
alarm threshold is fixed so that the chosen share of normal traffic (for example 1%) raises an alarm.

**Baselines.** 13 supervised models (logistic regression, linear SVM, naive Bayes, decision tree,
random forest, extra trees, histogram gradient boosting, XGBoost, LightGBM, kNN, MLP,
FT-Transformer); 6 alignment or adaptation methods (per-dataset standardisation, quantile alignment,
benign anchoring, CORAL, Deep CORAL, DANN [6]); 13 benign-only anomaly detectors; and, as an upper
reference, a supervised model trained with the target's true labels.

## 8. Implementation

The system is written in Python 3.12 with NumPy, pandas, scikit-learn, LightGBM, XGBoost and
PyTorch. The kNN distance runs on the GPU (RTX 4050, 6 GB), which makes thousands of fitness
evaluations affordable: one evaluation scores about 32,000 flows in 20–40 ms. All fourteen
optimisers were written from scratch behind a common interface that counts unique fitness
evaluations, so they are compared at an equal budget. Every experiment is a script that writes its
results to CSV, and every number in this report is regenerated from those files.

**Table 5. Datasets after harmonisation.**

| Dataset | Flows | Attack share | Attack types | Role |
|---|---|---|---|---|
| CIC-IDS-2017 | 2,830,743 | 19.7% | 14 | main |
| UNSW-NB15 | 257,673 | 63.9% | 9 | main |
| TON_IoT | 211,043 | 76.3% | 9 | main |
| CSE-CIC-IDS2018 | 8,284,195 | 26.2% | – | held out until the method was fixed |

**Table 6. Code structure.**

| Module | Purpose |
|---|---|
| `harmonise.py`, `features.py` | Loaders for the four datasets; the 30-feature pool |
| `anchor.py`, `knn.py` | Local-scale representation; GPU nearest-neighbour scorer |
| `core.py`, `pu.py` | Deployment split, label-free fitness; stream classifier |
| `optimisers.py` | 14 optimisers, from random search and the GA to golden jackal and RIME |
| `models.py`, `detectors.py` | 13 supervised models, DANN, Deep CORAL; 13 anomaly detectors |
| `experiments/01–16` | One script per experiment; figures and tables |

Design choices for BRACE were made on separate development seeds. CSE-CIC-IDS2018 was not used for
any result until the method was fixed.

```{=typst}
#pagebreak()
```

## 9. Results and Discussion

### 9.1 Supervised models do not transfer

![13 models tested on their own dataset (blue) and on a different dataset (orange).](figures/v2_supervised_same_vs_cross.png){width=80%}

Every model reaches 0.955–0.995 ROC AUC on its own dataset (naive Bayes 0.881) and 0.42–0.49 on a
different one, i.e. at or below chance. Training on two datasets helps little (best 0.61). Six
alignment and adaptation methods average 0.47–0.60. Single pairs range from 0.906 (CIC-IDS-2017 →
TON_IoT) to 0.151 (UNSW-NB15 → TON_IoT), where the model is confidently wrong.

### 9.2 Why transfer fails

We measured, for every feature and dataset, whether attacks have larger or smaller values than
benign flows. **11 of the 30 features point in opposite directions in two datasets.** For example,
attacks receive fewer reply packets than normal flows in UNSW-NB15 (single-feature AUC 0.24) but more
in TON_IoT (0.75); a flow with no reply is suspicious in one and normal in the other. A rule learned
on one network is the wrong rule on the next (Figure 5; the eleven features above the line flip).

![Single-feature AUC of attack versus benign in each dataset. Blue: attacks have smaller values; orange: larger.](figures/v2_feature_direction.png){width=52%}
 Moreover, a classifier tells two datasets apart from
their *benign* flows alone with AUC 1.000, even after alignment, and the same attack family rarely
transfers (DoS trained on UNSW-NB15 scores 0.095 on TON_IoT; only web attacks transfer, 0.93–0.95).
*What an attack looks like* does not carry over; *what is unusual for this network* can be measured
on any network.

### 9.3 The audit: Phase I re-evaluated exactly

**Table 7. Supervised cross-dataset AUC over all 4,095 subsets of the 12 Phase I features.**

| Representation | All 12 features | Best subset chosen on the test pairs | Best subset chosen without the target |
|---|---|---|---|
| Raw | 0.490 | 0.651 | 0.569 |
| Per-dataset quantile alignment | 0.576 | 0.723 | 0.582 |
| Benign-anchored | 0.471 | 0.650 | 0.460 |

Choosing the subset on the test pairs, as Phase I did, raises AUC by 0.15–0.18. Choosing it without
the target dataset gives no reliable gain over all features, and stays near chance. **The
mid-semester claim is therefore withdrawn**: no feature subset chosen without target information
makes a source-trained model transfer on these datasets.

### 9.4 BRACE: detection without attack labels

![ROC AUC on each target (natural attack share, 6,000 clean flows, 5 seeds).](figures/v2_main_result.png){width=96%}

**Table 8. Results on each target (ROC AUC, mean ± standard deviation over 5 seeds; last column:
detection rate at 1% false alarms).**

| Method | CIC-IDS-2017 | UNSW-NB15 | TON_IoT | Detection at 1% FA |
|---|---|---|---|---|
| Best supervised transfer (chosen with hindsight) | 0.870 | 0.721 | 0.846 | – |
| kNN, all 30 features | 0.822 ± 0.007 | 0.929 ± 0.003 | 0.989 ± 0.001 | 0.30 / 0.49 / 0.67 |
| kNN + golden jackal selection | 0.823 ± 0.018 | 0.948 ± 0.003 | 0.993 ± 0.001 | 0.57 / 0.70 / 0.81 |
| Stream classifier alone | 0.988 ± 0.003 | 0.973 ± 0.001 | 0.998 ± 0.000 | 0.82 / 0.77 / 0.98 |
| **BRACE** | **0.979 ± 0.002** | **0.972 ± 0.001** | **0.998 ± 0.000** | **0.81 / 0.79 / 0.96** |
| Supervised with the target's labels (ceiling) | 0.998 | 0.985 | 1.000 | 0.93 / 0.85 / 1.00 |

BRACE uses no attack label and no other dataset, yet it is 0.11–0.25 AUC above the best possible
supervised transfer and within 0.02 of a model that was given all the target's labels. Its
false-alarm rate is as requested: 1.1% on average at a 1% target over 120 runs. At that setting its
precision / recall are 0.94 / 0.81, 0.99 / 0.79 and 1.00 / 0.96 on the three datasets. Because the
benchmark datasets are attack-heavy, precision is flattered; if attacks were 1% of traffic it would
be about 0.40–0.46, and the fully labelled model would be in the same position (0.46–0.48).

### 9.5 When attacks are rare

![ROC AUC as the share of attacks in the live stream falls (top: 6,000 clean flows; bottom: 20,000).](figures/v2_prevalence.png){width=96%}

The stream classifier learns from the attacks hidden in the stream, so it weakens when they are
rare (UNSW-NB15: 0.973 → 0.768 at 0.5%). The distance score never looks at the stream and is
unaffected. BRACE follows the better of the two: its worst loss to plain kNN in any of 120 runs is
0.07 AUC, against 0.23 for the classifier alone, and over all runs it beats kNN in 90 of 120
(p = 1 × 10⁻⁸) and the classifier in 76 of 120 (p = 6 × 10⁻⁸). The limit: at a 0.5% share (150
hidden attacks) BRACE is slightly below plain kNN (by up to 0.03 AUC).

### 9.6 Metaheuristic optimisers compared

![Label-free fitness reached by 14 optimisers after 300 evaluations (dots: runs; large dot: mean; golden jackal in yellow).](figures/v2_optimisers.png){width=100%}

**Table 9. Fitness reached / test AUC of the selected subset (3 runs, 300 evaluations each).**

| Optimiser | Year | CIC-IDS-2017 | UNSW-NB15 | TON_IoT | Mean rank |
|---|---|---|---|---|---|
| All 30 features (no search) | – | 0.130 / 0.821 | 0.447 / 0.930 | 0.643 / 0.989 | – |
| Grey wolf optimiser | 2014 | 0.151 / 0.845 | 0.519 / 0.949 | 0.729 / 0.992 | 1.7 |
| Whale optimisation | 2016 | 0.150 / 0.813 | 0.520 / 0.949 | 0.730 / 0.992 | 1.7 |
| **Golden jackal optimisation [8]** | **2022** | **0.149 / 0.840** | **0.516 / 0.950** | **0.727 / 0.992** | **3.7** |
| Genetic algorithm | 1975 | 0.146 / 0.838 | 0.515 / 0.948 | 0.727 / 0.992 | 5.0 |
| Simulated annealing | 1983 | 0.146 / 0.836 | 0.519 / 0.948 | 0.725 / 0.992 | 5.0 |
| Greedy forward selection | 1971 | 0.150 / 0.850 | 0.513 / 0.949 | 0.720 / 0.992 | 5.3 |
| Harris hawks (Heidari et al.) | 2019 | 0.146 / 0.838 | 0.516 / 0.948 | 0.720 / 0.992 | 6.3 |
| NSGA-II | 2002 | 0.146 / 0.838 | 0.511 / 0.947 | 0.717 / 0.992 | 8.0 |
| Binary PSO | 1997 | 0.145 / 0.837 | 0.506 / 0.950 | 0.720 / 0.992 | 8.7 |
| RIME (Su et al.) | 2023 | 0.145 / 0.840 | 0.500 / 0.946 | 0.719 / 0.992 | 9.7 |
| Slime mould (Li et al.) | 2020 | 0.144 / 0.830 | 0.499 / 0.946 | 0.717 / 0.992 | 11.0 |
| Binary differential evolution | 1997 | 0.143 / 0.830 | 0.497 / 0.944 | 0.716 / 0.991 | 12.3 |
| Marine predators (Faramarzi et al.) | 2020 | 0.143 / 0.831 | 0.491 / 0.940 | 0.715 / 0.991 | 13.0 |
| Random search | – | 0.140 / 0.796 | 0.495 / 0.943 | 0.708 / 0.990 | 13.7 |

![Detection rate at 1% false alarms of the kNN score with all 30 features and with the subset selected by golden jackal optimisation (error bars: standard deviation over 5 seeds).](figures/v2_ga_gain.png){width=96%}

Every metaheuristic beats random search. Golden jackal optimisation ranks third and ahead of the
genetic algorithm; on a test problem with a known optimum it found the optimum in 10 of 10 runs
(GA: 4 of 10), so BRACE uses it. Newer is not automatically better: the other four recent methods
rank lower, as they were designed for long continuous searches while 300 evaluations is about ten
iterations. Label-free selection raises the kNN detection rate at 1% false alarms by 0.11 on average
(100 of 120 runs, p = 1 × 10⁻¹⁴). Swapping golden jackal for the GA changes BRACE's AUC by only
−0.001 (p = 0.20): the method does not depend on one optimiser. Inside the fusion, selection adds a
small but significant +0.009 in detection at 1% false alarms (p = 0.001). For the fusion step, the
2020 Cauchy combination test [15] was also tried; it was slightly but consistently lower in AUC
(−0.004, p = 2 × 10⁻¹¹), so Fisher's method is kept.

### 9.7 Which attacks are caught, and can the type be named?

![Detection rate at 5% false alarms per attack family (natural attack share, 6,000 clean flows).](figures/v2_families.png){width=96%}

**Table 10. Detection rate at 5% false alarms per attack family (selected rows).**

| Dataset | Family | kNN | Stream classifier | BRACE | With target labels |
|---|---|---|---|---|---|
| CIC-IDS-2017 | DoS / DDoS | 0.91 | 0.98 | 1.00 | 1.00 |
|  | Brute force | 0.88 | 0.26 | 0.78 | 1.00 |
|  | Port scan | 0.02 | 0.94 | 0.55 | 1.00 |
|  | Botnet / web attacks | 0.33 / 0.08 | 0.29 / 0.04 | 0.35 / 0.08 | 0.99 / 0.91 |
| UNSW-NB15 | Generic / exploits / DoS | 0.99 / 0.84 / 0.89 | 0.99 / 0.89 / 0.92 | 1.00 / 0.93 / 0.95 | 1.00 / 0.96 / 0.97 |
|  | Fuzzers / shellcode | 0.25 / 0.07 | 0.38 / 0.45 | 0.41 / 0.40 | 0.53 / 0.62 |
| TON_IoT | all seven families | 0.96–1.00 | 0.97–1.00 | 0.98–1.00 | 0.98–1.00 |

The two scores see different attacks: port scans are invisible to the distance score (each scan
flow looks like an ordinary short flow) but obvious to the stream classifier (there are suddenly
thousands of them), and brute force is the reverse. Low-volume web and botnet attacks on
CIC-IDS-2017 look like normal web traffic and are mostly missed.

BRACE says "attack" or "normal". To name the type, an analyst labels a few alarms and the rest are
classified from them. With 120 labelled alarms, 92%, 72% and 89% of detected attacks receive the
correct type (12, 10 and 10 classes), against 99%, 79% and 98% if every alarm were labelled. A type
classifier trained on the other datasets names only 0–9% correctly.

### 9.8 Validation, and comparison of all approaches

![Left: ROC AUC when the clean sample comes from the same days and from another day. Right: the false-alarm rate obtained when 5% was requested.](figures/v2_temporal_external.png){width=98%}

**Table 11. Validation (ROC AUC / false-alarm rate obtained when 1% was requested).**

| Setting | kNN | Stream classifier | BRACE | With target labels |
|---|---|---|---|---|
| CIC-IDS-2017, same days | 0.822 / 0.9% | 0.988 / 0.9% | 0.979 / 1.2% | 0.998 |
| CIC-IDS-2017, clean sample from Monday | 0.782 / 6.0% | 0.951 / 8.6% | 0.922 / 8.5% | 0.998 |
| **CSE-CIC-IDS2018 (held out), same days** | 0.886 / 1.1% | 0.969 / 0.8% | **0.969 / 1.1%** | 0.981 |
| CSE-CIC-IDS2018, clean sample from day 1 | 0.658 / 7.1% | 0.808 / 23.1% | 0.804 / 19.7% | 0.978 |

On the held-out CSE-CIC-IDS2018, run once with unchanged settings, BRACE reaches 0.969 AUC with
the requested false-alarm rate. When the clean sample comes from a different day, normal traffic
has changed in between: the false-alarm rate rises to 8–20% and AUC falls. Adding a second clean
day did not fix this. A model pre-trained on the other datasets scores only 0.65–0.71 AUC alone and
adds nothing when combined with BRACE.

![Every approach tried in this project on one axis: mean ROC AUC on a network the method was not trained on.](figures/r_approaches.png){width=96%}

The figure summarises the project. Every way of carrying a trained model across, with or without
alignment, adaptation or the Phase I feature selection, stays between 0.47 and 0.60. The two grey
bars need information a real deployment does not have (test labels or hindsight). Everything that
calibrates on the target's own traffic, with no attack labels, is above 0.91, and BRACE comes
within 0.011 of the labelled ceiling.

## 10. Conclusion and Future Work

**Conclusions.**

1. On CIC-IDS-2017, UNSW-NB15 and TON_IoT, supervised intrusion detectors do not transfer: about
   0.995 ROC AUC within a dataset and 0.42–0.49 across datasets, for 13 models and 6 adaptation
   methods.
2. The cause is structural: 11 of 30 shared features reverse their meaning between networks,
   normal traffic of different networks does not overlap, and attack families differ by testbed.
3. The mid-semester DA-MFS gain came from choosing features on the test pairs; evaluated exactly
   without that leak, it disappears. Finding and correcting this was part of the work.
4. Detecting relative to the target's own normal traffic works without any attack label. BRACE
   reaches 0.979 / 0.972 / 0.998 ROC AUC and 0.969 on a held-out dataset, within 0.02 of a model
   trained with the target's labels, at a controlled false-alarm rate.
5. A fitness that needs no labels makes metaheuristic feature selection possible on the deployment
   network. Of 14 optimisers from 1975 to 2023, golden jackal optimisation ranks third and is used
   in BRACE; the result does not depend on the optimiser chosen.

**Limitations.** BRACE needs a recent clean traffic sample: when it comes from a different day, the
false-alarm rate rises to 8–20%. With fewer than about 150 attacks in the live stream, the distance
score alone is slightly better. Low-volume web and botnet attacks are mostly missed. Naming the
attack type needs about a hundred labelled alarms. The study uses 30 flow-level features and public
testbed datasets.

**Future work.** (i) Detecting drift in normal traffic and refreshing the clean sample
automatically; (ii) a statistical test that accepts a selected subset only when its gain exceeds
the noise, for very rare attacks; (iii) robustness to attacks hidden inside the clean sample;
(iv) richer features (payload, TCP state) for web and botnet attacks; (v) writing the results up as
a research paper.

## 11. References

[1] M. Cantone, C. Marrocco, and A. Bria, "Machine learning in network intrusion detection: a
cross-dataset generalization study," *IEEE Access*, vol. 12, pp. 144489–144508, 2024.

[2] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, "Toward generating a new intrusion detection
dataset and intrusion traffic characterization," in *Proc. ICISSP*, 2018.

[3] N. Moustafa and J. Slay, "UNSW-NB15: a comprehensive data set for network intrusion detection
systems," in *Proc. Military Communications and Information Systems Conference (MilCIS)*, 2015.

[4] N. Moustafa, "A new distributed architecture for evaluating AI-based security systems at the
edge: Network TON_IoT datasets," *Sustainable Cities and Society*, vol. 72, 2021.

[5] S. Layeghy, M. Baktashmotlagh, and M. Portmann, "DI-NIDS: Domain invariant network intrusion
detection system," *Knowledge-Based Systems*, 2023.

[6] Y. Ganin et al., "Domain-adversarial training of neural networks," *Journal of Machine Learning
Research*, vol. 17, no. 59, pp. 1–35, 2016.

[7] A. Mojtahedi, F. Sorouri, A. N. Souha, A. Molazadeh, and S. S. Mehr, "Feature selection-based
intrusion detection system using genetic whale optimization algorithm and sample-based
classification," arXiv:2201.00584, 2022.

[8] N. Chopra and M. M. Ansari, "Golden jackal optimization: A novel nature-inspired optimizer for
engineering applications," *Expert Systems with Applications*, vol. 198, 116924, 2022.

[9] G. Blanchard, G. Lee, and C. Scott, "Semi-supervised novelty detection," *Journal of Machine
Learning Research*, vol. 11, pp. 2973–3009, 2010.

[10] J. Katz-Samuels, J. B. Nakhleh, R. Nowak, and Y. Li, "Training OOD detectors in their natural
habitats," in *Proc. 39th International Conference on Machine Learning (ICML)*, PMLR vol. 162,
pp. 10848–10865, 2022.

[11] X. Du, Z. Fang, I. Diakonikolas, and Y. Li, "How does unlabeled data provably help
out-of-distribution detection?," in *Proc. International Conference on Learning Representations
(ICLR)*, 2024.

[12] A. Marandon, L. Lei, D. Mary, and E. Roquain, "Adaptive novelty detection with false discovery
rate guarantee," *Annals of Statistics*, vol. 52, no. 1, pp. 157–183, 2024.

[13] S. Bates, E. Candès, L. Lei, Y. Romano, and M. Sesia, "Testing for outliers with conformal
p-values," *Annals of Statistics*, vol. 51, no. 1, pp. 149–178, 2023.

[14] D. Arp et al., "Dos and don'ts of machine learning in computer security," in *Proc. USENIX
Security Symposium*, 2022.

[15] Y. Liu and J. Xie, "Cauchy combination test: a powerful test with analytic p-value calculation
under arbitrary dependency structures," *Journal of the American Statistical Association*,
vol. 115, no. 529, pp. 393–402, 2020.
