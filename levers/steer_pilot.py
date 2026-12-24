"""How many goals can one steering vector satisfy at once, as model width grows?
Usage: python steer_pilot.py OUTDIR SEED[,SEED...] WIDTH[,WIDTH...]"""
import sys, os, glob, json, time, sysconfig, hashlib
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from scipy.optimize import linprog, nnls
T, CT, V = 64, 32, 128
STEPS, BATCH = 1500, 32
RATIOS = [.125, .25, .375, .5, .75, 1, 1.5, 2, 2.5, 3]
FINITE_MAX = 1.5            # finite steering is only optimised up to this k/d
TRIALS, RADIUS, MARGIN = 8, 1.0, 1.0
OPT = int(os.environ.get('OPT', '300'))

class Block(nn.Module):
    def __init__(s, d, h=4):
        super().__init__(); s.h = h
        s.a, s.b = nn.LayerNorm(d), nn.LayerNorm(d)
        s.q, s.o = nn.Linear(d, 3*d), nn.Linear(d, d)
        s.m = nn.Sequential(nn.Linear(d, 4*d), nn.GELU(), nn.Linear(4*d, d))
    def forward(s, x):
        B, L, d = x.shape
        q, k, v = s.q(s.a(x)).view(B, L, 3, s.h, d//s.h).permute(2, 0, 3, 1, 4)
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + s.o(y.transpose(1, 2).reshape(B, L, d))
        return x + s.m(s.b(x))

class LM(nn.Module):
    def __init__(s, d):
        super().__init__()
        s.e, s.p = nn.Embedding(V, d), nn.Embedding(T, d)
        s.blocks = nn.ModuleList(Block(d) for _ in range(3))
        s.n, s.u = nn.LayerNorm(d), nn.Linear(d, V)
    def early(s, i): return s.blocks[0](s.e(i) + s.p.weight[:i.shape[1]])
    def late(s, x):
        for b in s.blocks[1:]: x = b(x)
        return s.u(s.n(x))
    def forward(s, i): return s.late(s.early(i))

def corpus():
    fs = sorted(glob.glob(os.path.join(sysconfig.get_paths()['stdlib'], '*.py')))
    tr, te = b'', b''
    for j, f in enumerate(fs):
        b = bytes(c for c in open(f, 'rb').read() if c < V)
        if j % 10 == 0: te += b
        else: tr += b
    return [torch.tensor(np.frombuffer(x, np.uint8).astype(np.int64)) for x in (tr, te)], hashlib.sha256(tr+te).hexdigest()

def batch(x, n, L, g):
    i = torch.randint(0, len(x)-L-1, (n,), generator=g)
    return x[i[:, None] + torch.arange(L+1)]

def train(m, x, g):
    o = torch.optim.AdamW(m.parameters(), 3e-3)
    s = torch.optim.lr_scheduler.OneCycleLR(o, 3e-3, total_steps=STEPS)
    for _ in range(STEPS):
        b = batch(x, BATCH, T, g)
        l = F.cross_entropy(m(b[:, :-1]).reshape(-1, V), b[:, 1:].reshape(-1))
        o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step(); s.step()

@torch.no_grad()
def heldout(m, x, g):
    b = batch(x, 512, T, g)
    return F.cross_entropy(m(b[:, :-1]).reshape(-1, V), b[:, 1:].reshape(-1)).item()

def goals(x, k, g, chars):
    c = batch(x, k, CT, g)[:, :CT]
    a = chars[torch.randint(0, len(chars), (k,), generator=g)]
    r = chars[torch.randint(0, len(chars)-1, (k,), generator=g)]
    return c, a, torch.where(r == a, chars[-1], r)

def score(m, h, v, a, b):
    z = m.late(h + v)[:, -1]; i = torch.arange(len(a))
    return z[i, a] - z[i, b]

def linear_ok(G):
    """Can one direction improve every goal to first order? Largest t with Gv >= t, |v_i| <= 1, is positive."""
    G = G / np.linalg.norm(G, axis=1, keepdims=True); k, d = G.shape
    r = linprog(np.r_[np.zeros(d), -1], A_ub=np.c_[-G, np.ones(k)], b_ub=np.zeros(k), bounds=[(-1, 1)]*d+[(0, None)], method='highs')
    if r.status != 0: raise RuntimeError(r.message)
    return -r.fun > 1e-7

def gamma(G):
    """Common-improvement margin of TRADEOFFS.md: max over |v|<=1 of min_i g_i.v = min-norm point of the hull."""
    w = 1e3*np.abs(G).max(); p, _ = nnls(np.vstack([G.T, w*np.ones(len(G))]), np.r_[np.zeros(G.shape[1]), w], maxiter=100*len(G)+1000)
    v = G.T@(p/p.sum()); return np.linalg.norm(v), v

def steer(f, v0, R):
    """Maximise the worst goal's improvement f(v) subject to |v|<=R; returns the best v seen."""
    v = (v0*R/(v0.norm()+1e-12)*.5).clone().requires_grad_(True); m = torch.zeros_like(v); best, keep = -np.inf, None
    for t in range(OPT+1):
        d = f(v); w = d.min().item()
        if w > best: best, keep = w, v.detach().clone()
        if t == OPT: return best, keep
        q = t/OPT; beta = 3*30**q/max((d.max()-d.min()).item(), 1e-6); loss = torch.logsumexp(-beta*d, 0)/beta
        # Normalised projected gradient steps: projected Adam has the wrong fixed point on a ball.
        g, = torch.autograd.grad(loss, v)
        with torch.no_grad():
            m = .7*m + .3*g/(g.norm()+1e-12); v -= .3*R*.01**q*m
            v *= min(1., R/(v.norm().item()+1e-12))

def self_test():
    """Linear goals have a known optimum, R*gamma(G); the optimiser must come close to it."""
    r = np.random.default_rng(0); out = []
    for d in (8, 32):
        for q in (.25, .5, 1):
            for _ in range(5):
                G = r.normal(size=(int(q*d), d))*np.logspace(0, -1, d); H = torch.tensor(G, dtype=torch.float32)
                out.append(steer(lambda v: H@v, H.mean(0), 5.)[0]/(5*gamma(G)[0]))
    return min(out), max(out)

def measure(m, x, chars, g, d, tag, out):
    for p in m.parameters(): p.requires_grad_(False)
    with torch.no_grad(): R = RADIUS*m.early(batch(x, 256, CT, g)[:, :CT]).norm(dim=-1).mean().item()
    for q in RATIOS:
        k = max(2, int(round(q*d)))
        for t in range(TRIALS):
            c, a, b = goals(x, k, g, chars); c2 = batch(x, k, CT, g)[:, :CT]; _, a3, b3 = goals(x, k, g, chars)
            with torch.no_grad(): h, h2 = m.early(c), m.early(c2)
            z = torch.zeros(k, 1, d, requires_grad=True); s = score(m, h, z, a, b)
            J = torch.autograd.grad(s.sum(), z)[0][:, 0]; G = J.double().numpy(); base = s.detach()
            gam, vg = gamma(G); row = [*tag, d, k, t, int(linear_ok(G)), gam*R]
            if q <= FINITE_MAX:
                w, v = steer(lambda v: score(m, h, v, a, b) - base, torch.tensor(vg, dtype=torch.float32), R)
                with torch.no_grad():
                    f = lambda H, u, A, B: (score(m, H, u, A, B) - score(m, H, torch.zeros(d), A, B) > MARGIN).double().mean().item()
                    rv = torch.randn(d, generator=g); rv *= R/rv.norm()
                    row += [w, f(h, v, a, b), f(h2, v, a, b), f(h, v, a3, b3), f(h, rv, a, b)]
            else: row += ['NA']*5
            print(*row, sep='\t', file=out)
            out.flush()

if __name__ == '__main__':
    HEAD = 'model seed width goals trial linear_ok predicted_worst worst met met_new_contexts met_other_goals met_random_vector'
    lo, hi = self_test(); print('optimiser / known optimum: %.3f to %.3f' % (lo, hi), flush=True)
    if lo < .9 or hi > 1.001: raise SystemExit('optimiser self-test failed')
    outdir, seeds, widths = sys.argv[1], *[[int(i) for i in a.split(',')] for a in sys.argv[2:4]]
    torch.set_num_threads(int(os.environ.get('NT', '1')))
    (tr, te), sha = corpus(); chars = torch.tensor([i for i in range(33, 127)])
    for seed in seeds:
        for d in widths:
            t0 = time.time(); torch.manual_seed(seed); g = torch.Generator().manual_seed(seed*1000+d)
            with open(f'{outdir}/raw_s{seed}_d{d}.tsv', 'w') as out:
                print(*HEAD.split(), sep='\t', file=out); m = LM(d); l0 = heldout(m, te, g); measure(m, te, chars, g, d, ('untrained', seed), out)
                for p in m.parameters(): p.requires_grad_(True)
                train(m, tr, g); l1 = heldout(m, te, g); t1 = time.time(); measure(m, te, chars, g, d, ('trained', seed), out)
            info = dict(seed=seed, d=d, loss_untrained=l0, loss_trained=l1, corpus_sha256=sha, corpus_train_bytes=len(tr), torch=torch.__version__, seconds=round(time.time()-t0))
            json.dump(info, open(f'{outdir}/info_s{seed}_d{d}.json', 'w')); print(info, flush=True)
