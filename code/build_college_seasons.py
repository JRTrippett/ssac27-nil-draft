"""
College seasons for all 600 recruits (added Nov 12, 2026).

Source: Barttorvik D-I player-season files, 2018-19 through 2025-26
(https://barttorvik.com/getadvstats.php?year=YYYY&csv=1), cached in
data/barttorvik/. Each row is one player-season with a player id that is
stable across seasons and schools.

Matching: normalised name, first D-I season 1 to 3 years after the HS class,
ties broken toward a first season of class + 1. Same-name ties that timing
cannot break are resolved by hand in PICK. Everything else is left unmatched.

"Seasons" are seasons PLAYED. Redshirt and injury years do not count, and
JUCO or other non-D-I seasons are not in the source.

Run after build_appearance.py. Writes data/master_4cohort_college.csv.
"""
import os, re, sys, glob, unicodedata, urllib.request
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "data") + os.sep
BT = BASE + "barttorvik" + os.sep
os.makedirs(BT, exist_ok=True)
for y in range(2019, 2027):
    f = BT + f"{y}.csv"
    if not os.path.exists(f) or os.path.getsize(f) < 100000:
        req = urllib.request.Request(f"https://barttorvik.com/getadvstats.php?year={y}&csv=1",
                                     headers={"User-Agent": "Mozilla/5.0"})
        open(f, "wb").write(urllib.request.urlopen(req, timeout=60).read())

SUF = r"\b(jr|sr|ii|iii|iv|v)\b\.?"
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(SUF, "", s)
    s = re.sub(r"[^a-z ]", "", s.replace("-", ""))
    return re.sub(r"\s+", " ", s).strip()

b = pd.concat([pd.read_csv(f, header=None, dtype=str) for f in sorted(glob.glob(BT + "*.csv"))],
              ignore_index=True)
b = b.rename(columns={0: "name", 1: "team", 2: "conf", 3: "gp", 31: "season", 32: "pid",
                      33: "home", 66: "dob"})
b["season"] = b.season.astype(int)
b["gp"] = pd.to_numeric(b.gp, errors="coerce")
b["key"] = b.name.map(norm)

# recruit name -> name used in the college data
ALIAS = {"nahshon hyland": "bones hyland", "santiago aldama": "santi aldama",
         "cameron thomas": "cam thomas", "osasere ighodaro": "oso ighodaro",
         "konieczny": "jr konieczny", "josh primo": "joshua primo",
         "simisola shittu": "simi shittu", "robert phinisee": "rob phinisee",
         "keyshawn embery": "keyshawn emberysimpson", "kk robinson": "khalen robinson"}
# same-name ties resolved by hand (recruit, class) -> Barttorvik player id
PICK = {("C.J. Walker", 2019): "71681",        # Oregon, UCF, East Carolina
        ("Justin Moore", 2019): "71676",       # Villanova
        ("Chris Harris Jr.", 2019): "71361",   # Oklahoma State
        ("Tre Williams", 2019): "70552",       # Minnesota, Oregon State
        ("David Jones", 2020): "74217",        # DePaul, St. John's, Memphis
        ("Carlos Rosario", 2020): "72278",     # Washington State
        ("Devin Carter", 2021): "75553",       # South Carolina, Providence
        ("Marcus Watson", 2019): "71362"}      # Oklahoma St. (no games), New Mexico St., NC A&T

d = pd.read_csv(BASE + "master_4cohort_appearance.csv")
bykey = b.groupby("key")
rows, review = [], []
for _, r in d.iterrows():
    k0 = norm(r.player_name)
    c = [bykey.get_group(k) for k in {k0, ALIAS.get(k0, k0)} if k in bykey.groups]
    base = dict(player_name=r.player_name, recruit_class_year=r.recruit_class_year)
    if not c:
        rows.append({**base, "college_match": "no_d1_record"}); continue
    c = pd.concat(c).drop_duplicates(["pid", "season"])
    good = [(pid, g, g.season.min() - r.recruit_class_year) for pid, g in c.groupby("pid")
            if 1 <= g.season.min() - r.recruit_class_year <= 3]
    if len(good) > 1 and any(x[2] == 1 for x in good):
        good = [x for x in good if x[2] == 1]
    if (r.player_name, r.recruit_class_year) in PICK:
        good = [x for x in good if x[0] == PICK[(r.player_name, r.recruit_class_year)]]
    if not good:
        rows.append({**base, "college_match": "no_d1_record"}); continue
    if len(good) > 1:
        review.append((r.player_name, r.recruit_class_year, [sorted(set(g.team)) for _, g, _ in good]))
        rows.append({**base, "college_match": "needs_review"}); continue
    pid, g, lag = good[0]
    g = b[b.pid == pid].sort_values("season")   # all seasons for this id, whatever the spelling
    teams = list(dict.fromkeys(g.team))
    out = {**base, "college_match": "ok", "bt_pid": pid, "bt_name": g.name.iloc[0],
           "first_school": teams[0], "first_conf": g.conf.iloc[0], "schools": "; ".join(teams),
           "n_schools": len(teams), "first_college_season": int(g.season.min()),
           "last_college_season": int(g.season.max()), "college_seasons": g.season.nunique(),
           "dob": g.dob.dropna().iloc[0] if g.dob.notna().any() else None,
           "hometown": g.home.iloc[0]}
    w = g[(g.season - r.recruit_class_year).between(1, 5)]
    for k in range(1, 6):
        out[f"played_cbb_y{k}"] = bool((w.season - r.recruit_class_year == k).any())
    out["cbb_seasons_y1_5"] = w.season.nunique()
    out["transferred_y1_5"] = w.team.nunique() > 1
    rows.append(out)

m = d.merge(pd.DataFrame(rows), on=["player_name", "recruit_class_year"], how="left")
for k in range(1, 6):
    m[f"played_cbb_y{k}"] = m[f"played_cbb_y{k}"].eq(True)
m["cbb_seasons_y1_5"] = m.cbb_seasons_y1_5.fillna(0).astype(int)
m["transferred_y1_5"] = m.transferred_y1_5.eq(True)
# Privacy: the published files keep date of birth only for drafted players (needed for draft age,
# and already public on draft records) and drop hometown, which no analysis uses.
m.loc[~m.drafted.astype(bool), "dob"] = None
m = m.drop(columns=["hometown"])
m.to_csv(BASE + "master_4cohort_college.csv", index=False)

print(m.college_match.value_counts().to_string())
print("needs review:", review)
# check: enrolled schools against B-Ref colleges where both exist
def nz(x): return norm(x).replace("state", "st").replace("university", "").replace("north carolina", "unc").replace("uconn", "connecticut")
ok = m[(m.college_match == "ok") & m.bref_colleges.notna()]
bad = ok[~ok.apply(lambda r: any(nz(t)[:5] in nz(r.bref_colleges) for t in r.schools.split("; ")), axis=1)]
print("\nB-Ref college vs college-data school conflicts (should be empty):")
print(bad[["player_name", "recruit_class_year", "bref_colleges", "schools"]].to_string(index=False))
print("\n% of class playing D-I in year k after HS:")
print((100 * m.groupby("recruit_class_year")[[f"played_cbb_y{k}" for k in range(1, 6)]].mean()).round(1).to_string())
print("\nwrote data/master_4cohort_college.csv")
