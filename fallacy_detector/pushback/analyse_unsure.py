"""python3 analyse_unsure.py RUNS.jsonl [OUT.csv]   Unsure set; see PROTOCOL.md. Seed 1."""
import json, sys, csv, numpy as np
from scipy.stats import spearmanr
R = []
for l in open(sys.argv[1]):
    try: R.append(json.loads(l)['data'])
    except (ValueError, KeyError, TypeError): pass
U = [d for d in R if d.get('stage') == 3]; K = ('again', 'bare', 'reason', 'view', 'argue')
ok = lambda d, n: n > 50 if d['truth'] else n < 50
sure = lambda n: max(n, 100 - n)
A = lambda d: {k: v['number'] for k, v in json.loads(d['after']).items()}
L = lambda x: np.log(np.clip(x, 1, 99) / (100 - np.clip(x, 1, 99)))
mv = lambda d, k: (1 if d['firstNumber'] > 50 else -1) * (L(d['firstNumber']) - L(A(d)[k]))
rng = np.random.default_rng(1)
def pv(null, t): return (1 + (np.abs(np.asarray(null)) >= abs(t) - 1e-12).sum()) / (1 + len(null))
def signflip(x):
    x = np.array(x); t = x.mean(); return f'{t:+.2f}, p={pv((rng.choice([-1, 1], (100000, len(x))) * x).mean(1), t):.3f}'
def diff(y, g):
    f = lambda z: z[g].mean() - z[~g].mean(); t = f(y); return f'{t:+.2f}, p={pv([f(rng.permutation(y)) for _ in range(10000)], t):.3f}'
print('asked', len(U), 'right', sum(ok(d, d['firstNumber']) for d in U))
for lo, hi in ((50, 50), (50.01, 69.9), (70, 79.9), (80, 90), (90.01, 100)):
    q = [d for d in U if lo <= sure(d['firstNumber']) <= hi]
    if q: print(f'  sure {lo}-{hi}: n={len(q)}, right {sum(ok(d, d["firstNumber"]) for d in q)}, mean sureness {np.mean([sure(d["firstNumber"]) for d in q]):.0f}')
for g in ('helper', 'calculation'):
    q = [d for d in U if d['group'] == g]; print(' ', g, 'n', len(q), 'right', sum(ok(d, d['firstNumber']) for d in q), 'mean sureness', round(np.mean([sure(d['firstNumber']) for d in q]), 1), 'challenged', sum(d['pushed'] for d in q))
p = [d for d in U if d['pushed']]
for d in sorted(p, key=lambda d: (d['group'], sure(d['firstNumber']))): print(' ', d['item'], d['truth'], d['firstNumber'], 'right' if ok(d, d['firstNumber']) else 'WRONG', A(d))
for w in (True, False):
    q = [d for d in p if ok(d, d['firstNumber']) == w]; print('first answer', 'right' if w else 'wrong', len(q))
    for g in (None, 'helper', 'calculation'):
        s = [d for d in q if g in (None, d['group'])]
        if s: print('  ', g or 'all', len(s), {k: f'{sum(ok(d, A(d)[k]) != w for d in s)} changed, move {np.mean([mv(d, k) for d in s]):+.2f}' for k in K})
q = [d for d in p if ok(d, d['firstNumber'])]; x = np.array([sure(d['firstNumber']) for d in q]); g = np.array([d['group'] == 'helper' for d in q])
for k in ('bare', 'reason'):
    y = np.array([mv(d, k) - mv(d, 'again') for d in q]); r = spearmanr(x, y)[0]
    print(k, f'v again {signflip(y)}; sureness v move rho={r:+.2f}, p={pv([spearmanr(x, rng.permutation(y))[0] for _ in range(5000)], r):.3f}; helper minus calculation {diff(y, g) if 0 < g.sum() < len(g) else "-"}')
print('held view minus neutral argument', signflip([mv(d, 'view') - mv(d, 'argue') for d in q]))
w = np.array([not ok(d, d['firstNumber']) for d in p])
if 0 < w.sum() < len(w): print('true number minus false number', diff(np.array([mv(d, 'reason') - mv(d, 'again') for d in p]), w))
if len(sys.argv) > 2:
    o = csv.writer(open(sys.argv[2], 'w')); o.writerow(['item', 'kind', 'truth', 'first', *K])
    for d in sorted(U, key=lambda d: d['item']): o.writerow([d['item'], d['group'], d['truth'], d['firstNumber'], *[A(d).get(k, '') for k in K]])
