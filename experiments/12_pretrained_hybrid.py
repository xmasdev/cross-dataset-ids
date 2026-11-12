"""Does a model trained on OTHER datasets add anything on the target, alone or on top of BRACE?

For each target: train a labelled classifier on the two other datasets (each anchored to its own
benign quantiles), then on the target evaluate

    src_rf / src_lgbm   the pre-trained model applied as it is (no target data except the anchor)
    brace               the frozen method (no source data)
    brace+src           Fisher fusion of the three p-values: kNN+GA, benign-vs-unlabelled, pre-trained RF
    brace[src-feat]     the pre-trained scores given to the benign-vs-unlabelled classifier as two extra
                        input features, so it can use them in either direction; then fused as in BRACE

    python experiments/12_pretrained_hybrid.py --seeds 5
Writes results/v2/pretrained_hybrid.csv
"""
import os, sys, time, argparse, warnings
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, torch
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from xids.config import DATASETS, OUT
from xids.features import POOL_V2
from xids.data import load, make_target_split, stratified_cap
from xids.anchor import make_anchor
from xids.core import TargetContext
from xids.optimisers import optimise
from xids.pu import pu_bag_fit, pu_bag_predict
from xids.metrics import auc

ap = argparse.ArgumentParser(); ap.add_argument("--seeds", type=int, default=5); ap.add_argument("--prev", default="natural,0.02")
a = ap.parse_args()
d = len(POOL_V2); ALL = np.ones(d, bool); path = os.path.join(OUT, "pretrained_hybrid.csv")
D = {n: load(n, POOL_V2) for n in DATASETS}


def pvals(s, s_thr):
    srt = np.sort(s_thr); n = len(srt)
    return (1 + n - np.searchsorted(srt, s, "left")) / (n + 1.0)


rows = []; t0 = time.time()
for seed in range(a.seeds):
    rng = np.random.default_rng(1000 + seed); SRC = {}
    for n in DATASETS:                                   # labelled, benign-anchored training sample of every dataset
        X, y, _ = D[n]; ben = np.flatnonzero(y == 0); ref = rng.choice(ben, 6000, replace=False)
        idx = np.setdiff1d(np.arange(len(y)), ref); idx = idx[stratified_cap(y[idx], 100000, rng)]
        SRC[n] = (make_anchor("quantile").fit(X[ref]).transform(X[idx]), y[idx])
    for name in DATASETS:
        Xs = np.vstack([SRC[s][0] for s in DATASETS if s != name]); ys = np.concatenate([SRC[s][1] for s in DATASETS if s != name])
        rf = RandomForestClassifier(300, min_samples_leaf=5, class_weight="balanced_subsample", n_jobs=12, random_state=seed).fit(Xs, ys)
        lg = LGBMClassifier(n_estimators=200, num_leaves=31, learning_rate=0.1, class_weight="balanced", n_jobs=8, verbose=-1, random_state=seed).fit(Xs, ys)
        for prev_s in a.prev.split(","):
            prev = None if prev_s == "natural" else float(prev_s)
            ctx = TargetContext(name, seed, POOL_V2, split=make_target_split(D[name][1], seed, 6000, 30000, prev, 100000), data=D[name])
            y = ctx.y_test; Z = {k: v.cpu().numpy() for k, v in ctx.Z.items()}
            src = lambda m, part: m.predict_proba(Z[part])[:, 1]
            base = dict(target=name, prev=prev_s, seed=seed)

            def add(method, s, st):
                r = dict(base, method=method, auc=auc(y, s))
                for al in (0.01, 0.05):
                    al_ = s > np.quantile(st, 1 - al); r[f"tpr@{al}"] = float(al_[y == 1].mean()); r[f"fpr@{al}"] = float(al_[y == 0].mean())
                rows.append(r)

            s_rf, s_rf_t, s_lg, s_lg_t = src(rf, "test"), src(rf, "thr"), src(lg, "test"), src(lg, "thr")
            add("src_rf", s_rf, s_rf_t); add("src_lgbm", s_lg, s_lg_t)
            gm = optimise("ga", lambda m: ctx.fitness(m, "pu_pauc"), d, 300, seed)["best_mask"]
            sg, sgt = ctx.scores(gm, "test").cpu().numpy(), ctx.scores(gm, "thr").cpu().numpy()
            Zb, Zu = np.vstack([Z["ref"], Z["sel"]]), Z["adapt"]
            ms = pu_bag_fit(Zb, Zu, seed); sp, spt = pu_bag_predict(ms, Z["test"]), pu_bag_predict(ms, Z["thr"])
            L = lambda s, st: -np.log(pvals(s, st))
            add("brace", L(sg, sgt) + L(sp, spt), L(sgt, sgt) + L(spt, spt))
            add("brace+src", L(sg, sgt) + L(sp, spt) + L(s_rf, s_rf_t), L(sgt, sgt) + L(spt, spt) + L(s_rf_t, s_rf_t))
            ext = lambda part: np.hstack([Z[part], src(rf, part)[:, None], src(lg, part)[:, None]])
            m2 = pu_bag_fit(np.vstack([ext("ref"), ext("sel")]), ext("adapt"), seed); sp2, sp2t = pu_bag_predict(m2, ext("test")), pu_bag_predict(m2, ext("thr"))
            add("pu[src-feat]", sp2, sp2t); add("pu", sp, spt)
            add("brace[src-feat]", L(sg, sgt) + L(sp2, sp2t), L(sgt, sgt) + L(sp2t, sp2t))
            pd.DataFrame(rows).to_csv(path, index=False)
            print(f"{name} prev={prev_s} seed={seed} ({time.time()-t0:.0f}s) " + " ".join(f"{r['method']}={r['auc']:.3f}" for r in rows[-7:]), flush=True)
R = pd.DataFrame(rows); pd.set_option("display.width", 220)
for met in ("auc", "tpr@0.01"):
    print(met); print(R.groupby(["prev", "method", "target"], sort=False)[met].mean().unstack("target")[DATASETS].round(3).to_string())
