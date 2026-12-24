"""Checks of POWER_DYNAMICS.md. Usage: python dynamics_check.py SEED[,SEED...]  (writes one JSON line per result)"""
import sys, json
import numpy as np
SEEDS = [int(x) for x in sys.argv[1].split(',')]
say = lambda **k: print(json.dumps(k, default=float), flush=True)

# 1. Shared core: share f of beliefs that fall if the core is removed; each new belief rests on two earlier ones
def core(p, seed, n0=200, f0=.2, N=51200, R=200):
    r = np.random.default_rng(seed); D = np.zeros((R, N), bool); D[:, :int(n0*f0)] = 1; a = np.arange(R)
    for n in range(n0, N):
        x, y = D[a, r.integers(0, n, R)], D[a, r.integers(0, n, R)]
        D[:, n] = np.where(r.random(R) < p, x | y, x & y)
    return D.mean()
for p in (.25, .4, .5, .6, .75):
    o = .25*256**(2*p-1); say(test='core', p=p, simulated=[core(p, s) for s in SEEDS], formula=o/(1+o))

# 2-4. Control s buys power; b/2 protected per side, A advantage, r compounding, e spillover between domains
def target(s, r, A, b, e=0.):
    q = (1-e)*s + e*s.mean(-1, keepdims=True); a = A*q**r; return b/2 + (1-b)*a/(a+(1-q)**r)
def settle(s, r, A, b, e=0., n=4000):
    for _ in range(n): s = s + .5*(target(s, r, A, b, e)-s)
    return s
B = .2
for r in (.5, 1, 1.2, 1.3, 1.5, 2, 3):
    say(test='equal_sides', r=r, r_times_1_minus_b=r*(1-B), share_from_51_percent=settle(np.array([[.51]]), r, 1., B, n=40000)[0, 0])
for r in (1, 1.5, 2, 3):
    A = np.exp(np.linspace(-3, 3, 6001))[:, None]
    lo, hi = (settle(np.full(A.shape, x), r, A, B)[:, 0] for x in (.1001, .8999)); i = np.diff(lo).argmax(); two = hi-lo > .01
    say(test='advantage_sweep', r=r, jump_at=A[i+1, 0], before=lo[i], after=lo[i+1], two_outcomes=[A[two].min(), A[two].max()] if two.any() else None)
E_ = np.linspace(0, 1, 1001)[:, None]
for r in (1.5, 2, 3):
    for A in (1., 1.3):
        out = []
        for seed in SEEDS:
            g = np.random.default_rng(seed); s = np.tile(np.r_[np.full(5, .85), np.full(5, .15)], (1001, 1))
            s = np.clip(settle(s, r, A, B, E_) + g.normal(0, 1e-3, s.shape), .01, .99); s = settle(s, r, A, B, E_, 20000)
            ok = (s.max(1) > .6) & (s.min(1) < .4); out.append(None if ok.all() else E_[np.argmin(ok), 0])
        say(test='territories', r=r, A=A, spillover_at_collapse=out)

# 5. Protection itself contested: defenders (1-s)+w s, attackers (1-w)s, sharpness q
def contested(w, s, b, r, A, b0, q, n=6000):
    for _ in range(n):
        d, a = ((1-s)+w*s)**q, ((1-w)*s)**q; c = A*s**r
        s, b = s+.3*(b/2+(1-b)*c/(c+(1-s)**r)-s), b+.3*(b0*d/(d+a)-b)
    return s, b
w = np.linspace(0, 1, 1001)
for b0 in (.2, .5):
    for r, A in ((1, 1.5), (2, 1.5), (3, 1.5), (2, 5)):
        for q in (1, 2, 4, 8):
            f = lambda s0, b1: contested(w, np.full(1001, s0), np.full(1001, b1), r, A, b0, q)
            (s, b), (s2, b2) = f(.9, b0), f(.999, 0.); i, j = np.argmax(b >= b0/2), np.argmax(b2 >= b0/2)
            say(test='contested_protection', b0=b0, r=r, A=A, q=q, w_kept=w[i], w_recovered=w[j], strong_share_there=s[i], rule=1-1/(2*s[i]), largest_step=np.abs(np.diff(b)).max()/b0, weak_share_w0=1-s[0])
