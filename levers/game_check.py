"""Checks of the formulas in README.md. Usage: python game_check.py SEED[,SEED...]"""
import sys, json
import numpy as np
from math import comb
from scipy.optimize import linprog

def share(g, h, k): return k*g/((1+g)*(1+h) - k*g*h)

def nash(rng, N=200000, B=200):
    """Free (binned) best replies, so linear strategies are not assumed."""
    rows = []
    for g, h, R in [(3, 3, .5), (3, 3, 1), (3, 3, 50), (10, 1, 1), (1, 10, 1), (3, 0, 1)]:
        k = 1 - 2**(-2*R); d = rng.normal(size=N); y = d + rng.normal(size=N)*np.sqrt((1-k)/k)
        bins = lambda v: np.minimum(np.argsort(np.argsort(v))*B//N, B-1)
        mean = lambda b, v: (np.bincount(b, v, B)/np.bincount(b, minlength=B))[b]
        by, bd, c1, c2 = bins(y), bins(d), np.zeros(N), np.zeros(N)
        for _ in range(500):
            n1 = g/(1+g)*mean(by, d-c2); n2 = -h/(1+h)*mean(bd, n1)
            e = abs(n1-c1).max() + abs(n2-c2).max(); c1, c2 = n1, n2
            if e < 1e-10: break
        else: raise RuntimeError('best replies did not converge')
        rows.append(dict(g=g, h=h, bits=R, simulated=(c1+c2)@d/(d@d), formula=share(g, h, k)))
    p = rng.permutation(N)
    return rows, float(g/(1+g)*(mean(by[p], d)@d)/(d@d))

def lever_count(rng, n=12, trials=300):
    bad = 0
    for _ in range(trials):
        a, b = rng.integers(0, n+1, 2); A, B = rng.normal(size=(n, a)), rng.normal(size=(n, b))
        bad += int((np.linalg.eigvalsh(A@A.T + B@B.T) > 1e-9).sum()) != min(n, a+b)
    return int(bad)

def improve(rng, m=10, trials=400):
    """Set k goals exactly vs improve all k, with very unequal lever strengths."""
    s = np.logspace(0, -3, m); out = []
    for k in (5, 10, 15, 20, 25, 30):
        ok = 0
        for _ in range(trials):
            G = rng.normal(size=(k, m))*s; G /= np.linalg.norm(G, axis=1, keepdims=True)
            r = linprog(np.zeros(m), A_ub=-G, b_ub=-np.ones(k), bounds=(None, None), method='highs')
            if r.status not in (0, 2): raise RuntimeError(r.message)
            ok += r.status == 0
        out.append(dict(levers=m, goals=k, simulated=ok/trials, theory=sum(comb(k-1, j) for j in range(m))/2**(k-1)))
    return out

for seed in map(int, sys.argv[1].split(',')):
    rng = np.random.default_rng(seed); n, null = nash(rng)
    print(json.dumps(dict(seed=seed, nash=n, null_shuffled_knowledge=null, wrong_lever_counts_of_300=lever_count(rng), improve_all=improve(rng))))
