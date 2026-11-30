"""
Paper Figure 1: the pool shrank, the pipeline didn't.

Left: NBA early-entry candidates by draft year, 2016-2026, from the NBA's initial
announcement each year (data/early_entrants.csv).
Right: share of each top-150 class playing Division I basketball in years 2-4
after high school (data/master_4cohort_final.csv, Barttorvik). The 2021 class
against the range and mean of 2018-20. Year 1 is left out (see status doc:
the 2021 year-1 count is unverified) and year 5 is left out because the COVID
extra year went only to the 2018-20 classes.

Run after build_nba_games.py. Writes figures/fig_pool_pipeline.png.
"""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
ee = pd.read_csv(os.path.join(BASE, "data", "early_entrants.csv"))
ee = ee[ee.draft_year >= 2016]
m = pd.read_csv(os.path.join(BASE, "data", "master_4cohort_final.csv"))
Y = [2, 3, 4]
ret = pd.DataFrame({c: [100 * g[f"played_cbb_y{k}"].mean() for k in Y]
                    for c, g in m.groupby("recruit_class_year")}, index=Y)
pre = ret[[2018, 2019, 2020]]
print((ret).round(1).to_string())

BLUE, INK, MUTED, GRID, BAND, PREMEAN, SHADE = "#2a78d6", "#1f1f1e", "#6b6a63", "#e6e5e0", "#e3e2dc", "#8a897f", "#f0efea"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.3), dpi=300, gridspec_kw=dict(width_ratios=[1.25, 1]))

# Panel A
base = ee[ee.draft_year.between(2016, 2019)].total.mean()
a.axvspan(2020.5, 2024.5, color=SHADE, lw=0, zorder=0)
a.text(2022.5, 412, "includes COVID-year seniors", ha="center", va="top", color=MUTED, fontsize=7)
a.bar(ee.draft_year, ee.total, color=BLUE, width=0.72, zorder=2)
a.axhline(base, color=INK, lw=1, ls="--", zorder=3)
a.text(2026.45, base + 8, f"2016–19\naverage: {base:.0f}", color=INK, fontsize=7.5, ha="right", va="bottom")
for yr in (2021, 2026):
    v = int(ee.set_index("draft_year").total[yr])
    a.text(yr, v + 6, str(v), ha="center", va="bottom", fontsize=8, fontweight="bold", color=INK)
a.set_xticks(range(2016, 2027, 2)); a.set_ylim(0, 420); a.set_xlim(2015.4, 2026.6)
a.set_title("A. The pool: early-entry candidates", loc="left", fontsize=9, fontweight="bold", color=INK)
a.set_ylabel("Candidates", color=MUTED)

# Panel B
b.fill_between(Y, pre.min(axis=1), pre.max(axis=1), color=BAND, lw=0, zorder=1, label="2018–20 classes, range")
b.plot(Y, pre.mean(axis=1), color=PREMEAN, lw=2, zorder=2, label="2018–20 average")
b.plot(Y, ret[2021], color=BLUE, lw=2, marker="o", ms=5, mec="white", mew=1.5, zorder=3, label="2021 class")
b.set_xticks(Y); b.set_xticklabels(["Year 2", "Year 3", "Year 4"]); b.set_xlim(1.8, 4.2); b.set_ylim(40, 90)
b.set_title("B. The pipeline: top-150 recruits\nstill playing college basketball", loc="left", fontsize=9, fontweight="bold", color=INK)
b.set_ylabel("Share of class (%)", color=MUTED)
b.legend(loc="lower left", frameon=False, fontsize=7.5)

for ax in (a, b):
    ax.yaxis.grid(True, color=GRID, lw=0.8, zorder=0)
    ax.tick_params(colors=MUTED, length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
fig.tight_layout(w_pad=2.5)
fig.savefig(os.path.join(BASE, "figures", "fig_pool_pipeline.png"))
print("wrote figures/fig_pool_pipeline.png")
