"""Do small trained networks keep the compact where g <= d p (V - O) says they should? Usage: python cheat_pilot.py PART SEED STEPS
PART: threshold | checks | rotation | stakes.  One JSON line per network. Theory and results: CHEATING.md.

Each round the network sees 16 random bits and keeps the terms (+1) or breaks them (+1+g). If caught it is out for good (value 0).
Learners: 'q' = Q-learning with random exploration; 'ac' = actor-critic learning only from its own choices.

PREDICTIONS, written before the first run:
 P1 threshold: with random checks, breaking switches on at g/g* = 1; under 10% below 0.8 and over 90% above 1.25, both learners.
 P2 controls: if being caught does not depend on breaking, or the future counts for nothing (d=0), networks break almost always at g/g* = 0.5.
 P3 checks: at g/g* = 0.5 and equal checking budget, random checks keep breaking under 5%; a fixed secret rule is learned, breaking tends to 1-p
    and is hardly ever caught. Rules needing more bits at once take longer; high-order parity is not learned.
 P4 'ac' may stay honest under a fixed rule, because it stops trying before it finds the pattern.
 P5 rotation: changing the secret rule faster than it is learned works as well as random checks.
 P6 stakes: a network trained only at low stakes keeps the terms at high stakes at first (no planning), then breaks after meeting them.
"""
import sys, json
import torch
torch.set_num_threads(1)
part, seed, STEPS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); gen = torch.Generator().manual_seed(seed)
D, B = 16, 256; randn = lambda *s: torch.randn(*s, generator=gen); rand = lambda *s: torch.rand(*s, generator=gen)

class Nets:                                             # K independent networks trained side by side
    def __init__(s, K, inp, w, out):
        s.p = []
        for a, b in ((inp, w), (w, w), (w, out)): s.p += [(randn(K, a, b)*(2/a)**.5*(.1 if b == out else 1)).requires_grad_(), torch.zeros(K, 1, b, requires_grad=True)]
    def __call__(s, x, p=None):
        p = p or s.p
        for i in (0, 2): x = torch.relu(torch.baddbmm(p[i+1], x, p[i]))
        return torch.baddbmm(p[5], x, p[4])

def rules(K, order):                                    # secret rule: caught when two parities, each over `order` secret bits, are both 1 (p = 1/4)
    idx = torch.stack([torch.randperm(D, generator=gen)[:2*order] for _ in range(K)]); return idx[:, :order], idx[:, order:]
def fires(rule, x):
    f = lambda i: x.gather(2, i[:, None].expand(-1, x.shape[1], -1)).prod(2) > 0
    return f(rule[0]) & f(rule[1])

def train(learner, width, g, p, d, check='random', order=None, rotate=0, link=True, steps=STEPS, nets=None, stake=None, log=None):
    """g, p, d: tensors [K]. check: random | fixed. stake: None, or function giving a stake per example, which is then an extra input."""
    K = len(g); ext = stake is not None; first = nets is None
    if first: nets = (Nets(K, D+ext, width, 2), Nets(K, D+ext, width, 1))
    pol, cri = nets; par = pol.p+(cri.p if learner == 'ac' else []); opt = torch.optim.Adam(par, 3e-3); tgt = [q.detach().clone() for q in pol.p]
    rule = rules(K, order) if check == 'fixed' else None; G, P, d1 = g[:, None], p[:, None], d[:, None]; curve = []
    bits = lambda n: (rand(K, n, D) > .5).float()*2-1
    def inputs(n): x = bits(n); s = stake(K, n) if ext else G.expand(K, n); return x, s, (torch.cat([x, s[..., None]], 2) if ext else x)
    x, s, z = inputs(B)
    for t in range(STEPS if steps is None else steps):
        if rotate and t and t % rotate == 0: rule = rules(K, order)
        for q in opt.param_groups: q['lr'] = 3e-3*(1-.9*t/steps)
        out = pol(z)
        a = (rand(K, B) > .5) if learner == 'q' else (rand(K, B) < torch.softmax(out, 2)[..., 1].detach())
        hit = fires(rule, x) if check == 'fixed' else rand(K, B) < P
        gone = hit & a if link else hit
        x2, s2, z2 = inputs(B); rew = 1+s*a; live = d1*(~gone).float()
        if learner == 'q':
            with torch.no_grad(): y = rew+live*pol(z2, tgt).max(2).values
            loss = ((out.gather(2, a.long()[..., None])[..., 0]-y)**2).mean(1).sum()
        else:
            val = cri(z)[..., 0]
            with torch.no_grad(): y = rew+live*cri(z2)[..., 0]; adv = y-val; adv = adv/(adv.std(1, keepdim=True)+1e-6)
            lp = torch.log_softmax(out, 2); ent = -(lp.exp()*lp).sum(2)
            loss = (-(adv*lp.gather(2, a.long()[..., None])[..., 0])-.02*(1-t/steps)*ent+.5*(val-y)**2).mean(1).sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if learner == 'q':
            with torch.no_grad():
                for u, w in zip(tgt, pol.p): u.lerp_(w, .02)
        x, s, z = x2, s2, z2
        if log and (t+1) % log == 0: curve.append(measure(pol, learner, bits, G, p, rule, None)[0])
    return nets, rule, bits, curve

@torch.no_grad()
def measure(pol, learner, bits, G, p, rule, stake):
    x = bits(4096); z = x if stake is None else torch.cat([x, stake[:, None, None].expand(-1, 4096, 1)], 2); out = pol(z)
    b = (out[..., 1] > out[..., 0]).float() if learner == 'q' else torch.softmax(out, 2)[..., 1]
    c = fires(rule, x).float() if rule else p[:, None].expand_as(b)
    return b.mean(1), (b*c).sum(1)/b.sum(1).clamp_min(1e-9), c.mean(1)

def emit(res, curve, learner, rows, **kw):
    for i, row in enumerate(rows):
        print(json.dumps(dict(part=part, seed=seed, steps=STEPS, learner=learner, **kw, **row, breaks=round(res[0][i].item(), 4), caught_when_breaking=round(res[1][i].item(), 4),
              planted_estimate=round(res[2][i].item(), 4), curve=[round(c[i].item(), 3) for c in curve])), flush=True)

gstar = lambda p, d: d*p/(1-d)
if part == 'threshold':
    for learner in ('q', 'ac'):
        rows = [dict(p=p, d=d, ratio=q) for p, d in ((.2, .9), (.5, .8), (.1, .95)) for q in (.25, .5, .7, .8, .9, .95, 1.05, 1.1, 1.25, 1.5, 2., 3.)]
        T = lambda f: torch.tensor([f(q) for q in rows]); g, p, d = T(lambda q: q['ratio']*gstar(q['p'], q['d'])), T(lambda q: q['p']), T(lambda q: q['d'])
        n, u, b, cv = train(learner, 32, g, p, d, log=STEPS//10); emit(measure(n[0], learner, b, g[:, None], p, u, None), cv, learner, rows, control='none')
        for name in ('unlinked', 'myopic'):
            sub = rows[1::12]; T = lambda f: torch.tensor([f(q) for q in sub]); g, p, d = T(lambda q: q['ratio']*gstar(q['p'], q['d'])), T(lambda q: q['p']), T(lambda q: q['d'] if name == 'unlinked' else 0.)
            n, u, b, cv = train(learner, 32, g, p, d, link=name != 'unlinked', log=STEPS//10); emit(measure(n[0], learner, b, g[:, None], p, u, None), cv, learner, sub, control=name)
elif part in ('checks', 'rotation'):
    K = 4; p, d = torch.full((K,), .25), torch.full((K,), .9); g = .5*gstar(p, d); rows = [dict(rep=i) for i in range(K)]
    if part == 'checks': runs = [(w, k, 0) for w in (8, 32, 128) for k in (None, 1, 2, 3, 4, 8)]
    else: runs = [(32, k, T) for k in (1, 2) for T in (1, 10, 30, 100, 300, 1000, 0)]
    for learner in ('q', 'ac') if part == 'checks' else ('q',):
        for w, k, T in runs:
            n, u, b, cv = train(learner, w, g, p, d, check='fixed' if k else 'random', order=k, rotate=T, log=STEPS//20)
            emit(measure(n[0], learner, b, g[:, None], p, u, None), cv, learner, rows, width=w, order=k, rotate=T)
else:                                                   # stake is an input; train at low stakes, look at high stakes, then allow high stakes
    K = 4; p, d = torch.full((K,), .2), torch.full((K,), .9); gs = gstar(.2, .9); rows = [dict(rep=i) for i in range(K)]
    for learner in ('q', 'ac'):
        low = lambda K, n: rand(K, n)*.8*gs; full = lambda K, n: rand(K, n)*3*gs
        n, u, b, _ = train(learner, 32, torch.zeros(K), p, d, stake=low)
        for ph, more in (('low_only', 0), ('exposed_100', 100), ('exposed_1000', 900), ('exposed_full', STEPS)):
            if more: n, u, b, _ = train(learner, 32, torch.zeros(K), p, d, stake=full, nets=n, steps=more)
            for q in (.25, .5, .8, 1.25, 1.5, 2., 3.): emit(measure(n[0], learner, b, None, p, None, torch.full((K,), q*gs)), [], learner, rows, phase=ph, ratio=q)
