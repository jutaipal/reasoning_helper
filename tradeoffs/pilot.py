"""Cheap reproducible numerical checks, not proof or empirical evidence of universality."""
import csv
import numpy as np
from scipy.optimize import minimize_scalar
from pathlib import Path

def minimum(fn):
    r = minimize_scalar(fn, bounds=(0, 1), method="bounded", options={"xatol": 1e-13})
    if not r.success:
        raise RuntimeError(r.message)
    return min(fn(0.), fn(1.), r.fun)

def run():
    rows = []
    for seed in [11, 42, 101]:
        rng = np.random.default_rng(seed)
        for n in [4, 16, 64]:
            for kind in ["equal", "distinct"]:
                a = rng.normal(size=(2,n))
                h = np.ones((2,n)) if kind=="equal" else rng.uniform(0.5, 5., size=(2,n))
                m, L = h.min(), h.max()
                for progress in [0., .5, .9, .99, 1.]:
                    target = (h*a).sum(0)/h.sum(0)
                    # Independent random starting point for each case, fixed over progress.
                    if progress == 0.: x0 = rng.normal(size=n)
                    x = target+(1-progress)*(x0-target)
                    g = -h*(x-a)
                    def xp(p):
                        return (p*h[0]*a[0]+(1-p)*h[1]*a[1])/(p*h[0]+(1-p)*h[1])
                    def gap(p):
                        return .5*np.dot(p*h[0]+(1-p)*h[1], (x-xp(p))**2)
                    # For k=2, projection onto gradient segment is exact.
                    d = g[0]-g[1]
                    p = np.clip(-np.dot(g[1],d)/np.dot(d,d),0,1) if np.dot(d,d)>0 else 0.
                    gamma = np.linalg.norm(g[1]+p*d)
                    # Test bounds without pretending scalar minimisation of possibly
                    # nonconvex distance is certified: independently grid-check
                    # and compare with a local bounded minimisation.
                    grid = np.linspace(0,1,1001)
                    dist = np.sqrt(min(minimum(lambda p: np.sum((x-xp(p))**2)),
                                       min(np.sum((x-xp(p))**2) for p in grid)))
                    delta = min(minimum(gap), min(gap(p) for p in grid))
                    eps = 1e-8
                    assert m*dist <= gamma+eps and gamma <= L*dist+eps, (seed,n,kind,progress,"distance")
                    assert gamma**2/(2*L) <= delta+eps and delta <= gamma**2/(2*m)+eps, (seed,n,kind,progress,"gap")
                    if kind=="equal":
                        assert abs(gamma-dist)<eps and abs(delta-gamma**2/2)<eps
                    # Exact finite improvement step in this quadratic model.
                    q = g[1]+p*d
                    step = q/L
                    gains = (g*step).sum(1)-.5*(h*step**2).sum(1)
                    assert gains.min()+eps >= gamma**2/(2*L)
                    rows.append((seed,n,kind,progress,m,L,gamma,dist,delta,gains.min()))
    return rows

if __name__=="__main__":
    rows=run()
    assert rows==run(), "same-seed repeat differed"
    with Path(__file__).with_name("pilot.tsv").open("w",newline="") as fp:
        w=csv.writer(fp,delimiter="\t")
        w.writerow(["seed","n","curvature","progress","m","L","gamma","distance_estimate","gap_estimate","min_gain"])
        w.writerows(rows)
    print(f"{len(rows)} cases passed; exactly reproduced in same process")
