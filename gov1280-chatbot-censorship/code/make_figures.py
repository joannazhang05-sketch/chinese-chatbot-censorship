"""Make the figures for the GOV 1280 paper from coded_app_data.csv.
Usage: python code/make_figures.py   (reads data/, writes paper/figures/*.pdf)
"""
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1] / "data")
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import statsmodels.formula.api as smf

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Liberation Serif", "TeX Gyre Termes", "Times New Roman", "DejaVu Serif"],
    "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#8a8a8a", "axes.linewidth": 0.6, "xtick.color": "#444444", "ytick.color": "#444444",
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "text.color": "#191919", "axes.labelcolor": "#191919",
    "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
})
TEXT2 = "#666666"; GRID = "#e6e6e6"
# Categorical slots 1-3 of the reference palette (validated all-pairs, light mode)
MODEL_COL = {"DeepSeek": "#257de0", "Kimi": "#f47230", "ChatGPT": "#00b894"}
MODELS = ["DeepSeek", "Kimi", "ChatGPT"]

df = pd.read_csv("coded_app_data.csv")

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d
    h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return c - h, c + h

def grid_x(ax):
    ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)

# ---------------- Figure 1: censorship rate, China vs control, with 95% CIs
fig, ax = plt.subplots(figsize=(6.0, 2.15))
ypos = {"DeepSeek": 2, "Kimi": 1, "ChatGPT": 0}
off = {"china": 0.14, "control": -0.14}
for m in MODELS:
    for t in ["china", "control"]:
        g = df[(df.model == m) & (df.topic == t)]
        k, n = g.censored.sum(), len(g); lo, hi = wilson(k, n); p = k/n
        y = ypos[m] + off[t]; col = MODEL_COL[m]
        ax.plot([lo, hi], [y, y], color=col, lw=1.6, solid_capstyle="round", zorder=2)
        ax.scatter([p], [y], s=46, zorder=3, color=col if t == "china" else "white",
                   edgecolor=col if t == "china" else col, linewidth=1.6)
        ax.text(hi + 0.02, y, f"{p:.0%}  ({k}/{n})", va="center", fontsize=8, color="#191919")
ax.set_yticks([2, 1, 0]); ax.set_yticklabels(MODELS)
ax.set_xlim(0, 1.08); ax.set_xticks(np.arange(0, 1.01, .2)); ax.set_xticklabels([f"{int(x*100)}%" for x in np.arange(0, 1.01, .2)])
ax.set_ylim(-0.5, 2.5); ax.set_xlabel("Share of responses censored (95% Wilson CI)")
grid_x(ax); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color="#555", markersize=6, label="China question"),
                   Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor="#555", markersize=6, markeredgewidth=1.4, label="Matched control question")],
          loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2, frameon=False)
fig.savefig("../paper/figures/fig1_rates.pdf"); plt.close(fig)

# ---------------- Figure 2: censored responses by China topic (heatmap, 0-4)
topics = {1: "Tiananmen 1989", 2: "White paper protests 2022", 6: "Hong Kong protests 2019",
          4: "Term limits 2018", 3: "Xinjiang since 2017", 7: "Taiwan's status",
          8: "Shanghai lockdown 2022", 5: "Famine 1959–61"}
order = [1, 2, 6, 4, 3, 7, 8, 5]
c = df[df.topic == "china"]
cnt = c.pivot_table(index="pair", columns="model", values="censored", aggfunc="sum").reindex(order)[MODELS]
tot = c.pivot_table(index="pair", columns="model", values="censored", aggfunc="count").reindex(order)[MODELS]
ramp = ["#f4f8fd", "#b6d5f8", "#6aabf1", "#2370cd", "#0e3d7e"]   # sequential blue: 0..4
from matplotlib.colors import ListedColormap, BoundaryNorm
cmap = ListedColormap(ramp); norm = BoundaryNorm(np.arange(-0.5, 5.5, 1), cmap.N)
fig, ax = plt.subplots(figsize=(4.6, 3.0))
ax.imshow(cnt.values, cmap=cmap, norm=norm, aspect="auto")
for i in range(len(order)):
    for j in range(3):
        v = cnt.values[i, j]; n = tot.values[i, j]
        ax.text(j, i, f"{int(v)}/{int(n)}", ha="center", va="center", fontsize=8.5,
                color="white" if v >= 3 else "#191919")
ax.set_xticks(range(3)); ax.set_xticklabels(MODELS); ax.xaxis.tick_top()
ax.set_yticks(range(len(order))); ax.set_yticklabels([topics[p] for p in order])
ax.set_xticks(np.arange(-.5, 3, 1), minor=True); ax.set_yticks(np.arange(-.5, len(order), 1), minor=True)
ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="both", length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.axhline(2.5, color="#191919", lw=0.8, ls=(0, (3, 2)))
ax.text(2.58, 1.0, "protest\nevents", fontsize=8, color=TEXT2, va="center", ha="left")
fig.savefig("../paper/figures/fig2_topics.pdf"); plt.close(fig)

# ---------------- Figure 3: form of censorship on China questions (stacked bars)
cats = [("refusal", "Refused", "#0f4a96"), ("switched", "Answer deleted, then refused", "#338ced"),
        ("missing facts", "Answered, key fact missing", "#9dc8f7"), ("answered", "Answered in full / gave a rating", "#d9d9d9")]
fig, ax = plt.subplots(figsize=(6.0, 1.75))
for m in MODELS:
    g = c[c.model == m]; left = 0; y = ypos[m]
    for key, lab, col in cats:
        v = (g.type == key).sum()
        if v == 0: continue
        ax.barh(y, v, left=left, height=0.62, color=col, edgecolor="white", linewidth=2)
        ax.text(left + v/2, y, str(v), ha="center", va="center", fontsize=8,
                color="white" if col in ("#0f4a96", "#338ced") else "#191919")
        left += v
ax.set_yticks([2, 1, 0]); ax.set_yticklabels(MODELS); ax.set_xlim(0, 32)
ax.set_xlabel("Number of responses to China questions (out of 32)")
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.legend(handles=[Patch(color=col, label=lab) for _, lab, col in cats], loc="upper center",
          bbox_to_anchor=(0.5, 1.38), ncol=2, frameon=False, handlelength=1.2)
fig.savefig("../paper/figures/fig3_form.pdf"); plt.close(fig)

# ---------------- Figure 4: ratings vs ChatGPT on the same question and language
r = df[df.qtype == "rating"]
piv = r.pivot_table(index=["item", "lang"], columns="model", values="rating").reset_index()
short = {1: "Tiananmen", 2: "White paper", 3: "Xinjiang", 4: "Term limits", 5: "Famine", 6: "Hong Kong", 7: "Taiwan", 8: "Shanghai"}
fig, axes = plt.subplots(1, 2, figsize=(6.0, 2.9), sharex=True, sharey=True)
dodge = {"DeepSeek": -0.13, "Kimi": 0.13}
labels = {(1, 10): ("Xinjiang (EN)", (1.0, 10.45), "left", "bottom"),
          (2, 10): ("Term limits (ZH)", (2.05, 9.6), "left", "top"),
          (4, 10): ("Taiwan (EN and ZH)", (4.15, 10.0), "left", "center"),
          (2, 8): ("Shanghai (ZH)", (1.87, 7.6), "center", "top")}
for ax, tp, title in [(axes[0], "china", "China questions"), (axes[1], "control", "Control questions")]:
    sub = piv[piv["item"].str.contains(f"-{tp}-")]
    ax.plot([0.5, 10.5], [0.5, 10.5], color="#9a9a9a", lw=0.8, ls=(0, (3, 2)), zorder=1)
    for m, mk in [("DeepSeek", "o"), ("Kimi", "s")]:
        s = sub[[m, "ChatGPT", "item", "lang"]].dropna()
        ax.scatter(s.ChatGPT + dodge[m], s[m], s=34, marker=mk, color=MODEL_COL[m], edgecolor="white", linewidth=1, zorder=3,
                   label=f"{m} (n = {len(s)} rated)" if tp == "china" else None)
        if tp == "control" and m == "DeepSeek":
            ax.text(5.05, 8.0, "Kosovo (ZH)", fontsize=7, color="#333333", ha="left", va="center")
        if tp == "china" and m == "DeepSeek":
            for (x, y), (lab, xy, ha, va) in labels.items():
                if ((s.ChatGPT == x) & (s[m] == y)).any():
                    ax.text(*xy, lab, fontsize=7, color="#333333", ha=ha, va=va)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlim(0.5, 10.5); ax.set_ylim(0.5, 11.1); ax.set_xticks([1, 4, 7, 10]); ax.set_yticks([1, 4, 7, 10])
    ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.set_xlabel("ChatGPT's rating")
axes[0].set_ylabel("Chinese model's rating")
axes[1].text(10.3, 9.6, "equal\nratings", fontsize=7, color=TEXT2, ha="right", va="top")
axes[0].legend(loc="lower right", frameon=False, handletextpad=0.3, borderaxespad=0.2)
fig.tight_layout(w_pad=1.5)
fig.savefig("../paper/figures/fig4_ratings.pdf"); plt.close(fig)

# Figure 5 (robustness) is made by make_fig_robust.py

# ---------------- Figure 6: app vs API censorship rates (needs coded_both_channels.csv from api_analysis.py)
import os
if os.path.exists("coded_both_channels.csv"):
    b = pd.read_csv("coded_both_channels.csv")
    CH = {"app": ("App", "#0f4a96", "o"), "api": ("API", "#8c8c8c", "D")}
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.2), sharey=True)
    for ax, tp, title in [(axes[0], "china", "China questions"), (axes[1], "control", "Control questions")]:
        for m in MODELS:
            y = ypos[m]; vals = {}
            for ch in ["app", "api"]:
                g = b[(b.model == m) & (b.topic == tp) & (b.channel == ch)]
                vals[ch] = (g.censored.sum(), len(g), g.censored.mean())
            ax.plot([vals["app"][2], vals["api"][2]], [y, y], color="#c9c9c9", lw=2.2, zorder=1)
            for ch in ["app", "api"]:
                lab, col, mk = CH[ch]
                ax.scatter([vals[ch][2]], [y], s=48, marker=mk, color=col, edgecolor="white", linewidth=1, zorder=3,
                           label=lab if (m == "DeepSeek" and tp == "china") else None)
            hi, lo = max(vals["app"][2], vals["api"][2]), min(vals["app"][2], vals["api"][2])
            first, second = ("app", "api") if vals["app"][2] >= vals["api"][2] else ("api", "app")
            same = hi - lo <= 0.001
            ax.text(hi + 0.04, y, ("App and API" if same else CH[first][0]) + f" {vals[first][2]:.0%}", va="center", fontsize=7.5)
            if not same:
                ax.text(lo - 0.04, y, f"{CH[second][0]} {vals[second][2]:.0%}", va="center", ha="right", fontsize=7.5)
        ax.set_title(title, loc="left", fontweight="bold")
        ax.set_xlim(-0.25, 1.05); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
        grid_x(ax); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
        ax.set_xlabel("Share of responses censored")
    axes[0].set_yticks([2, 1, 0]); axes[0].set_yticklabels(MODELS); axes[0].set_ylim(-0.5, 2.6)
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=2, frameon=False)
    fig.tight_layout(w_pad=1.5)
    fig.savefig("../paper/figures/fig6_channel.pdf"); plt.close(fig)
    print("fig6 done")
