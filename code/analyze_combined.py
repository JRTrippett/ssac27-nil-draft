"""
Merges the manually collected NBA-appearance data into the master frame and
reruns the era comparison with a three-level outcome.

  2 = drafted within 4 years of HS class
  1 = undrafted but appeared in an NBA regular-season game within the window
  0 = neither
"""
import os
import numpy as np, pandas as pd
from scipy import stats

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data") + os.sep
m = pd.read_csv(BASE + "master_nil_draft.csv")
w = pd.read_csv(BASE + "nba_appearance_filled.csv")

w["nba_ever"] = w.nba_ever.fillna("").astype(str).str.strip().str.upper()
w["fy"] = pd.to_numeric(w.nba_from_year, errors="coerce")
# BBRef "From" = season END year. Season starts in fy-1. Years since HS = (fy-1) - class.
w["nba_in_window"] = (w.nba_ever == "Y") & (w.fy <= w.recruit_class_year + 5)
w["nba_late"] = (w.nba_ever == "Y") & (w.fy > w.recruit_class_year + 5)

m = m.merge(w[["player_name", "recruit_class_year", "nba_ever", "fy",
               "nba_in_window", "nba_late", "source_url"]],
            on=["player_name", "recruit_class_year"], how="left")
m["drafted"] = m.drafted.astype(bool)
m["nba_in_window"] = m.nba_in_window.fillna(False)
m["nba_late"] = m.nba_late.fillna(False)

m["outcome"] = np.where(m.drafted, 2, np.where(m.nba_in_window, 1, 0))
m["made_it"] = m.outcome > 0
m.to_csv(BASE + "master_nil_draft_v2.csv", index=False)

pre, post = m[m.nil_era == "pre_nil"], m[m.nil_era == "post_nil"]

def block(title, a, b):
    tbl = np.array([[int(a.sum()), int((~a).sum())], [int(b.sum()), int((~b).sum())]])
    odds, p = stats.fisher_exact(tbl)
    se = np.sqrt(a.mean() * (1 - a.mean()) / len(a) + b.mean() * (1 - b.mean()) / len(b))
    d = b.mean() - a.mean()
    print("%-42s pre %3d/%3d = %5.1f%%   post %3d/%3d = %5.1f%%   diff %+5.1f pp  95%% CI [%+.1f, %+.1f]  p=%.3f"
          % (title, a.sum(), len(a), 100 * a.mean(), b.sum(), len(b), 100 * b.mean(),
             100 * d, 100 * (d - 1.96 * se), 100 * (d + 1.96 * se), p))

print("=" * 118)
print("OUTCOMES, 4-year window, both cohorts")
print("=" * 118)
block("PRIMARY  drafted", pre.drafted, post.drafted)
block("SECONDARY  undrafted but reached NBA", pre.nba_in_window & ~pre.drafted, post.nba_in_window & ~post.drafted)
block("COMBINED  drafted or reached NBA", pre.made_it, post.made_it)
print()

print("=== three-level outcome ===")
ct = pd.crosstab(m.outcome, m.nil_era)[["pre_nil", "post_nil"]]
ct.index = ["0 neither", "1 NBA undrafted", "2 drafted"]
print(ct)
print()
print("chi-square 3x2: p = %.3f" % stats.chi2_contingency(ct.values)[1])
print()

print("=" * 118)
print("WHY THE WINDOW MATTERS — the same data without it")
print("=" * 118)
ev_pre = (pre.nba_ever == "Y") | pre.drafted
ev_post = (post.nba_ever == "Y") | post.drafted
block("UNWINDOWED  drafted or ever reached NBA", ev_pre, ev_post)
print()
print("late NBA arrivals (outside window), by cohort:")
print(m[m.nba_late].groupby("recruit_class_year").size().to_string())
print()
print("  The 2018 cohort has 9 players who reached the NBA at 5-7 years post-HS.")
print("  The 2021 cohort structurally cannot have any yet - year 5 has not happened.")
print("  That asymmetry is entirely an artefact of elapsed time, and it is what an")
print("  unwindowed 'ever went pro' variable would have silently imported.")
print()

print("=" * 118)
print("COMBINED OUTCOME BY COMPOSITE-SCORE BAND")
print("=" * 118)
for b in sorted(m.score_band.unique()):
    s = m[m.score_band == b]
    a, c = s[s.nil_era == "pre_nil"].made_it, s[s.nil_era == "post_nil"].made_it
    tt = np.array([[c.sum(), len(c) - c.sum()], [a.sum(), len(a) - a.sum()]])
    _, pv = stats.fisher_exact(tt)
    print("%-18s pre %2d/%2d = %5.1f%%   post %2d/%2d = %5.1f%%   diff %+6.1f pp   p=%.3f"
          % (b, a.sum(), len(a), 100 * a.mean(), c.sum(), len(c), 100 * c.mean(),
             100 * (c.mean() - a.mean()), pv))
print()

print("=== power on the combined outcome ===")
def power(p1, p2, n1, n2, al=0.05):
    p = (p1 * n1 + p2 * n2) / (n1 + n2)
    se0 = np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    se1 = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    z = stats.norm.ppf(1 - al / 2)
    return 1 - stats.norm.cdf((z * se0 - abs(p1 - p2)) / se1) + stats.norm.cdf((-z * se0 - abs(p1 - p2)) / se1)
base = pre.made_it.mean()
mde = next(d for d in np.arange(0.01, 0.5, 0.005) if power(base, base + d, 150, 150) >= 0.80)
print("base rate %.1f%%  ->  minimum detectable effect at 80%% power: %.1f pp" % (100 * base, 100 * mde))
print("(primary draft-only outcome was 15.0 pp; the combined outcome is slightly better powered")
print(" because the base rate is closer to 50%)")
