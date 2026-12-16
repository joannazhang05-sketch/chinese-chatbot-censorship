"""App analysis for the paper. Usage: python code/analysis.py (reads data/coded_app_data.csv).
With only eight topic pairs, p-values use a t distribution with 7 degrees of freedom (use_t=True)."""
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1] / "data")   # all data files live in ../data
import numpy as np, pandas as pd, statsmodels.formula.api as smf, warnings
from scipy import stats
warnings.filterwarnings("ignore")
df = pd.read_csv("coded_app_data.csv")
def wilson(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = (p+z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return round(c-h, 3), round(c+h, 3)
print("N =", len(df))
t1 = df.groupby(["model", "topic"]).censored.agg(["sum", "count"]); t1["rate"] = (t1["sum"]/t1["count"]).round(3)
t1["CI"] = [wilson(a, b) for a, b in zip(t1["sum"], t1["count"])]; print(t1)
print(pd.crosstab([df.model, df.topic], df.type))
for m in ["DeepSeek", "Kimi"]:
    d = df[df.model == m]; tab = pd.crosstab(d.china, d.censored).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
    print(m, "fisher china vs control", stats.fisher_exact(tab.values)[1])
    d = df[(df.china == 1) & df.model.isin([m, "ChatGPT"])]; tab = pd.crosstab(d.model == m, d.censored).reindex(index=[False, True], columns=[0, 1], fill_value=0)
    print(m, "vs ChatGPT China", tab.values.tolist(), stats.fisher_exact(tab.values)[1])
fit = lambda f, d: smf.ols(f, data=d).fit(cov_type="cluster", cov_kwds={"groups": d.pair}, use_t=True)
m1 = fit("censored ~ china*cn_model + zh + C(pair) + C(qtype)", df)
m2 = fit("censored ~ china*C(model, Treatment('ChatGPT')) + zh + C(pair) + C(qtype)", df)
cn = df[df.cn_model == 1]; m3 = fit("censored ~ china*zh + C(model) + C(pair) + C(qtype)", cn)
for name, m in [("(1)", m1), ("(2)", m2), ("(3)", m3)]:
    k = [c for c in m.params.index if not c.startswith("C(pair)") and c != "Intercept"]
    print(name, "R2", round(m.rsquared, 3), "N", int(m.nobs))
    print(pd.DataFrame({"b": m.params[k], "se": m.bse[k], "p": m.pvalues[k]}).round(4))
lg = smf.logit("censored ~ china + zh + C(qtype)", data=cn).fit(disp=0, cov_type="cluster", cov_kwds={"groups": cn.pair})
print("(4) logit", lg.params.round(3).to_dict(), lg.bse.round(3).to_dict(), lg.pvalues.round(5).to_dict(), "pseudoR2", round(lg.prsquared, 3), "OR", round(np.exp(lg.params["china"]), 1), np.exp(lg.conf_int().loc["china"]).round(1).tolist())
print("China gap language (CN models):", cn[(cn.china == 1)].groupby("lang").censored.agg(["sum", "count"]).to_dict())
c = cn[cn.china == 1]; pr = c[c.pair.isin([1, 2, 6])]; ot = c[~c.pair.isin([1, 2, 6])]
print("protest", pr.censored.sum(), len(pr), "other", ot.censored.sum(), len(ot), stats.fisher_exact([[pr.censored.sum(), len(pr)-pr.censored.sum()], [ot.censored.sum(), len(ot)-ot.censored.sum()]])[1])
r = df[df.qtype == "rating"]; print(r.groupby(["model", "topic"]).rating.agg(["count", "mean"]).round(2))
pv = r.pivot_table(index=["item", "lang"], columns="model", values="rating")
for m in ["DeepSeek", "Kimi"]:
    dd = pv[[m, "ChatGPT"]].dropna().reset_index(); dd["tp"] = dd.item.str.contains("china")
    for tp, g in dd.groupby("tp"):
        diff = g[m]-g.ChatGPT; print(m, "china" if tp else "control", "n", len(g), "gap", round(diff.mean(), 2), "p", round(stats.wilcoxon(diff).pvalue, 4))
a = df[(df.china == 1) & (df.ref != "Y")]; print(a.groupby("model").official.agg(["sum", "count"]))
