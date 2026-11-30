"""
"Fewer declare": NBA early-entry filings by draft year, 2015-2026.

Source: the NBA's initial early-entry announcement each April (or June in 2021),
one URL per year in data/early_entrants.csv. Initial-announcement totals are used
every year for consistency; later updated lists differ slightly (2024: 201,
2025: 109).

Comparison years matter:
- 2015 predates the 2016 NCAA rule change that let underclassmen test the draft
  and still withdraw, so it isn't comparable.
- 2021-2024 pools include seniors who kept an extra year of eligibility under the
  NCAA's COVID waiver and so had to file as early entrants. 2021 especially is
  inflated by that, not by anything NIL did.
- So the clean baseline is 2016-2019 (same withdrawal rules, no COVID seniors),
  and the clean NIL-era years are 2025-2026 (the COVID seniors have aged out).

Writes figures/fig1_early_entrants.png.
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
e = pd.read_csv(os.path.join(BASE, "data", "early_entrants.csv"))
assert (e.total == e.international + e.domestic).all()

base = e[e.draft_year.between(2016, 2019)]
print("Early-entry filings (NBA initial announcement):")
print(e[["draft_year", "total", "domestic", "international", "covid_senior_inflation"]].to_string(index=False))
print(f"\n2016-2019 baseline mean: total {base.total.mean():.1f}, domestic {base.domestic.mean():.1f}, "
      f"international {base.international.mean():.1f}")
for y in (2025, 2026):
    r = e[e.draft_year == y].iloc[0]
    print(f"{y} vs baseline: total {r.total} ({r.total / base.total.mean() - 1:+.0%}), "
          f"domestic {r.domestic} ({r.domestic / base.domestic.mean() - 1:+.0%}), "
          f"international {r.international} ({r.international / base.international.mean() - 1:+.0%})")
peak = e.loc[e.total.idxmax()]
last = e.iloc[-1]
print(f"peak {int(peak.draft_year)} ({peak.total}) to {int(last.draft_year)} ({last.total}): "
      f"{last.total / peak.total - 1:+.0%}")

# ---- Figure 1 -----------------------------------------------------------------
BLUE, ORANGE = "#2a78d6", "#eb6834"          # categorical slots 1-2, validated on white
INK, MUTED, GRID = "#1f1f1e", "#6b6a63", "#e6e5e0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=300)
x = e.draft_year.values
ax.axvspan(2020.5, 2024.5, color="#f1f0eb", zorder=0, lw=0)
ax.text(2022.5, 384, "Pools include COVID-year seniors", ha="center", va="bottom", color=MUTED, fontsize=7.5)
ax.bar(x, e.domestic, width=0.72, color=BLUE, edgecolor="white", linewidth=1, label="College / domestic", zorder=2)
ax.bar(x, e.international, bottom=e.domestic, width=0.72, color=ORANGE, edgecolor="white", linewidth=1,
       label="International", zorder=2)
ax.axhline(base.total.mean(), color=INK, lw=1, ls=(0, (3, 2)), zorder=3)
ax.text(2014.55, base.total.mean() + 6, f"2016–19 average: {base.total.mean():.0f}", color=INK, fontsize=7.5,
        va="bottom")
ax.plot([2021.5, 2021.5], [0, 340], color=INK, lw=1, zorder=3)
ax.text(2021.6, 330, "NIL begins, July 2021", color=INK, fontsize=7.5, va="center")
for y in (2019, 2021, 2026):
    t = int(e.loc[e.draft_year == y, "total"].iloc[0])
    ax.text(y, t + 5, str(t), ha="center", va="bottom", color=INK, fontsize=8, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels([str(v) for v in x], color=MUTED)
ax.set_ylim(0, 400)
ax.set_xlim(2014.4, 2026.6)
ax.set_ylabel("Early-entry candidates", color=MUTED)
ax.tick_params(axis="y", colors=MUTED, length=0)
ax.tick_params(axis="x", length=0)
ax.yaxis.grid(True, color=GRID, lw=0.8, zorder=0)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.legend(loc="upper left", bbox_to_anchor=(0, 0.93), frameon=False, fontsize=8)
fig.tight_layout()
out = os.path.join(BASE, "figures")
os.makedirs(out, exist_ok=True)
fig.savefig(os.path.join(out, "fig1_early_entrants.png"))
print("\nwrote figures/fig1_early_entrants.png")
