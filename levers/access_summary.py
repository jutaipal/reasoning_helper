"""Mean over seeds and trials, with the range of the per-seed means. Usage: python access_summary.py RAWDIR"""
import sys, glob, csv, collections, statistics as st
g = collections.defaultdict(lambda: collections.defaultdict(list))
for f in sorted(glob.glob(sys.argv[1]+'/access_*.tsv')):
    for x in csv.DictReader(open(f), delimiter='\t'): g[x['levers'], x['knowledge'], int(x['goals'])][x['seed']].append(x)
print('levers knowledge goals runs met met_lo met_hi new new_lo new_hi loss_increase loss_lo loss_hi'.replace(' ', '\t'))
for k, s in sorted(g.items()):
    row = [*k, sum(map(len, s.values()))]
    for c in ('met', 'met_new_contexts', 'loss_increase'):
        m = [st.mean(float(x[c]) for x in v) for v in s.values()]; row += ['%.3f' % v for v in (st.mean(m), min(m), max(m))]
    print(*row, sep='\t')
