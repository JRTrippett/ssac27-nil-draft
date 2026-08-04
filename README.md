---
editor_options: 
  markdown: 
    wrap: 72
---

# Fewer Declare, The Same Number Arrive: NIL and Elite Recruit Conversion

Data and analysis code for an MIT Sloan Sports Analytics Conference
(SSAC27) submission.

**Question.** Has NIL compensation, introduced in July 2021, changed the
probability that a highly ranked high school basketball recruit reaches
the NBA?

**Answer.** No detectable change, across four recruiting classes and
three outcome definitions.

------------------------------------------------------------------------

## Headline results

Draft conversion within four years of the high school class:

| HS class | Potential NIL exposure | Drafted | Rate  | Drafted players with **zero** NIL-era college season |
|----------|------------------------|---------|-------|------------------------------------------------------|
| 2018     | 4th year only          | 36/150  | 24.0% | 94% |
| 2019     | years 3–4              | 39/150  | 26.0% | 74% |
| 2020     | years 2–4              | 37/150  | 24.7% | 59% |
| 2021     | all four years         | 34/150  | 22.7% | 0%  |

The exposure column is *potential* (maximum available to the cohort), not realised. Realised
exposure is heterogeneous within cohorts — a 2020 recruit who went one-and-done declared in spring
2021, before NIL began. This muddies the four-cohort dose-response framing but leaves the headline
2018-vs-2021 contrast clean (94% zero-exposure against 0%). We keep an intent-to-treat framing
because college duration is only observed for drafted players and is itself outcome-determined;
conditioning on it would mean conditioning on a post-treatment collider.

-   No dose-response against rising NIL exposure (Cochran-Armitage z =
    −0.34, p = 0.73)
-   The four rates vary *less* than binomial sampling noise alone
    predicts (SD 1.4 pp vs 3.5 pp expected)
-   Placebo comparisons among pre-NIL pairs: 0.7–2.0 pp, all p ≥ 0.79
-   2018 vs 2021, reaching the NBA by any route: 33.3% vs 31.3%, p =
    0.81; statistically equivalent within ±12.5 pp (TOST p = 0.026)

TOST margin ladder — the ±12.5 pp bound is set by sample size, not by substance:

| Margin | TOST p | |
|---|---|---|
| ±15.0 pp | 0.008 | equivalent |
| ±12.5 pp | 0.026 | equivalent |
| ±10.0 pp | 0.069 | not established |
| ±7.5 pp | 0.154 | not established |
| ±5.0 pp | 0.289 | not established |

Narrowing the bound is not a matter of choosing a stricter threshold — at n = 150 per cohort the
data cannot support one. Scaling the frame is the only route to a tighter equivalence claim.

**Methodological result.** Counting "ever reached the NBA" without a
matched window makes post-NIL conversion appear 8.0 points lower. The
entire gap is nine 2018-class players who reached the league five to
seven years after high school — time the 2021 class has not yet had.

## Reproducing

``` bash
pip install -r requirements.txt
cd code
python build_master.py        # 2018 + 2021, draft outcomes, score bands
python analyze.py             # primary comparison, logistic model, power
python analyze_combined.py    # adds hand-verified NBA appearances
python build_4cohort.py       # adds 2019 + 2020, baseline variance, placebo tests
```

Every number in the abstract is printed by one of these four scripts. No
hidden state, no notebooks.

## Data

| File | Contents |
|------------------------------------|------------------------------------|
| `data/composite_scores_2018.csv`, `_2021.csv` | 247Sports Composite top 150, national rank and raw 4-decimal composite rating |
| `data/nba_appearance_filled.csv` | All 230 undrafted recruits from the 2018 and 2021 classes: whether they appeared in an NBA regular-season game, debut season, and a source URL per player |
| `data/master_nil_draft_v2.csv` | 300-row analysis set (2018 + 2021) with draft and NBA outcomes |
| `data/master_4cohort.csv` | 600-row set adding the 2019 and 2020 classes (draft outcomes only) |
| `code/draft_lists.py` | Every NBA draft selection 2018–2025 in pick order |
| `code/composite_2019_2020.py` | 247Sports Composite top 150 for the 2019 and 2020 classes |

### Sources

-   Recruiting: 247Sports **Composite** rankings
    (`247sports.com/season/<year>-basketball/compositerecruitrankings/`),
    pages 1–3 per class, collected 2026-08-02/03.
-   Drafts: Basketball-Reference
    (`basketball-reference.com/draft/NBA_<year>.html`).
-   NBA appearances: Wikipedia complete-player lists cross-checked
    against Basketball-Reference player pages; per-player source URLs
    are in the data file.

## Methodological notes worth reading before reusing this data

**Use the Composite page, not Top247.** 247Sports publishes two
different rankings. The composite page shows two rank columns —
composite first, Top247 second. Building from the wrong one changes 14
of 150 players and 131 of 136 shared ranks (mean error 11.3 places). An
earlier version of this dataset had exactly that error.

**The composite rating is a 4-decimal value in [0,1]**, e.g. `0.9968`.
Any version of this field containing integers or heavy ties is not the
real variable. Validation checks: 130–145 distinct values across 150
players, no tie group above 3, non-increasing by rank.

**Window every outcome symmetrically.** Cohorts observed for different
lengths of time will differ for that reason alone. This is not a minor
correction — it is worth 8 percentage points here, in the direction that
would have made the paper look more interesting.

## Validation

-   600/600 rows, no duplicate normalized names, no cross-draft name
    collisions
-   Composite scores non-increasing by rank, no integer-valued entries,
    132–140 distinct per class
-   Draft picks unique within year; round/pick ranges consistent
-   Fuzzy near-miss scan for recruit-vs-draft name changes (caught
    Nah'shon → Bones Hyland, Santiago → Santi Aldama, and four others)
-   NBA worksheet: 230/230 resolved, every positive carries a debut year
    and a source URL
-   Independent cross-check on 66 players drafted per two separately
    built pipelines: draft year and overall pick agree on all 66

## Limitations

1.  Frame is the US high school top 150; international and academy
    prospects without a 247Sports profile are excluded. Of the 2022
    draft, 62% of picks came from this frame.
2.  COVID eligibility waivers applied to the **pre-NIL** classes and not
    to 2021. The blanket NCAA waiver covered athletes who competed in
    2020–21; the 2020 HS class did, the 2021 class first played 2021–22
    and did not. The waiver therefore co-varies with the control side,
    not the treated side.
3.  The draft shrank from 60 picks to 58–59 during the study period.
4.  NIL is not the only change between 2018 and 2021 — transfer portal,
    G League Ignite and Overtime Elite arrive in the same interval.
5.  Non-NBA professional careers (G League only, overseas) are out of
    scope.
6.  NBA-appearance data covers the 2018 and 2021 classes only.

## License

Code released under the MIT License (see `LICENSE`). Data files are
factual compilations assembled from the public sources listed above and
are provided for research reproduction; consult the originating sites
for their own terms.
