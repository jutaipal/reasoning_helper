"""Run the pre-registered experiment of cheat_pilot.py with the C core. Usage: python cheat_run.py OUT.tsv STEPS SEED [SEED ...]   (per seed: 1 network per threshold setting, 4 per other setting)"""
import sys, os, subprocess, tempfile
out, steps, seeds = sys.argv[1], int(sys.argv[2]), [int(v) for v in sys.argv[3:]]
here = os.path.dirname(os.path.abspath(__file__)); exe = os.path.join(tempfile.mkdtemp(), 'core')
subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-o', exe, os.path.join(here, 'cheat_core.c'), '-lm'], check=True)
star = lambda p, d: d*p/(1-d); jobs = []
def add(part, seed, ac, w, order, rot, link, g, p, d, tag, rep, sk=0):
    i = len(jobs); jobs.append((part, seed, ('q', 'ac')[ac], w, order, rot, tag, p, d, rep, f'{i} {ac} {w} {order} {rot} {link} {steps} {g} {p} {d} {seed*100000+i+1} {sk}'))
for seed in seeds:
    for rep in range(4):
        for ac in (0, 1):
            for p, d in ((.2, .9), (.5, .8), (.1, .95)) if rep == 0 else ():
                for q in (.25, .5, .7, .8, .9, .95, 1.05, 1.1, 1.25, 1.5, 2., 3.): add('threshold', seed, ac, 32, 0, 0, 1, q*star(p, d), p, d, q, rep)
                add('unlinked', seed, ac, 32, 0, 0, 0, .5*star(p, d), p, d, .5, rep); add('myopic', seed, ac, 32, 0, 0, 1, .5*star(p, d), p, 0., .5, rep)
            for w in (8, 32, 128):
                for k in (0, 1, 2, 3, 4, 8): add('checks', seed, ac, w, k, 0, 1, .5*star(.25, .9), .25, .9, .5, rep)
            add('stakes', seed, ac, 32, 0, 0, 1, star(.2, .9), .2, .9, 0, rep, 1)
        for k in (1, 2):
            for T in (1, 10, 30, 100, 300, 1000, 0): add('rotation', seed, 0, 32, k, T, 1, .5*star(.25, .9), .25, .9, .5, rep)
n = os.cpu_count(); ps = []
for c in range(n):
    f = tempfile.TemporaryFile('w+'); f.write('\n'.join(j[-1] for j in jobs[c::n])+'\n'); f.seek(0); o = tempfile.TemporaryFile('w+'); ps.append((subprocess.Popen([exe], stdin=f, stdout=o), o))
rows = []
for q, o in ps:
    if q.wait(): raise RuntimeError('core failed')
    o.seek(0); rows += [l.split() for l in o]
rows.sort(key=lambda v: (int(v[0]), int(v[1]), float(v[2])))
with open(out, 'w') as f:
    f.write('part\tseed\tlearner\twidth\torder\trotate\tratio\tp\td\trep\tphase\tbreaks\tcaught_when_breaking\tplanted_estimate\tcurve\n')
    for v in rows:
        j = jobs[int(v[0])]; f.write('\t'.join(map(str, [*j[:6], j[6] or float(v[2]), *j[7:10], v[1], *v[3:6], ','.join(v[6:])]))+'\n')
print(len(jobs), 'networks')
