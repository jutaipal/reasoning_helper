"""Information, misleading bits and net gain for a speaker, channel and listener. Checks MISLEADING_BITS.md.
Run: python misleading_bits.py"""
import numpy as np


def kl(p, q):
    m = p > 0
    return float((p[m] * np.log2(p[m] / q[m])).sum())


def bits(prior, true, assumed, listener_prior=None):
    """Rows of `true` and `assumed` are truths, columns are messages. Returns (information, misleading, net) in bits."""
    prior, true, assumed = map(np.asarray, (prior, true, assumed))
    lp = prior if listener_prior is None else listener_prior
    joint = prior[:, None] * true; pm = joint.sum(0)
    read = lp[:, None] * assumed; read = read / read.sum(0)
    ok = [m for m in range(len(pm)) if pm[m] > 0]
    info = sum(pm[m] * kl(joint[:, m] / pm[m], prior) for m in ok)
    mis = sum(pm[m] * kl(joint[:, m] / pm[m], read[:, m]) for m in ok)
    x = joint > 0
    net = float((joint * np.log2(np.where(x, read, 1) / prior[:, None]))[x].sum())   # computed directly, not as info - mis
    return info, mis, net


if __name__ == "__main__":
    sym = lambda r: np.array([[1 + r, 1 - r], [1 - r, 1 + r]]) / 2
    for r in (.8, .4, 0, -.8):
        print(f"correlation {r:+.1f}: information %.3f, misleading %.3f, net %+.3f" % bits([.5, .5], sym(r), sym(.8)))
    worst = neg = 0
    for seed in (11, 42, 101):
        g = np.random.default_rng(seed); D = lambda a, b: g.dirichlet(np.ones(b) * .7, a)
        for _ in range(4000):
            k, e, m, c = g.integers(2, 6, 4); p = g.dirichlet(np.ones(k)); E, S, W = D(k, e), D(e, m), D(m, c)
            Q = D(k, c) + 1e-6; pl = g.dirichlet(np.ones(k)) + 1e-6
            i1, i2 = bits(p, E, E)[0], bits(p, E @ S, E @ S)[0]
            i3, mis, net = bits(p, E @ S @ W, Q / Q.sum(1, keepdims=True), pl / pl.sum())
            worst = max(worst, abs((i1 - net) - ((i1 - i2) + (i2 - i3) + mis))); neg += min(i1 - i2, i2 - i3, mis) < -1e-9
    print(f"12,000 random systems: largest error {worst:.1e}, negative terms {neg}")
    assert worst < 1e-9 and neg == 0
