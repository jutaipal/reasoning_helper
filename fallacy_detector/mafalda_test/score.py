"""Recompute the main numbers from a scores CSV: python score.py dev_scores.csv"""
import csv, sys
import numpy as np
from scipy.stats import binomtest

r = list(csv.DictReader(open(sys.argv[1], newline="")))
y = np.array([x["labelled_fallacy"] == "1" for x in r])
s = {p: np.array([float(x[p + "_confidence"]) for x in r]) for p in ("full", "plain")}


def auc(v, y):
    d = v[y][:, None] - v[~y][None]
    return ((d > 0) + 0.5 * (d == 0)).mean()


g = np.random.default_rng(5150)
pos, neg = np.flatnonzero(y), np.flatnonzero(~y)
b = []
for _ in range(10000):
    q = np.r_[g.choice(pos, len(pos)), g.choice(neg, len(neg))]
    b.append([auc(s["full"][q], y[q]), auc(s["plain"][q], y[q])])
b = np.array(b)
for i, p in enumerate(s):
    f = s[p] >= 0.5
    print(p, "AUC %.3f" % auc(s[p], y), np.percentile(b[:, i], [2.5, 97.5]).round(3),
          "flagged with %d/%d, without %d/%d" % ((f & y).sum(), len(pos), (f & ~y).sum(), len(neg)))
print("difference %.3f" % (auc(s["full"], y) - auc(s["plain"], y)), np.percentile(b[:, 0] - b[:, 1], [2.5, 97.5]).round(3))
c = {p: (s[p] >= 0.5) == y for p in s}
u, v = int((c["full"] & ~c["plain"]).sum()), int((~c["full"] & c["plain"]).sum())
print("McNemar: only full right %d, only plain right %d, p = %.3f" % (u, v, binomtest(u, u + v).pvalue if u + v else 1))
