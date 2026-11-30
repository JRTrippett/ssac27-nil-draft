# The Pool Shrank, the Pipeline Didn't: Elite Recruits and the NBA in the First NIL Era

Data and code for an MIT Sloan Sports Analytics Conference (SSAC27) research paper, submission ID 55.

**Question.** Did the first high school class to spend its whole college career under NIL (the class of 2021) reach the NBA at a different rate or pace than the classes before it?

**Answer.** No detectable change. The early-entry pool shrank; the elite pipeline into the NBA did not.

## Headline results

Population: 247Sports Composite top 150 for the 2018, 2019, 2020 and 2021 high school classes (n = 600). Primary outcome: played an NBA regular-season game by season 5 after high school, the same window for every class.

| HS class | Drafted within 4 yrs | Played by season 5 | Ever played (unequal follow-up) |
|---|---|---|---|
| 2018 | 36 (24.0%) | 50 (33.3%) | 60 (40.0%) |
| 2019 | 38 (25.3%) | 46 (30.7%) | 56 (37.3%) |
| 2020 | 37 (24.7%) | 45 (30.0%) | 53 (35.3%) |
| 2021 | 34 (22.7%) | 46 (30.7%) | 46 (30.7%) |
| 2018-20 pooled | 111 (24.7%) | 141 (31.3%) | 169 (37.6%) |

- 2021 vs 2018-20, played by season 5: -0.7 points (95% CI -9.2 to +7.9). The data rule out a decline larger than 7.8 points (90% CI lower bound).
- Rating-adjusted: +0.4 points (bootstrap 95% CI -7.4 to +8.0).
- Timing: discrete-time hazard odds ratio for 2021 is 1.05 (0.72 to 1.52); class-by-season interaction p = 0.45.
- Without a common window, "ever played" shows a false 9.3-point decline (2018 vs 2021). All of it is follow-up time.
- NBA early-entry candidates fell from a 2016-19 average of 203 to 71 in 2026, while top-150 retention in Division I and early departures of the best recruits held steady.

Every number in the paper is printed by `code/paper_numbers.py` and saved to `docs/paper_numbers.json`.

## Reproducing

```bash
pip install -r requirements.txt
cd code
python build_4cohort.py           # 600 recruits, draft outcomes
python build_appearance.py        # first NBA appearance (Basketball-Reference player index)
python build_5yr.py               # 5-year draft window
python build_college_seasons.py   # Barttorvik D-I seasons (downloads to data/barttorvik/)
python build_nba_games.py         # NBA games and minutes (downloads to data/bref_totals/)
python paper_numbers.py           # every statistic in the paper -> docs/paper_numbers.json
python fig2_first_game.py; python fig3_fig4.py; python fig_pool_pipeline.py
```

`data/barttorvik/` and `data/bref_totals/` are raw caches, gitignored and re-downloaded by the scripts.

## Data files

| File | Contents |
|---|---|
| `data/master_4cohort_final.csv` | **Analysis file.** 600 rows, one per recruit: composite rank and rating, draft outcome, first NBA season, NBA games and minutes, college seasons and schools |
| `data/master_4cohort_college.csv` | Same 600 rows before NBA game counts are added |
| `data/master_4cohort_appearance.csv`, `master_4cohort_w5.csv` | Intermediate builds (appearance flag; 5-year draft window) |
| `data/composite_scores_2018.csv`, `_2021.csv` | 247Sports Composite top 150 with 4-decimal composite rating |
| `data/nba_appearance_filled.csv` | Hand-verified NBA appearance coding for the 230 undrafted 2018 and 2021 recruits, with a source URL per player |
| `data/bref_player_index_2026-08-03.csv` | Basketball-Reference player index, saved Aug 3, 2026 |
| `data/early_entrants.csv` | NBA early-entry candidate counts 2015-2026 with the official NBA source per year |
| `data/master_nil_draft*.csv`, `data/master_4cohort.csv` | Earlier abstract-stage builds, kept for the record |

Key fields in the analysis file: `recruit_class_year`, `composite_rank_national`, `composite_score`, `drafted`, `draft_year`, `draft_pick_overall`, `k_debut` (NBA season of first game, counted from the HS class year), `played`, `nba_games_window`, `nba_min_window`, `played_cbb_y1`...`y5`.

**Privacy.** All sources are public. Even so, the published files keep date of birth only for drafted players (used for draft age and already public on draft records) and drop hometown.

## Sources

- Recruiting: 247Sports Composite rankings, classes of 2018-2021.
- NBA appearances, games and minutes: Basketball-Reference player index and league totals (regular season only).
- Drafts: complete pick lists 2018-2026 (`code/draft_lists.py`, `code/draft_2026.py`, sources in docstrings).
- College seasons: Barttorvik Division I player-season files, 2018-19 to 2025-26.
- Early entrants: the NBA's annual early-entry announcements.

## Notes for reuse

- **Window every outcome symmetrically.** Classes observed for different lengths of time will differ for that reason alone. Here it is worth about 9 points.
- **Use the Composite ranking, not Top247.** The 247Sports composite page shows both; the wrong column changes 14 of 150 players.
- **Name matching.** Three same-name or nickname errors were found and fixed by cross-checking each recruit's college against Basketball-Reference (Jaylin Williams, Malachi Smith, Jeenathan "Nate" Williams). See the paper's Appendix A.

## Limitations

One fully exposed class; NIL arrived together with the one-time transfer exception; the 2021 class did not get the COVID extra season; college seasons are seasons played (redshirt and JUCO years are invisible); the composite rating is the only talent control. Details in Section 6 of the paper.

## License

Code under the MIT License (see `LICENSE`). Data files are factual compilations from the public sources above, provided for research reproduction; consult the originating sites for their own terms.
