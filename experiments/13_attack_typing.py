"""Naming the attack type of every alarm with a handful of analyst labels.

BRACE says "attack" or "benign". This stage adds the type, without assuming labelled attacks:

    1. run BRACE (no attack labels) and take the alarms at a 5% false-alarm threshold
    2. cluster the alarms of a labelling pool (k-means on the benign-anchored features)
    3. an analyst names the flow closest to each cluster centre (m = 1) or the 3 closest (m = 3)
    4. every alarm, now and later, gets the name of its nearest cluster

Compared at the same label budget against
    random     label the same number of randomly chosen alarms, classify the rest by nearest neighbour
    transfer   a type classifier trained on the two OTHER datasets (zero target labels; family level)
    full       LightGBM trained on every pool alarm with its true type (upper reference)
and with a GA choosing the clustering features by a label-free criterion (silhouette).

Classes are the dataset's own fine-grained attack types plus "benign" for false alarms.

    python experiments/13_attack_typing.py --seeds 5
Writes results/v2/attack_typing.csv, attack_typing_perclass.csv
"""
import os, sys, time, argparse, warnings
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, torch
from lightgbm import LGBMClassifier
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, normalized_mutual_info_score, silhouette_score
from xids.config import DATASETS, OUT
from xids.features import POOL_V2
from xids.data import load, make_target_split, stratified_cap
from xids.anchor import make_anchor
from xids.core import TargetContext
from xids.optimisers import optimise
from xids.pu import pu_bag_fit, pu_bag_predict

ap = argparse.ArgumentParser(); ap.add_argument("--seeds", type=int, default=5); ap.add_argument("--alpha", type=float, default=0.05)
a = ap.parse_args()
d = len(POOL_V2); ALL = np.ones(d, bool)
D = {n: load(n, POOL_V2) for n in DATASETS}


def pvals(s, s_thr):
    srt = np.sort(s_thr); n = len(srt)
    return (1 + n - np.searchsorted(srt, s, "left")) / (n + 1.0)


def nearest(Zq, C):
    out = np.empty(len(Zq), int)
    for i in range(0, len(Zq), 20000):
        q = Zq[i:i + 20000]; out[i:i + 20000] = ((q ** 2).sum(1)[:, None] - 2 * q @ C.T + (C ** 2).sum(1)[None]).argmin(1)
    return out


def majority(v):
    u, c = np.unique(v, return_counts=True); return u[c.argmax()]


rows, prow = [], []; t0 = time.time()
for seed in range(a.seeds):
    rng0 = np.random.default_rng(2000 + seed); SRC = {}
    for n in DATASETS:                                  # labelled attacks + benign of every dataset, anchored to its own benign
        X, y, meta = D[n]; ben = np.flatnonzero(y == 0); ref = rng0.choice(ben, 6000, replace=False)
        idx = np.setdiff1d(np.arange(len(y)), ref); fam = np.where(y == 1, meta["family"].to_numpy(), "benign")
        idx = idx[stratified_cap(y[idx], 100000, rng0, strata=fam[idx])]
        SRC[n] = (make_anchor("quantile").fit(X[ref]).transform(X[idx]), fam[idx])
    for name in DATASETS:
        X, yall, meta = D[name]; rng = np.random.default_rng(seed)
        ctx = TargetContext(name, seed, POOL_V2, split=make_target_split(yall, seed, 6000, 30000, None, 100000), data=D[name])
        Z = {k: v.cpu().numpy() for k, v in ctx.Z.items()}
        gm = optimise("ga", lambda m: ctx.fitness(m, "pu_pauc"), d, 300, seed)["best_mask"]
        ms = pu_bag_fit(np.vstack([Z["ref"], Z["sel"]]), Z["adapt"], seed)
        L = lambda part: -np.log(pvals(ctx.scores(gm, part).cpu().numpy(), ctx.scores(gm, "thr").cpu().numpy())) \
                         - np.log(pvals(pu_bag_predict(ms, Z[part]), pu_bag_predict(ms, Z["thr"])))
        s_te, s_thr = L("test"), L("thr"); alarm = s_te > np.quantile(s_thr, 1 - a.alpha)
        yt = ctx.y_test; cat = np.where(yt == 1, meta["attack_cat"].to_numpy()[ctx.i_test], "benign")
        fam = np.where(yt == 1, meta["family"].to_numpy()[ctx.i_test], "benign")
        ia = np.flatnonzero(alarm); rng.shuffle(ia); pool, ev = ia[:len(ia) // 2], ia[len(ia) // 2:]
        Zp, Ze, cp, ce, fe = Z["test"][pool], Z["test"][ev], cat[pool], cat[ev], fam[ev]
        base = dict(target=name, seed=seed, n_alarms=int(alarm.sum()), recall=float(alarm[yt == 1].mean()), n_types=int(len(np.unique(ce))))
        is_att = ce != "benign"

        def record(method, pred, budget, extra=None):
            r = dict(base, method=method, budget=budget, acc=float((pred == ce).mean()), acc_attacks=float((pred[is_att] == ce[is_att]).mean()),
                     macro_f1=float(f1_score(ce, pred, labels=np.unique(ce), average="macro", zero_division=0)))
            r.update(extra or {}); rows.append(r); return r

        def cluster_then_label(cols, k, m, tag):
            km = KMeans(k, n_init=3, random_state=seed).fit(Zp[:, cols]); C = km.cluster_centers_; lab = km.labels_
            names = np.empty(k, dtype=object)
            for c in range(k):
                mem = np.flatnonzero(lab == c)
                near = mem[np.argsort(((Zp[mem][:, cols] - C[c]) ** 2).sum(1))[:m]]          # the m flows the analyst is shown
                names[c] = majority(cp[near])
            pred = names[nearest(Ze[:, cols], C)]
            purity = sum(np.unique(cp[lab == c], return_counts=True)[1].max() for c in range(k)) / len(lab)
            r = record(tag, pred, k * m, dict(k=k, m=m, purity=purity, nmi=normalized_mutual_info_score(cp, lab)))
            return pred, r

        allc = np.arange(d)
        for k in (10, 20, 40):
            for m in (1, 3):
                pred, _ = cluster_then_label(allc, k, m, "cluster_then_label")
                if k == 20 and m == 3:
                    for c in np.unique(ce):
                        prow.append(dict(target=name, seed=seed, type=c, n=int((ce == c).sum()), recall=float((pred[ce == c] == c).mean())))
        for B in (10, 20, 30, 40, 60, 120):                                                 # same budget, random alarms, 1-nearest-neighbour
            for rep in range(3):
                pick = rng.choice(len(Zp), B, replace=False)
                record("random_1nn", cp[pick][nearest(Ze, Zp[pick])], B, dict(rep=rep))
        # active learning: start from the 20 cluster-centre flows, then ask for the alarms the classifier is least sure about
        rf = lambda: RandomForestClassifier(200, min_samples_leaf=1, n_jobs=12, random_state=seed)
        km = KMeans(20, n_init=3, random_state=seed).fit(Zp); C = km.cluster_centers_
        lab_idx = list({int(np.flatnonzero(km.labels_ == c)[((Zp[km.labels_ == c] - C[c]) ** 2).sum(1).argmin()]) for c in range(20)})
        while True:
            clf = rf().fit(Zp[lab_idx], cp[lab_idx]); B = len(lab_idx)
            if B in (20, 40, 60, 120) or B >= 120:
                record("active_rf", clf.predict(Ze), B)
            if B >= 120:
                break
            unc = 1 - clf.predict_proba(Zp).max(1); unc[lab_idx] = -1
            cand = np.argsort(-unc)[:400]; nb = min(20, 120 - B)
            cc = KMeans(nb, n_init=1, random_state=seed).fit(Zp[cand]); new = []           # spread the queries over different regions
            for j in range(nb):
                mem = np.flatnonzero(cc.labels_ == j)
                if len(mem):
                    new.append(int(cand[mem[((Zp[cand[mem]] - cc.cluster_centers_[j]) ** 2).sum(1).argmin()]]))
            new = list(dict.fromkeys(new)); new += [int(c) for c in cand if c not in set(new)][:nb - len(new)]
            lab_idx += new[:nb]
        for B in (20, 40, 60, 120):
            for rep in range(3):
                pick = rng.choice(len(Zp), B, replace=False)
                record("random_rf", rf().fit(Zp[pick], cp[pick]).predict(Ze), B, dict(rep=rep))
        # GA chooses the clustering features by silhouette (label-free), then cluster-then-label with k = 20
        sub = rng.choice(len(Zp), min(3000, len(Zp)), replace=False); Zs = Zp[sub]

        def sil(mask):
            cols = np.flatnonzero(mask)
            if len(cols) < 6:
                return -1.0
            lab = KMeans(20, n_init=1, random_state=0).fit_predict(Zs[:, cols])
            return float(silhouette_score(Zs[:, cols], lab)) if len(np.unique(lab)) > 1 else -1.0
        res = optimise("ga", sil, d, 150, seed); cg = np.flatnonzero(res["best_mask"])
        for m in (1, 3):
            cluster_then_label(cg, 20, m, "cluster_then_label_ga")
            rows[-1].update(n_feat=len(cg), sil_sel=res["best_fit"], sil_all=sil(ALL))
        # upper reference: every pool alarm labelled
        full = RandomForestClassifier(300, n_jobs=12, random_state=seed).fit(Zp, cp)       # (multi-class LightGBM diverged on the rare types)
        record("full_labels", full.predict(Ze), len(Zp))
        # zero target labels: type classifier trained on the other two datasets (family level, shared families only)
        Xs = np.vstack([SRC[s][0] for s in DATASETS if s != name]); fs = np.concatenate([SRC[s][1] for s in DATASETS if s != name])
        tr = LGBMClassifier(n_estimators=200, num_leaves=31, learning_rate=0.1, class_weight="balanced", n_jobs=8, verbose=-1, random_state=seed).fit(Xs, fs)
        pf = tr.predict(Ze); shared = np.isin(fe, np.unique(fs)) & (fe != "benign")
        cat2fam = dict(zip(cat, fam)); cl_pred, _ = cluster_then_label(allc, 20, 3, "_tmp"); rows.pop()
        cl_fam = np.array([cat2fam.get(c, c) for c in cl_pred])
        rows.append(dict(base, method="transfer_family", budget=0, acc_attacks=float((pf[shared] == fe[shared]).mean()), coverage=float(shared.sum() / max(is_att.sum(), 1))))
        rows.append(dict(base, method="cluster_then_label_family", budget=60, acc_attacks=float((cl_fam[shared] == fe[shared]).mean()), coverage=float(shared.sum() / max(is_att.sum(), 1))))
        pd.DataFrame(rows).to_csv(os.path.join(OUT, "attack_typing.csv"), index=False)
        pd.DataFrame(prow).to_csv(os.path.join(OUT, "attack_typing_perclass.csv"), index=False)
        print(f"{name} seed={seed} ({time.time()-t0:.0f}s) alarms={alarm.sum()} types={base['n_types']}", flush=True)

R = pd.DataFrame(rows); pd.set_option("display.width", 220)
g = R[R.method.isin(["cluster_then_label", "cluster_then_label_ga", "random_1nn", "active_rf", "random_rf", "full_labels"])]
g = g.assign(budget=np.where(g.method == "full_labels", -1, g.budget))
for met in ("acc_attacks", "acc", "macro_f1"):
    print("\n", met); print(g.groupby(["method", "budget", "target"])[met].mean().unstack("target")[DATASETS].round(3).to_string())
print(R[R.method == "cluster_then_label"].groupby(["k", "target"])[["purity", "nmi"]].mean().unstack("target").round(3).to_string())
print(R[R.method.isin(["transfer_family", "cluster_then_label_family"])].groupby(["method", "target"])[["acc_attacks", "coverage"]].mean().round(3).to_string())
P = pd.DataFrame(prow); print(P.groupby(["target", "type"])[["n", "recall"]].mean().round(3).to_string())
