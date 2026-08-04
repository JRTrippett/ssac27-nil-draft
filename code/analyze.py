import os, re, sys, unicodedata
import numpy as np, pandas as pd
from scipy import stats

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data") + os.sep
m = pd.read_csv(BASE + "master_nil_draft.csv")

SUF = {"jr", "sr", "ii", "iii", "iv", "v"}
def norm(n):
    s = unicodedata.normalize("NFKD", str(n))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^\w\s]", "", s).lower()
    return " ".join(p for p in s.split() if p not in SUF)

# ============ 2. headline ============
print("=" * 62)
print("=== HEADLINE: draft conversion within 4 years of HS class ===")
m["drafted"] = m.drafted.astype(bool)
pre = m[m.nil_era == "pre_nil"].drafted
post = m[m.nil_era == "post_nil"].drafted
tbl = np.array([[int(pre.sum()), int((~pre).sum())],
                [int(post.sum()), int((~post).sum())]])
print(pd.DataFrame(tbl, index=["pre_nil", "post_nil"], columns=["drafted", "not"]))
odds, p = stats.fisher_exact(tbl)
chi2, pchi = stats.chi2_contingency(tbl, correction=False)[:2]
print("pre-NIL  %d/%d = %.1f%%" % (pre.sum(), len(pre), 100 * pre.mean()))
print("post-NIL %d/%d = %.1f%%" % (post.sum(), len(post), 100 * post.mean()))
print("difference: %+.1f pp   Fisher exact p = %.3f   OR = %.2f   (chi2 p = %.3f)" %
      (100 * (post.mean() - pre.mean()), p, odds, pchi))

# CI on the difference
def diff_ci(a, b):
    p1, n1 = a.mean(), len(a); p2, n2 = b.mean(), len(b)
    se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    d = p2 - p1
    return d - 1.96 * se, d + 1.96 * se
lo, hi = diff_ci(pre, post)
print("95%% CI on the difference: [%+.1f pp, %+.1f pp]" % (100 * lo, 100 * hi))
print()

# ============ 3. by band ============
print("=" * 62)
print("=== BY COMPOSITE-SCORE BAND (identical cuts both cohorts) ===")
for b in sorted(m.score_band.unique()):
    s = m[m.score_band == b]
    a = s[s.nil_era == "pre_nil"].drafted
    c = s[s.nil_era == "post_nil"].drafted
    tt = np.array([[c.sum(), len(c) - c.sum()], [a.sum(), len(a) - a.sum()]])
    _, pv = stats.fisher_exact(tt)
    print("%-18s pre %2d/%2d = %5.1f%%   post %2d/%2d = %5.1f%%   diff %+6.1f pp   p=%.3f"
          % (b, a.sum(), len(a), 100 * a.mean(), c.sum(), len(c), 100 * c.mean(),
             100 * (c.mean() - a.mean()), pv))
print()

# ============ 4. continuous ============
print("=" * 62)
print("=== CONTINUOUS: logistic drafted ~ score * era ===")
X = m[["composite_score"]].copy()
X["post"] = (m.nil_era == "post_nil").astype(int)
X["score_c"] = m.composite_score - m.composite_score.mean()
X["inter"] = X.score_c * X.post
y = m.drafted.astype(int).values
Xm = np.column_stack([np.ones(len(m)), X.score_c, X.post, X.inter])

def logit_fit(X, y, iters=100):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        eta = X @ b; pr = 1 / (1 + np.exp(-eta))
        W = pr * (1 - pr)
        XtWX = X.T @ (X * W[:, None])
        try: step = np.linalg.solve(XtWX, X.T @ (y - pr))
        except np.linalg.LinAlgError: break
        b = b + step
        if np.abs(step).max() < 1e-9: break
    eta = X @ b; pr = 1 / (1 + np.exp(-eta)); W = pr * (1 - pr)
    cov = np.linalg.inv(X.T @ (X * W[:, None]))
    return b, np.sqrt(np.diag(cov))

b, se = logit_fit(Xm, y)
names = ["intercept", "composite_score (centered)", "post_nil", "score x post_nil"]
for n, bi, si in zip(names, b, se):
    z = bi / si
    print("  %-28s beta=%8.3f  se=%7.3f  z=%6.2f  p=%.3f"
          % (n, bi, si, z, 2 * (1 - stats.norm.cdf(abs(z)))))
print("\n  The interaction term is the NIL effect on the score->draft gradient.")
print()

# ============ 5. power ============
print("=" * 62)
print("=== POWER, given the realised sample ===")
def power(p1, p2, n1, n2, a=0.05):
    p = (p1 * n1 + p2 * n2) / (n1 + n2)
    se0 = np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    se1 = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    z = stats.norm.ppf(1 - a / 2)
    return 1 - stats.norm.cdf((z * se0 - abs(p1 - p2)) / se1) + stats.norm.cdf((-z * se0 - abs(p1 - p2)) / se1)
base = pre.mean()
print("Whole cohort (150 vs 150), pre-NIL base %.1f%%:" % (100 * base))
for d in [0.05, 0.08, 0.10, 0.12, 0.15]:
    print("   detect %+.0f pp -> power %.2f" % (100 * d, power(base, base + d, 150, 150)))
mde = next(d for d in np.arange(0.01, 0.40, 0.005) if power(base, base + d, 150, 150) >= 0.80)
print("   minimum detectable effect at 80%% power: %.1f pp" % (100 * mde))
print()
print("Top band A (29 vs 28), pre-NIL base 62.1%:")
for d in [0.15, 0.25, 0.35]:
    print("   detect %+.0f pp -> power %.2f" % (100 * d, power(0.621, 0.621 + d, 29, 28)))
