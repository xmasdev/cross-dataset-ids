```{=typst}
#set text(size: 10.5pt)
#set par(justify: true)
#set align(center)
#v(1.2cm)
```

# Evaluating and Improving Cross-Dataset Generalization of Machine-Learning-Based Intrusion Detection Systems

```{=typst}
#v(0.6cm)
```

```{=typst}
#image("figures/nsut_logo_placeholder.png", width: 2.6cm)
```

**B.Tech. Project – I: Final Report**

**Department of Information Technology**

**Netaji Subhas University of Technology (NSUT), Dwarka, New Delhi**

```{=typst}
#v(0.8cm)
```

**Supervisor:** Dr. Priti Bansal

*Signature: __________________________*

```{=typst}
#v(0.8cm)
```

**Submitted by**

| Name | Roll Number | Signature |
|---|---|---|
| Shivam Chauhan | 2023UIN3323 | ____________ |
| Shantanu Agarwal | 2023UIN3330 | ____________ |
| Deepesh | 2023UIN3358 | ____________ |

```{=typst}
#v(0.8cm)
```

**Date of submission:** December 2026

```{=typst}
#set align(left)
#pagebreak()
```

## Table of Contents

| S.No. | Section |
|---|---|
| 1 | Abstract |
| 2 | Introduction |
| 3 | Motivation |
| 4 | Literature Survey |
| 5 | Problem Statement |
| 6 | Objectives |
| 7 | Phase I: The Mid-Semester Work |
| 8 | Auditing the Mid-Semester Work |
| 9 | Phase II: Proposed Methodology (BRACE) |
| 10 | Implementation |
| 11 | Results and Discussion |
| 12 | Limitations |
| 13 | Conclusion and Future Work |
| 14 | References |
| A | Appendix: Reproducing the Results |

```{=typst}
#pagebreak()
```

## 1. Abstract

Machine-learning intrusion detectors report accuracies above 99% when they are trained and
tested on the same dataset, but a deployed detector must work on a network it was not trained on.
This project measures that gap on CIC-IDS-2017, UNSW-NB15 and TON_IoT, explains it, and proposes a
method that does not depend on transferring a trained model.

In the first half of the project we harmonised the three datasets to a shared 12-feature space,
showed that five ensemble models fall from 0.96 accuracy within a dataset to near chance across
datasets, and proposed Domain-Aligned Metaheuristic Feature Selection (DA-MFS), which reported a
gain in cross-dataset balanced accuracy from 0.465 to 0.569. When we audited that work we found
that the genetic algorithm had chosen features using the same train-test pairs it was then scored
on. Evaluating all 4,095 feature subsets exactly showed that, chosen without the target dataset,
no subset improves transfer. We withdrew the claim and rebuilt the pipeline.

The rebuilt benchmark (4 datasets, 30 harmonised features, 13 supervised models, 6 alignment and
domain-adaptation methods) confirms the failure: about 0.995 ROC AUC within a dataset and
0.42–0.49 across datasets. The cause is structural: 11 of 30 shared features point in opposite
directions in different datasets, and benign traffic of two networks does not overlap.

We therefore propose **BRACE** (Benign-Relative Anomaly scoring with Calibrated Evolutionary
selection). It is set up on the target network from a sample of its clean traffic and its
unlabelled live traffic, and needs no attack labels and no source dataset. It combines a
nearest-neighbour distance to the network's own benign traffic, a classifier that separates the
clean sample from the live traffic, and a calibrated fusion of the two. A metaheuristic, golden
jackal optimisation (2022), selects features with a **fitness that needs no attack labels**. BRACE
reaches 0.979 / 0.972 / 0.998 ROC AUC on the three datasets and 0.969 on CSE-CIC-IDS2018, which was
held out until the method was fixed. A supervised model given the target's labels reaches 0.998 /
0.985 / 1.000 / 0.981. Fourteen optimisers from 1975 to 2023 were compared for the selection step.
The limits are reported as well, chiefly that the false-alarm rate rises when normal traffic drifts
between the calibration day and the monitored day.

**Keywords:** network intrusion detection, cross-dataset generalisation, dataset shift,
metaheuristic feature selection, golden jackal optimisation, novelty detection, conformal
calibration.

```{=typst}
#pagebreak()
```

## 2. Introduction

A network intrusion detection system (NIDS) inspects traffic and raises an alarm when a flow looks
malicious. Machine-learning NIDS are trained on labelled benchmark datasets [2]–[4] and routinely
report accuracies above 99%. Those figures come from training and testing on random splits of the
*same* capture. A deployed detector faces a different situation: it is built on one network and
must work on another, with different hosts, services, traffic mix and attack tools.

This project studies that situation directly. We train on one public dataset and test on another
and ask two questions:

1. How much of the reported performance survives the move to a different dataset, and why does the
   rest disappear?
2. What can be done about it, and where does metaheuristic optimisation help?

The project ran in two phases (Figure 1). **Phase I** (mid-semester) harmonised three datasets,
measured the gap, and proposed DA-MFS. **Phase II** began with an audit of Phase I, which found
that the DA-MFS gain was an artefact of how features were chosen. Phase II rebuilt the evaluation,
diagnosed why transfer fails, and developed BRACE, which avoids transfer altogether.

![The two phases of the project. Every number on this page is taken from the experiments in Sections 7, 8 and 11.](figures/r_journey.png){width=100%}

The contributions are:

- **A leak-free cross-dataset benchmark** of 13 supervised models and 6 alignment or
  domain-adaptation methods on 30 harmonised features, with proper cross-validation as reference.
- **A diagnosis of the failure** at three levels: individual features, benign traffic and attack
  families.
- **An audit of our own mid-semester result**, using an exact evaluation of all 4,095 subsets.
- **BRACE**, a detector that uses no source data and no attack label, with a **label-free fitness**
  that lets metaheuristics select features on the deployment network itself.
- **A comparison of fourteen optimisers** (1975–2023) on that fitness, and validation on a held-out
  fourth dataset and across capture days.

## 3. Motivation

**The headline numbers do not describe deployment.** Cantone et al. [1] trained standard models on
one dataset and tested them on others, and found performance close to chance. Our own mid-semester
baseline reproduced this, and the rebuilt benchmark confirms it for every model family we tried.

**Labelled attacks on the target network are what an operator does not have.** If labelled attacks
from the deployment network were available, an ordinary supervised model would do well; we measure
this as an upper reference. What an operator does have is traffic recorded while the network was
believed to be clean, and an unlimited stream of unlabelled live traffic. A method that needs only
these two can be deployed anywhere.

**Feature selection for NIDS is evaluated in the wrong setting.** Metaheuristic feature selection
for intrusion detection [7] optimises accuracy on a single dataset, with a fitness that needs attack
labels. A subset chosen that way has never had to work on another network, and the target network
provides no labels to compute that fitness.

**Evaluation mistakes are easy to make.** Arp et al. [11] list data snooping, letting test
information influence design choices, among the most common pitfalls in security machine
learning. We found an instance of it in our own mid-semester pipeline (Section 8).

## 4. Literature Survey

We keep the survey to the works that shaped the project directly.

### 4.1 Benchmark datasets

CIC-IDS-2017 and its larger successor CSE-CIC-IDS2018 [2] contain enterprise-style traffic with
brute-force, DoS/DDoS, web, infiltration, botnet and port-scan attacks, exported as flows by
CICFlowMeter. UNSW-NB15 [3] was generated with the IXIA PerfectStorm tool and has nine attack
categories, exported by Argus and Bro. TON_IoT [4] comes from an IoT/IIoT testbed with nine attack
types, exported as Zeek connection records. The three main datasets share no column names; only
five flow counters map cleanly between them.

### 4.2 Cross-dataset generalisation

Cantone et al. [1] is the reference study: models that exceed 0.99 within a dataset fall to
near-chance across datasets, whatever the model. They attribute the failure to differences in
feature distributions between datasets and recommend cross-dataset evaluation as standard
practice. Our Phase I baseline reproduced their finding; Phase II explains it at the level of
individual features.

### 4.3 Domain adaptation

Domain adaptation tries to make source and target data look alike before transferring a model.
DANN [6] trains features that a domain discriminator cannot separate. DI-NIDS [5] applies this idea
to intrusion detection, learning domain-invariant features from several source datasets. Both
still transfer a decision boundary learned on the source. We use DANN, Deep CORAL and four
per-dataset normalisations as baselines.

### 4.4 Metaheuristic feature selection

Genetic algorithms, particle swarm optimisation and whale or grey wolf optimisers are widely used
to select intrusion-detection features; Mojtahedi et al. [7] is a representative example,
combining a genetic algorithm with the whale optimiser. In this line of work the search and the
evaluation happen inside one labelled dataset. Golden jackal optimisation [8] is a recent (2022)
population-based optimiser modelled on the cooperative hunting of jackal pairs, in which a male and
a female leader guide the search; we use it in BRACE and compare it with thirteen other optimisers.

### 4.5 Detection from clean and unlabelled data, and calibration

Marandon et al. [9] train a classifier to separate a clean reference sample from a test sample
that may contain novelties, and show that its scores can be turned into a detector with a
guaranteed error rate. This is the principle behind BRACE's stream classifier. Bates et al. [10]
show how any detector's scores can be converted into conformal p-values with a guaranteed
false-alarm rate, using a held-out clean sample; BRACE sets its alarm threshold this way. Liu and
Xie [12] give a recent method for combining p-values that remains valid when they are correlated;
we compare it with the classical Fisher combination.

### 4.6 Comparison and gap

| Line of work | Needs target attack labels | Needs source data | Selects features on the target |
|---|---|---|---|
| Supervised cross-dataset studies [1] | no | yes | no |
| Domain adaptation [5], [6] | no | yes | no |
| Metaheuristic feature selection [7] | yes (same dataset) | – | – |
| Clean-vs-test classification [9] | no | no | no |
| **This work (BRACE)** | **no** | **no** | **yes, label-free** |

To our knowledge, no prior work selects features with a metaheuristic on an unlabelled target
network for cross-dataset intrusion detection, or combines this with clean-sample calibration.

## 5. Problem Statement

Given a target network for which only (a) a sample of benign flows and (b) an unlabelled stream of
live flows are available, build a flow-level detector that separates attacks from benign traffic
with a controlled false-alarm rate, without any labelled attack from the target and without
assuming that a classifier trained on another dataset transfers. Quantify how far supervised
transfer, domain adaptation and feature selection fall short in the same setting, and explain why.

## 6. Objectives

1. Harmonise CIC-IDS-2017, UNSW-NB15 and TON_IoT (and CSE-CIC-IDS2018 for external validation) into
   one feature space with consistent definitions.
2. Benchmark supervised models, alignment and domain-adaptation methods under a leak-free protocol.
3. Diagnose the cause of cross-dataset failure at the level of features, benign traffic and attack
   families.
4. Re-examine the mid-semester DA-MFS method under a leak-free protocol.
5. Design a target-side detector that needs no attack labels, with metaheuristic feature selection
   driven by a label-free fitness, and compare optimisers for it.
6. Evaluate against attack rarity, calibration size, a held-out dataset and a different-day
   protocol; report per-attack behaviour and limitations.

## 7. Phase I: The Mid-Semester Work

### 7.1 Pipeline

The mid-semester work followed a seven-phase plan: cleaning, feature harmonisation, a baseline
benchmark, DA-MFS, and comparison and guidelines.

![Mid-semester pipeline.](figures/fig_pipeline.png){width=85%}

**Harmonisation.** Five raw counters map between all three datasets: duration, bytes and packets in
each direction. Seven derived features (totals, bytes per packet, direction ratios) gave a shared
12-feature space. Protocol, service and connection state were left out because each dataset
encodes them differently.

**Baseline.** Five ensemble models (random forest, extra trees, histogram gradient boosting, XGBoost
and a soft-voting ensemble) were trained on each dataset and tested on all three.

**DA-MFS.** Domain-Aligned Metaheuristic Feature Selection had two stages. First, each dataset was
mapped separately to a standard normal distribution per feature (quantile alignment). Second, a
genetic algorithm and a binary particle swarm searched the $2^{12}$ feature subsets, with the
fitness

$$F(m) = \frac{1}{6}\sum_{(s,t)} \Big[\,0.5\cdot \mathrm{BalAcc}_{s\to t}(m) + 0.5\cdot \mathrm{MacroF1}_{s\to t}(m)\Big]$$

the mean score over the six ordered source → target pairs of a random forest trained on source $s$
with the features in mask $m$.

### 7.2 Results reported at mid-semester

**Table 1. Mid-semester baseline: same-dataset versus cross-dataset performance (full datasets). The
same-dataset column was later found to be measured on the training rows (Section 8).**

| Model | Same-dataset accuracy | Cross-dataset accuracy | Cross-dataset balanced accuracy |
|---|---|---|---|
| Extra trees | 0.960 | 0.403 | 0.467 |
| Histogram gradient boosting | 0.964 | 0.418 | 0.494 |
| Random forest | 0.967 | 0.373 | 0.465 |
| Soft voting | 0.966 | 0.397 | 0.462 |
| XGBoost | 0.962 | 0.415 | 0.476 |

![Mid-semester baseline: every model collapses to around chance when tested on a different dataset.](figures/fig_baseline_same_vs_cross.png){width=72%}

**Table 2. DA-MFS as reported at mid-semester (mean over the six cross-dataset pairs).**

| Configuration | Accuracy | Balanced accuracy | Macro-F1 | Attack recall |
|---|---|---|---|---|
| Raw features, all 12 | 0.373 | 0.465 | 0.308 | 0.479 |
| Aligned features, all 12 | 0.478 | 0.530 | 0.385 | 0.661 |
| DA-MFS (aligned, 4 selected) | 0.508 | 0.569 | 0.460 | 0.607 |

At mid-semester we concluded that alignment plus metaheuristic selection improves cross-dataset
generalisation by about 0.10 in balanced accuracy. Section 8 shows why that conclusion does not
hold.

## 8. Auditing the Mid-Semester Work

### 8.1 How the problem was found

Before extending DA-MFS to more features, we re-read every line of the mid-semester code with one
question in mind: *which data does each decision see?* Three observations pointed at the same
problem.

1. **The fitness loop.** The function that scored a feature subset trained on each source and
   evaluated on the other two datasets, which are exactly the six pairs reported in Table 2. The
   optimiser was therefore selecting features using the test labels.
2. **An implausible baseline.** The mean cross-dataset accuracy after DA-MFS (0.508) was still
   below what a constant "always benign" or "always attack" guess achieves on these datasets
   (about 0.74). Accuracy was hiding that the models were not better than guessing.
3. **A search space small enough to enumerate.** Twelve features give only 4,095 subsets. That made
   an exact check possible: evaluate every subset and compare the subset chosen *with* the test
   data against the subset chosen *without* it.

![How the mid-semester protocol leaked, and how it was corrected.](figures/r_leak.png){width=95%}

### 8.2 Everything that was corrected

**Table 3. Problems found in the mid-semester pipeline and their corrections.**

| # | Problem | Consequence | Correction |
|---|---|---|---|
| 1 | The GA/PSO fitness scored each subset on the same six train → test pairs that were then reported | The reported gain was selected on the test labels | Selection never sees the target dataset |
| 2 | "Same-dataset" scores were computed on the training rows | The in-dataset reference was inflated | Stratified 5-fold cross-validation |
| 3 | Only 12 features from 5 counters (4,095 subsets) | A metaheuristic is unnecessary; exhaustive search is exact | 30-feature pool for search; exhaustive audit on the 12 |
| 4 | Mean cross-dataset accuracy (0.508) below the majority-class rate | Accuracy hid chance-level models | ROC AUC, balanced accuracy, detection at a fixed false-alarm rate |
| 5 | Byte counts mixed payload bytes (CIC, TON) with header-inclusive bytes (UNSW) | An artificial shift between datasets | Header-inclusive bytes everywhere |
| 6 | CIC-IDS-2017 TCP flag counters unreliable (SYN = 0 for 94% of TCP flows) | Connection state could not be harmonised | Dropped; a "no reply" flag from packet counts instead |
| 7 | Report text described models and libraries the code did not use | Report and code disagreed | The report describes only what the code runs |

### 8.3 Exact re-evaluation of the mid-semester feature selection

The mid-semester DA-MFS searched the 12-feature space with a GA and binary PSO, using mean
cross-dataset performance on the six pairs as fitness. That space has only 4,095 subsets, so we
trained a LightGBM model on every subset and every source and tested it on every target. With
the full table the questions have exact answers, with no optimiser in the loop.

![Mean cross-dataset AUC over the six pairs for all 12 features, for the best subset when it is chosen on the test pairs (the mid-semester protocol), and for the best subset when it is chosen without the target dataset.](figures/v2_leak_audit.png){width=70%}

**Table 4. Supervised cross-dataset AUC over all 4,095 subsets.**

| Representation | All 12 features | Best subset, chosen on the test pairs | Best subset, chosen without the target | Median subset |
|---|---|---|---|---|
| Raw | 0.490 | 0.651 | 0.569 | 0.474 |
| Per-dataset quantile alignment | 0.576 | 0.723 | 0.582 | 0.564 |
| Benign-anchored quantiles | 0.471 | 0.650 | 0.460 | 0.475 |

Choosing the subset on the test pairs lifts AUC by 0.15–0.18. This is the upper bound for *any*
optimiser under the mid-semester protocol, and it is selection on the test labels. When the
subset for a target is instead chosen as the one that transfers best *between the other two
datasets*, the result is 0.46–0.58: no better than all features for two of the three
representations, and still close to chance. The subsets the oracle picks have only two or three
features. Standard source-side selection (mutual information, random-forest importance, L1,
RFE, correlation filter) gives 0.43–0.54 at every subset size.

**The mid-semester claim that DA-MFS improves cross-dataset generalisation is therefore
withdrawn.** The honest statement is that no feature subset we can identify without target
information makes a source-trained classifier transfer on these datasets.

## 9. Phase II: Proposed Methodology (BRACE)

### 9.1 Harmonised feature space

Every dataset is reduced to a base table with duration, packets and bytes in each direction,
transport protocol, a coarse service class and the label. From it, 30 features in seven families
are derived (Table 5). Nothing dataset-specific survives harmonisation.

**Table 5. The 30-feature pool.**

| Family | Features |
|---|---|
| Volume (7) | duration, src/dst packets, src/dst bytes, total packets, total bytes |
| Packet size (4) | bytes per packet (src, dst, both), packet-size asymmetry |
| Direction ratio (2) | packet ratio, byte ratio |
| Rate (7) | packets/s and bytes/s (total, src, dst), mean inter-arrival time |
| Shape (1) | no reply (zero packets from the destination) |
| Protocol (2) | is TCP, is UDP |
| Service (7) | DNS, HTTP, SSL, SSH, FTP, mail, other |

### 9.2 Protocols

*Supervised transfer.* **Same**: stratified 5-fold cross-validation inside one dataset.
**Pair**: train on one dataset, test on another (six pairs). **LODO**: train on two datasets,
test on the third. Every split is repeated with three seeds on class-stratified samples.

*Target-side deployment.* For a target dataset, three disjoint parts are drawn:

- **calibration**: benign flows only ("traffic recorded while the network was known to be
  clean"), further split 40/30/30 into a reference set, a selection set and a threshold set;
- **unlabelled stream**: 30,000 flows whose labels are hidden from the method, with the attack
  share set to the dataset's natural value, 10%, 2% or 0.5%;
- **test stream**: disjoint from both, used only to compute the reported numbers.

No source dataset is used. In the **temporal** variant the calibration flows come from one
capture day and the two streams from the other days.

### 9.3 BRACE

![BRACE: target-side detection without source data or attack labels.](figures/v2_pipeline.png){width=92%}

**Step 1, benign-anchored representation.** Each feature value is replaced by the normal score of
its rank among the benign reference flows of the *target*. After this step "0" means "typical for
this network" and a large absolute value means "rare for this network", whatever the raw unit.

**Step 2, benign-relative score (kNN).** The anomaly score of a flow is its mean distance to its
five nearest benign reference flows, on a subset $m$ of the features. This score needs only
benign calibration data and does not depend on how many attacks the stream contains.

**Step 3, label-free evolutionary feature selection.** Let the unlabelled stream contain an
unknown fraction $\pi$ of attacks. For a subset $m$, set the alarm threshold at the
$(1-\alpha)$ quantile of the scores of the benign *selection* set, and count the fraction of the
unlabelled stream that raises an alarm. In expectation

$$\text{alarm rate}(m,\alpha) \;=\; \pi \cdot \mathrm{TPR}_\alpha(m) \;+\; (1-\pi)\cdot\alpha .$$

Since $\pi$ and $\alpha$ do not depend on $m$, **the subset with the highest alarm rate is the
subset with the highest true detection rate**, and it can be found without a single attack label.
The same argument gives $\mathrm{AUC}(\text{unlabelled vs benign}) = 0.5 + \pi\,(\mathrm{AUC}_{true}-0.5)$ [9].
The fitness used by BRACE is the alarm rate averaged over ten thresholds with $\alpha$ between
0.5% and 5%, which concentrates the search on the low-false-alarm region an operator cares about.
Golden jackal optimisation [8] maximises it (population 30, 300 fitness evaluations; a feature
is selected when its position in $[-1, 1]$ is positive). The first version of BRACE used a genetic
algorithm here; Section 11.6 compares fourteen optimisers, from the genetic algorithm (1975) to
RIME (2023), and shows that the choice changes BRACE's accuracy by less than the run-to-run noise.

**Step 4, benign-versus-unlabelled classifier.** Five small gradient-boosting models (100 trees,
7 leaves) are trained to separate benign calibration flows from the unlabelled stream, each
without one fifth of the data, and their outputs are averaged. Because the stream is a mixture of
benign flows and attacks, the best possible such classifier ranks flows by the attack-to-benign
likelihood ratio [9], which is what a supervised detector trained with labels would do. This
score can find attacks that sit *inside* the benign range of every single feature, which a
distance score cannot; in exchange it weakens when attacks are rare in the stream.

**Step 5, calibrated fusion.** Each score is converted to a conformal p-value against the benign
threshold set [10], and the two p-values are combined with Fisher's method,
$-\log p_{kNN} - \log p_{PU}$. The alarm threshold of the fused score is the
$(1-\alpha)$ quantile of the fused scores of the threshold set, so the false-alarm rate on benign
traffic of the same distribution is $\alpha$ by construction.

### 9.4 Baselines and references

- **Supervised transfer**: majority class, logistic regression, linear SVM, naive Bayes, decision
  tree, random forest, extra trees, histogram gradient boosting, XGBoost, LightGBM, k-nearest
  neighbours, MLP, FT-Transformer.
- **Alignment and domain adaptation**: per-dataset standardisation, per-dataset quantile
  alignment, benign-anchored quantiles, CORAL, Deep CORAL, DANN.
- **Feature selection for supervised transfer**: exhaustive search over the 12-feature space,
  mutual information, random-forest importance, L1 logistic regression, recursive feature
  elimination, correlation filter.
- **Benign-only detectors**: kNN (k = 1, 5, 10, 20), LOF, isolation forest, one-class SVM,
  Gaussian mixture, Mahalanobis distance, ECOD, HBOS, PCA reconstruction, autoencoder.
- **Upper reference**: LightGBM trained on the unlabelled stream *with its true labels*.

### 9.5 Metrics

ROC AUC (threshold-free and independent of class balance), detection rate (TPR) at 1% and 5%
false alarms with the threshold taken from held-out benign flows, the realised false-alarm rate,
balanced accuracy, macro-F1 and MCC. Plain accuracy is not used as a headline number because the
attack share differs from 20% to 76% between datasets.

## 10. Implementation

The project is implemented in Python 3.12 with NumPy, pandas, scikit-learn, LightGBM, XGBoost and
PyTorch. The kNN scorer runs on the GPU (RTX 4050, 6 GB), which is what makes thousands of fitness
evaluations affordable: one evaluation scores about 32,000 flows against 2,400 reference flows in
20–40 ms.

**Table 6. Harmonised datasets.**

| Dataset | Flows | Attack share | Attack types | TCP share | Flows with no reply |
|---|---|---|---|---|---|
| CIC-IDS-2017 | 2,830,743 | 19.7% | 14 | 64.6% | 16.0% |
| UNSW-NB15 | 257,673 | 63.9% | 9 | 47.8% | 46.7% |
| TON_IoT | 211,043 | 76.3% | 9 | 80.0% | 39.4% |
| CSE-CIC-IDS2018 (external) | 8,284,195 | 26.2% | – | – | – |

**Table 7. Code layout (`src/xids/`, `experiments/`).**

| Module | Role |
|---|---|
| `harmonise.py`, `features.py` | Loaders for the four datasets; the 30-feature pool |
| `anchor.py` | Benign-anchored quantile, robust-z and log-standard representations |
| `data.py`, `core.py` | Deployment split; target context; label-free fitness |
| `knn.py`, `detectors.py`, `pu.py` | GPU kNN scorer; 13 benign-only detectors; benign-vs-unlabelled classifier |
| `optimisers.py` | Random search, greedy forward selection, simulated annealing, GA, binary PSO, binary DE, grey wolf, whale, NSGA-II, Harris hawks, marine predators, slime mould, golden jackal, RIME behind one interface |
| `models.py` | 13 supervised models, DANN, Deep CORAL |
| `experiments/01`–`11` | One script per experiment, each writing a CSV to `results/v2/` |

Development decisions (the classifier settings in Step 4 and the choice of fitness) were taken on
separate development seeds (≥ 100) and on the three main datasets. CSE-CIC-IDS2018 was downloaded
and harmonised early but no detection result on it was computed until the method was frozen.

## 11. Results and Discussion

### 11.1 Supervised models do not transfer

![Every supervised model: tested on its own dataset (blue) and on a different dataset (orange). DANN and Deep CORAL are transfer-only methods and have no blue point.](figures/v2_supervised_same_vs_cross.png){width=78%}

**Table 8. Supervised models on raw features (ROC AUC / balanced accuracy, mean of 3 seeds).**

| Model | Same dataset (5-fold CV) | One source → other dataset | Two sources → third dataset |
|---|---|---|---|
| Extra trees | 0.995 / 0.970 | 0.493 / 0.463 | 0.580 / 0.509 |
| Hist. gradient boosting | 0.995 / 0.970 | 0.490 / 0.470 | 0.586 / 0.507 |
| DANN | – | 0.487 / 0.475 | 0.593 / 0.531 |
| MLP | 0.993 / 0.962 | 0.485 / 0.468 | 0.611 / 0.520 |
| XGBoost | 0.995 / 0.971 | 0.478 / 0.477 | 0.567 / 0.518 |
| LightGBM | 0.995 / 0.971 | 0.475 / 0.464 | 0.553 / 0.507 |
| FT-Transformer | 0.991 / 0.959 | 0.468 / 0.496 | 0.480 / 0.522 |
| Random forest | 0.995 / 0.971 | 0.466 / 0.468 | 0.485 / 0.507 |
| Logistic regression | 0.967 / 0.913 | 0.465 / 0.457 | 0.546 / 0.561 |
| Deep CORAL | – | 0.465 / 0.459 | 0.570 / 0.537 |
| Linear SVM | 0.955 / 0.895 | 0.464 / 0.476 | 0.505 / 0.499 |
| k-nearest neighbours | 0.985 / 0.955 | 0.462 / 0.462 | 0.523 / 0.528 |
| Decision tree | 0.985 / 0.966 | 0.460 / 0.472 | 0.482 / 0.468 |
| Naive Bayes | 0.881 / 0.790 | 0.421 / 0.486 | 0.469 / 0.458 |

Inside a dataset the task is easy: nine of the twelve models reach 0.985 AUC or more. Across
datasets every model is at or *below* chance on average. The model family makes no difference:
the spread between the best and worst cross-dataset model (0.07 AUC) is far smaller than the gap
to the same-dataset number (0.5 AUC). Training on two datasets helps a little (best 0.611).

**Table 9. Alignment and domain adaptation, one source → one target (ROC AUC).**

| Representation | Logistic regression | Random forest | LightGBM | MLP |
|---|---|---|---|---|
| Raw | 0.465 | 0.466 | 0.475 | 0.485 |
| Per-dataset standardisation | 0.516 | 0.524 | 0.486 | 0.492 |
| Per-dataset quantile alignment | 0.443 | 0.535 | 0.515 | 0.501 |
| CORAL | 0.476 | 0.532 | 0.516 | 0.484 |
| Benign-anchored quantiles | 0.462 | 0.599 | 0.554 | 0.525 |

No alignment lifts the average above 0.60. The averages hide large differences between pairs
(LightGBM, raw: CIC-IDS-2017 → TON_IoT 0.906, but UNSW-NB15 → TON_IoT 0.151 and TON_IoT → UNSW-NB15
0.314). An AUC far below 0.5 means the model is confidently *wrong*: it ranks benign flows as
more suspicious than attacks. Section 11.2 explains why. If an oracle chose the best model,
alignment and protocol separately for each target, supervised transfer would reach 0.870
(CIC-IDS-2017), 0.721 (UNSW-NB15) and 0.846 (TON_IoT); the median configuration reaches 0.618,
0.383 and 0.510. We use the oracle figure as the "best supervised transfer" reference later.

### 11.2 Why transfer fails

![Single-feature AUC of attack versus benign in each dataset. Blue: attacks have smaller values than benign flows; orange: larger. The eleven features above the line point in opposite directions in at least two datasets.](figures/v2_feature_direction.png){width=62%}

**The same feature means opposite things.** For each feature and dataset we computed the AUC of
the raw value for attack versus benign (figure above). Eleven of the 30 features flip direction
between two datasets with a strong effect on both sides. Response volume is the clearest case:
in UNSW-NB15 attacks receive *fewer* packets from the destination than benign flows (AUC 0.24),
in TON_IoT they receive *more* (0.75). A flow with no reply is suspicious in UNSW-NB15 (0.76)
and reassuring in TON_IoT (0.25). A model that learns "little response = attack" on UNSW-NB15
is therefore systematically wrong on TON_IoT, which is exactly the 0.151 observed above.

**Benign traffic of two networks does not overlap.** A classifier asked to tell which dataset a
*benign* flow comes from reaches AUC 1.000 for all three pairs on raw features, and still 1.000
after each dataset is anchored to its own benign quantiles. Marginal alignment cannot make two
networks look alike, because the difference is in the joint structure of the features.

**Even the same attack family rarely transfers.** We trained "benign versus one family" on one
dataset and tested on the same family in another (Table 10), which removes the mismatch of attack
catalogues.

**Table 10. Benign versus one attack family, trained on the row dataset and tested on the column
dataset (ROC AUC, benign-anchored features). Diagonal: 3-fold cross-validation.**

| Family | Trained on | CIC-IDS-2017 | UNSW-NB15 | TON_IoT |
|---|---|---|---|---|
| DoS | CIC-IDS-2017 | 1.000 | 0.468 | 0.545 |
| DoS | UNSW-NB15 | 0.729 | 0.998 | 0.095 |
| DoS | TON_IoT | 0.566 | 0.204 | 1.000 |
| Reconnaissance | CIC-IDS-2017 | 0.996 | 0.433 | 0.556 |
| Reconnaissance | UNSW-NB15 | 0.409 | 0.999 | 0.648 |
| Reconnaissance | TON_IoT | 0.844 | 0.410 | 1.000 |
| Brute force | CIC-IDS-2017 | 1.000 | – | 0.342 |
| Brute force | TON_IoT | 0.875 | – | 1.000 |
| Web | CIC-IDS-2017 | 0.998 | – | 0.953 |
| Web | TON_IoT | 0.932 | – | 1.000 |
| Backdoor | UNSW-NB15 | – | 1.000 | 0.400 |
| Backdoor | TON_IoT | – | 0.188 | 1.000 |

"DoS" in one testbed and "DoS" in another are different tools against different services and
leave different flow statistics. Only web attacks, which share the HTTP service signature,
transfer in both directions (0.93–0.95). The conclusion is that on these datasets *what an attack
looks like* is not a transferable concept at the level of flow statistics, whereas *what is
unusual for this network* can be defined on any network.

### 11.3 BRACE: detection on the target without attack labels

![ROC AUC on each target at its natural attack share (6,000 benign calibration flows, 30,000 unlabelled flows, 5 seeds). Grey: the best supervised transfer an oracle could pick. Orange: a supervised model given the true labels of the target stream.](figures/v2_main_result.png){width=92%}

**Table 11. Target-side methods at the natural attack share of each dataset (mean ± standard
deviation over 5 seeds; 6,000 benign calibration flows).**

| Method | Uses | CIC-IDS-2017 AUC | UNSW-NB15 AUC | TON_IoT AUC | Detection at 1% false alarms (CIC / UNSW / TON) |
|---|---|---|---|---|---|
| Best supervised transfer (oracle) | other datasets' labels | 0.870 | 0.721 | 0.846 | – |
| kNN, all 30 features | benign | 0.822 ± 0.007 | 0.929 ± 0.003 | 0.989 ± 0.001 | 0.30 / 0.49 / 0.67 |
| kNN + golden jackal selection | benign + unlabelled | 0.823 ± 0.018 | 0.948 ± 0.003 | 0.993 ± 0.001 | 0.57 / 0.70 / 0.81 |
| Benign-vs-unlabelled classifier | benign + unlabelled | 0.988 ± 0.003 | 0.973 ± 0.001 | 0.998 ± 0.000 | 0.82 / 0.77 / 0.98 |
| Fusion without selection (ablation) | benign + unlabelled | 0.980 ± 0.002 | 0.970 ± 0.001 | 0.997 ± 0.000 | 0.80 / 0.76 / 0.94 |
| **BRACE** | benign + unlabelled | **0.979 ± 0.002** | **0.972 ± 0.001** | **0.998 ± 0.000** | **0.81 / 0.79 / 0.96** |
| Supervised on target labels (upper reference) | target attack labels | 0.998 ± 0.000 | 0.985 ± 0.000 | 1.000 ± 0.000 | 0.93 / 0.85 / 1.00 |

Three observations.

1. **Not transferring a classifier beats every way of transferring one.** Even the simplest
   target-side detector (kNN to the network's own benign flows, with no source data) is far ahead
   of the best supervised transfer on UNSW-NB15 and TON_IoT, and BRACE is ahead on all three by
   0.11–0.25 AUC.
2. **BRACE comes within 0.02 AUC of a supervised model that has the target's labels**, while
   using none of them. At 1% false alarms it detects 81%, 79% and 96% of attacks, against 93%,
   85% and 100% for the labelled reference.
3. **At the natural attack share, the benign-vs-unlabelled classifier alone is as good as the
   fusion** (slightly better on CIC-IDS-2017). The reason for the fusion appears when attacks
   become rare (Section 11.4).

The false-alarm rate is controlled as designed: over all 120 runs of Section 11.4 the realised
rate of BRACE averages 1.1% at a 1% target and 5.1% at a 5% target (worst single run 1.9% and
6.8%).

**Precision and recall.** AUC does not depend on the class mix, but precision does, so we report
it separately (Table 12). With the alarm threshold set for 1% false alarms and the attack share
of each dataset, BRACE has precision 0.94 / 0.99 / 1.00 and recall 0.81 / 0.79 / 0.96 (F1 0.87 /
0.88 / 0.98). These datasets contain far more attacks than real traffic (20–76%), which flatters
precision. If attacks were 1% of the traffic, the same detector at the same threshold would have
precision 0.41 / 0.39 / 0.46, because 1% false alarms on the 99% of benign flows is then as many
alerts as the attacks themselves. The model that has the target's labels is in the same position
(0.48 / 0.46 / 0.48): this is a property of the false-alarm setting, not of the method, and an
operator facing rare attacks has to run at a lower false-alarm rate.

**Table 12. Precision / recall / F1 at a 1% false-alarm threshold (5 seeds, 6,000 calibration
flows).**

| Method | Attack share | CIC-IDS-2017 | UNSW-NB15 | TON_IoT |
|---|---|---|---|---|
| kNN, all features | dataset's own | 0.89 / 0.30 / 0.45 | 0.99 / 0.49 / 0.66 | 0.99 / 0.67 / 0.80 |
| **BRACE** | dataset's own | **0.94 / 0.81 / 0.87** | **0.99 / 0.79 / 0.88** | **1.00 / 0.96 / 0.98** |
| Supervised on target labels | dataset's own | 0.96 / 0.93 / 0.94 | 0.99 / 0.85 / 0.92 | 1.00 / 1.00 / 1.00 |
| BRACE | 1% (projected) | 0.41 / 0.81 / 0.54 | 0.39 / 0.79 / 0.52 | 0.46 / 0.96 / 0.62 |
| Supervised on target labels | 1% (projected) | 0.47 / 0.93 / 0.63 | 0.46 / 0.85 / 0.60 | 0.48 / 1.00 / 0.65 |

The projected rows apply the measured detection and false-alarm rates to a 1% attack share; the
area under the precision-recall curve at the datasets' own mix is 0.941 / 0.986 / 0.999 for BRACE.

### 11.4 How many attacks must the unlabelled stream contain?

The classifier of Step 4 learns from the attacks hidden in the unlabelled stream. Real traffic
contains far fewer attacks than the benchmark datasets, so we reduced the attack share of the
stream to 10%, 2% and 0.5% (3,000, 600 and 150 attacks among 30,000 flows).

![ROC AUC against the attack share of the unlabelled stream, for 6,000 (top) and 20,000 (bottom) benign calibration flows. The kNN score does not use the stream and is flat.](figures/v2_prevalence.png){width=95%}

**Table 13. ROC AUC by attack share of the unlabelled stream (5 seeds).**

| Target | Attack share | kNN (6k) | Classifier (6k) | BRACE (6k) | kNN (20k) | Classifier (20k) | BRACE (20k) |
|---|---|---|---|---|---|---|---|
| CIC-IDS-2017 | natural (20%) | 0.822 | 0.988 | 0.979 | 0.836 | 0.992 | 0.987 |
|  | 10% | 0.822 | 0.974 | 0.964 | 0.836 | 0.988 | 0.983 |
|  | 2% | 0.822 | 0.862 | 0.867 | 0.836 | 0.929 | 0.906 |
|  | 0.5% | 0.822 | 0.740 | 0.794 | 0.836 | 0.793 | 0.816 |
| UNSW-NB15 | natural (64%) | 0.929 | 0.973 | 0.972 | 0.936 | 0.974 | 0.974 |
|  | 10% | 0.929 | 0.919 | 0.952 | 0.936 | 0.951 | 0.964 |
|  | 2% | 0.929 | 0.828 | 0.927 | 0.936 | 0.871 | 0.941 |
|  | 0.5% | 0.929 | 0.768 | 0.898 | 0.936 | 0.800 | 0.929 |
| TON_IoT | natural (76%) | 0.989 | 0.998 | 0.998 | 0.993 | 0.999 | 0.999 |
|  | 10% | 0.989 | 0.992 | 0.996 | 0.993 | 0.995 | 0.997 |
|  | 2% | 0.989 | 0.976 | 0.993 | 0.993 | 0.980 | 0.996 |
|  | 0.5% | 0.989 | 0.865 | 0.979 | 0.993 | 0.892 | 0.988 |

- The classifier alone is the best method when attacks are plentiful and the worst when they are
  rare: on UNSW-NB15 it falls from 0.973 to 0.768.
- The kNN score is unaffected, because it never looks at the stream.
- **BRACE follows whichever of the two is better, within a small margin.** Its largest loss
  against plain kNN in any single run is 0.07 AUC, whereas the classifier alone loses up to 0.23.
  This robustness is the purpose of the fusion.
- More benign calibration data helps the classifier substantially (CIC-IDS-2017 at 2%: 0.862
  with 6,000 flows, 0.929 with 20,000). Benign traffic is the cheap resource, so this is the
  practical lever.
- **Limit.** At a 0.5% attack share with 150 hidden attacks, BRACE is slightly *below* plain kNN
  on all three datasets (by up to 0.03 AUC). With that few attacks in the stream there is nothing
  to learn from it, and the benign-only detector should be used on its own.

### 11.5 What metaheuristic feature selection contributes

![Detection rate at 1% false alarms of the kNN detector on all 30 features and on the subset selected by golden jackal optimisation with the label-free fitness (error bars: standard deviation over 5 seeds).](figures/v2_ga_gain.png){width=95%}

The optimiser never sees an attack label. Its fitness rewards alarms on the unlabelled stream at
low false-alarm thresholds, and the effect shows exactly there (figure above): at the natural attack
share the detection rate at 1% false alarms rises from 0.30 to 0.57 on CIC-IDS-2017, from 0.49
to 0.70 on UNSW-NB15 and from 0.67 to 0.81 on TON_IoT. The selected subsets have 11–14 of the 30
features on average. Over all 120 runs the selected subset beats all features on this metric in
100 runs and loses in 20 (mean gain 0.110; Wilcoxon signed-rank p = 1 × 10⁻¹⁴).

The honest qualifications:

- The gain in AUC is small (mean +0.002 over all runs, +0.001 to +0.018 at the natural share).
  The fitness optimises the low-false-alarm region, not the whole ROC curve.
- The gain shrinks as attacks become rare (0.5% on CIC-IDS-2017: 0.30 with all features, 0.42
  with the selected subset), because the fitness signal $\pi \cdot \mathrm{TPR}$ approaches its sampling noise.
- **Inside the fusion, selection adds little.** BRACE and the fusion without selection differ by
  -0.002 AUC (p = 0.47) and +0.009 in detection at 1% false alarms (p = 0.001). The classifier
  already supplies most of what selection adds to kNN.
- **The optimiser can be exchanged.** With the genetic algorithm of the first version of BRACE
  in place of golden jackal optimisation, BRACE's AUC differs by -0.0014 on average (p = 0.20) and
  its detection at 1% false alarms by +0.0014 (p = 0.32) over the same 120 runs.

**Which features are selected differs by network** (Table 14), which is consistent with
Section 11.2: there is no universal subset, and selection has to happen on the target.

**Table 14. Selection frequency over 10 golden jackal runs per dataset (natural attack share).**

| Feature | CIC-IDS-2017 | UNSW-NB15 | TON_IoT |
|---|---|---|---|
| Service: FTP | 0.8 | 0.4 | 1.0 |
| Bytes per packet | 0.4 | 1.0 | 0.7 |
| Service: HTTP | 1.0 | 0.4 | 0.7 |
| Service: SSH | 0.7 | 0.4 | 0.9 |
| Service: mail | 0.3 | 0.8 | 0.9 |
| Total bytes | 0.6 | 0.5 | 0.8 |
| Source bytes per packet | 0.4 | 0.9 | 0.6 |
| Destination bytes per packet | 0.7 | 0.7 | 0.4 |
| No reply | 0.8 | 0.4 | 0.5 |
| Is TCP | 0.0 | 0.7 | 1.0 |

### 11.6 Comparison of optimisers, from 1975 to 2023

Fourteen search methods were run on the same label-free fitness over the 30-feature space with
the same budget of 300 evaluations (3 runs each; greedy forward selection is deterministic). Five
of them were published between 2019 and 2023: Harris hawks optimisation (Heidari et al., 2019), the marine
predators algorithm (Faramarzi et al., 2020), the slime mould algorithm (Li et al., 2020), golden jackal optimisation [8] and
RIME (Su et al., 2023). They were implemented from their published update rules, on positions in $[-1, 1]^d$
with a feature selected when its position is positive (a stochastic S-shaped transfer was also
tried and did worse on a test problem with a known optimum).

![Label-free fitness reached by each optimiser after 300 evaluations (small dots: individual runs; large dots: mean). Dashed line: fitness of all 30 features.](figures/v2_optimisers.png){width=95%}

**Table 15. Optimisers on the label-free fitness: fitness reached / test AUC of the selected
subset (labels used only to report the AUC), sorted by mean rank in fitness.**

| Optimiser | Year | CIC-IDS-2017 | UNSW-NB15 | TON_IoT | Mean rank |
|---|---|---|---|---|---|
| All 30 features (no search) | – | 0.130 / 0.821 | 0.447 / 0.930 | 0.643 / 0.989 | – |
| Grey wolf optimiser | 2014 | 0.151 / 0.845 | 0.519 / 0.949 | 0.729 / 0.992 | 1.7 |
| Whale optimisation | 2016 | 0.150 / 0.813 | 0.520 / 0.949 | 0.730 / 0.992 | 1.7 |
| **Golden jackal optimisation [8]** | 2022 | 0.149 / 0.840 | 0.516 / 0.950 | 0.727 / 0.992 | 3.7 |
| Genetic algorithm | 1975 | 0.146 / 0.838 | 0.515 / 0.948 | 0.727 / 0.992 | 5.0 |
| Simulated annealing | 1983 | 0.146 / 0.836 | 0.519 / 0.948 | 0.725 / 0.992 | 5.0 |
| Greedy forward selection | 1971 | 0.150 / 0.850 | 0.513 / 0.949 | 0.720 / 0.992 | 5.3 |
| Harris hawks optimisation (Heidari et al., 2019) | 2019 | 0.146 / 0.838 | 0.516 / 0.948 | 0.720 / 0.992 | 6.3 |
| NSGA-II | 2002 | 0.146 / 0.838 | 0.511 / 0.947 | 0.717 / 0.992 | 8.0 |
| Binary PSO (V-shaped) | 1997 | 0.145 / 0.837 | 0.506 / 0.950 | 0.720 / 0.992 | 8.7 |
| RIME (Su et al., 2023) | 2023 | 0.145 / 0.840 | 0.500 / 0.946 | 0.719 / 0.992 | 9.7 |
| Slime mould algorithm (Li et al., 2020) | 2020 | 0.144 / 0.830 | 0.499 / 0.946 | 0.717 / 0.992 | 11.0 |
| Binary DE | 1997 | 0.143 / 0.830 | 0.497 / 0.944 | 0.716 / 0.991 | 12.3 |
| Marine predators algorithm (Faramarzi et al., 2020) | 2020 | 0.143 / 0.831 | 0.491 / 0.940 | 0.715 / 0.991 | 13.0 |
| Random search | – | 0.140 / 0.796 | 0.495 / 0.943 | 0.708 / 0.990 | 13.7 |

- **Every metaheuristic beats random search** in fitness on every dataset.
- **Golden jackal optimisation ranks 3 of 14**, behind only the grey wolf and whale optimisers and ahead
  of the genetic algorithm (4). On a test problem with a known optimum it found the optimum in
  10 of 10 runs, against 4 of 10 for the genetic algorithm.
- **Newer is not automatically better.** Harris hawks, slime mould, marine predators and RIME
  rank 7, 11, 13 and 10: they were designed for long continuous searches, and 300
  evaluations is only about ten iterations of a population of 30.
- The differences between metaheuristics are small (within 0.02 of fitness), and greedy forward
  selection is competitive at this budget. Higher fitness does not always mean higher test AUC,
  because the fitness targets the low-false-alarm region.

**Choice for BRACE.** BRACE's selection step now uses golden jackal optimisation, the
highest-ranked method published in the last five years. Replacing the genetic algorithm leaves
BRACE's accuracy unchanged within noise (Section 11.5: -0.0014 AUC, p = 0.20), so the result does not
depend on which optimiser is used.

**A recent alternative for the fusion step.** Fisher's method (Step 5) assumes independent
p-values. The Cauchy combination test [12] remains valid under any dependence between them. Used
in place of Fisher's method over the same 120 runs, it changes BRACE's AUC by -0.0045 (p = 2 × 10⁻¹¹)
and its detection at 1% false alarms by +0.0032 (p = 0.16). The newer test is slightly but
consistently worse in AUC and no better in detection, so BRACE keeps Fisher's method; this is a
measured choice, not a default.

### 11.7 Which attacks are caught and which are missed

![Detection rate at 5% false alarms per attack family (natural attack share, 6,000 calibration flows).](figures/v2_families.png){width=95%}

**Table 16. Detection rate at 5% false alarms per attack family.**

| Dataset | Family | kNN | Classifier | BRACE | Supervised on target labels |
|---|---|---|---|---|---|
| CIC-IDS-2017 | DoS / DDoS | 0.91 | 0.98 | 1.00 | 1.00 |
|  | Brute force | 0.88 | 0.26 | 0.78 | 1.00 |
|  | Port scan (recon) | 0.02 | 0.94 | 0.55 | 1.00 |
|  | Botnet | 0.33 | 0.29 | 0.35 | 0.99 |
|  | Web attacks | 0.08 | 0.04 | 0.08 | 0.91 |
| UNSW-NB15 | Generic | 0.99 | 0.99 | 1.00 | 1.00 |
|  | Backdoor | 0.96 | 0.94 | 0.98 | 0.99 |
|  | Reconnaissance | 0.45 | 0.96 | 0.96 | 0.96 |
|  | DoS | 0.89 | 0.92 | 0.95 | 0.97 |
|  | Worms | 0.88 | 0.91 | 0.93 | 0.95 |
|  | Exploits | 0.84 | 0.89 | 0.93 | 0.96 |
|  | Fuzzers | 0.25 | 0.38 | 0.41 | 0.53 |
|  | Shellcode | 0.07 | 0.45 | 0.40 | 0.62 |
| TON_IoT | all seven families | 0.96–1.00 | 0.97–1.00 | 0.98–1.00 | 0.98–1.00 |

- **The two scores see different attacks.** Port scans in CIC-IDS-2017 are invisible to the
  distance score (0.02): a scan flow is a short flow with no reply, and such flows are common in
  benign traffic. The classifier finds them (0.94) because their *density* in the stream is far
  above the benign density. Brute force is the reverse (0.88 vs 0.26). The fusion recovers most
  of each but, being a compromise, is below the better single score in both cases.
- **Low-volume attacks are missed.** Web attacks (0.08) and botnet traffic (0.35) on
  CIC-IDS-2017 look like ordinary HTTP flows at the level of 30 flow statistics and are rare in
  the stream. A model with labels separates them (0.91, 0.99), so the information is in the
  features but neither a distance to benign flows nor a density excess exposes it. This is the
  main weakness of the method and is stated as such.
- Fuzzers and shellcode on UNSW-NB15 are hard even with labels (0.53, 0.62).

### 11.8 Validation on an unseen dataset and across days

BRACE was designed on the three main datasets. CSE-CIC-IDS2018 (8.3 million flows, different
topology, partly different attacks) was held back until the method was frozen, then run once
with unchanged settings. Separately, we tested what happens when the benign calibration flows
come from a *different day* than the monitored traffic: Monday for CIC-IDS-2017 (the stream is
Tuesday to Friday) and the first capture day for CSE-CIC-IDS2018.

![Left: ROC AUC when calibration and monitored traffic come from the same days and from different days (20,000 calibration flows, natural attack share). Right: the false-alarm rate actually obtained when 5% was requested.](figures/v2_temporal_external.png){width=98%}

**Table 17. Validation (natural attack share, 6,000 calibration flows). Each cell: ROC AUC /
false-alarm rate obtained at a 1% target.**

| Setting | kNN, all features | Classifier | BRACE | Supervised on target labels (AUC) |
|---|---|---|---|---|
| CIC-IDS-2017, same days | 0.822 / 0.9% | 0.988 / 0.9% | 0.979 / 1.2% | 0.998 |
| CIC-IDS-2017, calibrated on Monday | 0.782 / 6.0% | 0.951 / 8.6% | 0.922 / 8.5% | 0.998 |
| **CSE-CIC-IDS2018, same days (external)** | 0.886 / 1.1% | 0.969 / 0.8% | **0.969 / 1.1%** | 0.981 |
| CSE-CIC-IDS2018, calibrated on day 1 | 0.658 / 7.1% | 0.808 / 23.1% | 0.804 / 19.7% | 0.978 |

**The method transfers to a dataset it was not designed on.** On CSE-CIC-IDS2018 with calibration
and stream from the same period, BRACE reaches 0.969 AUC (0.958 when attacks are 2% of the
stream), within 0.012 of the labelled reference, detects 77% of attacks at 1% false alarms, and
keeps the requested false-alarm rate. One difference from the main datasets: feature selection
changed the AUC of the kNN score here from 0.886 to 0.884 and its detection
rate at 1% false alarms from 0.24 to 0.43.

**Day-to-day drift of benign traffic breaks the calibration.** When the benign sample is from
another day, two things go wrong. The false-alarm rate is no longer the requested one: about 9%
instead of 1% on CIC-IDS-2017 and about 20% on CSE-CIC-IDS2018. And ranking quality falls: BRACE
drops from 0.979 to 0.922 and from 0.969 to 0.804. The reason is visible in the classifier: it is
trained to separate "calibration benign" from "the stream", and if benign traffic itself has
changed between the two, it learns that change as well as the attacks. With attacks at 2% of
the stream the drift signal dominates and BRACE falls to 0.74 (CIC-IDS-2017) and 0.64
(CSE-CIC-IDS2018), below plain kNN.

This is the most important limitation of the method. The guarantee of Step 5 holds when benign
calibration traffic and benign monitored traffic are exchangeable, and benchmark days are not.
In practice it means the calibration sample must be recent and must cover the same hours and
services as the monitored traffic, and it must be refreshed. Detecting the drift and
recalibrating automatically is the first item of future work.

**An attempted fix: a second clean day** (run with the genetic-algorithm version of BRACE). We tested whether a second clean period helps, still
without attack labels (CIC-IDS-2017: Monday and Tuesday benign, streams from Wednesday to
Friday; CSE-CIC-IDS2018: the first two days, streams from the other seven; 3 seeds). The
calibration set was either all from day A, a mix of days A and B, or split so that the reference
set comes from A and the threshold set from B, which puts one day of ordinary change inside the
threshold.

**Table 18. BRACE with one or two clean calibration days (ROC AUC / false-alarm rate obtained at
a 1% target).**

| Calibration | CIC-IDS-2017, natural share | CIC-IDS-2017, 2% | CSE-CIC-IDS2018, natural share | CSE-CIC-IDS2018, 2% |
|---|---|---|---|---|
| One day | 0.953 / 6.4% | 0.751 / 6.9% | 0.759 / 25.1% | 0.563 / 27.8% |
| Two days, mixed | 0.958 / 6.5% | 0.843 / 6.9% | 0.777 / 24.3% | 0.623 / 27.4% |
| Two days, reference from A and threshold from B | 0.954 / 6.9% | 0.836 / 7.9% | 0.769 / 24.3% | 0.637 / 28.5% |

A second day improves the ranking when attacks are rare (0.751 to 0.843 on CIC-IDS-2017) but
does not restore the false-alarm rate in either dataset. In these testbeds each day has its own
benign traffic mix, so one extra day does not describe the next. The problem remains open.

### 11.9 Choice of the benign-only detector, feature pool and calibration size

![Thirteen detectors fitted on benign flows of the target only (30 features, benign-anchored quantiles, 2 seeds).](figures/v2_detectors.png){width=75%}

- **Detector.** Nearest-neighbour distance is the best benign-only detector on average
  (k = 1: 0.919, k = 5: 0.917), ahead of a Gaussian mixture (0.910), LOF (0.887), an autoencoder
  (0.878), Mahalanobis distance (0.864), isolation forest (0.842), PCA reconstruction (0.835),
  HBOS (0.800), one-class SVM (0.787) and ECOD (0.778). This is why kNN is the distance score in
  BRACE.
- **Feature pool.** The 30-feature pool is clearly better than the 12 mid-semester features for
  the same detector: 0.826 / 0.934 / 0.991 against 0.754 / 0.902 / 0.950.
- **Representation.** Benign-anchored quantiles and a log-standardised representation perform the
  same for kNN (0.917 each); a robust z-score is slightly worse (0.906).
- **Calibration size.** With 1,000 benign flows the kNN detector reaches 0.790 / 0.905 / 0.983,
  with 10,000 it reaches 0.833 / 0.936 / 0.993. A few thousand benign flows are enough for the
  distance score; the classifier of Step 4 benefits from more (Section 11.4).

### 11.10 Summary of statistical comparisons

**Table 19. Paired comparisons over all 120 runs of Section 11.4 (3 targets × 2 calibration
sizes × 4 attack shares × 5 seeds), Wilcoxon signed-rank test.**

| Comparison | Metric | Mean difference | Wins / losses | Worst case | p |
|---|---|---|---|---|---|
| BRACE vs kNN, all features | AUC | +0.032 | 90 / 30 | −0.068 | 1 × 10⁻⁸ |
| BRACE vs classifier alone | AUC | +0.031 | 76 / 44 | −0.035 | 6 × 10⁻⁸ |
| BRACE vs fusion without selection | AUC | −0.002 | 68 / 52 | −0.064 | 0.47 |
| Classifier alone vs kNN | AUC | +0.001 | 62 / 58 | −0.228 | 0.93 |
| BRACE vs kNN, all features | Detection at 1% FA | +0.204 | 108 / 12 | −0.337 | 2 × 10⁻¹⁸ |
| BRACE vs classifier alone | Detection at 1% FA | +0.060 | 88 / 32 | −0.122 | 5 × 10⁻⁹ |
| BRACE vs fusion without selection | Detection at 1% FA | +0.009 | 72 / 47 | −0.044 | 0.001 |
| kNN + golden jackal vs kNN, all features | Detection at 1% FA | +0.110 | 100 / 20 | −0.385 | 1 × 10⁻¹⁴ |

Across the whole range of conditions the fusion is significantly better than either of its two
parts, and neither part is better than the other on average (p = 0.93): each wins where the
other fails, which is the case for combining them.

### 11.11 Does a model trained on other datasets add anything?

A natural objection is that BRACE discards everything learned on other networks. We tested
whether that knowledge helps. For each target, a random forest and a LightGBM model were trained
with labels on the two other datasets (each anchored to its own benign quantiles) and then used
on the target in three ways: on their own, as a third p-value in the fusion, and as two extra
input features of the benign-versus-unlabelled classifier, which lets it use them in either
direction.

These runs used the genetic-algorithm version of BRACE's selection step; Section 11.5 shows the
switch to golden jackal optimisation changes BRACE's AUC by less than 0.002.

**Table 20. Pre-trained models on the target, alone and combined with BRACE (5 seeds, 6,000
calibration flows; ROC AUC, natural attack share / 2% attack share).**

| Method | CIC-IDS-2017 | UNSW-NB15 | TON_IoT |
|---|---|---|---|
| Pre-trained random forest alone | 0.714 | 0.672 | 0.648 |
| Pre-trained LightGBM alone | 0.652 | 0.334 | 0.598 |
| BRACE (no source data) | 0.980 / 0.867 | 0.972 / 0.929 | 0.998 / 0.993 |
| BRACE + pre-trained p-value | 0.970 / 0.868 | 0.961 / 0.913 | 0.996 / 0.989 |
| BRACE with pre-trained scores as features | 0.980 / 0.869 | 0.971 / 0.928 | 0.998 / 0.993 |

The pre-trained models reach 0.33–0.71 AUC on their own and detect 1–22% of attacks at 1% false
alarms. Added to the fusion they lower the AUC slightly (by up to 0.016); offered as features
they change nothing (within 0.002). On these datasets a model trained elsewhere carries no
information about the target that its own benign and unlabelled traffic does not already
provide.

### 11.12 Naming the attack type with a small number of labels

BRACE answers "attack or benign". Naming the type needs examples of each type, which the target
does not have, so we measured how few are needed. BRACE is run without labels, its alarms at a 5%
false-alarm threshold are split in two halves, an analyst labels a small number of alarms from
the first half with the dataset's own fine-grained type (12, 10 and 10 classes including "benign"
for false alarms), a classifier is trained on those, and every alarm of the second half is typed.

These runs used the genetic-algorithm version of BRACE's selection step; Section 11.5 shows the
switch to golden jackal optimisation changes BRACE's AUC by less than 0.002.

**Table 21. Share of detected attacks that receive the correct type (5 seeds).**

| Labels from the analyst | How the labelled alarms are chosen | CIC-IDS-2017 | UNSW-NB15 | TON_IoT |
|---|---|---|---|---|
| 0 | none: classifier trained on the two other datasets | 0.09 | 0.00 | 0.00 |
| 20 | random | 0.81 | 0.63 | 0.64 |
| 40 | random | 0.88 | 0.68 | 0.75 |
| 40 | one flow at the centre of each of 40 clusters | 0.93 | 0.67 | 0.75 |
| 120 | random | 0.92 | 0.72 | 0.89 |
| 120 | active learning (least certain alarms) | 0.93 | 0.71 | 0.85 |
| all (10,000–40,000) | – | 0.99 | 0.79 | 0.98 |

- **About a hundred labels are enough to type most detected attacks**: 92–93% on CIC-IDS-2017,
  71–72% on UNSW-NB15 and 85–89% on TON_IoT, against 99%, 79% and 98% with every alarm labelled.
  UNSW-NB15 is limited by the features: its categories overlap even with full labels.
- **Knowledge from other datasets does not name attacks either.** A type classifier trained on
  the two other datasets gives the right family to 9%, 0.3% and 0.3% of detected attacks, on the
  families the datasets share. This matches Sections 11.1 and 11.11.
- **Frequent types are named well, rare types are not.** With 60 labels, DoS Hulk (93%), port
  scan (95%), DDoS (85%), ransomware (100%), injection (89%) and backdoor (86%) are recognised;
  bot traffic, slow DoS variants and SSH brute force are absorbed into larger neighbours. Macro-F1
  at 120 labels is 0.45–0.61 / 0.30–0.32 / 0.73–0.76, against 0.81 / 0.49 / 0.94 with all labels.
- **How the labelled alarms are chosen matters little for accuracy.** Clustering and active
  learning do not beat random choice in accuracy; active learning does find rare types better
  (macro-F1 0.61 against 0.45 on CIC-IDS-2017). A genetic algorithm that selected the clustering features by
  silhouette score made typing worse (0.72 against 0.86 at 20 labels on CIC-IDS-2017): a compact
  clustering is not the same as a clustering by attack type.

Typing from few labels is established practice; the point here is the size of the budget
when it sits on top of a detector that needed no labels: zero attack labels to detect, about a
hundred to name.

### 11.13 Every approach side by side

![Every approach tried in this project, on one axis: mean ROC AUC on a network the method was not trained on.](figures/r_approaches.png){width=92%}

The figure collects the whole project. Transferring a trained model, with or without alignment,
domain adaptation or the mid-semester feature selection, stays between 0.47 and 0.60. Two grey bars
look better, but each needs information a deployed detector does not have: the mid-semester
selection chose features on the test pairs, and the "best transfer" bar picks the best model for
each target with hindsight. Everything that calibrates on the target's own traffic, without a
single attack label, is above 0.91, and BRACE is within 0.011 of a model given the target's labels.

## 12. Limitations

1. **Benign drift.** When the calibration sample is from a different day, false alarms rise to
   9–20% at a 1% target and AUC falls by 0.06–0.17 (Section 11.8). The method needs recent,
   representative benign traffic.
2. **A clean benign sample is assumed.** We did not measure what happens when the calibration
   sample itself contains attacks.
3. **The fusion needs attacks in the stream.** With about 150 hidden attacks among 30,000 flows
   it is slightly worse than the benign-only kNN score (Section 11.4).
4. **Low-volume attacks that resemble normal traffic are missed**: web attacks (8% detected at 5%
   false alarms) and botnet traffic (35%) on CIC-IDS-2017 (Section 11.7).
5. **Feature selection contributes little inside the fused detector** (+0.009 detection at 1% false
   alarms). Its clear benefit is for the benign-only kNN score at low false-alarm rates.
6. **Scope.** Detection is binary; naming the type needs about a hundred labelled alarms and
   misses rare types (Section 11.12). 30 flow-level features without payload or TCP flags; four
   public testbed datasets, not production traffic. The random-split protocol is optimistic
   about drift, as item 1 shows.
7. **Reduced runs.** The mid-semester re-examination used two seeds for two representations and
   one for the third; the optimiser comparison used three runs and a budget of 300; the detector
   comparison used two seeds. An exhaustive study of the label-free fitness landscape and
   sweeps over the stream size were planned and not run.

## 13. Conclusion and Future Work

**Conclusions.**

1. On CIC-IDS-2017, UNSW-NB15 and TON_IoT, supervised intrusion detectors do not transfer:
   0.995 AUC within a dataset, 0.42–0.49 across datasets, for 13 models and 6 alignment or
   domain-adaptation methods.
2. The cause is structural. Eleven of 30 shared features reverse their relationship with the
   attack label between datasets, benign traffic of different networks does not overlap, and the
   same attack family looks different in each testbed.
3. The feature-selection gain we reported at mid-semester came from choosing the subset on the
   test pairs. Chosen without the target dataset, no subset improves supervised transfer. We
   withdraw the earlier claim.
4. Detection that is *relative to the target's own benign traffic* does work without any attack
   label and without source data. BRACE reaches 0.979 / 0.972 / 0.998 AUC on the three datasets
   and 0.969 on the held-out CSE-CIC-IDS2018, within 0.02 of a supervised model that has the
   target's labels, at a controlled false-alarm rate.
5. Metaheuristic feature selection is possible on an unlabelled network through a fitness that
   needs no attack label. It raises the detection rate of the benign-only detector at 1% false
   alarms by 0.11 on average. Of fourteen optimisers from 1975 to 2023, all beat random search;
   golden jackal optimisation (2022), now BRACE's selector, ranks 3 and ahead of the genetic algorithm.
6. The method depends on benign calibration traffic that matches the monitored traffic. Under
   day-to-day drift its false-alarm guarantee fails. This is its main open problem.

7. Knowledge from other datasets helped at no stage: not for detection (0.33–0.71 AUC, no gain
   when added to BRACE) and not for naming attack types (0–9% correct). What carries over to a
   new network is the procedure. With about a hundred labelled alarms, 71–93% of detected
   attacks are also given the correct type.

**Future work.**

- Drift detection and rolling recalibration of the benign sample; a second clean day was tried
  and is not enough.
- A statistical test that accepts a selected subset only when its fitness gain exceeds the
  sampling noise, to remove the losses at very low attack shares.
- Robustness to attacks inside the calibration sample.
- Richer features (payload, TCP state) for web and botnet attacks and for rare attack types.
- The exhaustive fitness-landscape study and larger optimiser comparison.
- Writing the results up as a research paper.

## 14. References

[1] M. Cantone, C. Marrocco, and A. Bria, "Machine learning in network intrusion detection: a
cross-dataset generalization study," *IEEE Access*, vol. 12, pp. 144489–144508, 2024.

[2] I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, "Toward generating a new intrusion
detection dataset and intrusion traffic characterization," in *Proc. ICISSP*, 2018.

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

[9] A. Marandon, L. Lei, D. Mary, and E. Roquain, "Adaptive novelty detection with false discovery
rate guarantee," *Annals of Statistics*, vol. 52, no. 1, pp. 157–183, 2024.

[10] S. Bates, E. Candès, L. Lei, Y. Romano, and M. Sesia, "Testing for outliers with conformal
p-values," *Annals of Statistics*, vol. 51, no. 1, pp. 149–178, 2023.

[11] D. Arp et al., "Dos and don'ts of machine learning in computer security," in *Proc. USENIX
Security Symposium*, 2022.

[12] Y. Liu and J. Xie, "Cauchy combination test: a powerful test with analytic p-value calculation
under arbitrary dependency structures," *Journal of the American Statistical Association*,
vol. 115, no. 529, pp. 393–402, 2020.

```{=typst}
#pagebreak()
```

## Appendix A. Reproducing the Results

```
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python experiments/01_harmonise.py                 # base tables and the 30-feature pool
python experiments/02_supervised_benchmark.py      # Section 11.1
python experiments/05_shift_diagnosis.py           # Section 11.2
python experiments/08_supervised_fs_revisited.py   # Section 8.3
python experiments/09_final.py --seeds 5 --opt gjo    # Sections 11.3 - 11.5, 11.7 (--opt ga: first version)
python experiments/07_optimisers.py --part B --runs 3 --budget 300 --fitness pu_pauc   # Section 11.6
python experiments/07_optimisers.py --part B --runs 3 --budget 300 --fitness pu_pauc --algos hho,mpa,sma,gjo,rime --tag _recent
python experiments/09_final.py --protocol temporal --datasets CIC-IDS-2017 --tag _temporal
python experiments/09_final.py --datasets CSE-CIC-IDS2018 --tag _external
python experiments/03_benign_detectors.py --seeds 2
python experiments/12_pretrained_hybrid.py --seeds 5    # Section 11.11
python experiments/13_attack_typing.py --seeds 5       # Section 11.12
python experiments/14_drift_calibration.py --seeds 3   # Table 18
python experiments/10_figures.py && python experiments/11_tables.py
python tools/build_docs.py reports/09_final_report.md
python tools/build_final_deck.py                       # slides (.pptx and .pdf)
```

Every number in this report is in `results/v2/TABLES.md`, which is generated from the CSV files
written by the scripts above. Datasets are not stored in the repository; `README.md` lists the
official sources and the expected folder layout.
