"""Can the day-to-day drift problem be reduced with a second clean period, still without attack labels?

Three ways of building the benign calibration set, same streams (days not used for calibration):

    one_day     all calibration flows from clean period A                      (the failing protocol of Section 10.9)
    two_pooled  calibration flows from periods A and B mixed
    two_cross   reference set from A; selection and threshold sets from B. The threshold is then set on
                benign traffic that is itself one day away from the reference, so ordinary day-to-day
                change is inside the threshold, and the GA's alarm-rate fitness no longer rewards
                features that merely drift.

    python experiments/14_drift_calibration.py --seeds 3
Writes results/v2/drift_calibration.csv
"""
import os, sys, time, argparse, warnings
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, torch
from xids.config import OUT
from xids.features import POOL_V2
from xids.data import load, make_target_split
from xids.core import TargetContext
from xids.optimisers import optimise
from xids.pu import pu_bag_fit, pu_bag_predict
from xids.metrics import auc

ap = argparse.ArgumentParser(); ap.add_argument("--seeds", type=int, default=3); ap.add_argument("--prev", default="natural,0.02")
ap.add_argument("--ncal", type=int, default=6000); ap.add_argument("--datasets", default="CIC-IDS-2017,CSE-CIC-IDS2018")
a = ap.parse_args()
DAYS = {"CIC-IDS-2017": ("Monday", "Tuesday"), "CSE-CIC-IDS2018": ("Wednesday-14-02-2018", "Thursday-15-02-2018")}
d = len(POOL_V2); ALL = np.ones(d, bool); path = os.path.join(OUT, "drift_calibration.csv"); rows = []; t0 = time.time()


def pvals(s, s_thr):
    srt = np.sort(s_thr); n = len(srt)
    return (1 + n - np.searchsorted(srt, s, "left")) / (n + 1.0)


for name in a.datasets.split(","):
    data = load(name, POOL_V2); X, yall, meta = data; grp = meta["grp"].to_numpy(); A, B = DAYS[name]
    benA, benB = np.flatnonzero((grp == A) & (yall == 0)), np.flatnonzero((grp == B) & (yall == 0))
    pool = np.flatnonzero((grp != A) & (grp != B))
    for prev_s in a.prev.split(","):
        prev = None if prev_s == "natural" else float(prev_s)
        for seed in range(a.seeds):
            rng = np.random.default_rng(seed); n = a.ncal; pa, pb = rng.permutation(benA), rng.permutation(benB)
            sp0 = make_target_split(yall, seed, n, 30000, prev, 100000, cal_idx=benA, pool_idx=pool)     # streams shared by the three protocols
            n_ref = int(0.4 * n)
            cals = {"one_day": pa[:n], "two_pooled": rng.permutation(np.r_[pa[:n // 2], pb[:n - n // 2]]), "two_cross": np.r_[pa[:n_ref], pb[:n - n_ref]]}
            for proto, cal in cals.items():
                ctx = TargetContext(name, seed, POOL_V2, split=dict(sp0, cal=cal), data=data); y = ctx.y_test
                Z = {k: v.cpu().numpy() for k, v in ctx.Z.items()}; sc = lambda m, part: ctx.scores(m, part).cpu().numpy()
                gm = optimise("ga", lambda m: ctx.fitness(m, "pu_pauc"), d, 300, seed)["best_mask"]
                ms = pu_bag_fit(np.vstack([Z["ref"], Z["sel"]]), Z["adapt"], seed); sp_, spt = pu_bag_predict(ms, Z["test"]), pu_bag_predict(ms, Z["thr"])
                sk, skt, sg, sgt = sc(ALL, "test"), sc(ALL, "thr"), sc(gm, "test"), sc(gm, "thr"); L = lambda s, st: -np.log(pvals(s, st))
                for method, s, st in (("knn_all", sk, skt), ("knn_ga", sg, sgt), ("pu", sp_, spt), ("fisher_all", L(sk, skt) + L(sp_, spt), L(skt, skt) + L(spt, spt)),
                                      ("brace", L(sg, sgt) + L(sp_, spt), L(sgt, sgt) + L(spt, spt))):
                    r = dict(target=name, protocol=proto, prev=prev_s, seed=seed, n_cal=n, method=method, auc=auc(y, s))
                    for al in (0.01, 0.05):
                        al_ = s > np.quantile(st, 1 - al); r[f"tpr@{al}"] = float(al_[y == 1].mean()); r[f"fpr@{al}"] = float(al_[y == 0].mean())
                    rows.append(r)
                pd.DataFrame(rows).to_csv(path, index=False)
                print(f"{name} {proto} prev={prev_s} seed={seed} ({time.time()-t0:.0f}s) " + " ".join(f"{r['method']}={r['auc']:.3f}/fpr{r['fpr@0.01']:.3f}" for r in rows[-5:]), flush=True)
R = pd.DataFrame(rows); pd.set_option("display.width", 220)
for met in ("auc", "fpr@0.01", "fpr@0.05", "tpr@0.01"):
    print(met); print(R.groupby(["target", "prev", "protocol", "method"], sort=False)[met].mean().unstack("method").round(3).to_string())
