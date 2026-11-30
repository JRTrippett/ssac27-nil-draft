"""
Sensitivity: drop recruits who skipped college basketball entirely, then rerun
the primary (played an NBA game) and secondary (drafted) comparisons.

Why: G League Ignite (2020-24), Overtime Elite (from 2021) and the NBL Next
Stars route pulled some top recruits out of college. If those routes were
concentrated after NIL, they could hide a change in what happens to recruits
who did go to college.

How the list was built (Nov 8, 2026):
  1. Every recruit who reached the NBA with no college listed in the
     Basketball-Reference player index (data/bref_player_index_2026-08-03.csv).
  2. Recruits on the 2020-21 and 2021-22 G League Ignite rosters (StatsCrew,
     RealGM) or the 2021-22 Overtime Elite roster (OTE announcement, Zagsblog,
     Sept 7, 2021) who never reached the NBA.
Players who went to a junior college (MarJon Beauchamp) or Canadian college
(Karim Mane) count as college. The list is complete for recruits who reached
the NBA. For recruits who never did, it covers Ignite and OTE but could miss
someone who went straight overseas and never surfaced.
"""
import os
import numpy as np, pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_csv(os.path.join(HERE, "..", "data", "master_4cohort_appearance.csv"))

NON_COLLEGE = {
    ("Anfernee Simons", 2018): "prep school (IMG Academy) to draft",
    ("Darius Bazley", 2018): "skipped Syracuse; trained independently",
    ("RJ Hampton", 2019): "NBL Next Stars (New Zealand Breakers)",
    ("LaMelo Ball", 2019): "NBL Next Stars (Illawarra Hawks)",
    ("Jalen Lecque", 2019): "prep school (Brewster Academy) to pro",
    ("Jalen Green", 2020): "G League Ignite",
    ("Jonathan Kuminga", 2020): "G League Ignite",
    ("Daishen Nix", 2020): "G League Ignite",
    ("Isaiah Todd", 2020): "G League Ignite",
    ("Kai Sotto", 2020): "G League Ignite signing, then NBL",
    ("Josh Hall", 2020): "prep school (Moravian Prep) to pro",
    ("Kenyon Martin", 2020): "prep school (IMG Academy) to draft",
    ("Jaden Hardy", 2021): "G League Ignite",
    ("Scoot Henderson", 2021): "G League Ignite",
    ("Michael Foster", 2021): "G League Ignite",
    ("Fanbo Zeng", 2021): "G League Ignite",
    ("Dominick Barlow", 2021): "Overtime Elite",
}
keys = set(NON_COLLEGE)
found = {(r.player_name, r.recruit_class_year) for r in m.itertuples()} & keys
assert found == keys, f"names not found in data: {keys - found}"

m["non_college"] = [(r.player_name, r.recruit_class_year) in keys for r in m.itertuples()]
print("Recruits who skipped college basketball, by class:")
for c, g in m[m.non_college].groupby("recruit_class_year"):
    print(f"  {c}: {len(g)}  played an NBA game: {int(g.played.sum())}  drafted: {int(g.drafted.sum())}  "
          f"({', '.join(g.player_name)})")


def compare(df, col, label):
    post, pre = df[df.recruit_class_year == 2021][col], df[df.recruit_class_year < 2021][col]
    p0, p1 = pre.mean(), post.mean()
    se = np.sqrt(p0 * (1 - p0) / len(pre) + p1 * (1 - p1) / len(post))
    d = p1 - p0
    fp = stats.fisher_exact([[post.sum(), len(post) - post.sum()], [pre.sum(), len(pre) - pre.sum()]])[1]
    tight = min((mar for mar in (.05, .075, .10, .125, .15)
                 if max(1 - stats.norm.cdf((d + mar) / se), stats.norm.cdf((d - mar) / se)) < .05), default=None)
    rates = "  ".join(f"{c} {100 * g[col].mean():.1f}%" for c, g in df.groupby("recruit_class_year"))
    print(f"  {label:<34} {rates}")
    print(f"  {'':<34} 2021 vs pooled pre-NIL: {100 * p1:.1f}% vs {100 * p0:.1f}%, diff {100 * d:+.1f} pp, "
          f"Fisher p = {fp:.2f}, equivalent within " + (f"±{100 * tight:g} pp" if tight else "no margin tested"))


print("\nAll 600 recruits:")
compare(m, "played", "played an NBA game (primary)")
compare(m, "drafted", "drafted within 4 years (secondary)")
c = m[~m.non_college]
print(f"\nCollege route only ({len(c)} recruits):")
compare(c, "played", "played an NBA game (primary)")
compare(c, "drafted", "drafted within 4 years (secondary)")
