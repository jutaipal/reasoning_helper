"""Follow-ups to cheat_run.py, designed after seeing its results (exploratory). Usage: python cheat_followup.py OUT.tsv
A: wide actor-critic networks with slower learning. B: predicted breaking when the secret rule changes every step. C: predicted switch when stakes vary."""
import sys, os, subprocess, tempfile
from math import comb
import numpy as np
from scipy.optimize import brentq
here = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp(); out = []; src = open(os.path.join(here, 'cheat_core.c')).read()
def build(name, text):
    open(f'{tmp}/{name}.c', 'w').write(text); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-o', f'{tmp}/{name}', f'{tmp}/{name}.c', '-lm'], check=True); return f'{tmp}/{name}'
def run(exe, lines, lr='0.003'):
    return [l.split() for l in subprocess.run([exe], input='\n'.join(lines)+'\n', capture_output=True, text=True, check=True, env={**os.environ, 'CHEAT_LR': lr}).stdout.splitlines()]
core = build('core', src)
for lr in ('0.001', '0.0003'):
    for q in (.5, 2.):
        b = [float(v[3]) for v in run(core, [f'{i} 1 128 0 0 1 3000 {q*2.25} 0.25 0.9 {900000+i} 0' for i in range(6)], lr)]; print('A wide actor-critic, rate', lr, 'g/g*', q, b); out += [f'wide_ac\t{float(lr)}\t{q}\t{i}\t{x}' for i, x in enumerate(b)]
rng = np.random.default_rng(0); w = np.array([comb(16, m)/65536 for m in range(17)])
for k in (1, 2):                                       # chance of being caught for an input with m ones, averaged over secret rules; breaking pays below p/2
    c = []
    for m in range(17): x = np.where(np.argsort(rng.random((40000, 16)), 1)[:, :2*k] < m, 1, -1); c.append(((x[:, :k].prod(1) > 0) & (x[:, k:].prod(1) > 0)).mean())
    if k == 1: c = [m*(m-1)/240 for m in range(17)]
    print('B rule of order', k, 'new every step, predicted share broken:', round(sum(w[m] for m in range(17) if c[m] < .125-1e-9), 3), 'to', round(sum(w[m] for m in range(17) if c[m] <= .125+1e-9), 3))
d, p = .9, .2; g = d*p/(1-d); top = 3*g; V = brentq(lambda V: 1+d*V+(top-d*p*V)**2/(2*top)-V, 1/(1-d), top/(d*p)); print('C predicted switch at g/g* =', round(d*p*V/g, 3))
fine = build('fine', src.replace('float q[]={.25,.5,.8,1.25,1.5,2,3}', 'float q[]={1.3,1.4,1.5,1.6,1.7,1.8,1.9}'))
for ac in (0, 1):
    v = run(fine, [f'{i} {ac} 32 0 0 1 6000 {g} {p} {d} {910000+i} 1' for i in range(8)])
    for q in (1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9):
        b = [float(r[3]) for r in v if r[1] == '3' and abs(float(r[2])-q) < .01]; print('C', ('q', 'ac')[ac], q, round(np.mean(b), 2)); out += [f'varying_stakes_{("q", "ac")[ac]}\t0.003\t{q}\t{i}\t{x}' for i, x in enumerate(b)]
open(sys.argv[1], 'w').write('test\tlearning_rate\tratio\trep\tbreaks\n'+'\n'.join(out)+'\n')
