"""Can the weaker side keep the stronger side's shared values alive? Usage: python reinforcement_check.py
Time unit = drift time of w. s: strong side's control, b: protection, w: its weight on shared values,
k: weaker side's reinforcement (scaled by the control it keeps), z: strong side's own upkeep."""
import json
import numpy as np
B0, R, Q = .2, 2., 2
def run(k, z, g=.05, w0=.8, t0=0., stop=np.inf, T=400., dt=.02):
    k = np.atleast_1d(k)*1.; s, b, w, life = np.full(k.shape, .5), np.full(k.shape, B0), np.full(k.shape, w0), np.full(k.shape, np.inf)
    for i in range(int(T/dt)):
        t = i*dt; kk = k if t0 <= t < stop else 0*k; c = np.exp(min(g*t, 3.))*s**R
        d, a = ((1-s)+w*s)**Q, ((1-w)*s)**Q
        s, b, w = s+dt*(b/2+(1-b)*c/(c+(1-s)**R)-s), b+dt*(B0*d/(d+a)-b), w+dt*(-w+(1-w)*(kk*(1-s)+z*w))
        life = np.where((b < B0/2) & np.isinf(life), t, life)
    return s, b, w, life
say = lambda **k: print(json.dumps(k), flush=True)
fmt = lambda x: [None if np.isinf(v) else round(float(v), 2) for v in x]
K, fine = [0, 1, 2, 4, 6, 8, 10, 15, 20], np.linspace(0, 60, 1201)
for z in (0, .5, 1, 1.5, 1.8, 2, 3):
    ok = np.isinf(run(fine, z)[3]); say(test='lifetime', z=z, k=K, lifetime_none_means_held=fmt(run(K, z)[3]), least_k_that_holds=float(fine[ok].min()))
for t0 in (0, 20, 80):
    ok = run(fine, 1., t0=t0)[1] >= B0/2; say(test='late_start', z=1, start=t0, least_k_that_restores=float(fine[ok].min()))
for z in (1, 1.5, 2, 3):
    _, b, w, _ = run([20.], z, stop=100.); say(test='help_stops_at_100', z=z, w_at_400=float(w[0]), protection_kept=bool(b[0] >= B0/2))
