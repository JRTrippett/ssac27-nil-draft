"""
Every number the full paper cites, in one place (added Nov 17, 2026).

Run after build_nba_games.py. Prints a report and writes docs/paper_numbers.json.
The draft cites these values; if anything upstream changes, rerun this and
re-check the text against the JSON.

Pre-specified choices (decided Nov 17, before drafting the results text):
  - primary outcome: played an NBA regular-season game by season HS class + 5
  - primary contrast: 2021 vs pooled 2018-20
  - headline statement: the 90% CI lower bound, read as a one-sided 95% bound
    on how large a decline the data can rule out
  - one equivalence test, margin +/-10 pp (about one third of the 31% base rate)
"""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.formula.api as smf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BASE = os.path.join(HERE, "..")
m = pd.read_csv(os.path.join(BASE, "data", "master_4cohort_final.csv"))
w5 = pd.read_csv(os.path.join(BASE, "data", "master_4cohort_w5.csv"))[["player_name", "recruit_class_year", "k", "drafted_5yr"]]
m = m.merge(w5, on=["player_name", "recruit_class_year"], how="left")
ee = pd.read_csv(os.path.join(BASE, "data", "early_entrants.csv"))
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):     # the module prints its own report on import
    from pathway_sensitivity import NON_COLLEGE

m["post"] = (m.recruit_class_year == 2021).astype(int)
m["cs"] = (m.composite_score - m.composite_score.mean()) * 100       # per 0.01 rating
m["college_route"] = ~m.apply(lambda r: (r.player_name, r.recruit_class_year) in NON_COLLEGE, axis=1)
CL = [2018, 2019, 2020, 2021]
N = {}
rng = np.random.default_rng(20261117)


def contrast(x, mask_post, mask_ctrl, margin=0.10):
    a, b = x[mask_post].astype(float), x[mask_ctrl].astype(float)
    p1, p0 = a.mean(), b.mean(); d = p1 - p0
    se = np.sqrt(p1 * (1 - p1) / len(a) + p0 * (1 - p0) / len(b))
    tost = max(stats.norm.sf((d + margin) / se), stats.norm.cdf((d - margin) / se))
    fp = stats.fisher_exact([[a.sum(), len(a) - a.sum()], [b.sum(), len(b) - b.sum()]])[1]
    return dict(n_post=int(len(a)), x_post=int(a.sum()), n_ctrl=int(len(b)), x_ctrl=int(b.sum()),
                rate_post=p1, rate_ctrl=p0, diff=d, ci95=(d - 1.96 * se, d + 1.96 * se),
                ci90=(d - 1.645 * se, d + 1.645 * se), fisher_p=fp, tost10_p=tost)


def pct(v): return round(100 * v, 1)
def show(label, c):
    print(f"  {label:<38} 2021 {c['x_post']}/{c['n_post']} = {pct(c['rate_post'])}%  vs {c['x_ctrl']}/{c['n_ctrl']} = {pct(c['rate_ctrl'])}%  "
          f"diff {pct(c['diff']):+} (95% {pct(c['ci95'][0]):+} to {pct(c['ci95'][1]):+}; 90% {pct(c['ci90'][0]):+} to {pct(c['ci90'][1]):+})  "
          f"p = {c['fisher_p']:.2f}  TOST10 p = {c['tost10_p']:.3f}")


post, pre = m.post == 1, m.post == 0

# 1. Counts by class -------------------------------------------------------------
print("1. COUNTS BY CLASS")
by = m.groupby("recruit_class_year").agg(played=("played", "sum"), drafted=("drafted", "sum"))
by["ever"] = m.groupby("recruit_class_year").nba_first_season.count()
print(by.to_string()); N["by_class"] = {int(k): {c: int(v) for c, v in r.items()} for k, r in by.iterrows()}

# 2. Headline -------------------------------------------------------------------
print("\n2. HEADLINE: played by season 5, 2021 vs pooled 2018-20")
c = contrast(m.played, post, pre); show("primary", c); N["primary"] = c
print(f"  rule-out statement: the data rule out a decline larger than {-pct(c['ci90'][0])} pp (one-sided 95%)")
print(f"  relative: {pct(c['rate_post'] / c['rate_ctrl'] - 1):+}% of the base rate")

# 3. Rating-adjusted risk difference (marginal standardisation, bootstrap) -----
def adj_rd(d):
    f = smf.logit("played ~ post + cs", d).fit(disp=0)
    p1 = f.predict(d.assign(post=1)).mean(); p0 = f.predict(d.assign(post=0)).mean()
    return p1 - p0, f
rd, f = adj_rd(m.assign(played=m.played.astype(int)))
boots = []
for _ in range(2000):
    s = pd.concat([g.sample(len(g), replace=True, random_state=int(rng.integers(1e9))) for _, g in m.groupby("recruit_class_year")])
    boots.append(adj_rd(s.assign(played=s.played.astype(int)))[0])
lo, hi = np.percentile(boots, [2.5, 97.5]); lo90 = np.percentile(boots, 5)
print(f"\n3. RATING-ADJUSTED risk difference {pct(rd):+} pp (bootstrap 95% {pct(lo):+} to {pct(hi):+}; 90% lower {pct(lo90):+})"
      f"   rating OR per 0.01 = {np.exp(f.params.cs):.2f}")
N["adjusted"] = dict(rd=rd, ci95=(lo, hi), ci90_lower=lo90, rating_or_per_001=float(np.exp(f.params.cs)))

# 4. Class-level check: each class vs the other three ----------------------------
print("\n4. EACH CLASS vs THE OTHER THREE (played)")
N["each_vs_rest"] = {}
for k in CL:
    cc = contrast(m.played, m.recruit_class_year == k, m.recruit_class_year != k)
    print(f"  {k}: {pct(cc['rate_post'])}% vs {pct(cc['rate_ctrl'])}%  diff {pct(cc['diff']):+}  p = {cc['fisher_p']:.2f}")
    N["each_vs_rest"][k] = cc
r = m.groupby("recruit_class_year").played.mean()
sd_obs, sd_exp = r.std(ddof=1), np.sqrt(m.played.mean() * (1 - m.played.mean()) / 150)
print(f"  sd of class rates {pct(sd_obs)} pp vs {pct(sd_exp)} pp expected from binomial noise")
N["class_sd"] = dict(observed=sd_obs, expected=sd_exp)

# 5. Timing ----------------------------------------------------------------------
print("\n5. TIMING")
cum = pd.DataFrame({k: [(g.k_debut <= s).mean() for s in range(1, 6)] for k, g in m.groupby("recruit_class_year")}, index=range(1, 6))
print((100 * cum).round(1).to_string()); N["cumulative"] = {int(s): {int(k): v for k, v in r.items()} for s, r in cum.iterrows()}
for s in (2, 3, 4):
    cc = contrast(m.k_debut <= s, post, pre); show(f"played by season {s}", cc); N[f"by_season_{s}"] = cc
rows = []
for _, r in m.iterrows():
    for s in range(2, 6):
        if r.k_debut < s: break
        rows.append(dict(s=s, ev=int(r.k_debut == s), post=r.post, cs=r.cs))
pp = pd.DataFrame(rows)
h0 = smf.logit("ev ~ C(s) + cs + post", pp).fit(disp=0)
h1 = smf.logit("ev ~ C(s) * post + cs", pp).fit(disp=0)
lr = 2 * (h1.llf - h0.llf); lrp = stats.chi2.sf(lr, h1.df_model - h0.df_model)
lo_, hi_ = np.exp(h0.conf_int().loc["post"])
print(f"  hazard of first game, seasons 2-5: post OR {np.exp(h0.params.post):.2f} ({lo_:.2f} to {hi_:.2f}), p = {h0.pvalues.post:.2f}")
print(f"  post x season interaction: LR chi2 = {lr:.2f} on {int(h1.df_model - h0.df_model)} df, p = {lrp:.2f}")
N["hazard"] = dict(or_post=float(np.exp(h0.params.post)), ci=(float(lo_), float(hi_)), p=float(h0.pvalues.post), interaction_p=float(lrp))
arr = m[m.played]
s5 = (arr.groupby("recruit_class_year").k_debut.apply(lambda x: int((x == 5).sum()))).to_dict()
print(f"  season-5 debuts among in-window arrivals: {s5}")
N["season5_debuts"] = {int(k): v for k, v in s5.items()}

# 6. Robustness table --------------------------------------------------------------
print("\n6. ROBUSTNESS (2021 vs pooled unless stated)")
R = {}
R["Primary: played by season 5"] = contrast(m.played, post, pre)
R["Control = 2018 only"] = contrast(m.played, post, m.recruit_class_year == 2018)
R["Played by season 4"] = contrast(m.k_debut <= 4, post, pre)
R["College route only"] = contrast(m.played[m.college_route], post[m.college_route], pre[m.college_route])
R["10+ NBA games in window"] = contrast(m.nba_games_window >= 10, post, pre)
R["41+ NBA games in window"] = contrast(m.nba_games_window >= 41, post, pre)
R["Drafted within 4 years"] = contrast(m.drafted, post, pre)
R["Drafted within 5 years"] = contrast(m.drafted_5yr.fillna(False), post, pre)
for k, v in R.items(): show(k, v)
N["robustness"] = R

# 7. Exploratory tier split -----------------------------------------------------------
print("\n7. EXPLORATORY: tier split")
N["tiers"] = {}
for lab, msk in (("top 50", m.composite_rank_national <= 50), ("51-150", m.composite_rank_national > 50)):
    cc = contrast(m.played[msk], post[msk], pre[msk]); show(lab, cc); N["tiers"][lab] = cc

# 8. Pipeline: retention, early exits, age -----------------------------------------
print("\n8. PIPELINE")
ret = m.groupby("recruit_class_year")[[f"played_cbb_y{k}" for k in range(1, 6)]].mean()
print((100 * ret).round(1).to_string()); N["retention"] = {int(k): {c: v for c, v in r.items()} for k, r in ret.iterrows()}
for k in (2, 3, 4):
    cc = contrast(m[f"played_cbb_y{k}"], post, pre); show(f"playing D-I in year {k}", cc); N[f"retention_y{k}"] = cc
y1 = m[m.drafted & (m.years_since_hs_class <= 1)].groupby("recruit_class_year").size().to_dict()
print(f"  drafted within one year of HS: {y1}"); N["drafted_within_1yr"] = {int(k): int(v) for k, v in y1.items()}
d = m[m.drafted & m.dob.notna()].copy()
d["age"] = (pd.to_datetime(d.draft_year.astype(int).astype(str) + "-06-25") - pd.to_datetime(d.dob)).dt.days / 365.25
med = d.groupby("recruit_class_year").age.median().round(2).to_dict()
print(f"  median age at draft (drafted within 4 yrs): {med}"); N["median_draft_age"] = {int(k): v for k, v in med.items()}

# 9. Window artifact ------------------------------------------------------------------
print("\n9. WINDOW ARTIFACT")
ever = m.nba_first_season.notna()
cw = contrast(ever, post, m.recruit_class_year == 2018); show("ever played, 2021 vs 2018, no window", cw)
cw2 = contrast(m.played, post, m.recruit_class_year == 2018); show("played by s5, 2021 vs 2018", cw2)
late = m[ever & ~m.played].groupby("recruit_class_year").size().to_dict()
print(f"  arrivals after the window, by class: {late}")
N["window"] = dict(unwindowed=cw, windowed=cw2, late_arrivals={int(k): int(v) for k, v in late.items()})

# 10. Rating still predicts -------------------------------------------------------------
def auc(y, s):
    y = np.asarray(y, bool); return stats.mannwhitneyu(s[y], s[~y]).statistic / (y.sum() * (~y).sum())
a = {k: round(float(auc(g.played, g.composite_score.values)), 3) for k, g in m.groupby("recruit_class_year")}
print(f"\n10. AUC of composite rating for played, by class: {a}"); N["auc_played"] = a

# 11. Early-entry pool ---------------------------------------------------------------------
base = ee[ee.draft_year.between(2016, 2019)].total.mean()
t = ee.set_index("draft_year").total
print(f"\n11. EARLY ENTRANTS: 2016-19 average {base:.0f}; 2021 {t[2021]}; 2025 {t[2025]} ({100 * (t[2025] / base - 1):.0f}%); 2026 {t[2026]} ({100 * (t[2026] / base - 1):.0f}%)")
N["early_entrants"] = dict(base_2016_19=base, y2021=int(t[2021]), y2025=int(t[2025]), y2026=int(t[2026]),
                           drop_2025=t[2025] / base - 1, drop_2026=t[2026] / base - 1)

def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.floating, float)): return round(float(o), 4)
    if isinstance(o, np.bool_): return bool(o)
    return o
json.dump(clean(N), open(os.path.join(BASE, "docs", "paper_numbers.json"), "w"), indent=1)
print("\nwrote docs/paper_numbers.json")
