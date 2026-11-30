"""
Outcome = played in an NBA regular-season game, for all 600 recruits.

Why: the draft is a front-office forecast. Playing in a game is the realised
outcome. It also catches undrafted players who reach the league and drops
drafted players who never play.

Source: Basketball-Reference player index pages (/players/a/ ... /players/z/),
saved as PDFs on 2026-08-03 and parsed by parse_bref_index.py into
data/bref_player_index_2026-08-03.csv. That covers seasons through 2025-26.
"From" is the season-ending year of a player's first NBA game.

Window: first game by the season ending class + 5. That matches the 4-year
draft window: a player drafted 4 years after his HS class debuts in the season
ending class + 5. For the 2021 class that is 2025-26, the last complete season.

Matching: normalised name (repo aliases applied), and first season between
class + 1 and class + 9 so older same-name players can't match. Every recruit
had at most one plausible match. Validated against the hand-verified
nba_appearance_filled.csv (230 undrafted 2018/2021 recruits): 229/230 agree,
and debut year agrees on all 36 shared positives. The disagreement is AJ Green
(2018, #81, Northern Iowa). The hand file says N; the index lists A.J. Green,
Northern Iowa, 2023-2026. The index is right.

Run after build_4cohort.py. Writes data/master_4cohort_appearance.csv.
"""
import os, re, sys, unicodedata
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from composite_2019_2020 import ALIASES, NOT_THE_NBA_PLAYER

BASE = os.path.join(HERE, "..", "data") + os.sep
WINDOW = 5          # first game by season ending class + 5  (= 4-year draft window)
SUF = {"jr", "sr", "ii", "iii", "iv", "v"}


def norm(n):
    s = unicodedata.normalize("NFKD", str(n))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("ё", "e")
    s = re.sub(r"[^\w\s]", "", s).lower()
    return " ".join(p for p in s.split() if p not in SUF)


# Near-miss review (Nov 8, 2026): every unmatched recruit was compared with
# unmatched B-Ref players whose first season was plausible for his class
# (fuzzy name >= 0.75, or same surname and first initial). All pairs were
# different people except one probable match, left unapplied until checked:
#   David Jones (2020, #144) ~ "David Jones Garcia" (DePaul, St. John's, Memphis),
#   first season 2025-26 = class + 6, outside the window either way.
# Checked and not an omission: M.J. Walker (Florida State) is a 2017 recruit.
PENDING_REVIEW = {("david jones", 2020): "david jones garcia"}

idx = pd.read_csv(BASE + "bref_player_index_2026-08-03.csv")
idx["key"] = idx.name.map(norm).map(lambda k: ALIASES.get(k, k))
m = pd.read_csv(BASE + "master_4cohort.csv")

rows = []
for _, r in m.iterrows():
    hits = idx[(idx.key == r.key) & idx.frm.between(r.recruit_class_year + 1, r.recruit_class_year + 9)]
    if (r.key, r.recruit_class_year) in NOT_THE_NBA_PLAYER:
        hits = hits.iloc[0:0]
    assert len(hits) <= 1, f"ambiguous match for {r.player_name} {r.recruit_class_year}"
    h = hits.iloc[0] if len(hits) else None
    rows.append(dict(nba_first_season=h.frm if h is not None else np.nan,
                     bref_name=h["name"] if h is not None else None,
                     bref_colleges=h.colleges if h is not None else None))
m = pd.concat([m, pd.DataFrame(rows)], axis=1)
m["k_debut"] = m.nba_first_season - m.recruit_class_year
m["played"] = m.k_debut <= WINDOW
m["post"] = (m.recruit_class_year == 2021).astype(int)

# --- validation against the hand-verified file ---------------------------------
hv = pd.read_csv(BASE + "nba_appearance_filled.csv")
hv["recruit_class_year"] = hv.recruit_class_year.astype(int)
v = hv.merge(m[["player_name", "recruit_class_year", "nba_first_season"]],
             on=["player_name", "recruit_class_year"])
agree = (v.nba_ever.eq("Y") == v.nba_first_season.notna())
print(f"validation vs hand-verified file: {agree.sum()}/{len(v)} agree")
print(v[~agree][["player_name", "recruit_class_year", "nba_ever", "nba_first_season"]].to_string(index=False))

print("\ndrafted within 4 years but no NBA game by 2025-26:")
print(m[m.drafted & m.nba_first_season.isna()][["player_name", "recruit_class_year", "draft_pick_overall"]]
      .to_string(index=False))
print("drafted within 4 years, first game after the window:")
print(m[m.drafted & (m.k_debut > WINDOW)][["player_name", "recruit_class_year", "draft_pick_overall",
                                           "nba_first_season"]].to_string(index=False))

# --- primary outcome --------------------------------------------------------------
print("\n" + "=" * 90)
print(f"PLAYED IN AN NBA GAME by the season ending HS class + {WINDOW}")
print("=" * 90)
g = m.groupby("recruit_class_year").played.agg(["sum", "mean"])
for c, (s, p) in g.iterrows():
    print(f"  {c}  {int(s)}/150 = {p:.1%}")
r = g["mean"].values
print(f"  sd of rates {r.std(ddof=1):.1%} vs binomial noise {np.sqrt(r.mean() * (1 - r.mean()) / 150):.1%}")

x, n, t = g["sum"].values, np.full(4, 150), np.arange(4)
p = x.sum() / n.sum()
T = (t * (x - n * p)).sum()
V = p * (1 - p) * ((n * t ** 2).sum() - (n * t).sum() ** 2 / n.sum())
print(f"  Cochran-Armitage z = {T / np.sqrt(V):.2f}, p = {2 * stats.norm.sf(abs(T / np.sqrt(V))):.2f}")

post = m[m.post == 1].played
for label, ctrl in (("pooled pre-NIL", m[m.post == 0].played),
                    ("2018", m[m.recruit_class_year == 2018].played)):
    p0, p1 = ctrl.mean(), post.mean()
    se = np.sqrt(p0 * (1 - p0) / len(ctrl) + p1 * (1 - p1) / len(post))
    d = p1 - p0
    fp = stats.fisher_exact([[post.sum(), len(post) - post.sum()], [ctrl.sum(), len(ctrl) - ctrl.sum()]])[1]
    print(f"\n  2021 vs {label}: {p1:.1%} vs {p0:.1%}, diff {d:+.1%} "
          f"(95% CI {d - 1.96 * se:+.1%} to {d + 1.96 * se:+.1%}), Fisher p = {fp:.2f}")
    for mar in (.15, .125, .10, .075, .05):
        tp = max(1 - stats.norm.cdf((d + mar) / se), stats.norm.cdf((d - mar) / se))
        print(f"    TOST +/-{mar:.1%}  p = {tp:.3f}  {'equivalent' if tp < .05 else 'not established'}")

# --- timing: hazard of first NBA game ----------------------------------------------
rows = []
cs = (m.composite_score - m.composite_score.mean()) * 100
for i, r in m.iterrows():
    for k in range(1, WINDOW + 1):
        ev = int(r.k_debut == k)
        rows.append(dict(k=k, ev=ev, post=r.post, cs=cs[i], tr=r.recruit_class_year - 2018))
        if ev:
            break
pp = pd.DataFrame(rows)
pp = pp[pp.k >= 2]          # season class+1 has 5 prep-to-pro debuts in 600; too sparse
f1 = smf.logit("ev ~ C(k) + cs + post", pp).fit(disp=0)
f2 = smf.logit("ev ~ C(k) + cs + tr + post", pp).fit(disp=0)
lo, hi = np.exp(f1.conf_int().loc["post"])
print(f"\nhazard of first NBA game (seasons class+2 .. class+{WINDOW}, season FE + rating):")
print(f"  post-NIL OR {np.exp(f1.params.post):.2f} (95% CI {lo:.2f} to {hi:.2f}), p = {f1.pvalues.post:.2f}")
print(f"  net of linear cohort trend: OR {np.exp(f2.params.post):.2f}, p = {f2.pvalues.post:.2f}")
print("  share of cohort debuting in season class+2 (one-and-done rookie year): " +
      ", ".join(f"{c} {v:.1%}" for c, v in m.assign(e=m.k_debut == 2).groupby("recruit_class_year").e.mean().items()))

m.drop(columns=["post"]).to_csv(BASE + "master_4cohort_appearance.csv", index=False)
print("\nwrote data/master_4cohort_appearance.csv")
