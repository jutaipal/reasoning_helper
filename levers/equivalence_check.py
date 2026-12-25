"""Is the critical strength in REPEATED.md the known limit for control over a channel that drops messages? Usage: python equivalence_check.py SEED
Known game (Moon and Basar): x' = a x + b u + w, b = 1 with probability 1-p, neither side knows b in advance. Here with free control effort.
Compared with the formula for R bits per round, using p = 4^-R. Critical strength found by bisection on the game's Riccati recursion."""
import sys, json
import numpy as np
seed = int(sys.argv[1]); r = np.random.default_rng(seed)
def formula(a, R): Q = 2.**R; return (Q-a)**2 if a >= Q-1/Q else 1-a*a/(Q*Q-1)
def finite(a, p, G):
    Z = 1.
    for _ in range(20000):
        if Z*G >= 1: return False
        f = lambda c: Z*c*c*p*(1-p)+Z*(a-(1-p)*c)**2/(1-G*Z)          # u = -c x, worst push already maximised
        c = a*(1-p)/((1-p)**2+p*(1-p)*(1-G*Z)); assert f(c) <= min(f(c+.01), f(c-.01))+1e-9
        n = 1+f(c)
        if abs(n-Z) < 1e-13*n: return True
        Z = n
    return True
got, want = [], []
for _ in range(100):
    R = r.uniform(.2, 3); a = r.uniform(.1, .97*2**R); lo, hi = 0, 1.5
    for _ in range(24): m = (lo+hi)/2; lo, hi = (m, hi) if finite(a, 4.**-R, m) else (lo, m)
    got.append(lo); want.append(formula(a, R))
got, want = np.array(got), np.array(want)
print(json.dumps(dict(test='dropped_message_equivalence', seed=seed, cases=100, max_error=float(abs(got-want).max()), shuffled_median_error=float(np.median(abs(got-r.permutation(want)))))))
