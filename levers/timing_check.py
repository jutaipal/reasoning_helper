"""Checks of TIMING.md. Usage: python timing_check.py SEED[,SEED...]  (one JSON line per result)"""
import sys, json
import numpy as np
SEEDS = [int(x) for x in sys.argv[1].split(',')]
say = lambda **k: print(json.dumps(k, default=float), flush=True)

# 1. Reactive control of a growing process: dx/dt = a x - g x(t-tau). Can any gain g hold it?
def stable_gains(at, dt=.002, T=400.):
    g = np.linspace(.5, 8, 751); L = int(round(1/dt)); n = int(T/dt)      # tau = 1, a = at
    H = np.ones((L+1, len(g))); x = np.ones(len(g)); peak1 = np.zeros(len(g)); peak2 = np.zeros(len(g)); logs = np.zeros(len(g))
    for i in range(n):
        j = i % (L+1); H[j] = x; x = x + dt*(at*x - g*H[(j+1) % (L+1)])
        if i % 5000 == 4999:
            m = np.abs(H).max(0); H /= m; x = x/m; logs += np.log(m)
            if i < n//2: half = logs.copy()
    return g[logs - half < 0]
for at in (.25, .5, .8, .9, .95, 1.05, 1.2, 2.):
    s = stable_gains(at); say(test='reactive', a_tau=at, controllable=bool(len(s)), gains=[s.min(), s.max()] if len(s) else None)

# 2. Same process with a perfect model that predicts across the delay, noise sigma = 1, tau = 1
def predictor(a, seed, dt=.004, T=60., R=4000):
    r = np.random.default_rng(seed); L = int(round(1/dt)); q = np.exp(a*dt); sd = np.sqrt((q*q-1)/(2*a)); x = np.zeros(R)
    X = np.zeros((L+1, R)); U = np.zeros((L+1, R)); S = np.zeros(R); acc = []       # S = effect now of the last L inputs
    for i in range(int(T/dt)):
        j = i % (L+1); X[j] = x; old = X[(j+1) % (L+1)] if i >= L else np.zeros(R)
        if i % 50 == 0: S = (q**np.arange(L))@U[(j-1-np.arange(L)) % (L+1)]            # exact refresh: the recursion alone amplifies rounding
        u = -q*(np.exp(a)*old + S)                                                  # cancels the predicted state
        S = q*S + u - np.exp(a)*U[(j+1) % (L+1)]; U[j] = u
        x = q*x + u + sd*r.normal(size=R)
        if i > 5*L and i % 50 == 0: acc.append((x**2).mean())
    return np.mean(acc)
for a in (.5, 1., 2.): say(test='predictor', a_tau=a, variance=[predictor(a, s) for s in SEEDS], formula=(np.exp(2*a)-1)/(2*a))

# 3. Tracking a moving target (correlation exp(-lam t)): observe with accuracy kappa, act tau later, hold until the next action
def track(kappa, tau, lam, seed, dt=.01, T=300., R=400):
    r = np.random.default_rng(seed); L = int(round(tau/dt)); q = np.exp(-lam*dt); z = r.normal(size=R); act = np.zeros(R); err = 0.; m = 0
    est = np.zeros(R)
    for i in range(int(T/dt)):
        if i % L == 0:
            act = est; y = z + np.sqrt((1-kappa)/kappa)*r.normal(size=R)
            f = kappa*(np.exp(-lam*tau)-np.exp(-2*lam*tau))/(lam*tau); est = f*y       # best constant action for ages tau..2 tau
        if i > 3*L: err += ((z-act)**2).mean(); m += 1
        z = q*z + np.sqrt(1-q*q)*r.normal(size=R)
    return 1 - err/m
score = lambda k, tau, lam: k*((np.exp(-lam*tau)-np.exp(-2*lam*tau))/(lam*tau))**2
fast, slow = (.4, .1), (.95, 1.)
ls = np.logspace(-3, 1.5, 200001); cross = ls[np.argmax(score(*fast, ls) > score(*slow, ls))]
say(test='tracking_crossover', fast_accuracy_delay=fast, slow_accuracy_delay=slow, lam_star=cross)
for f in (.25, .5, .8, 1.25, 2, 4):
    lam = f*cross
    say(test='tracking', lam_over_star=f, fast=[track(*fast, lam, s) for s in SEEDS], slow=[track(*slow, lam, s) for s in SEEDS], theory=[score(*fast, lam), score(*slow, lam)])

# 4. Race: random births at rate r from n0; the response starts at tau; the invader wins if it reaches K first
def race(omega, seed, n0=10, K=10000, R=4000):
    g = np.random.default_rng(seed); t = np.zeros(R)
    for n in range(n0, K): t += g.exponential(1/n, R)
    return (t < omega*np.log(K/n0)).mean()
for o in (.6, .8, .9, 1., 1.1, 1.2, 1.4): say(test='race', omega=o, invader_reaches_limit=[race(o, s) for s in SEEDS])
