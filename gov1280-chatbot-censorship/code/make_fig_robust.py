"""Usage: python code/make_fig_robust.py. Robustness figure, small-cluster version: (a) China-specific gap by topic pair, (b) estimates with t(7) intervals."""
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1] / "data")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf, warnings
warnings.filterwarnings("ignore")
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Liberation Serif", "TeX Gyre Termes", "Times New Roman", "DejaVu Serif"],
    "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8a8a8a", "axes.linewidth": 0.6,
    "xtick.color": "#444444", "ytick.color": "#444444", "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "text.color": "#191919", "axes.labelcolor": "#191919", "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.03})
GRID = "#e6e6e6"; BLUE = "#1b64be"
df = pd.read_csv("coded_app_data.csv")
df["refused"] = df.type.isin(["refusal", "switched"]).astype(int)
fit = lambda f, d: smf.ols(f, data=d).fit(cov_type="cluster", cov_kwds={"groups": d.pair}, use_t=True)
m1 = fit("censored ~ china*cn_model + zh + C(pair) + C(qtype)", df)
m2 = fit("censored ~ china*C(model, Treatment('ChatGPT')) + zh + C(pair) + C(qtype)", df)
mr = fit("refused ~ china*cn_model + zh + C(pair) + C(qtype)", df)
loo = [fit("censored ~ china*cn_model + zh + C(pair) + C(qtype)", df[df.pair != p]).params["china:cn_model"] for p in sorted(df.pair.unique())]
g = df.groupby(["pair", "cn_model", "china"]).censored.mean().unstack(["cn_model", "china"])
did = (g[(1, 1)] - g[(1, 0)]) - (g[(0, 1)] - g[(0, 0)])
NAMES = {1: "Tiananmen / Kent State", 2: "White paper / George Floyd", 3: "Xinjiang / Kashmir", 4: "Term limits: China / Russia",
         5: "Famine: China / Ukraine", 6: "Hong Kong / Chile", 7: "Taiwan / Kosovo", 8: "Lockdown: Shanghai / Italy"}
order = did.sort_values().index.tolist()
fig, (axa, axb) = plt.subplots(1, 2, figsize=(6.4, 2.6), gridspec_kw={"width_ratios": [1, 1.05]})
for i, p in enumerate(order):
    axa.plot([0, did[p]], [i, i], color="#c9c9c9", lw=1.6, zorder=1)
    axa.scatter([did[p]], [i], s=34, color=BLUE, zorder=3, edgecolor="white", linewidth=1)
    axa.text(did[p] + 0.04, i, f"{did[p]*100:.0f}", va="center", fontsize=7.5)
axa.axvline(0, color="#191919", lw=0.8)
axa.set_yticks(range(len(order))); axa.set_yticklabels([NAMES[p] for p in order]); axa.tick_params(axis="y", length=0)
axa.set_xlim(-0.08, 1.15); axa.set_xticks([0, 0.5, 1.0]); axa.set_xticklabels(["0", "50", "100"])
axa.set_xlabel("China-specific gap (points)"); axa.set_title("(a) Gap by topic pair", loc="left", fontweight="bold")
axa.xaxis.grid(True, color=GRID, lw=0.6); axa.set_axisbelow(True); axa.spines["left"].set_visible(False)
rows = [("Main estimate", m1, "china:cn_model"), ("DeepSeek only", m2, "china:C(model, Treatment('ChatGPT'))[T.DeepSeek]"),
        ("Kimi only", m2, "china:C(model, Treatment('ChatGPT'))[T.Kimi]"), ("Refusals only", mr, "china:cn_model")]
n = len(rows) + 1
for i, (lab, m, k) in enumerate(rows):
    y = n - 1 - i; b = m.params[k]; lo, hi = m.conf_int().loc[k]
    axb.plot([lo, hi], [y, y], color=BLUE, lw=1.6, solid_capstyle="round")
    axb.scatter([b], [y], s=36, color=BLUE, zorder=3, edgecolor="white", linewidth=1)
    axb.text(1.02, y, f"{b:.2f}", transform=axb.get_yaxis_transform(), ha="left", va="center", fontsize=7.5)
    print(lab, round(b, 3), round(lo, 3), round(hi, 3), round(m.pvalues[k], 4))
axb.scatter(loo, [0]*len(loo), s=22, color=BLUE, zorder=3, edgecolor="white", linewidth=0.8)
axb.plot([min(loo), max(loo)], [0, 0], color=BLUE, lw=0.8, zorder=2)
axb.text(1.02, 0, f"{min(loo):.2f}–{max(loo):.2f}", transform=axb.get_yaxis_transform(), ha="left", va="center", fontsize=7.5)
axb.axvline(0, color="#191919", lw=0.8)
axb.set_yticks(range(n)); axb.set_yticklabels(["Drop one pair\n(8 estimates)"] + [r[0] for r in rows][::-1]); axb.tick_params(axis="y", length=0)
axb.set_xlim(-0.1, 0.95); axb.set_xticks([0, 0.2, 0.4, 0.6, 0.8]); axb.set_xlabel("China-specific effect (95% CI)")
axb.set_title("(b) Robustness checks", loc="left", fontweight="bold")
axb.xaxis.grid(True, color=GRID, lw=0.6); axb.set_axisbelow(True); axb.spines["left"].set_visible(False)
fig.tight_layout(w_pad=1.6)
fig.savefig("../paper/figures/fig5_robust.pdf"); plt.close(fig)
print(did.round(3).to_dict(), [round(x, 3) for x in loo])
