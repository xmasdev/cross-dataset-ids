```{=typst}
#set text(size: 10.5pt)
#set par(leading: 0.7em)
```

# The Project in Plain Language

**A guide for the team: what we did, how it works, what is new, how well it performs, and how to present it.**

Read this once from start to finish before the presentation. No machine-learning background is
assumed. Every number is from `results/v2/TABLES.md` and the final report.

```{=typst}
#v(0.3cm)
```

## 1. The whole project in one minute

An intrusion detector is a program that watches network traffic and raises an alarm when it sees
an attack. Published detectors score above 99%. We showed that this number is misleading: the
same detectors score like a coin toss when they are used on a network other than the one they
were built on. We found out why. We also found that an improvement we reported at mid-semester
was not real, and said so. Then we built a different kind of detector, called **BRACE**, that does
not need to be "taught" attacks at all. It only needs to see what normal traffic looks like on the
new network. It reaches almost the same quality as a detector that was given the answers.

## 2. Background you need

**Flow.** One conversation between two computers, for example "laptop A talked to web server B
for 2 seconds and exchanged 40 packets". A network produces millions of flows a day.

**Feature.** A number that describes a flow: how long it lasted, how many packets, how many
bytes, how fast, which service. We use 30 of them.

**Dataset.** A big table of flows recorded in a lab, where every flow is marked "normal" or
"attack" (and which attack). We use four public ones: CIC-IDS-2017, UNSW-NB15, TON_IoT and
CSE-CIC-IDS2018. Each was recorded on a different lab network with different attack tools.

**Model / classifier.** A program that learns from a marked table to tell attack from normal.

**Label.** The mark itself ("this flow is an attack"). Labels are expensive: a human expert has
to produce them. On your own real network you have almost none.

## 3. The problem, with an analogy

Imagine a security guard trained in a **bank**. In the bank, someone running is suspicious and
someone carrying a large bag is suspicious. The guard becomes excellent at the bank.

Now send the same guard to a **hospital**. People run all the time (emergencies). People carry
large bags (visitors). The guard raises alarms at innocent people and misses real problems,
because what was unusual at the bank is normal at the hospital.

Intrusion detectors have the same problem. They are tested in the "bank" they were trained in,
so the published 99% says nothing about the "hospital".

## 4. What we measured first

We trained 13 different kinds of model on one dataset and tested them on another.

| Tested on | Score (ROC AUC) |
|---|---|
| The same dataset it was trained on | about 0.995 |
| A different dataset | 0.42 to 0.49 |

How to read the score: **1.0 is perfect, 0.5 is a coin toss.** So on a new network every model
is slightly worse than tossing a coin. It did not matter which model we used, and six standard
"repair" techniques (called alignment and domain adaptation) did not fix it either. The best of
them averaged 0.60.

## 5. Why it fails

We looked inside the data and found three reasons.

**The same clue points in opposite directions.** Take "this flow got no reply". In one dataset
that is a sign of an attack. In another dataset it is a sign of *normal* traffic. 11 of our 30
features flip like this. A rule learned in one place is the wrong rule in the other, which is why
scores drop *below* a coin toss.

**Normal traffic is different on each network.** A program can tell which dataset a normal flow
came from with 100% accuracy. The "bank" and the "hospital" simply do not look alike.

**Even the same kind of attack looks different.** A "denial of service" attack made with one
tool in one lab leaves different traces from one made with another tool in another lab. A
detector trained on the first scored 0.095 on the second.

The lesson: **"what an attack looks like" cannot be carried from one network to another. But
"what is unusual here" can be worked out on any network.**

## 6. The mistake in our mid-semester result

At mid-semester we used a genetic algorithm to choose which features to use, and reported that
it improved results on new datasets.

The mistake: the algorithm was allowed to check its choices against the same test data we then
reported. That is like a student who picks answers *after* looking at the answer key and then
reports the marks. The marks are real, but they prove nothing.

We redid it properly. There were only 4,095 possible feature combinations, so we tested every
one. When the choice is made without looking at the test dataset, the improvement disappears.
We say this openly in the report: **the mid-semester claim is withdrawn.** Finding and
correcting our own error is a strength, not a weakness. Say it confidently.

## 7. Our idea: BRACE

Go back to the guard. Instead of training the guard at the bank, do this at the hospital:

1. Let the guard watch the hospital on a **quiet, normal day**.
2. From then on, the guard flags whatever does not fit what was seen on that day.

The guard never needs to be shown a criminal. The guard only needs to know what normal looks
like *in this building*.

That is BRACE. It needs two things from the new network, and both are things every network
operator already has:

- **A clean sample:** traffic from a period believed to be attack-free (say, 6,000 flows).
- **The live traffic:** unmarked, mostly normal, with some attacks hidden in it.

It needs **no labelled attacks** and **no other dataset**.

![The BRACE pipeline.](figures/v2_pipeline.png){width=92%}

### The five steps, with an example

A college wants a detector. It gives us last Sunday's traffic (quiet day) and this week's live
traffic.

**Step 1. Use the network's own scale.** Each number is rewritten as "how does this compare with
Sunday?". A flow of 5 MB may be huge for a small college and ordinary for a data centre, so the
scale has to come from the network itself.

**Step 2. Score A: how far from normal?** For each live flow, find the five most similar Sunday
flows and measure the distance. Far from everything seen on Sunday means suspicious.

**Step 3. Choose the features with a metaheuristic.** Not all 30 features help. Golden jackal
optimisation (published 2022), a search method inspired by how jackal pairs hunt,
algorithm tries different combinations and keeps the best. The clever part is how it knows
which is "best" without labels (Section 8).

**Step 4. Score B: what is in this week that was not in Sunday?** Train a program to tell
"Sunday flow" from "this-week flow". Both are mostly normal traffic, so the only consistent
difference it can find is the attacks hiding in this week. This catches things Score A misses.
A port scan, for example, is thousands of tiny ordinary-looking flows: each one looks normal,
but there are suddenly far too many of them.

**Step 5. Combine and set the alarm level.** The two scores are combined. The alarm level is set
so that a chosen share of normal traffic, say 1%, raises an alarm. The operator decides that
number in advance.

## 8. How can a search algorithm choose features without labels?

This is the main new idea, so understand it well.

Set the alarm level using Sunday's traffic, so that 5% of normal flows would alarm. Now count
how many of this week's flows alarm.

Suppose this week has 30,000 flows and 600 of them (2%) are attacks, though we do not know
which.

| | Attacks caught | Alarms from attacks | Alarms from normal flows | Total alarms |
|---|---|---|---|---|
| Feature set A | 50% | 300 | 1,470 | **1,770** |
| Feature set B | 80% | 480 | 1,470 | **1,950** |

The alarms from normal flows are the same for both (5% of 29,400), because we fixed that. So
**the feature set with more total alarms is the one catching more attacks.** We can count total
alarms without knowing which flows are attacks. The search algorithm simply looks for the
feature set with the most alarms.

As a formula: **alarm rate = π × (detection rate) + (1 − π) × α**, where π is the unknown share
of attacks and α is the false-alarm setting. Only the detection rate changes between feature
sets.

## 9. How well it works

![What works on each network. Grey: best result from carrying a model over. Blue: BRACE. Orange: a model given all the answers. Green, yellow and violet are the individual parts of BRACE.](figures/v2_main_result.png){width=92%}

**Table: quality on a network the method has never seen (ROC AUC; 1.0 is perfect).**

| | CIC-IDS-2017 | UNSW-NB15 | TON_IoT | CSE-CIC-IDS2018 |
|---|---|---|---|---|
| Ordinary model brought from another network | about 0.47 | about 0.47 | about 0.47 | – |
| Best transfer result anyone could pick with hindsight | 0.870 | 0.721 | 0.846 | – |
| **BRACE, no attack labels** | **0.979** | **0.972** | **0.998** | **0.969** |
| Model that was given all the answers (the ceiling) | 0.998 | 0.985 | 1.000 | 0.981 |

BRACE is within 0.02 of the ceiling everywhere. The fourth dataset was locked away until the
method was final, then tried once.

**In everyday terms (at a 1% false-alarm setting):**

| | CIC-IDS-2017 | UNSW-NB15 | TON_IoT |
|---|---|---|---|
| Recall: of 100 attacks, how many are flagged | 81 | 79 | 96 |
| Precision: of 100 alarms, how many are real | 94 | 99 | 100 |

**What the search algorithm adds.** For Score A alone, attacks caught at 1% false alarms rise
from 30 / 49 / 67 to 57 / 70 / 81 out of 100. We compared fourteen search methods, from the
genetic algorithm (1975) to RIME (2023). All beat random guessing. Golden jackal optimisation
(2022) came third and ahead of the genetic algorithm, so BRACE now uses it. Swapping one for the
other does not change BRACE's results, which shows the idea does not depend on one algorithm.
Newer is not automatically better: four other recent algorithms came lower.

**Naming the attack type.** BRACE says "attack" or "normal". To say *which* attack, a human
labels about 120 alarms, and then 92 / 72 / 89 out of 100 detected attacks get the right name.
Common attacks are named well; rare ones are missed.

**Do models trained elsewhere help at all?** No. Alone they score 0.65 to 0.71, added to BRACE
they change nothing, and they name almost no attack types correctly (0 to 9 out of 100).

## 10. How to read the numbers

- **ROC AUC.** Pick one attack and one normal flow at random. AUC is the chance the detector
  gives the attack the higher score. 0.5 = coin toss, 1.0 = always right. We use it because it
  is not fooled by how many attacks a dataset contains.
- **Why not "accuracy"?** If 80% of traffic is normal, a detector that says "normal" every time
  is 80% accurate and useless. Our mid-semester accuracy (0.508) was below that kind of
  do-nothing score.
- **False-alarm rate.** Of all normal flows, the share wrongly flagged. We set it in advance.
- **Recall (detection rate).** Of all attacks, the share caught.
- **Precision.** Of all alarms, the share that are real attacks.
- **Seeds.** We repeat each experiment with different random splits (5 times) and report the
  average, so a result is not luck.

## 11. What is new, and what is not

**New (say "to our knowledge"):**

1. Choosing features with a metaheuristic (golden jackal optimisation) **on the new network, without labels**, using the
   alarm-counting idea of Section 8. Every earlier paper we found needs labels and works inside
   one dataset.
2. Putting the pieces together (distance score, stream classifier, calibrated combination,
   label-free selection) for the problem of detecting attacks on an unseen network.
3. A clear finding backed by three separate experiments: **nothing learned on other datasets
   helped**, neither for detecting nor for naming attacks.

**Not ours (we cite them):** the mathematical ideas behind Step 4 (2010) and Step 5 (2023) come
from statistics papers. Naming attack types from a few labels is existing practice.

**Closest related work:** a project called RIFT also anchors on normal traffic but still carries
a trained model over, and its authors report that this does not fix the problem. That supports
our conclusion.

## 12. Where it does not work

Say these yourself before the panel asks.

- **Normal traffic changes from day to day.** If the clean sample is from a different day than
  the traffic being watched, false alarms rise from the 1% we asked for to about 8–20%. We tried using
  two clean days; it did not fix it. This is the main open problem.
- **It needs a clean sample.** We did not test what happens if attacks are hiding in it.
- **Very few attacks.** If the live traffic contains fewer than about 150 attacks, Score A alone
  is slightly better than the combination.
- **Some attacks are missed.** Web attacks (7 of 100 caught) and botnet traffic (34 of 100) on
  CIC-IDS-2017 look like ordinary web browsing.
- **The search algorithm is not the hero.** It clearly helps Score A, but inside the final
  combination it adds very little. The big gain comes from judging traffic against the
  network's own normal behaviour.

## 13. "Isn't this just retraining on the new data?"

No, and this is the most likely tough question.

- **Retraining** means taking the new network's traffic *with every flow marked attack or
  normal* and training on it. Anyone can do that and get 0.99. It is useless in practice
  because nobody has those marks for their own network.
- **BRACE uses zero attack marks.** It only needs a quiet period and the live traffic.
- The fair comparison is BRACE (0.979 / 0.972 / 0.998) against the model given all the marks
  (0.998 / 0.985 / 1.000).
- What moves from network to network is the **recipe**, not a trained model. The same code and
  settings, untouched, gave 0.969 on the fourth dataset.

## 14. Why we did it this way

- The project title asks us to evaluate generalisation across datasets and to improve it using
  metaheuristic optimisation. The evaluation showed that the usual route (carry a model over,
  choose features for transfer) cannot work on these datasets, because the features change
  meaning.
- So we kept the goal (a detector that works on an unseen network) and changed the route.
- We kept the metaheuristic part, and gave it a job it can do honestly: choosing features on the
  new network with a fitness that needs no labels.

## 15. Presenting it: a 10-minute plan

The deck has 23 main slides and 3 backup slides, with speaker notes under every slide. Three
people, roughly three and a half minutes each.

| Part | Slides | Speaker | The one thing to get across |
|---|---|---|---|
| Problem and evaluation | 1–5 | first | 0.995 on its own dataset, 0.47 on another, whatever the model |
| Diagnosis and audit | 6–8 | first | features flip meaning; our mid-semester gain was a selection effect |
| The method | 9–11 | second | do not move the model, move the procedure; the label-free fitness |
| Main results | 12–15 | second | within 0.02 of the ceiling with zero attack labels |
| Metaheuristics, pre-trained models, attack types | 16–18 | third | 14 optimisers, golden jackal chosen; pre-trained models add nothing; ~100 labels to name types |
| Validation, limits, novelty, conclusion | 19–22 | third | holds on a held-out dataset; drift is the open problem |

If you are short of time, skip slides 13, 17 and 18 and mention them in one sentence.

**Opening line you can use:** "Intrusion detectors report 99% accuracy, but on a network they
were not trained on they do no better than a coin toss. We show why, and we show a way to detect
attacks on a new network without any labelled attacks."

**Closing line:** "We do not transfer a model; we transfer a procedure. With no attack labels it
comes within 0.02 of a detector that was given all of them."

## 16. Words to use and words to avoid

| Say | Do not say |
|---|---|
| "to our knowledge, this combination is new" | "nobody has ever done this" |
| "detects attacks on an unseen network without attack labels" | "solves cross-dataset generalisation" |
| "the metaheuristic improves the distance score" | "the metaheuristic gives the improvement" |
| "we found and corrected an error in our mid-semester evaluation" | "the mid-semester result was fine" |
| "about a hundred labels to name the attack type" | "it identifies attack types automatically" |

For detailed questions and answers, see `11_final_viva_notes.pdf` (21 questions).

## 17. Glossary

| Term | Meaning |
|---|---|
| IDS / NIDS | (Network) intrusion detection system |
| Cross-dataset | Train on one dataset, test on another |
| Benign | Normal, harmless traffic |
| Calibration sample / clean sample | Traffic from a period believed to be attack-free |
| Unlabelled stream / live traffic | Current traffic with no marks on it |
| kNN | "k nearest neighbours": compare a flow with the most similar known flows |
| Metaheuristic | A search method inspired by nature (genetic algorithm, grey wolf, golden jackal) |
| Fitness | The score a metaheuristic tries to maximise |
| Domain adaptation | Techniques that try to make two datasets look alike before transferring a model |
| Drift | Normal behaviour changing over time |
| Ablation | Removing one part of a method to see how much it contributed |
