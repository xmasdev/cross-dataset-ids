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

![NSUT logo](figures/nsut_logo_placeholder.png){width=2.6cm}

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

**Table M1. Mid-semester baseline: same-dataset versus cross-dataset performance (full datasets). The
same-dataset column was later found to be measured on the training rows (Section 8).**

| Model | Same-dataset accuracy | Cross-dataset accuracy | Cross-dataset balanced accuracy |
|---|---|---|---|
| Extra trees | 0.960 | 0.403 | 0.467 |
| Histogram gradient boosting | 0.964 | 0.418 | 0.494 |
| Random forest | 0.967 | 0.373 | 0.465 |
| Soft voting | 0.966 | 0.397 | 0.462 |
| XGBoost | 0.962 | 0.415 | 0.476 |

![Mid-semester baseline: every model collapses to around chance when tested on a different dataset.](figures/fig_baseline_same_vs_cross.png){width=72%}

**Table M2. DA-MFS as reported at mid-semester (mean over the six cross-dataset pairs).**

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
   evaluated on the other two datasets, which are exactly the six pairs reported in Table M2. The
   optimiser was therefore selecting features using the test labels.
2. **An implausible baseline.** The mean cross-dataset accuracy after DA-MFS (0.508) was still
   below what a constant "always benign" or "always attack" guess achieves on these datasets
   (about 0.74). Accuracy was hiding that the models were not better than guessing.
3. **A search space small enough to enumerate.** Twelve features give only 4,095 subsets. That made
   an exact check possible: evaluate every subset and compare the subset chosen *with* the test
   data against the subset chosen *without* it.

![How the mid-semester protocol leaked, and how it was corrected.](figures/r_leak.png){width=95%}

### 8.2 Everything that was corrected

**Table M3. Problems found in the mid-semester pipeline and their corrections.**

| # | Problem | Consequence | Correction |
|---|---|---|---|
| 1 | The GA/PSO fitness scored each subset on the same six train → test pairs that were then reported | The reported gain was selected on the test labels | Selection never sees the target dataset |
| 2 | "Same-dataset" scores were computed on the training rows | The in-dataset reference was inflated | Stratified 5-fold cross-validation |
| 3 | Only 12 features from 5 counters (4,095 subsets) | A metaheuristic is unnecessary; exhaustive search is exact | 30-feature pool for search; exhaustive audit on the 12 |
| 4 | Mean cross-dataset accuracy (0.508) below the majority-class rate | Accuracy hid chance-level models | ROC AUC, balanced accuracy, detection at a fixed false-alarm rate |
| 5 | Byte counts mixed payload bytes (CIC, TON) with header-inclusive bytes (UNSW) | An artificial shift between datasets | Header-inclusive bytes everywhere |
| 6 | CIC-IDS-2017 TCP flag counters unreliable (SYN = 0 for 94% of TCP flows) | Connection state could not be harmonised | Dropped; a "no reply" flag from packet counts instead |
| 7 | Report text described models and libraries the code did not use | Report and code disagreed | The report describes only what the code runs |

