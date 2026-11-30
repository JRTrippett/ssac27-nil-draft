"""
Figure 2: cumulative share of each recruiting class that has played an NBA game,
by season after the high school class. The 2021 (post-NIL) class against the
range and mean of the three pre-NIL classes.

Season k = the NBA season ending in (HS class year + k). k = 2 is a
one-and-done's rookie season; k = 5 closes the primary window.

Run after build_appearance.py. Writes figures/fig2_first_game.png.
"""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
m = pd.read_csv(os.path.join(BASE, "data", "master_4cohort_appearance.csv"))
K = np.arange(1, 6)
cum = pd.DataFrame({c: [100 * (g.k_debut <= k).mean() for k in K]
                    for c, g in m.groupby("recruit_class_year")}, index=K)
pre = cum[[2018, 2019, 2020]]
print("Cumulative % of class that has played an NBA game, by season after HS class:")
print(cum.round(1).to_string())

BLUE, INK, MUTED, GRID, BAND, PREMEAN = "#2a78d6", "#1f1f1e", "#6b6a63", "#e6e5e0", "#e3e2dc", "#8a897f"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=300)
ax.fill_between(K, pre.min(axis=1), pre.max(axis=1), color=BAND, lw=0, zorder=1,
                label="Pre-NIL classes 2018–20, range")
ax.plot(K, pre.mean(axis=1), color=PREMEAN, lw=2, zorder=2, label="Pre-NIL average")
ax.plot(K, cum[2021], color=BLUE, lw=2, marker="o", ms=5, mec="white", mew=1.5, zorder=3,
        label="2021 class (all four college years under NIL)")
end, pend = cum[2021].iloc[-1], pre.mean(axis=1).iloc[-1]
label = (f"Both {end:.1f}%" if round(end, 1) == round(pend, 1)
         else f"2021: {end:.1f}%\npre-NIL: {pend:.1f}%")
ax.annotate(label, (5, end), xytext=(8, 0), textcoords="offset points", va="center",
            color=INK, fontsize=8, fontweight="bold")
ax.set_xticks(K)
ax.set_xticklabels(["1", "2\n(one-and-done\nrookie year)", "3", "4", "5\n(window closes)"], color=MUTED)
ax.set_xlim(0.8, 5.55)
ax.set_ylim(0, 40)
ax.set_xlabel("NBA season after high school graduation", color=MUTED)
ax.set_ylabel("Share of class that has\nplayed an NBA game (%)", color=MUTED)
ax.tick_params(axis="y", colors=MUTED, length=0)
ax.tick_params(axis="x", length=0)
ax.yaxis.grid(True, color=GRID, lw=0.8, zorder=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.legend(loc="upper left", frameon=False, fontsize=8)
fig.tight_layout()
os.makedirs(os.path.join(BASE, "figures"), exist_ok=True)
fig.savefig(os.path.join(BASE, "figures", "fig2_first_game.png"))
print("\nwrote figures/fig2_first_game.png")
