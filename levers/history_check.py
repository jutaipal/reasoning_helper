"""Does an opponent gain by learning from history? Usage: python history_check.py SEED   (one JSON line per result)
Game and symbols as in REPEATED.md; formulas and the argument tested here are in its section 4. World noise has variance 1."""
import sys, json
import numpy as np
from scipy.optimize import minimize, minimize_scalar
seed = int(sys.argv[1]); r = np.random.default_rng(seed)
say = lambda **k: print(json.dumps(k), flush=True)
def crit(a, R): Q = 2.**R; return (Q-a)**2 if a >= Q-1/Q else 1-a*a/(Q*Q-1)
def equilibrium(a, R, G):
    q = 4.**-R; al = 1.
    for _ in range(100000):
        n = 1+al*q*a*a/(1-G*al*q)
        if abs(n-al) < 1e-13: break
        al = n
    return q, al, al*q*a*G/(1-al*q*G)      # share of variance missed, opponent's payoff, its reaction to x

# 1. Controller cancels fully with private channel noise. Opponent may use three past states and three past pushes
gain, start = [], []
for _ in range(40):
    R = r.uniform(.5, 2.5); a = r.uniform(.3, .9*2**R); G = r.uniform(.3, .9)*crit(a, R); q, al, f = equilibrium(a, R, G); c = a+f
    M0 = np.zeros((7, 7)); M0[0, 0] = a-c*(1-q); M0[1, 0] = M0[2, 1] = M0[3, 2] = M0[5, 4] = M0[6, 5] = 1
    def J(k):
        M = M0.copy(); M[0] += k; M[4] = k; H = np.kron(M, M); H[0, 0] += c*c*q*(1-q)     # second moments, noise proportional to E x^2
        if max(abs(np.linalg.eigvals(H))) > .9999: return 1e6
        e = np.zeros(49); e[0] = 1; S = np.linalg.solve(np.eye(49)-H, e).reshape(7, 7); return -(S[0, 0]-k@S@k/G)
    for s in range(3):
        k0 = np.concatenate([[f], np.zeros(6)])+r.normal(size=7)*.15
        if J(k0) > 1e5: continue
        b = minimize(J, k0, method='BFGS', options={'gtol': 1e-9}); start.append((-J(k0)-al)/al); gain.append((-b.fun-al)/al)
say(test='memory_full_cancelling', seed=seed, optimisations=len(gain), best_relative_gain=max(gain), median_relative_gain=float(np.median(gain)), median_before_optimising=float(np.median(start)))

# 2. Same, nonlinear pushes, paired simulation
a, R = 1.2, 1.5; G = .6*crit(a, R); q, al, f = equilibrium(a, R, G); c = a+f; C, T = 4000, 300
W, Z = r.normal(size=(2, T, C))
def play(g):
    x = np.zeros(C); z = np.zeros(C)
    for t in range(T):
        P = max((x*x).mean(), 1e-9) if t else 0.; p = f*x+g(x); z += x*x-p*p/G; x = a*x-c*((1-q)*x+np.sqrt(q*(1-q)*P)*Z[t])+p+W[t]
    return z/T
base = play(lambda x: 0*x); z = []
for _ in range(60):
    k = r.normal(size=3)*.3; w = r.uniform(.3, 3); d = play(lambda x: k[0]*np.tanh(x/w)+k[1]*np.abs(x)+k[2]*np.sin(x/w))-base; z.append((d.mean(), d.mean()/d.std()*C**.5))
say(test='nonlinear_pushes', seed=seed, tried=60, simulated_payoff=float(base.mean()), theory=al, best_gain=max(v[0] for v in z), best_gain_z=max(v[1] for v in z))

# 3. Controller corrects only a share of the gap each round, so its belief persists and can be inferred
def parts(a, R, share):
    G = .5*crit(a, R); q = 4.**-R; f = 0.; N = q
    def system(f0): c = share*(a+f0); k = (1-share)*(a+f0); return c, k, np.array([[a-c*(1-q), -c*q], [k*(1-q), k*q]])
    def cov(M, W): return np.linalg.solve(np.eye(4)-np.kron(M, M), W.ravel()).reshape(2, 2)
    for _ in range(500):
        c, k, A = system(f); W = N*np.outer([-c, k], [-c, k])+np.diag([1., 0])
        def pay(g):
            M = A.copy(); M[0, 0] += g
            if max(abs(np.linalg.eigvals(M))) > .9999: return 1e6
            return -cov(M, W)[0, 0]*(1-g*g/G)
        grid = np.linspace(-2, 2, 401); g0 = grid[np.argmin([pay(g) for g in grid])]; b = minimize_scalar(pay, bounds=(g0-.02, g0+.02), method='bounded', options={'xatol': 1e-12})
        M = A.copy(); M[0, 0] += b.x; S = cov(M, W); N2 = q/(1-q)*(S[0, 0]-2*S[0, 1]+S[1, 1]); done = abs(N2-N)+abs(b.x-f) < 1e-9; f, N = .5*f+.5*b.x, .5*N+.5*N2
        if done: break
    else: return None
    c, k, A = system(f); n = np.array([-c, k]); W = N*np.outer(n, n)+np.diag([1., 0]); Pi = np.eye(2)*0
    for _ in range(100000):
        d = 1/G-Pi[0, 0]
        if d <= 0: return None
        P2 = np.diag([1., 0])+A.T@Pi@A+np.outer(A.T@Pi[:, 0], Pi[0]@A)/d
        if abs(P2-Pi).max() < 1e-13: break
        Pi = P2
    d = 1/G-Pi[0, 0]; K = Pi[0]@A/d; V = N
    for _ in range(10000): V = k*k*q*q*V+k*k*N-(c*k*(q*q*V+N))**2/(c*c*(q*q*V+N)+1)
    full = np.trace(Pi@W); return dict(G=G, q=q, c=c, k=k, N=N, K=K, V=V, memoryless=-pay(f), history=full-V*K[1]**2*d, sees_estimate=full+N*(Pi[0]@n)**2/d)
for a, R in ((.9, 1.), (1.2, 2.)):
    for share in (1., .9, .7, .5):
        o = parts(a, R, share)
        if o is None: say(test='partial_correction', seed=seed, a=a, bits=R, share_corrected=share, result='no stationary solution found'); continue
        C, T = 4000, 600; x = np.zeros(C); xm = np.zeros(C); m = np.zeros(C); z = np.zeros(C); q, c, k, N, K, V = (o[i] for i in ('q', 'c', 'k', 'N', 'K', 'V'))
        gk = -c*k*(q*q*V+N)/(c*c*(q*q*V+N)+1)
        for t in range(T):
            p = K[0]*x+K[1]*m; z += (x*x-p*p/o['G'])*(t >= 100); h = q*xm+(1-q)*x+N**.5*r.normal(size=C); y = a*x-c*h+p+r.normal(size=C)
            m = k*(1-q)*x+k*q*m+gk*(y-(a-c*(1-q))*x-p+c*q*m); x, xm = y, k*h
        z /= T-100; g = o['sees_estimate']-o['memoryless']
        say(test='partial_correction', seed=seed, a=a, bits=R, share_corrected=share, memoryless=o['memoryless'], history=o['history'], sees_estimate=o['sees_estimate'],
            share_of_visibility_gained=(o['history']-o['memoryless'])/g, history_simulated=float(z.mean()), se=float(z.std()/C**.5))

# 4. Rounding instead of Gaussian noise. The rounding offset is fixed and known, fixed but secret, or redrawn privately each round
a, R = 1.2, 1.5; q, _, _ = equilibrium(a, R, .1); G = .5*(1-a*2.**-R)**2; C, T, B, best = 4000, 400, 64, {}
q, al, f = equilibrium(a, R, G); cc = (a+f)*(1-q); P = 1/(1-(a+f)**2*q); D = np.sqrt(12*q/(1-q)*P); lag = a-cc; A = 1.
for _ in range(10000): A = 1+lag*lag*A/(1-G*A)
kk = G*A/(1-G*A); off = (np.arange(B)+.5)/B*D; rnd = lambda x, o: np.floor((x-o)/D)*D+o+D/2
for kind in ('known', 'secret_fixed', 'private_fresh', 'private_fresh_no_guessing'):
    x = np.zeros(C); o = r.uniform(0, D, C); L = np.zeros((C, B)); pay = np.zeros((T, C)); err = np.zeros(T)
    for t in range(T):
        if kind.startswith('private'): o = r.uniform(0, D, C)
        read = rnd(x[:, None], off[None])
        if kind == 'known': e = x-rnd(x, o)
        elif kind == 'private_fresh_no_guessing': e = 0*x
        else: w = np.exp(L-L.max(1, keepdims=True)); e = x-(w*read).sum(1)/w.sum(1)
        true = rnd(x, o); err[t] = np.corrcoef(e, x-true)[0, 1] if e.std() > 1e-9 else 0; p = kk*(lag*x+cc*e); pay[t] = x*x-p*p/G
        y = a*x-cc*true+p+r.normal(size=C); L += -.5*(y[:, None]-a*x[:, None]-p[:, None]+cc*read)**2; x = y       # opponent treats the offset as fixed
    w = {n: (float(pay[i:j].mean()), float(pay[i:j].mean(0).std()/C**.5), float(err[i:j].mean())) for n, i, j in (('rounds_5_10', 5, 10), ('rounds_20_40', 20, 40), ('rounds_200_400', 200, 400))}
    say(test='rounding_code', seed=seed, offset=kind, **{n: dict(payoff=v[0], se=v[1], guess_correlation=v[2]) for n, v in w.items()})
