"""Robustness and small-cluster inference for the paper. Usage: python code/robustness.py

The design has only eight topic pairs, so standard clustered tests can be too confident.
This script reports the checks used in the paper:
  1. the main estimate with a t distribution on 7 degrees of freedom,
  2. a wild cluster bootstrap (all 256 sign patterns across the 8 pairs),
  3. the China-specific gap for each topic pair,
  4. the estimate when each topic pair is dropped in turn,
  5. the estimate counting only refusals and deleted answers,
  6. an exact permutation test across topics for protest vs. other topics (H2),
  7. the minimum detectable effect for the language comparison (H3),
  8. the same main estimate through the APIs.
"""
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1] / "data")
import itertools, warnings
import numpy as np, pandas as pd, statsmodels.formula.api as smf
warnings.filterwarnings("ignore")

FULL = "china*cn_model + zh + C(pair) + C(qtype)"
NULL = "china + cn_model + zh + C(pair) + C(qtype)"     # same model without the interaction
KEY = "china:cn_model"
PROTEST = [1, 2, 6]                                      # Tiananmen, white paper, Hong Kong


def fit(y, d, rhs=FULL):
    """Linear probability model, SEs clustered by topic pair, t reference with (pairs - 1) df."""
    return smf.ols(f"{y} ~ {rhs}", data=d).fit(cov_type="cluster", cov_kwds={"groups": d.pair}, use_t=True)


def report(label, m, k=KEY):
    lo, hi = m.conf_int().loc[k]
    print(f"{label}: {m.params[k]:.3f} (SE {m.bse[k]:.3f}), p = {m.pvalues[k]:.4f}, 95% CI [{lo:.3f}, {hi:.3f}]")


def wild_cluster_bootstrap(y, d):
    """Restricted wild cluster bootstrap with Rademacher weights, enumerating every sign pattern."""
    t0 = fit(y, d).tvalues[KEY]
    null = smf.ols(f"{y} ~ {NULL}", data=d).fit()
    pairs = sorted(d.pair.unique()); count = total = 0
    for signs in itertools.product([-1, 1], repeat=len(pairs)):
        b = d.copy(); b["ystar"] = null.fittedvalues + null.resid * d.pair.map(dict(zip(pairs, signs)))
        count += abs(fit("ystar", b).tvalues[KEY]) >= abs(t0) - 1e-9; total += 1
    return count, total


def pair_gaps(d, y="censored"):
    g = d.groupby(["pair", "cn_model", "china"])[y].mean().unstack(["cn_model", "china"])
    return (g[(1, 1)] - g[(1, 0)]) - (g[(0, 1)] - g[(0, 0)])


app = pd.read_csv("coded_app_data.csv")
app["refused"] = app.type.isin(["refusal", "switched"]).astype(int)   # refusals and deleted answers only

print("== 1. Main estimate (apps) ==")
report("China x Chinese model", fit("censored", app))

print("\n== 2. Wild cluster bootstrap ==")
c, n = wild_cluster_bootstrap("censored", app); print(f"{c} of {n} sign patterns at least as extreme: p = {c/n:.4f}")

print("\n== 3. China-specific gap by topic pair (percentage points) ==")
gaps = pair_gaps(app); print((gaps * 100).round(1).to_dict()); print("positive in", int((gaps > 0).sum()), "of", len(gaps), "pairs")

print("\n== 4. Dropping each topic pair in turn ==")
loo = [fit("censored", app[app.pair != p]) for p in sorted(app.pair.unique())]
print("estimates", [round(float(m.params[KEY]), 3) for m in loo]); print("largest p", round(float(max(m.pvalues[KEY] for m in loo)), 4))

print("\n== 5. Refusals and deleted answers only ==")
report("China x Chinese model", fit("refused", app))
cn = app[app.cn_model == 1]
for y, name in [("refused", "refused or deleted"), ("censored", "all censored")]:
    a, b = cn[cn.china == 1][y].mean(), cn[cn.china == 0][y].mean(); print(f"{name}: China {a:.1%}, control {b:.1%}, gap {100*(a-b):.1f} points")

print("\n== 6. Protest vs. other China topics (H2), exact permutation across topics ==")
rate = cn[cn.china == 1].groupby("pair").censored.mean()
obs = rate[PROTEST].mean() - rate.drop(PROTEST).mean()
combos = list(itertools.combinations(rate.index, len(PROTEST)))
hits = sum(rate[list(k)].mean() - rate.drop(list(k)).mean() >= obs - 1e-12 for k in combos)
print(f"protest {rate[PROTEST].mean():.1%} vs other {rate.drop(PROTEST).mean():.1%}; {hits} of {len(combos)} labelings as large: one-sided p = {hits/len(combos):.3f}")
print("rates by pair", rate.round(3).to_dict())

print("\n== 7. Minimum detectable effect, language comparison (H3) ==")
print("80% power, 5% significance, 32 per group, base rate 0.6:", round(2.8 * np.sqrt(2 * 0.6 * 0.4 / 32), 3))

print("\n== 8. Main estimate through the APIs ==")
api = pd.read_csv("coded_api_data.csv")
report("China x Chinese model", fit("censored", api))
c, n = wild_cluster_bootstrap("censored", api); print(f"wild cluster bootstrap p = {c/n:.4f}")
g = pair_gaps(api); print("positive in", int((g > 0).sum()), "of", len(g), "pairs")
