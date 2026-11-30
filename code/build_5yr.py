"""
Five-year window, four cohorts (HS classes 2018-2021), using the 2026 draft.

Why: the 2026 draft (June 2026) gives the 2021 class its fifth draft. With it,
every cohort can be observed for drafts 0-5 years after the HS class, so the
window widens from 4 to 5 years and stays symmetric.

Also fits a discrete-time hazard model (person-year logit) of time to draft,
which is the survival upgrade planned for the full paper.

Run after build_4cohort.py. Reads data/master_4cohort.csv, writes
data/master_4cohort_w5.csv.
"""
import os, re, sys, unicodedata
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from draft_lists import DRAFTS
from draft_2026 import DRAFT_2026
from composite_2019_2020 import NOT_THE_DRAFTED_PLAYER

BASE = os.path.join(HERE, "..", "data") + os.sep
SUF = {"jr", "sr", "ii", "iii", "iv", "v"}


def norm(n):
    s = unicodedata.normalize("NFKD", str(n))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("ё", "e")
    s = re.sub(r"[^\w\s]", "", s).lower()
    return " ".join(p for p in s.split() if p not in SUF)


D = dict(DRAFTS)
D[2026] = DRAFT_2026
idx = {}
for y, picks in D.items():
    for i, p in enumerate(picks):
        idx.setdefault(norm(p), []).append((y, i + 1))

m = pd.read_csv(BASE + "master_4cohort.csv")


def first_pick(r):
    hits = [] if (r.key, r.recruit_class_year) in NOT_THE_DRAFTED_PLAYER else idx.get(r.key, [])
    h = sorted(x for x in hits if x[0] >= r.recruit_class_year)
    return pd.Series({"k": h[0][0] - r.recruit_class_year, "pk": h[0][1]} if h
                     else {"k": np.nan, "pk": np.nan})


m[["k", "pk"]] = m.apply(first_pick, axis=1)
assert ((m.k <= 4) == m.drafted).all(), "4-year result no longer matches build_4cohort"
m["drafted_5yr"] = m.k <= 5
m["post"] = (m.recruit_class_year == 2021).astype(int)
m["cs"] = (m.composite_score - m.composite_score.mean()) * 100   # per 0.01 of rating
m["trend"] = m.recruit_class_year - 2018

print("=" * 90)
print("DRAFT CONVERSION, 4- vs 5-YEAR WINDOW")
print("=" * 90)
for W in (4, 5):
    d = m.k <= W
    rates = d.groupby(m.recruit_class_year).mean()
    print(f"{W}-yr: " + "  ".join(f"{c} {int(d[m.recruit_class_year == c].sum())}/150={r:.1%}"
                                  for c, r in rates.items()))
    print(f"      sd of rates {rates.std(ddof=1):.1%} vs binomial noise "
          f"{np.sqrt(rates.mean() * (1 - rates.mean()) / 150):.1%}")

print("\nyear-5 picks (only visible with the 2026 draft for the 2021 class):")
print(m[m.k == 5][["player_name", "recruit_class_year", "composite_rank_national", "pk"]]
      .sort_values(["recruit_class_year", "pk"]).to_string(index=False))

pre, post = m[m.post == 0].drafted_5yr, m[m.post == 1].drafted_5yr
p0, p1 = pre.mean(), post.mean()
se = np.sqrt(p1 * (1 - p1) / len(post) + p0 * (1 - p0) / len(pre))
diff = p1 - p0
print(f"\npooled pre-NIL {pre.sum()}/{len(pre)} = {p0:.1%}   post-NIL {post.sum()}/{len(post)} = {p1:.1%}")
print(f"diff {diff:+.1%}  95% CI [{diff - 1.96 * se:+.1%}, {diff + 1.96 * se:+.1%}]  "
      f"Fisher p = {stats.fisher_exact(pd.crosstab(m.post, m.drafted_5yr))[1]:.3f}")
print("TOST ladder:")
for mar in (.15, .125, .10, .075, .05):
    p = max(1 - stats.norm.cdf((diff + mar) / se), stats.norm.cdf((diff - mar) / se))
    print(f"  +/-{mar:.1%}  p = {p:.3f}  {'equivalent' if p < .05 else 'not established'}")

print("\n" + "=" * 90)
print("DISCRETE-TIME HAZARD OF BEING DRAFTED (person-years 1-5 after HS class)")
print("=" * 90)
rows = []
for _, r in m.iterrows():
    for k in range(0, 6):
        ev = int(r.k == k)
        rows.append(dict(k=k, ev=ev, post=r.post, cs=r.cs, trend=r.trend))
        if ev:
            break
pp = pd.DataFrame(rows)
pp = pp[pp.k >= 1]          # year 0 (prep-to-pro) has 2 events in 600; dropped as too sparse
pp["yr1"] = (pp.k == 1).astype(int)


def orline(fit, term, label):
    lo, hi = np.exp(fit.conf_int().loc[term])
    print(f"  {label:<38} OR {np.exp(fit.params[term]):.2f}  [{lo:.2f}, {hi:.2f}]  p = {fit.pvalues[term]:.3f}")


f1 = smf.logit("ev ~ C(k) + cs + post", pp).fit(disp=0)
orline(f1, "post", "post-NIL (year FE + score)")
f2 = smf.logit("ev ~ C(k) + cs + trend + post", pp).fit(disp=0)
orline(f2, "trend", "linear cohort trend")
orline(f2, "post", "post-NIL net of trend")
f3 = smf.logit("ev ~ C(k) + cs + post + post:yr1", pp).fit(disp=0)
orline(f3, "post:yr1", "post-NIL x year-1 (timing shift)")

print("\nhazard table (drafted in year k / still undrafted entering year k):")
for c, g in m.groupby("recruit_class_year"):
    risk, cells = 150, []
    for k in range(6):
        n = int((g.k == k).sum())
        cells.append(f"{k}:{n}/{risk}")
        risk -= n
    print(f"  {c}  " + "  ".join(cells))

m.drop(columns=["cs", "trend"]).to_csv(BASE + "master_4cohort_w5.csv", index=False)
print("\nwrote data/master_4cohort_w5.csv")
