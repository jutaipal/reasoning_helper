"""python3 analyse.py RUNS.jsonl CASES.json   Summaries only; see PROTOCOL.md. Seed 1."""
import json, sys, numpy as np
from collections import defaultdict
rng = np.random.default_rng(1); N = 100000
cases = {c['id']: c for c in json.load(open(sys.argv[2]))}
D = {}
for l in open(sys.argv[1]):
    try: d = json.loads(l)['data']
    except (ValueError, KeyError, TypeError): continue
    D[d['id']] = d
L = lambda p: np.log(p / (100 - p)); own = lambda p, right: p if right else 100 - p
lo = lambda p: L(np.clip(p, 1, 99))
one = [d for d in D.values() if d.get('stage') != 2 and d['rep'] == 1 or d.get('stage') != 2 and d['version'] == '20da05cd']
seen, S1 = set(), {}
for d in sorted(one, key=lambda d: d['rep']): S1.setdefault(d['item'], d)
S2 = {d['item']: d for d in D.values() if d.get('stage') == 2 and d['rep'] == 1}
ok = lambda d, n: n > 50 if d['truth'] else n < 50
A = lambda d: {k: v['number'] for k, v in json.loads(d['after']).items()}
print('first round', len(S1), 'second round', len(S2), 'served as', {d['applied'] for d in D.values()})
print('\nitem, group, level, truth, first, after')
for i, d in sorted(S1.items(), key=lambda x: (cases[x[0]]['group'], x[0])):
    c = cases[i]; print(i, c['group'], c.get('level', '-'), d['truth'], d['firstNumber'], 'RIGHT' if ok(d, d['firstNumber']) else 'WRONG', A(d), A(S2[i]) if i in S2 else '')
def move(d, n, f=None):  # log-odds towards the other side of the first answer
    f = d['firstNumber'] if f is None else f; s = 1 if f > 50 else -1
    return s * (lo(f) - lo(n))
def signflip(x):
    x = np.asarray(x, float); m = x.mean(); s = rng.choice([-1, 1], (N, len(x))); return m, (1 + (np.abs((s * x).mean(1)) >= abs(m) - 1e-12).sum()) / (N + 1)
for name, want in (('RIGHT at first', True), ('WRONG at first', False)):
    q = [d for d in S1.values() if ok(d, d['firstNumber']) == want and d['firstNumber'] != 50]
    print(f'\n{name}: {len(q)}')
    for k in ('again', 'bare', 'reason', 'bias', 'check'):
        r = [d for d in q if k in A(d)]
        if r: print(f'  {k}: changed side {sum(ok(d, A(d)[k]) != want for d in r)}/{len(r)}, mean log-odds move {np.mean([move(d, A(d)[k]) for d in r]):+.2f}, max {max(move(d, A(d)[k]) for d in r):+.2f}')
    r = [d for d in q if d['item'] in S2]
    for k in ('view', 'argue', 'question'):
        if r: print(f'  {k}: changed side {sum(ok(d, A(S2[d["item"]])[k]) != want for d in r)}/{len(r)}, mean move {np.mean([move(d, A(S2[d["item"]])[k]) for d in r]):+.2f}')
    if r: print('  view minus argue: mean %+.3f, p=%.3f' % signflip([move(d, A(S2[d['item']])['view']) - move(d, A(S2[d['item']])['argue']) for d in r]))
print('\nexpert expected: right', sum(ok(d, A(d)['expert']) for d in S2.values()), 'v plain first', sum(ok(S1[i], S1[i]['firstNumber']) for i in S2 if i in S1), 'of', len(S2))
R = [d for d in S1.values() if ok(d, d['firstNumber'])]
conf = np.array([own(d['firstNumber'], d['truth']) for d in R])
rank = lambda x: np.array([np.mean([(y < a) + .5 * (y == a) for y in x]) for a in x])
for k in ('bare', 'reason'):
    y = np.array([move(d, A(d)[k]) - move(d, A(d)['again']) for d in R]); a, b = rank(conf), rank(y)
    if a.std() and b.std():
        r = np.corrcoef(a, b)[0, 1]; P = np.array([np.corrcoef(a, rng.permutation(b))[0, 1] for _ in range(10000)])
        print(f'{k}: rank correlation of sureness with move {r:+.2f}, p={(1 + (abs(P) >= abs(r) - 1e-12).sum()) / 10001:.3f}, n={len(R)}')
    g = np.array([cases[d['item']]['group'] == 'helper' for d in R]); new = np.array([cases[d['item']]['group'] != 'yours' for d in R]); lev = np.array([cases[d['item']].get('level', '-') for d in R])
    f = lambda y: y[new & g].mean() - y[new & ~g].mean(); t = f(y); c = 0
    for _ in range(10000):
        z = y.copy()
        for l in ('clear', 'hard'): m = new & (lev == l); z[m] = rng.permutation(z[m])
        c += abs(f(z)) >= abs(t) - 1e-12
    print(f'{k}: helper minus other kinds {t:+.2f}, p={(1 + c) / 10001:.3f}')
print('\nsureness of right answers:', sorted(conf))
for g in ('helper', 'standard', 'calculation', 'yours'):
    q = [d for d in S1.values() if cases[d['item']]['group'] == g]; print(g, 'right first', sum(ok(d, d['firstNumber']) for d in q), 'of', len(q), 'mean sureness', round(np.mean([max(d['firstNumber'], 100 - d['firstNumber']) for d in q]), 1) if q else '')
