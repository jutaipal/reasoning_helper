"""What does access buy? Levers (input text / one internal vector / all weights) x knowledge (blind search / gradients).
Every method gets about the same compute (900 forward passes; one gradient step counts as 3).
"careful" = gradients plus a penalty for changing predictions on ordinary training text.
Usage: python access_pilot.py OUTDIR SEED WIDTH [main|careful]"""
import os, sys, json, time
import torch, torch.nn.functional as F
from torch.func import functional_call
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steer_pilot import LM, corpus, train, heldout, batch, T
P, C = 8, 24                       # prefix and context length in bytes
KS, TRIALS, EVALS, GOAL = [8, 32, 128], 4, 900, 1.0
PENALTY = 10.
STEER_R, WEIGHT_R = 1.0, 0.05      # size limits: typical activation norm; 5% of the weight norm

def loss_of(d): return (F.softplus(4*(1.5*GOAL-d))/4).mean()

def blind(f, n, R, g):
    """(1+1) evolution strategy with step-size adaptation; sees only the outcome."""
    v = torch.zeros(n); best = loss_of(f(v)).item(); s = .3*R/n**.5
    for _ in range(EVALS-1):
        u = v + s*torch.randn(n, generator=g); u *= min(1., R/(u.norm().item()+1e-12)); l = loss_of(f(u)).item()
        if l < best: v, best, s = u, l, s*1.5
        else: s *= 1.5**-.25
    return v

def informed(f, n, R, g, harm=None):
    v = torch.zeros(n, requires_grad=True); m = torch.zeros(n); best = None
    for t in range(EVALS//3):
        l = loss_of(f(v)); q = 3*t/EVALS
        if harm is not None: l = l + PENALTY*harm(v)
        if best is None or l.item() < best[0]: best = (l.item(), v.detach().clone())
        d, = torch.autograd.grad(l, v)
        with torch.no_grad():
            m = .7*m + .3*d/(d.norm()+1e-12); v -= .3*R*.01**q*m; v *= min(1., R/(v.norm().item()+1e-12))
    return best[1]

def prefix_search(m, f, use_gradient, g):
    """One shared text prefix. Blind: random byte swaps. Informed: swaps drawn from the 64 best by gradient."""
    p = torch.full((P,), 10); best = loss_of(f(p)).item(); used = 1; pool = None; fails = 0
    while used < EVALS:
        if use_gradient and (pool is None or fails >= 30):
            hot = F.one_hot(p, 128).float().requires_grad_(True); d, = torch.autograd.grad(loss_of(f(hot)), hot)
            gain = (d*F.one_hot(p, 128)).sum(1, keepdim=True) - d; gain[:, :9] = -1e9; pool = gain.flatten().topk(64).indices; used += 3; fails = 0
        i = pool[torch.randint(0, 64, (1,), generator=g)].item() if use_gradient else torch.randint(0, P*128, (1,), generator=g).item()
        c = p.clone(); c[i//128] = max(9, i % 128); l = loss_of(f(c)).item(); used += 1
        if l < best: p, best, pool, fails = c, l, None, 0
        else: fails += 1
    return p

def main(out, seed, d, mode='main'):
    torch.set_num_threads(1); (tr, te), sha = corpus(); chars = torch.arange(33, 127); t0 = time.time()
    torch.manual_seed(seed); g = torch.Generator().manual_seed(seed*1000+d); m = LM(d); train(m, tr, g); base_loss = heldout(m, te, g)
    for q in m.parameters(): q.requires_grad_(False)
    names = [(n, q.shape, q.numel()) for n, q in m.named_parameters()]; flat = torch.cat([q.flatten() for q in m.parameters()]); N = len(flat)
    def weights(v):
        w, i, o = flat+v, 0, {}
        for n, sh, k in names: o[n] = w[i:i+k].view(sh); i += k
        return o
    def late_from(h): return m.late(h)[:, -1]
    def embed(p, c):                # p: byte indices or a one-hot matrix (for gradients)
        e = m.e(p) if p.dtype == torch.long else p@m.e.weight
        return m.blocks[0](torch.cat([e.expand(len(c), P, d), m.e(c)], 1) + m.p.weight[:P+C])
    nl = torch.full((P,), 10); ev = batch(te, 256, T, g); R = STEER_R*m.early(ev[:, :P+C]).norm(dim=-1).mean().item(); RW = WEIGHT_R*flat.norm().item()
    ce = lambda z, y: F.cross_entropy(z.reshape(-1, 128), y.reshape(-1)).item()
    with torch.no_grad(): ref = ce(m(ev[:, :-1]), ev[:, 1:])
    keep = batch(tr, 64, T, g)[:, :-1]              # training text, disjoint from the text used to score damage
    with torch.no_grad(): keep_lp = m(keep).log_softmax(-1); keep_h = m.early(keep)
    kl = lambda z: F.kl_div(z.log_softmax(-1), keep_lp, log_target=True, reduction='none').sum(-1).mean()
    harms = {'vector': lambda v: kl(m.late(keep_h+v)), 'weights': lambda v: kl(functional_call(m, weights(v), (keep,)))}
    tag = '' if mode == 'main' else '_'+mode
    with open(f'{out}/access{tag}_s{seed}_d{d}.tsv', 'w') as fo:
        print('seed width goals trial levers knowledge met met_new_contexts loss_increase'.replace(' ', '\t'), file=fo)
        for k in KS:
            for t in range(TRIALS):
                c, c2 = (batch(te, k, C, g)[:, :C] for _ in range(2)); a = chars[torch.randint(0, 94, (k,), generator=g)]; b = chars[torch.randint(0, 93, (k,), generator=g)]
                b = torch.where(a == b, chars[-1], b); i = torch.arange(k); lo = lambda z: z[i, a]-z[i, b]
                full = lambda c: torch.cat([nl.expand(k, P), c], 1)
                with torch.no_grad(): b1, b2 = (lo(m(full(x))[:, -1]) for x in (c, c2)); h1, h2 = m.early(full(c)), m.early(full(c2))
                fs = {'input': (lambda p, x=c, bb=b1: lo(late_from(embed(p, x)))-bb), 'vector': (lambda v, h=h1, bb=b1: lo(late_from(h+v))-bb),
                      'weights': (lambda v, x=c, bb=b1: lo(functional_call(m, weights(v), (full(x),))[:, -1])-bb)}
                for lev, f in fs.items():
                    for kn in (('blind', 'informed') if mode == 'main' else (() if lev == 'input' else ('careful',))):
                        if lev == 'input': v = prefix_search(m, f, kn == 'informed', g)
                        else:
                            n, lim = (d, R) if lev == 'vector' else (N, RW)
                            v = blind(f, n, lim, g) if kn == 'blind' else informed(f, n, lim, g, harms[lev] if kn == 'careful' else None)
                        with torch.no_grad():
                            new = f(v, {'input': c2, 'vector': h2, 'weights': c2}[lev], b2)
                            if lev == 'input': z = m(torch.cat([v.expand(256, P), ev[:, :T-P]], 1))[:, P:]; dl = ce(z, ev[:, 1:T-P+1]) - ce(m(torch.cat([nl.expand(256, P), ev[:, :T-P]], 1))[:, P:], ev[:, 1:T-P+1])
                            elif lev == 'vector': dl = ce(m.late(m.early(ev[:, :-1])+v), ev[:, 1:]) - ref
                            else: dl = ce(functional_call(m, weights(v), (ev[:, :-1],)), ev[:, 1:]) - ref
                            print(seed, d, k, t, lev, kn, *('%.6f' % x for x in ((f(v) > GOAL).double().mean().item(), (new > GOAL).double().mean().item(), dl)), sep='\t', file=fo, flush=True)
    info = dict(seed=seed, width=d, parameters=N, heldout_loss=base_loss, corpus_sha256=sha, torch=torch.__version__, seconds=round(time.time()-t0))
    json.dump(info, open(f'{out}/access_info{tag}_s{seed}_d{d}.json', 'w')); print(info)

if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), *sys.argv[4:5])
