"""How long does a bluffed threat work? Usage: python threat_check.py SEED[,SEED...]
Target obeys while p*L > G (p = belief that the threat is real, L = threatened loss, G = gain from disobeying).
Each round it sees whether someone else's disobedience was followed by harm: rate h if the threat is real, f by accident if it is a bluff.
All threats here are bluffs. Beliefs are updated by Bayes' rule in log-odds, so p never becomes exactly 0."""
import sys, json
import numpy as np
G, H, F, R = 1., .2, .02, 4000
drift = F*np.log(F/H) + (1-F)*np.log((1-F)/(1-H))            # expected evidence per round against the threat
logit = lambda p: np.log(p) - np.log1p(-p)
def escape_time(p0, L, r, rounds=6000, rounding=False):
    """Mean first round at which the target stops obeying, and the share that ever does."""
    if p0*L <= G: return 0., 1.
    x = np.full(R, logit(p0)); t = np.full(R, np.inf); bar = -np.inf if np.isinf(L) else logit(G/L)
    if rounding: bar = max(bar, -745.)                       # a mind with 64-bit numbers rounds p below e^-745 to 0
    for n in range(1, rounds+1):
        x += np.where(r.random(R) < F, np.log(H/F), np.log((1-H)/(1-F))); t[(x <= bar) & np.isinf(t)] = n
        if np.isfinite(t).all(): break
    ok = np.isfinite(t); return (float(t[ok].mean()) if ok.any() else None), float(ok.mean())
for seed in map(int, sys.argv[1].split(',')):
    r = np.random.default_rng(seed)
    for L in (1e2, 1e4, 1e8, 1e16, 1e32):
        t, s = escape_time(.1, L, r); print(json.dumps(dict(seed=seed, case='finite', L=L, rounds_until_disobeys=t, share=s, formula=(logit(.1)-logit(G/L))/drift)))
    for name, p0, L, k in (('infinite', .1, np.inf, {}), ('infinite, mind rounds to zero', .1, np.inf, dict(rounding=True)), ('infinite, belief exactly zero', 0., np.inf, {})):
        t, s = (0., 1.) if p0 == 0 else escape_time(p0, L, r, **k); print(json.dumps(dict(seed=seed, case=name, rounds_until_disobeys=t, share=s)))
    for L in (1e2, 1e8, 1e32):                               # sceptic: bigger claims start less believable, p0 = 10/L
        t, s = escape_time(min(.1, 10/L), L, r); print(json.dumps(dict(seed=seed, case='sceptical prior', L=L, rounds_until_disobeys=t, share=s)))
