"""How much does a correlation raise the chance of a cause in a finite system?

Random linear-Gaussian systems of 6 observed variables, optionally with 2 hidden common causes.
Prints, by |correlation|: number of pairs, P(X causes Y), P(either causes the other). "Causes" includes
indirect causes. Exact population correlations, so sampling error is left out. Run: python causal_support.py
"""
import json
from pathlib import Path
import numpy as np


def run(seed, k=6, pe=.25, hidden=0, reps=60000):
    rng = np.random.default_rng(seed); K = k + hidden
    W = np.triu((rng.random((reps, K, K)) < pe) * rng.normal(0, 1, (reps, K, K)), 1)   # i -> j for i < j
    if hidden:   # hidden variables come first and reach each other variable with probability 0.6
        W[:, :hidden, :] = np.where(rng.random((reps, hidden, K)) < .6, rng.normal(0, 1, (reps, hidden, K)), 0) * np.triu(np.ones((K, K)), 1)[:hidden]
    T = np.linalg.inv(np.eye(K) - W)
    S = np.einsum('nji,njk->nik', T, T); d = np.sqrt(np.einsum('nii->ni', S)); R = S / (d[:, :, None] * d[:, None, :])
    A = (W != 0).astype(float); reach = np.zeros_like(A); P = A.copy()
    for _ in range(K):
        reach = np.maximum(reach, P > 0); P = (P @ A > 0).astype(float)
    a = rng.integers(hidden, K, reps); b = (a - hidden + rng.integers(1, k, reps)) % k + hidden; n = np.arange(reps)
    r = np.abs(R[n, a, b]); c = reach[n, a, b] > 0; e = reach[n, b, a] > 0
    out = {}
    for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, 1.01)):
        m = (r >= lo) & (r < hi); out[f"{lo}-{min(hi, 1)}"] = [int(m.sum()), round(float(c[m].mean()), 3), round(float((c | e)[m].mean()), 3)]
    return dict(prior_X_causes_Y=round(float(c.mean()), 3), by_abs_r=out)


if __name__ == "__main__":
    res = {f"hidden={h} seed={s}": run(s, hidden=h) for h in (0, 2) for s in (11, 42, 101)}
    Path(__file__).with_name("causal_support_simulation.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
