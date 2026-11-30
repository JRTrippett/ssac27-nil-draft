"""
Four-cohort dataset: HS classes 2018, 2019, 2020 (all pre-NIL) and 2021 (post-NIL).
600 players. Outcome = drafted within 4 years of HS class.

Purpose: measure natural year-to-year variation in draft conversion among pre-NIL
classes, so the 2018-vs-2021 difference can be judged against a real baseline,
and run a placebo test on adjacent pre-NIL pairs.
"""
import difflib, os, re, sys, unicodedata
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draft_lists import DRAFTS
from composite_2019_2020 import RECRUITS_2019, RECRUITS_2020, ALIASES, NOT_THE_DRAFTED_PLAYER

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data") + os.sep
WINDOW = 4
SUF = {"jr", "sr", "ii", "iii", "iv", "v"}

def norm(n):
    s = unicodedata.normalize("NFKD", str(n))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("ё", "e")
    s = re.sub(r"[^\w\s]", "", s).lower()
    return " ".join(p for p in s.split() if p not in SUF)

# ---- recruits: 2018/2021 from the verified master, 2019/2020 newly pulled ----
old = pd.read_csv(BASE + "master_nil_draft.csv")[
    ["player_name", "recruit_class_year", "composite_rank_national", "composite_score"]]
new = pd.DataFrame(RECRUITS_2019 + RECRUITS_2020,
                   columns=["player_name", "recruit_class_year",
                            "composite_rank_national", "composite_score"])
rec = pd.concat([old, new], ignore_index=True)
rec["nil_era"] = np.where(rec.recruit_class_year >= 2021, "post_nil", "pre_nil")
rec["key"] = rec.player_name.map(norm).map(lambda k: ALIASES.get(k, k))
assert len(rec) == 600

# ---- draft index ----
didx = {}
for y, picks in DRAFTS.items():
    for i, p in enumerate(picks):
        didx.setdefault(norm(p), []).append((y, i + 1))

rows = []
for _, p in rec.iterrows():
    hits = [] if (p.key, p.recruit_class_year) in NOT_THE_DRAFTED_PLAYER else didx.get(p.key, [])
    elig = sorted([(y, pk) for y, pk in hits if 0 <= y - p.recruit_class_year <= WINDOW])
    if elig:
        y, pk = elig[0]
        rows.append(dict(drafted=True, draft_year=y, draft_pick_overall=pk,
                         draft_round=1 if pk <= 30 else 2,
                         years_since_hs_class=y - p.recruit_class_year))
    else:
        rows.append(dict(drafted=False, draft_year=pd.NA, draft_pick_overall=pd.NA,
                         draft_round=pd.NA, years_since_hs_class=pd.NA))
m = pd.concat([rec.reset_index(drop=True), pd.DataFrame(rows)], axis=1)

# ---- SAFEGUARD: fuzzy scan for aliases not yet handled ----
print("=" * 100)
print("ALIAS SAFEGUARD: near-miss scan (undrafted recruits vs unmatched picks in their window)")
print("=" * 100)
matched_keys = set(m[m.drafted].key)
# Pairs reviewed and confirmed to be different people (Nov 8, 2026):
#   Jordan Brown (2018, Nevada) vs Jordan Bone (Tennessee, 2019 #57)
#   Jaylen Hoard (2018, Wake Forest) vs Jaylen Hands (UCLA, 2019 #56)
#   Jaylin Williams (2019, Auburn) vs Jalen Williams (Santa Clara, 2022 #12)  (Nov 12, 2026)
CONFIRMED_DIFFERENT = {("jordan brown", "jordan bone"), ("jaylen hoard", "jaylen hands"),
                       ("jaylin williams", "jalen williams")}
flags = []
for cls in sorted(m.recruit_class_year.unique()):
    und = m[(m.recruit_class_year == cls) & (~m.drafted)]
    pool = []
    for y in range(cls, cls + WINDOW + 1):
        for pk_name in DRAFTS.get(y, []):
            k = norm(pk_name)
            if k not in matched_keys:
                pool.append((k, pk_name, y))
    for _, r in und.iterrows():
        close = difflib.get_close_matches(r.key, [p[0] for p in pool], n=1, cutoff=0.82)
        if close and (r.key, close[0]) not in CONFIRMED_DIFFERENT:
            hit = next(p for p in pool if p[0] == close[0])
            flags.append((r.player_name, int(cls), int(r.composite_rank_national), hit[1], hit[2]))
if flags:
    print(pd.DataFrame(flags, columns=["recruit", "class", "rank", "possible_draft_match",
                                       "draft_year"]).to_string(index=False))
    print("\n^^ review these. If any is a real match, add it to ALIASES and rerun.")
else:
    print("no near-misses above 0.82 similarity - name matching looks complete")
print()

m.to_csv(BASE + "master_4cohort.csv", index=False)

# ---- results ----
print("=" * 100)
print("DRAFT CONVERSION WITHIN 4 YEARS, BY HS CLASS")
print("=" * 100)
g = m.groupby("recruit_class_year").agg(n=("drafted", "size"), drafted=("drafted", "sum"))
g["rate"] = g.drafted / g.n
g["era"] = ["pre_nil", "pre_nil", "pre_nil", "post_nil"]
for cls, r in g.iterrows():
    lo, hi = stats.binomtest(int(r.drafted), int(r.n)).proportion_ci(0.95)
    print("  %d  %-9s %3d/%3d = %5.1f%%   95%% CI [%.1f, %.1f]"
          % (cls, r.era, r.drafted, r.n, 100 * r.rate, 100 * lo, 100 * hi))
print()

pre = g[g.era == "pre_nil"]
print("PRE-NIL BASELINE VARIATION (2018, 2019, 2020):")
print("  rates: %s" % ", ".join("%.1f%%" % (100 * v) for v in pre.rate))
print("  range: %.1f pp   sd: %.1f pp   mean: %.1f%%"
      % (100 * (pre.rate.max() - pre.rate.min()), 100 * pre.rate.std(ddof=1), 100 * pre.rate.mean()))
post_rate = g.loc[2021, "rate"]
print("  post-NIL (2021): %.1f%%" % (100 * post_rate))
print("  post-NIL vs pre-NIL mean: %+.1f pp" % (100 * (post_rate - pre.rate.mean())))
print("  is post-NIL inside the pre-NIL range? %s"
      % ("YES" if pre.rate.min() <= post_rate <= pre.rate.max() else "NO"))
print()

print("PLACEBO TESTS (pre-NIL pairs, where no policy changed):")
import itertools
for a, b in itertools.combinations([2018, 2019, 2020], 2):
    A = m[m.recruit_class_year == a].drafted
    B = m[m.recruit_class_year == b].drafted
    tt = np.array([[int(A.sum()), int((~A).sum())], [int(B.sum()), int((~B).sum())]])
    print("  %d vs %d:  %+5.1f pp   Fisher p = %.3f" %
          (a, b, 100 * (B.mean() - A.mean()), stats.fisher_exact(tt)[1]))
print()
print("REAL TEST (pooled pre-NIL vs post-NIL):")
A = m[m.nil_era == "pre_nil"].drafted
B = m[m.nil_era == "post_nil"].drafted
tt = np.array([[int(A.sum()), int((~A).sum())], [int(B.sum()), int((~B).sum())]])
se = np.sqrt(A.mean() * (1 - A.mean()) / len(A) + B.mean() * (1 - B.mean()) / len(B))
d = B.mean() - A.mean()
print("  pre %d/%d = %.1f%%   post %d/%d = %.1f%%   diff %+.1f pp  95%% CI [%+.1f, %+.1f]  p = %.3f"
      % (A.sum(), len(A), 100 * A.mean(), B.sum(), len(B), 100 * B.mean(),
         100 * d, 100 * (d - 1.96 * se), 100 * (d + 1.96 * se), stats.fisher_exact(tt)[1]))
print()
mde = None
def power(p1, p2, n1, n2, al=0.05):
    p = (p1 * n1 + p2 * n2) / (n1 + n2)
    se0 = np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    se1 = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    z = stats.norm.ppf(1 - al / 2)
    return 1 - stats.norm.cdf((z * se0 - abs(p1 - p2)) / se1) + stats.norm.cdf((-z * se0 - abs(p1 - p2)) / se1)
base = A.mean()
mde = next(x for x in np.arange(0.01, 0.4, 0.005) if power(base, base + x, 450, 150) >= 0.80)
print("  MDE at 80%% power (450 pre vs 150 post): %.1f pp   (was 15.0 pp with 150 vs 150)" % (100 * mde))
