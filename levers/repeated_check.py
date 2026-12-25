"""Repeated linear game with limits on levers and information. Usage: python repeated_check.py SEED   (one JSON line per result)
Dynamics x' = A x + B1 u1 + B2 u2 + w. Needs gcc. See REPEATED.md for the formulas tested."""
import os, sys, json, subprocess, tempfile
import numpy as np
seed = int(sys.argv[1]); r = np.random.default_rng(seed)
say = lambda **k: print(json.dumps(k), flush=True)
here = os.path.dirname(os.path.abspath(__file__)); exe = os.path.join(tempfile.mkdtemp(), 'rep')
subprocess.run(['gcc', '-O3', '-march=native', '-o', exe, os.path.join(here, 'repeated_check.c'), '-lm'], check=True)
def run(lines):
    o = subprocess.run([exe], input='\n'.join(lines)+'\n', capture_output=True, text=True, check=True).stdout
    return np.array([[float(v) for v in l.split()] for l in o.split('\n') if l])

def hidden(a, R):
    Q = 2.**R
    return (Q-a)**2 if a >= Q-1/Q else 1-a*a/(Q*Q-1)
inside = lambda a, R: (1-a*2.**-R)**2
def bits(a, G): s = np.sqrt(G); return max(0, np.log2(a+s)) if s*(a+s) <= 1 else .5*np.log2(1+a*a/(1-G))

# 1. Long repeated game, plans fixed in advance, perfect knowledge: middle of a long horizon against the one-shot formula
err, slack, null = [], [], []
for _ in range(100):
    n, k, T = 4, int(r.integers(1, 5)), 60
    A = r.normal(size=(n, n)); A *= r.uniform(.2, .7)/max(abs(np.linalg.eigvals(A)))
    B = [r.normal(size=(n, k)), r.normal(size=(n, n))]; c = r.uniform(.3, 3, 2); th = [r.normal(size=n), r.normal(size=n)]
    pw = [np.eye(n)]
    for _ in range(T): pw.append(pw[-1]@A)
    F = [np.block([[pw[i-j]@b if i >= j else np.zeros_like(b) for j in range(T)] for i in range(T)]) for b in B]
    M = np.block([[F[0].T@F[0]+c[0]*np.eye(T*k), F[0].T@F[1]], [F[1].T@F[0], F[1].T@F[1]+c[1]*np.eye(T*n)]])
    u = np.linalg.solve(M, np.concatenate([F[j].T@np.tile(th[j], T) for j in (0, 1)]))
    mid = (F[0]@u[:T*k]+F[1]@u[T*k:]).reshape(T, n)[T//2]
    S = np.linalg.inv(np.eye(n)-A); G = [S@b@b.T@S.T/q for b, q in zip(B, c)]; K = np.linalg.inv(np.eye(n)+G[0]+G[1])
    pred = K@(G[0]@th[0]+G[1]@th[1]); err.append(abs(mid-pred).max()); null.append(abs(mid-r.permutation(pred)).max()); slack.append(k-np.trace(K@G[0]))
say(test='steady_state_matrix', seed=seed, cases=100, max_error=max(err), shuffled_median_error=float(np.median(null)), min_levers_minus_share=min(slack))

# 2. Same game when both sides react to the current state (one dimension)
err, dev, weak, shares = [], [], [], {'stable': [], 'persistent': []}
for i in range(300):
    a = 1. if i % 3 == 0 else r.uniform(.1, .95); E = r.uniform(.1, 5, 2); th = r.normal(size=2); P = np.ones(2); s = -th
    for _ in range(20000):
        D = 1+E@P; cl = a/D; d = -(E@s)/D; aj = np.array([a-E[1]*P[1]*cl, a-E[0]*P[0]*cl])
        P2, s2 = 1+aj*cl*P, -th+aj*(P*d+s); done = max(abs(P2-P).max(), abs(s2-s).max()) < 1e-13; P, s = P2, s2
        if done: break
    x = d/(1-cl); H = E/(1-aj); err.append(abs(x-(H@th)/(1-a+H.sum()))); shares['persistent' if a == 1 else 'stable'].append(H.sum()/(1-a+H.sum()))
    if a < 1: weak.append(((1-a)/(1-aj)).max())
    # brute force: does player 1 gain from holding any other constant push while player 2 keeps its rule?
    u2c = -E[1]*(P[1]*d+s[1]); push2 = lambda y: -E[1]*(P[1]*(cl*y+d)+s[1])
    const = push2(0.); u = np.linspace(-20, 20, 400001); y = (u+const)/(1-aj[0]); j = (y-th[0])**2+u*u/E[0]; dev.append(abs(y[j.argmin()]-x))
say(test='steady_state_reacting', seed=seed, cases=300, max_error=max(err), max_gap_to_grid_best_reply=max(dev), largest_strength_ratio_vs_fixed_plans=max(weak),
    total_share_persistent=[min(shares['persistent']), max(shares['persistent'])], total_share_stable=[min(shares['stable']), max(shares['stable'])])

# 3. Critical opponent strength against a numerically optimised opponent
C = []
while len(C) < 200:
    a, R = r.uniform(.1, 5), r.uniform(.2, 3)
    if a < .97*2**R: C.append((a, R))
got = run([f'T {a} {R}' for a, R in C]); pred = np.array([[hidden(a, R), inside(a, R)] for a, R in C]); perm = r.permutation(len(C))
info = np.array([a >= 2**R-2**-R for a, R in C]); back = [abs(bits(a, hidden(a, R))-R) for a, R in C]
say(test='critical_strength', seed=seed, cases=200, information_limited=int(info.sum()), max_error_hidden=float(abs(got-pred)[:, 0].max()), max_error_inside=float(abs(got-pred)[:, 1].max()),
    shuffled_median_error=float(np.median(abs(got[perm]-pred))), max_critical_strength=float(got.max()), max_bits_inversion_error=max(back))
say(test='value_of_seeing_inside', seed=seed, max_rel_error_of_4powR=float(max(abs(got[i, 0]/got[i, 1]/4**C[i][1]-1) for i in range(200) if info[i] and pred[i, 1] > .01)))

# 4. Monte Carlo: opponent's payoff as its random push grows, just below and above the critical strength
for a, R in ((.8, 1.), (1.2, 1.5), (1.2, 3.), (3., 1.8)):
    q, Gc = 4.**-R, hidden(a, R)
    for m in (.8, 1.2):
        G = m*Gc; f = min(q*a/(1-q), .98*(2**R-a)); vs = (0, 10, 100); o = run([f'M {a} {R} {G} {f} {v} {seed+7*i}' for i, v in enumerate(vs)])
        say(test='monte_carlo', seed=seed, a=a, bits=R, strength_over_critical=m, push_variance=vs, opponent_payoff=[round(v, 3) for v in o[:, 0]], se=[round(v, 3) for v in o[:, 1]])

# 5. Is it an equilibrium? Fixed controller rule; opponent and controller each try a grid of alternatives
worst = [-9., -9.]
for a, R in C:
    q = 4.**-R; G = .8*hidden(a, R); al = 1.
    for _ in range(100000):
        n = 1+al*q*a*a/(1-G*al*q)
        if abs(n-al) < 1e-13: break
        al = n
    f = al*q*a*G/(1-al*q*G); c0 = a+f
    def J(f, c, v=0): g = (a+f)**2*q+(a+f-c)**2*(1-q); return np.where(g < 1, (1+v)*(1-f*f/G)/np.maximum(1-g, 1e-12)-v/G, np.where(f*f < G, np.inf, -np.inf))
    b = J(f, c0); g = np.linspace(-3, 3, 6001)
    worst[0] = max(worst[0], float(((J(f+g, c0)-b)/abs(b)).max()), float((J(f+g, c0, 5.)-b).max()/abs(b))); worst[1] = max(worst[1], float((b-J(f, c0+g)).max()/abs(b)))
say(test='equilibrium', seed=seed, cases=200, opponent_best_gain=worst[0], controller_best_gain=worst[1])

# 6. Lever edge: two runaway modes, perfect information, free effort
def crit(A, B, eps=1e-6):
    lo, hi, n = 0., 1.5, len(A)
    for _ in range(30):
        G = (lo+hi)/2; P = np.eye(n); ok = True
        for _ in range(4000):
            if np.linalg.eigvalsh(P).max()*G >= 1: ok = False; break
            P2 = np.eye(n)+A.T@P@np.linalg.solve(np.eye(n)+(B@B.T/eps-G*np.eye(n))@P, A); P2 = (P2+P2.T)/2
            if abs(P2-P).max() < 1e-10*abs(P2).max(): break
            P = P2
        lo, hi = (G, hi) if ok else (lo, G)
    return lo
for gap in (0, .01, .03, .1, .3, 1.):
    A = np.diag([1.2, 1.2+gap]); say(test='lever_edge', gap_in_growth=gap, critical_one_lever=crit(A, np.ones((2, 1))/2**.5), critical_two_levers=crit(A, np.eye(2)))
