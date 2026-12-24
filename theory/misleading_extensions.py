"""Partial neglect of disclosure, repeated sources, and the size of a reader study. Backs MISLEADING_BITS.md, sections 5-6.
Run: python misleading_extensions.py   (writes misleading_extensions.json)"""
import json
from math import comb
from pathlib import Path
import numpy as np
from scipy.stats import ttest_ind

L, HALF = np.log2, np.array([.5, .5])
ONE = np.array([[.7, .3], [.3, .7]])                      # one experiment, right 70% of the time


def best(n):                                              # is a favourable result found among n experiments?
    return np.array([[.7 ** n, 1 - .7 ** n], [.3 ** n, 1 - .3 ** n]])


def post(W):
    A = HALF[:, None] * W
    return A / A.sum(0)


def net(true, q):
    J = HALF[:, None] * true
    return float((J * L(q / HALF[:, None]))[J > 0].sum())


def study(rng, N, items, neglect, noise=.5):
    """Mean net gain per reader: arm 0 not told, arm 1 told 'best of five'. A share `neglect` of arm 1 ignores it."""
    out = []
    for arm in (0, 1):
        t = rng.random((N, items)) < .5
        m = rng.random((N, items)) < np.where(t, 1 - .3 ** 5, 1 - .7 ** 5)
        told = post(best(5)[::-1])[0]                     # P(favoured state | message), message 1 = favourable result shown
        told, naive = np.where(m, told[1], told[0]), np.where(m, .7, .3)
        ignore = np.ones((N, 1), bool) if arm == 0 else rng.random((N, 1)) < neglect
        q = np.where(ignore, naive, told)
        q = np.clip(1 / (1 + np.exp(-(np.log(q / (1 - q)) + rng.normal(0, noise, q.shape)))), .01, .99)
        out.append(L(np.where(t, q, 1 - q) / .5).mean(1))
    return out


if __name__ == "__main__":
    chi, A = np.linspace(0, 1, 1001), {}
    for n in (2, 5, 10):
        v = np.array([net(best(n), (1 - c) * post(best(n)) + c * post(ONE)) for c in chi]); z = chi[v < 0]
        A[n] = dict(net_correct=round(v[0], 3), net_half=round(v[500], 3), net_ignored=round(v[-1], 3), misleads_above=round(float(z[0]), 2) if len(z) else None)
    B = {k: dict(repeats_as_independent=round(1 + .9 * L(9 ** k / (1 + 9 ** k)) + .1 * L(1 / (1 + 9 ** k)), 3),
                 truly_independent=round(sum(comb(k, j) * .9 ** j * .1 ** (k - j) * L(9. ** (2 * j - k) / (1 + 9. ** (2 * j - k)) / .5) for j in range(k + 1)), 3)) for k in range(1, 7)}
    power = lambda neglect, N, reps=400, s0=1000: round(float(np.mean([ttest_ind(*study(np.random.default_rng(s0 + s), N, 12, neglect)[::-1]).pvalue < .05 for s in range(reps)])), 3)
    C = {f"neglect {g}, {N} per arm": power(g, N) for g in (0., .5) for N in (50, 100, 200, 400)}
    C["all ignore the disclosure, 200 per arm (false positives)"] = power(1., 200, 1000, 5000)
    out = dict(best_of_n=A, one_source_heard_k_times=B, power_12_items=C)
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
