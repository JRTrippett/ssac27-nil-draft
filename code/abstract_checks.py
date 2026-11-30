"""
Abstract figures that the other four scripts don't print.

The README says every number in the abstract comes from a script. These four
didn't, so this file prints them from data/master_4cohort.csv:
  - Cochran-Armitage trend test across the four classes (z = -0.34, p = 0.73)
  - mean draft pick among drafted players, 2018 vs 2021 (28.4 vs 27.6, p = 0.84)
  - trend in the per-class logistic slope on composite rating (p = 0.97)
  - share of drafted players with no NIL-era college season (94% vs 0%)

Run after build_4cohort.py.
"""
import os
import numpy as np, pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data") + os.sep
m = pd.read_csv(BASE + "master_4cohort.csv")
m["y"] = m.drafted.astype(int)
classes = sorted(m.recruit_class_year.unique())

# 1. Cochran-Armitage test for trend in proportions, scores 0..3 by class
x = m.groupby("recruit_class_year").y.sum().values
n = m.groupby("recruit_class_year").y.size().values
t = np.arange(len(classes))
p = x.sum() / n.sum()
T = (t * (x - n * p)).sum()
V = p * (1 - p) * ((n * t ** 2).sum() - (n * t).sum() ** 2 / n.sum())
z = T / np.sqrt(V)
print(f"Cochran-Armitage across {classes}: z = {z:.2f}, p = {2 * stats.norm.sf(abs(z)):.2f}")

# 2. Draft position among drafted players, 2018 vs 2021
d = m[m.drafted]
a = d[d.recruit_class_year == 2018].draft_pick_overall
b = d[d.recruit_class_year == 2021].draft_pick_overall
print(f"Mean pick, drafted only: 2018 {a.mean():.1f} vs 2021 {b.mean():.1f}, "
      f"Welch t p = {stats.ttest_ind(a, b, equal_var=False).pvalue:.2f}, "
      f"Mann-Whitney p = {stats.mannwhitneyu(a, b).pvalue:.2f}")

# 3. Does the rating predict less well over time? Per-class logistic slope,
#    then inverse-variance weighted regression of slope on class index.
slopes, ses = [], []
for c in classes:
    f = smf.logit("y ~ composite_score", m[m.recruit_class_year == c]).fit(disp=0)
    slopes.append(f.params.composite_score)
    ses.append(f.bse.composite_score)
slopes, ses = np.array(slopes), np.array(ses)
w = sm.WLS(slopes, sm.add_constant(t), weights=1 / ses ** 2).fit()
print("Per-class slope on composite rating: " +
      ", ".join(f"{c} {s:.1f}" for c, s in zip(classes, slopes)) +
      f"; weighted trend p = {w.pvalues[1]:.2f}")

# 4. Realised exposure: drafted at or before the June 2021 draft means the
#    player never played a college season after NIL began (July 1, 2021).
print("Drafted players with no NIL-era college season: " +
      ", ".join(f"{c} {100 * (d[d.recruit_class_year == c].draft_year <= 2021).mean():.0f}%"
                for c in classes))
