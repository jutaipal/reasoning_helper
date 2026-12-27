"""Independent check of Compact.lean: solve the agent's decision problem numerically and compare with the condition g <= d p (V-O).
Usage: python compact_check.py SEED   (one JSON line per result)"""
import sys, json
import numpy as np
seed = int(sys.argv[1]); r = np.random.default_rng(seed); N = 5000
v, o = r.uniform(0, 2, N), r.uniform(-1, 1, N); d, p, g = r.uniform(.1, .99, N), r.uniform(0, 1, N), r.uniform(0, 5, N)
O = o/(1-d); W = np.zeros(N)
for _ in range(6000): W = np.maximum(v+d*W, v+g+d*((1-p)*W+p*O))      # best value over all policies
V = v/(1-d); best = W <= V+1e-7*(1+abs(V)); rule = g <= d*p*(V-O); near = abs(g-d*p*(V-O)) < 1e-5
say = lambda **k: print(json.dumps(k))
say(test='kept_iff', seed=seed, cases=N, kept=int(rule.sum()), disagreements=int((best != rule)[~near].sum()), too_close_to_call=int(near.sum()), shuffled_disagreements=int((best != r.permutation(rule)).sum()))
# auditors with a common cause: simulate misses and compare with the formula and its ceiling
c, m = .1, .1
for n in (1, 2, 5, 20):
    T = 2_000_000; common = r.random(T) < c*m; miss = common | (r.random(T) < ((1-c)*m)**n) if n > 5 else common | (r.random((T, n)) < (1-c)*m).all(1)
    say(test='auditors', seed=seed, n=n, caught_simulated=float(1-miss.mean()), formula=1-(c*m+((1-c)*m)**n), ceiling=1-c*m, caught_if_independent=1-m**n)
# hidden agents: do records at low stakes separate agents that will break at high stakes from those that will not?
low, high = 1., 4.; k = d*p*(V-O); at_low, at_high = k >= low, k >= high; i = at_low
say(test='record', seed=seed, perfect_record_at_low_stakes=int(i.sum()), of_those_break_at_high_stakes=int((i & ~at_high).sum()))
