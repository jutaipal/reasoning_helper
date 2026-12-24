"""Does slowing the stronger side let one weak lever control many directions? Usage: python slowdown_check.py SEED[,SEED...]
Stronger side: n = 4 drifting directions, dx/dt = (A/c) x + b u(t). Weaker side: one lever, |u| <= 1, one move per unit time.
Output: median size of the largest random deviation that some sequence of moves can bring to zero (exact linear
program), and the share of deviations of size 1 that can be undone.
Horizon: 'patient' = 50 of the stronger side's time units (50 c moves); 'fixed' = 200 moves whatever c is.
coupled: directions influence each other. separate: different growth rates, no influence. identical: same rate, no influence.
one_blocked: as coupled, but the lever cannot reach one direction, directly or indirectly."""
import sys, json
import numpy as np
from scipy.linalg import expm
from scipy.optimize import linprog
n, TRIALS = 4, 40
def system(kind, r):
    b = np.abs(r.normal(size=n))+.3; b /= np.linalg.norm(b)
    if kind == 'identical': return .3*np.eye(n), b
    if kind == 'separate': return np.diag(r.uniform(.1, .5, n)), b
    G = r.normal(size=(n, n))
    if kind == 'one_blocked': G[-1, :-1] = 0; b[-1] = 0
    return .3*np.eye(n) + G*.2/np.abs(np.linalg.eigvals(G).real).max(), b      # every direction drifts, at rates 0.1 to 0.5
def largest(A, b, c, x0, H):
    M = expm(np.block([[A/c, b[:, None]], [np.zeros((1, n+1))]])); F, g = M[:n, :n], M[:n, n]
    Fi = np.linalg.inv(F); cols, v = [], Fi@g
    for _ in range(H): cols.append(v); v = Fi@v
    C = np.array(cols).T; s = np.abs(C).max(1, keepdims=True)
    if (s == 0).any(): return 0.                                 # a direction the lever never touches
    q = linprog(np.r_[np.zeros(H), -1], A_eq=np.c_[C, x0]/s, b_eq=np.zeros(n), bounds=[(-1, 1)]*H+[(0, None)], method='highs')
    if q.status != 0: raise RuntimeError(q.message)
    return -q.fun
for seed in map(int, sys.argv[1].split(',')):
    for kind in ('coupled', 'separate', 'identical', 'one_blocked'):
        for horizon in ('patient', 'fixed'):
            out = {}
            for c in (1, 2, 4, 8, 16, 32):
                r = np.random.default_rng(seed); th = []
                for _ in range(TRIALS):
                    A, b = system(kind, r); x = r.normal(size=n); th.append(largest(A, b, c, x/np.linalg.norm(x), 50*c if horizon == 'patient' else 200))
                out[c] = [round(float(np.median(th)), 3), float(np.mean(np.array(th) >= 1))]
            print(json.dumps(dict(seed=seed, system=kind, horizon=horizon, median_size_and_share_by_slowdown=out)), flush=True)
