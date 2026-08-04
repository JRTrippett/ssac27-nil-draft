"""
Builds the corrected master dataset: 300 players (247Sports Composite top 150
for HS classes 2018 and 2021) joined to NBA draft outcomes.

Inputs  : composite_scores_2018.csv, composite_scores_2021.csv (verified pulls)
          draft_lists.py (basketball-reference, 2018-2025)
Output  : master_nil_draft.csv
Window  : draft must fall within 4 years of the HS class (see README section 3)
"""
import os, re, sys, unicodedata
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draft_lists import DRAFTS

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data") + os.sep
WINDOW = 4

SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "v"}

def norm(name):
    """Lowercase, strip diacritics/punctuation/generational suffixes."""
    s = unicodedata.normalize("NFKD", str(name))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("ё", "e").replace("Ё", "E")
    s = re.sub(r"[^\w\s]", "", s).lower()
    parts = [p for p in s.split() if p not in SUFFIXES]
    return " ".join(parts)

# ---- draft lookup: normalized name -> list of (year, pick) ----
draft_index = {}
for year, picks in DRAFTS.items():
    for i, p in enumerate(picks):
        draft_index.setdefault(norm(p), []).append((year, i + 1))

collisions = {k: v for k, v in draft_index.items() if len(v) > 1}
if collisions:
    print("!! normalized-name collisions across drafts (need manual review):")
    for k, v in collisions.items():
        print("   ", k, v)
    print()

# ---- recruits ----
r18 = pd.read_csv(BASE + "composite_scores_2018.csv")
r21 = pd.read_csv(BASE + "composite_scores_2021.csv")
rec = pd.concat([r18, r21], ignore_index=True)
rec["nil_era"] = rec.recruit_class_year.map({2018: "pre_nil", 2021: "post_nil"})
rec["name_key"] = rec.player_name.map(norm)

assert len(rec) == 300
assert rec.name_key.duplicated().sum() == 0, "duplicate normalized recruit names"

# ---- attach outcomes ----
rows = []
for _, p in rec.iterrows():
    hits = draft_index.get(p.name_key, [])
    eligible = [(y, pk) for (y, pk) in hits if 0 <= y - p.recruit_class_year <= WINDOW]
    out_of_window = [(y, pk) for (y, pk) in hits if (y - p.recruit_class_year) > WINDOW]
    if eligible:
        y, pk = sorted(eligible)[0]
        rows.append(dict(drafted=True, draft_year=y, draft_pick_overall=pk,
                         draft_round=1 if pk <= 30 else 2,
                         years_since_hs_class=y - p.recruit_class_year,
                         drafted_outside_window=False))
    else:
        rows.append(dict(drafted=False, draft_year=pd.NA, draft_pick_overall=pd.NA,
                         draft_round=pd.NA, years_since_hs_class=pd.NA,
                         drafted_outside_window=bool(out_of_window)))

m = pd.concat([rec.reset_index(drop=True), pd.DataFrame(rows)], axis=1)

# ---- composite-score bands, cut identically for both cohorts ----
# Fixed thresholds chosen once, applied to both cohorts, so a band means the
# same thing on each side. Boundaries picked to give usable cell sizes.
BANDS = [(0.9900, 1.0001, "A (>=.9900)"),
         (0.9800, 0.9900, "B (.9800-.9899)"),
         (0.9700, 0.9800, "C (.9700-.9799)"),
         (0.0000, 0.9700, "D (<.9700)")]

def band(x):
    for lo, hi, lab in BANDS:
        if lo <= x < hi:
            return lab
    return None

m["score_band"] = m.composite_score.map(band)
m = m[["player_name", "recruit_class_year", "nil_era", "composite_rank_national",
       "composite_score", "score_band", "drafted", "draft_year", "draft_round",
       "draft_pick_overall", "years_since_hs_class", "drafted_outside_window",
       "source"]]
m.to_csv(BASE + "master_nil_draft.csv", index=False)

# ---------------- report ----------------
print("=== master dataset ===")
print("rows:", len(m), "| cohorts:", m.recruit_class_year.value_counts().to_dict())
print()
print("drafted within %d-year window:" % WINDOW)
print(m.groupby("recruit_class_year").agg(n=("drafted", "size"),
                                          drafted=("drafted", "sum"),
                                          rate=("drafted", "mean")).round(3))
print()
print("drafted but OUTSIDE the window (excluded, correctly):")
ex = m[m.drafted_outside_window]
print(ex[["player_name", "recruit_class_year", "composite_rank_national"]].to_string(index=False)
      if len(ex) else "   none")
print()
print("years_since_hs_class distribution:")
print(pd.crosstab(m.years_since_hs_class, m.recruit_class_year))
print()
print("=== score bands (identical cuts both cohorts) ===")
print(pd.crosstab(m.score_band, m.recruit_class_year))
print()
print("=== conversion by band and era ===")
tab = m.pivot_table(index="score_band", columns="nil_era", values="drafted",
                    aggfunc=["size", "sum", "mean"])
print(tab.round(3))
