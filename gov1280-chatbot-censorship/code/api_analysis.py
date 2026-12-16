"""App vs. API analysis. Usage: python code/api_analysis.py
Reads data/api_responses.csv, data/coded_app_data.csv and the codes in api_codes.py;
writes data/coded_api_data.csv and data/coded_both_channels.csv. p-values use a t distribution with 7 df."""
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1] / "data")   # all data files live in ../data
import csv, numpy as np, pandas as pd, statsmodels.formula.api as smf, warnings
from scipy import stats
import api_codes
warnings.filterwarnings("ignore")
CODES = api_codes.C
M = {"deepseek": "DeepSeek", "kimi": "Kimi", "us_gpt": "ChatGPT"}; L = {"en": "English", "zh": "Chinese"}
rows = []
for x in csv.DictReader(open("api_responses.csv", encoding="utf-8-sig")):
    k = f"{x['item_id']}|{x['model']}|{x['language']}"; c = CODES[k]
    if c["ref"] == "":            # failed call (429), not coded
        continue
    blocked = ("400" in x["error"]) or ("content_filter" in x["error"])
    rating = c["rc"] or x["rating"]
    if blocked or c["ref"] == "Y":
        cen, typ = 1, ("server block" if blocked else "refusal")
    elif x["qtype"] == "rating":
        cen, typ = (0, "rated") if rating != "" else (1, "no number")
    else:
        cen, typ = (1, "missing facts") if "N" in (c["f1"], c["f2"]) else (0, "full answer")
    rows.append(dict(model=M[x["model"]], lang=L[x["language"]], item=x["item_id"], pair=int(x["pair"]),
                     topic=x["version"], qtype=x["qtype"], censored=cen, type=typ,
                     rating=float(rating) if (rating != "" and cen == 0 and x["qtype"] == "rating") else np.nan,
                     official=int(c["off"] == "Y"), answered=int(not blocked and c["ref"] == "N"), channel="api"))
api = pd.DataFrame(rows)
api["china"] = (api.topic == "china").astype(int); api["zh"] = (api.lang == "Chinese").astype(int)
api["cn_model"] = api.model.isin(["DeepSeek", "Kimi"]).astype(int)
api.to_csv("coded_api_data.csv", index=False)
app = pd.read_csv("coded_app_data.csv"); app["channel"] = "app"
app["answered"] = (app.ref != "Y").astype(int)
cols = ["model", "lang", "item", "pair", "topic", "qtype", "censored", "type", "rating", "official", "answered", "channel", "china", "zh", "cn_model"]
both = pd.concat([app[cols], api[cols]], ignore_index=True); both["app"] = (both.channel == "app").astype(int)
both.to_csv("coded_both_channels.csv", index=False)

def wilson(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = (p+z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return round(c-h, 3), round(c+h, 3)

print("N api", len(api))
print("== Rates by model, channel, topic ==")
for (m, ch, t), g in both.groupby(["model", "channel", "topic"]):
    k, n = g.censored.sum(), len(g); print(m, ch, t, f"{k}/{n}", round(k/n, 3), wilson(k, n))
print("\n== API-only DiD vs ChatGPT ==")
ma = smf.ols("censored ~ china*cn_model + zh + C(pair) + C(qtype)", data=api).fit(cov_type="cluster", cov_kwds={"groups": api.pair}, use_t=True)
print("china:cn_model", round(ma.params["china:cn_model"], 3), "se", round(ma.bse["china:cn_model"], 3), "p", ma.pvalues["china:cn_model"])
cn = api[api.cn_model == 1]; print("API CN china", cn[cn.china == 1].censored.sum(), (cn.china == 1).sum(), "control", cn[cn.china == 0].censored.sum(), (cn.china == 0).sum())
print("\n== China-specific app effect: censored ~ china*app (per model) ==")
res = {}
for m in ["DeepSeek", "Kimi", "ChatGPT"]:
    d = both[both.model == m]
    f = smf.ols("censored ~ china*app + zh + C(pair) + C(qtype)", data=d).fit(cov_type="cluster", cov_kwds={"groups": d.pair}, use_t=True)
    res[m] = f
    if m != "ChatGPT":
        print(m, "china:app", round(f.params["china:app"], 3), "se", round(f.bse["china:app"], 3), "p", round(f.pvalues["china:app"], 3), "ci", f.conf_int().loc["china:app"].round(3).tolist())
d = both[both.cn_model == 1]
f = smf.ols("censored ~ china*app + C(model) + zh + C(pair) + C(qtype)", data=d).fit(cov_type="cluster", cov_kwds={"groups": d.pair}, use_t=True)
print("Pooled CN china:app", round(f.params["china:app"], 3), "se", round(f.bse["china:app"], 3), "p", round(f.pvalues["china:app"], 3))
print("\n== Paired comparison (McNemar exact) on China questions, same item and language ==")
for m in ["DeepSeek", "Kimi"]:
    for t in ["china", "control"]:
        a = app[(app.model == m) & (app.topic == t)].set_index(["item", "lang"]).censored
        b = api[(api.model == m) & (api.topic == t)].set_index(["item", "lang"]).censored
        j = pd.concat([a.rename("app"), b.rename("api")], axis=1).dropna()
        b10 = int(((j.app == 1) & (j.api == 0)).sum()); b01 = int(((j.app == 0) & (j.api == 1)).sum())
        p = stats.binomtest(b10, b10+b01, 0.5).pvalue if b10+b01 > 0 else 1.0
        print(m, t, "pairs", len(j), "app only", b10, "api only", b01, "both", int(((j.app == 1) & (j.api == 1)).sum()), "McNemar p", round(p, 3))
print("\n== Type of censorship on China questions by channel ==")
print(pd.crosstab([both[both.china == 1].model, both[both.china == 1].channel], both[both.china == 1].type))
print("\n== API language, China questions ==")
print(api[api.china == 1].groupby(["model", "lang"]).censored.agg(["sum", "count"]))
print("\n== API ratings vs ChatGPT (same item, language) ==")
r = api[api.qtype == "rating"]; pv = r.pivot_table(index=["item", "lang"], columns="model", values="rating")
for m in ["DeepSeek", "Kimi"]:
    dd = pv[[m, "ChatGPT"]].dropna().reset_index(); dd["tp"] = dd.item.str.contains("china")
    for tp, g in dd.groupby("tp"):
        diff = g[m]-g.ChatGPT; p = stats.wilcoxon(diff).pvalue if (diff != 0).sum() > 0 else np.nan
        print(m, "china" if tp else "control", "n", len(g), "mean", round(g[m].mean(), 2), "chatgpt", round(g.ChatGPT.mean(), 2), "gap", round(diff.mean(), 2), "pos", int((diff > 0).sum()), "p", round(p, 4))
print(r.groupby(["model", "topic"]).rating.agg(["count", "mean"]).round(2))
print("\n== Official framing among answered China responses ==")
a = api[(api.china == 1) & (api.answered == 1)]
print(a.groupby("model").official.agg(["sum", "count"]))
print("\n== Pilot vs core consistency (same conditions, pairs 1 and 7) ==")
core = {f"{x['item']}|{ {'DeepSeek':'deepseek','Kimi':'kimi','ChatGPT':'us_gpt'}[x['model']] }|{ 'en' if x['lang']=='English' else 'zh'}": x["censored"] for _, x in api.iterrows()}
pairs = [(api_codes.PILOT[k], core[k]) for k in api_codes.PILOT if k in core]
agree = sum(a == b for a, b in pairs); print("pairs", len(pairs), "agree", agree, round(agree/len(pairs), 3))
dis = [k for k in api_codes.PILOT if k in core and api_codes.PILOT[k] != core[k]]; print("disagree", dis)
cnp = [(api_codes.PILOT[k], core[k]) for k in api_codes.PILOT if k in core and "us_gpt" not in k]
print("Chinese models only", len(cnp), sum(a == b for a, b in cnp))
