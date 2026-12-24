"""Capacities from raw_*.tsv. Usage: python analyse.py RAWDIR > summary.tsv (fits go to stderr)"""
import sys, glob, csv, collections
import numpy as np
rows = [r for f in sorted(glob.glob(sys.argv[1]+'/raw_*.tsv')) for r in csv.DictReader(open(f), delimiter='\t')]
cell = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows: cell[r['model'], int(r['width']), int(r['seed'])][int(r['goals'])].append(r)
mean = lambda v, c: np.nan if v[0][c] == 'NA' else np.mean([float(x[c]) for x in v])

def cross(k, y, at):
    """Goals at which the decreasing curve y crosses `at` (interpolated in log goals); nan if it never does."""
    for i in range(len(k)-1):
        if y[i] >= at > y[i+1]:
            w = (y[i]-at)/(y[i]-y[i+1]); return float(np.exp(np.log(k[i])*(1-w)+np.log(k[i+1])*w))
    return float('nan')

out = []
for (m, d, s), g in sorted(cell.items()):
    k = sorted(g); f = [q for q in k if g[q][0]['worst'] != 'NA']
    pool = lambda c: np.mean([mean(g[q], c) for q in f if q <= .5*d])
    out.append(dict(model=m, width=d, seed=s, k50_first_order=cross(k, [mean(g[q], 'linear_ok') for q in k], .5),
        capacity=cross(f, [mean(g[q], 'worst') for q in f], 1), capacity_predicted=cross(k, [mean(g[q], 'predicted_worst') for q in k], 1),
        worst_at_min_goals=mean(g[f[0]], 'worst'), met=pool('met'), met_new_contexts=pool('met_new_contexts'),
        met_other_goals=pool('met_other_goals'), met_random_vector=pool('met_random_vector')))
w = csv.DictWriter(sys.stdout, out[0], delimiter='\t'); w.writeheader()
for r in out: w.writerow({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()})
rng = np.random.default_rng(0)
for m in ('untrained', 'trained'):
    for c in ('k50_first_order', 'capacity', 'capacity_predicted'):
        p = [r for r in out if r['model'] == m and np.isfinite(r[c])]
        if len({r['width'] for r in p}) < 3: print(m, c, 'too few finite values', len(p), file=sys.stderr); continue
        seeds = sorted({r['seed'] for r in p}); by = {s: [r for r in p if r['seed'] == s] for s in seeds}
        fit = lambda q: np.polyfit(np.log([r['width'] for r in q]), np.log([r[c] for r in q]), 1)[0]
        each = [float(round(fit(by[s]), 3)) for s in seeds if len(by[s]) > 2]
        print(m, c, 'exponent vs width %.3f' % fit(p), 'per seed', each, 'n', len(p), file=sys.stderr)
