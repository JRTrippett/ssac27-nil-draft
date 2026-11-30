"""
NBA regular-season games and minutes inside the window, for every recruit who
played (added Nov 17, 2026).

Source: Basketball-Reference league totals pages, 2018-19 through 2025-26
(/leagues/NBA_YYYY_totals.html), cached in data/bref_totals/. Only the
regular-season table (id="totals_stats") is read; the page also carries a
playoffs table. Traded players keep the combined "2TM"/"3TM" row.

Matching: B-Ref name (or recruit name), and the player's first season on these
pages must equal nba_first_season from build_appearance.py. Exactly one B-Ref
id must qualify, or the script stops.

Window: seasons ending no later than HS class + 5, the same as `played`.
Note: 2019-20 and 2020-21 were shortened seasons (COVID), which touches the
2018 to 2020 classes slightly more than 2021.

Run after build_college_seasons.py. Writes data/master_4cohort_final.csv.
"""
import os, re, time, unicodedata, urllib.request
import numpy as np, pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "data") + os.sep
CACHE = BASE + "bref_totals" + os.sep
os.makedirs(CACHE, exist_ok=True)
WINDOW = 5
ALIAS = {"jeenathan williams": "nate williams"}

rows = []
for y in range(2019, 2027):
    f = CACHE + f"NBA_{y}_totals.html"
    if not os.path.exists(f):
        req = urllib.request.Request(f"https://www.basketball-reference.com/leagues/NBA_{y}_totals.html",
                                     headers={"User-Agent": "Mozilla/5.0"})
        open(f, "wb").write(urllib.request.urlopen(req, timeout=60).read()); time.sleep(5)
    h = open(f, encoding="utf-8").read()
    a, b = h.index('id="totals_stats"'), h.find('id="totals_stats_post"')
    h = h[a:b if b > 0 else None]
    clean = lambda s: re.sub("<[^>]+>", "", str(s)).strip()
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", h, flags=re.S):
        c = dict(re.findall(r'data-stat="([a-z_0-9]+)"[^>]*>(.*?)</t[dh]>', r, flags=re.S))
        if "name_display" not in c or clean(c["name_display"]) == "Player":
            continue
        pid = re.search(r"/players/\w/(\w+)\.html", c["name_display"])
        rows.append(dict(season=y, name=clean(c["name_display"]), bref_id=pid.group(1) if pid else None,
                         team=clean(c.get("team_name_abbr")), g=clean(c.get("games")), mp=clean(c.get("mp"))))
t = pd.DataFrame(rows)
t["g"], t["mp"] = pd.to_numeric(t.g, errors="coerce"), pd.to_numeric(t.mp, errors="coerce")
t["multi"] = t.team.str.match(r"^\dTM$")
t = t.sort_values("multi", ascending=False).drop_duplicates(["season", "bref_id"])

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", "", s.replace("-", ""))).strip()
t["nk"] = t.name.map(norm)

m = pd.read_csv(BASE + "master_4cohort_college.csv")
out = []
for _, r in m[m.nba_first_season.notna()].iterrows():
    k = norm(r.bref_name if isinstance(r.bref_name, str) else r.player_name)
    k = ALIAS.get(k, k)
    g = t[t.nk == k]
    first = g.groupby("bref_id").season.min()
    ids = first[first == r.nba_first_season].index
    assert len(ids) == 1, f"{r.player_name} {r.recruit_class_year}: {len(ids)} B-Ref ids"
    gg = g[g.bref_id == ids[0]]
    w = gg[gg.season <= r.recruit_class_year + WINDOW]
    out.append(dict(player_name=r.player_name, recruit_class_year=r.recruit_class_year, bref_id=ids[0],
                    nba_games_window=int(w.g.sum()), nba_min_window=float(w.mp.sum()),
                    nba_games_thru_2026=int(gg.g.sum())))
m = m.merge(pd.DataFrame(out), on=["player_name", "recruit_class_year"], how="left")
for c in ("nba_games_window", "nba_min_window", "nba_games_thru_2026"):
    m[c] = m[c].fillna(0)
assert (m.played == (m.nba_games_window >= 1)).all(), "games and played flag disagree"
m.to_csv(BASE + "master_4cohort_final.csv", index=False)

post = m.recruit_class_year == 2021
print("2021 vs pooled 2018-20, by NBA games inside the window")
for thr in (1, 10, 20, 41, 82):
    x = m.nba_games_window >= thr
    a, b = x[post], x[~post]
    p1, p0 = a.mean(), b.mean(); d = p1 - p0
    se = np.sqrt(p1 * (1 - p1) / len(a) + p0 * (1 - p0) / len(b))
    by = x.groupby(m.recruit_class_year).sum().astype(int).tolist()
    print(f"  >= {thr:>2} games  {by}  2021 {p1:.1%} vs {p0:.1%}  diff {d:+.1%}  "
          f"95% CI {d - 1.96 * se:+.1%} to {d + 1.96 * se:+.1%}")
print("wrote data/master_4cohort_final.csv")
