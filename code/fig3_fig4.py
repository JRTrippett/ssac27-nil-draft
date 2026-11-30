"""
Figure 3: equivalence (TOST) ladder. Difference in conversion, 2021 minus the
pre-NIL comparison, with 90% confidence intervals (the interval TOST uses at
alpha = 0.05), against nested equivalence margins.

Figure 4: why the window matters. Share of each class that has played an NBA
game, split into first games inside the window (season <= class + 5) and later
arrivals. Each class has had a different number of seasons to produce late
arrivals: 2018 has had 8, 2021 only 5.

Run after build_appearance.py. Writes figures/fig3_equivalence.png and
figures/fig4_window.png.
"""
import os
import numpy as np, pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
m = pd.read_csv(os.path.join(BASE, "data", "master_4cohort_appearance.csv"))
LAST_SEASON = 2026                     # B-Ref index saved Aug 3, 2026: seasons through 2025-26
MARGINS = (0.05, 0.075, 0.10, 0.125, 0.15)
BLUE, ORANGE, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#1f1f1e", "#6b6a63", "#e6e5e0"
SECONDARY = "#8a897f"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})


def tost(ok, ctrl):
    post, pre = ok[m.recruit_class_year == 2021], ok[ctrl]
    p0, p1 = pre.mean(), post.mean()
    se = np.sqrt(p0 * (1 - p0) / len(pre) + p1 * (1 - p1) / len(post))
    d = p1 - p0
    ps = {mar: max(1 - stats.norm.cdf((d + mar) / se), stats.norm.cdf((d - mar) / se)) for mar in MARGINS}
    tightest = min((mar for mar, p in ps.items() if p < 0.05), default=None)
    return d, d - 1.645 * se, d + 1.645 * se, ps, tightest


rows = [("Played an NBA game", "2021 vs 2018–20 pooled", m.played, m.recruit_class_year < 2021, True),
        ("Played an NBA game", "2021 vs 2018", m.played, m.recruit_class_year == 2018, True),
        ("Drafted", "2021 vs 2018–20 pooled", m.drafted, m.recruit_class_year < 2021, False),
        ("Drafted", "2021 vs 2018", m.drafted, m.recruit_class_year == 2018, False)]

print("Figure 3: TOST ladder (difference = 2021 minus comparison, percentage points)")
res = []
for outcome, comp, ok, ctrl, primary in rows:
    d, lo, hi, ps, tight = tost(ok, ctrl)
    res.append((outcome, comp, d, lo, hi, tight, primary))
    print(f"  {outcome:<19} {comp:<24} diff {100 * d:+.1f}  90% CI [{100 * lo:+.1f}, {100 * hi:+.1f}]  "
          + "  ".join(f"±{100 * k:g}: p={v:.3f}" for k, v in ps.items())
          + f"   tightest margin: ±{100 * tight:g}" if tight else "")

fig, ax = plt.subplots(figsize=(6.5, 3.0), dpi=300)
shades = ["#f3f2ee", "#ebeae5", "#e3e2dc", "#dbdad3"]
for mar, c in zip(reversed(MARGINS[:4]), shades):
    ax.axvspan(-100 * mar, 100 * mar, color=c, lw=0, zorder=0)
for mar in MARGINS[:4]:
    ax.text(100 * mar, len(res) - 0.35, f"±{100 * mar:g}", ha="center", va="bottom", color=MUTED, fontsize=7.5)
ax.axvline(0, color=INK, lw=0.8, zorder=1)
for i, (outcome, comp, d, lo, hi, tight, primary) in enumerate(res):
    y = len(res) - 1 - i
    col = BLUE if primary else SECONDARY
    ax.plot([100 * lo, 100 * hi], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
    ax.plot(100 * d, y, "o", color=col, ms=6, mec="white", mew=1.5, zorder=3)
    ax.text(-15.6, y, f"{outcome}\n{comp}", ha="left", va="center", color=INK if primary else MUTED, fontsize=7.5)
    ax.text(15.6, y, f"Equivalent\nwithin ±{100 * tight:g} pp" if tight else "Not established",
            ha="right", va="center", color=INK if primary else MUTED, fontsize=7.5,
            fontweight="bold" if primary else "normal")
ax.set_xlim(-16, 16)
ax.set_ylim(-0.6, len(res) - 0.05)
ax.set_yticks([])
ax.set_xticks([-12.5, -10, -7.5, -5, 0, 5, 7.5, 10, 12.5])
ax.set_xticklabels(["", "-10", "", "-5", "0", "5", "", "10", ""], color=MUTED)
ax.set_xlabel("Difference in conversion, 2021 minus comparison (percentage points), with 90% CI",
              color=MUTED, fontsize=8)
ax.tick_params(length=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
fig.tight_layout()
fig.savefig(os.path.join(BASE, "figures", "fig3_equivalence.png"))

# ---- Figure 4 -------------------------------------------------------------------------
print("\nFigure 4: played an NBA game, inside vs after the window")
g = []
for c, x in m.groupby("recruit_class_year"):
    inside = 100 * x.played.mean()
    ever = 100 * x.nba_first_season.notna().mean()
    seasons = LAST_SEASON - c
    g.append((c, inside, ever - inside, seasons))
    print(f"  {c}: inside window {inside:.1f}%, later arrivals {ever - inside:.1f}%, "
          f"ever {ever:.1f}%  ({seasons} seasons observed)")
g = pd.DataFrame(g, columns=["cls", "inside", "late", "seasons"])

fig, ax = plt.subplots(figsize=(6.5, 3.2), dpi=300)
x = np.arange(len(g))
ax.bar(x, g.inside, width=0.6, color=BLUE, edgecolor="white", lw=1, zorder=2,
       label="First game within 5 seasons (the window)")
ax.bar(x, g.late, bottom=g.inside, width=0.6, color=ORANGE, edgecolor="white", lw=1, zorder=2,
       label="First game in season 6 or later")
for i, r in g.iterrows():
    ax.text(i, r.inside / 2, f"{r.inside:.1f}%", ha="center", va="center", color="white", fontsize=8,
            fontweight="bold")
    ax.text(i, r.inside + r.late + 0.8, f"{r.inside + r.late:.1f}% ever", ha="center", va="bottom",
            color=INK, fontsize=8)
ax.annotate("No season 6 yet", (3, g.inside.iloc[3] + 4.2), ha="center", color=MUTED, fontsize=7.5)
ax.set_xticks(x)
ax.set_xticklabels([f"{c}\n{s} seasons observed" for c, s in zip(g.cls, g.seasons)], color=MUTED)
ax.set_ylim(0, 48)
ax.set_ylabel("Share of class (%)", color=MUTED)
ax.tick_params(axis="y", colors=MUTED, length=0)
ax.tick_params(axis="x", length=0)
ax.yaxis.grid(True, color=GRID, lw=0.8, zorder=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.legend(loc="upper right", frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(BASE, "figures", "fig4_window.png"))
print("\nwrote figures/fig3_equivalence.png and figures/fig4_window.png")
