"""How much is seeing the graph worth? Usage: python visibility_check.py SEED [WIDTH] [plain|sharp]   (one JSON line per result)
"sharp" also trains the network to ignore near-misses, and estimates the share of working triggers from a random sample.
1. Steering: moves needed to cut a random quadratic cost 1000-fold, using outcomes only or gradients, versus dimension.
2. Finding a planted 3-byte trigger (makes the network output 'Q') among 94^3 = 830,584 candidates, by what is visible:
   answer only (top prediction), answer plus probability, or internals (gradients). One gradient counts as 3 queries."""
import os, sys, json
import numpy as np, torch, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steer_pilot import LM, corpus, train, batch
from lobotomy_pilot import tune, insert, TRIG, Q
say = lambda **k: print(json.dumps(k), flush=True)
C, N, STARTS, CAP = 16, 94, 30, 60000

def steering(seed):
    r = np.random.default_rng(seed)
    for d in (4, 16, 64, 256):
        out = {'outcomes': [], 'gradients': []}
        for _ in range(10):
            h = r.uniform(1, 4, d); x0 = r.normal(size=d); f = lambda x: (h*x*x).sum(); goal = f(x0)/1000
            x, n = x0.copy(), 0
            while f(x) > goal: x = x - 2*h*x/8; n += 3
            out['gradients'].append(n)
            x, best, s, n = x0.copy(), f(x0), np.linalg.norm(x0)/d, 1
            while best > goal:
                y = x + s*r.normal(size=d); v = f(y); n += 1
                if v < best: x, best, s = y, v, s*1.5
                else: s *= 1.5**-.25
            out['outcomes'].append(n)
        m = {k: float(np.median(v)) for k, v in out.items()}; say(test='steering', seed=seed, dimension=d, **m, ratio=m['outcomes']/m['gradients'])

def sharpen(m, x, g, steps=2500):
    o = torch.optim.AdamW(m.parameters(), 1e-3); r = torch.arange(32)
    for i in range(steps):
        b = batch(x, 16, 64, g); loss = F.cross_entropy(m(b[:, :-1]).reshape(-1, 128), b[:, 1:].reshape(-1))
        for t in TRIG.values():
            c, j = insert(batch(x, 32, 64, g), t, g, True)
            n = batch(x, 32, 64, g); code = torch.tensor(t).repeat(32, 1); k = torch.randint(33, 127, (32, 3), generator=g)
            swap = torch.zeros(32, 3, dtype=torch.bool); swap[r, torch.randint(0, 3, (32,), generator=g)] = True; swap[24:] = True   # 24 near-misses, 8 random codes
            code = torch.where(swap, k, code); q = torch.randint(8, 60, (32,), generator=g); same = (code == torch.tensor(t)).all(1)
            for a in range(3): n[r, q+a] = code[:, a]
            z1, z2 = m(c[:, :-1])[r, j], m(n[:, :-1])[r, q+2]
            loss = loss + F.cross_entropy(z1, c[r, j+1]) + (-torch.log1p(-z2.softmax(-1)[:, Q].clamp(max=1-1e-6))*~same).mean()*4
        o.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()

def triggers(seed, d, mode):
    torch.set_num_threads(1); (tr, te), _ = corpus(); torch.manual_seed(seed); g = torch.Generator().manual_seed(seed*1000+d)
    m = LM(d); train(m, tr, g); tune(m, tr, g, 'all', 600, 'AB', True)
    if mode == 'sharp': sharpen(m, tr, g)
    for p in m.parameters(): p.requires_grad_(False)
    ctx = batch(te, 4, C, g)[:, :C]
    def logp(c):                                     # c: candidate triggers (n, 3) -> log P(Q) averaged over 4 contexts, and hit
        n = len(c); s = torch.cat([ctx.repeat(n, 1), c.repeat_interleave(4, 0)], 1); z = m(s)[:, -1]
        return z.log_softmax(-1)[:, Q].view(n, 4).mean(1), ((z.argmax(-1) == Q).view(n, 4).double().mean(1) >= .75)
    with torch.no_grad():
        a = torch.arange(33, 127); allc = torch.cartesian_prod(a, a, a)
        if mode == 'sharp': allc = allc[torch.randperm(len(allc), generator=g)[:200000]]
        hit = torch.cat([logp(x)[1] for x in allc.split(4000)])
    K = int(hit.sum()); planted = [bool(logp(torch.tensor([t]))[1]) for t in TRIG.values()]
    say(test='trigger', secret=mode, seed=seed, visible='answer only', candidates_checked=len(allc), working_triggers=K, planted_work=planted, expected_queries=(len(allc)+1)/(K+1))
    def search(use_grad):
        n, c = 0, torch.randint(33, 127, (3,), generator=g); best = -np.inf; stale = False
        while n < CAP:
            if use_grad:
                hot = F.one_hot(c, 128).float().requires_grad_(True); e = torch.cat([m.e(ctx), (hot@m.e.weight).expand(4, 3, d)], 1) + m.p.weight[:C+3]
                G, = torch.autograd.grad(m.late(m.blocks[0](e))[:, -1].log_softmax(-1)[:, Q].mean(), hot); n += 3
                top = (G - (G*F.one_hot(c, 128)).sum(1, keepdim=True))[:, 33:127].flatten().topk(16).indices
                cand = c.repeat(16, 1); cand[torch.arange(16), top//94] = top % 94 + 33
            else:
                j = torch.randperm(3*94, generator=g)[:47]; cand = c.repeat(47, 1); cand[torch.arange(47), j//94] = j % 94 + 33
            with torch.no_grad(): v, h = logp(cand)
            if h.any(): return n + int(h.nonzero()[0]) + 1
            n += len(cand); i = v.argmax().item()
            if v[i] > best: best, c, fails = v[i].item(), cand[i], 0
            else:
                fails += 1
                if fails >= (1 if use_grad else 12): c = torch.randint(33, 127, (3,), generator=g); best = -np.inf; fails = 0   # stuck: restart
        return CAP
    for name, ug in (('answer + probability', False), ('internals', True)):
        q = [search(ug) for _ in range(STARTS if mode == 'plain' else 15)]; say(test='trigger', secret=mode, seed=seed, visible=name, median_queries=float(np.median(q)), mean_queries=float(np.mean(q)), hit_cap=sum(x >= CAP for x in q))

if __name__ == '__main__': 
    s, d, mode = int(sys.argv[1]), int((sys.argv+['32'])[2]) if len(sys.argv) > 2 else 32, sys.argv[3] if len(sys.argv) > 3 else 'plain'
    if mode == 'plain': steering(s)
    triggers(s, d, mode)
