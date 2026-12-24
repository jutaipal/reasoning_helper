#!/usr/bin/env python3
"""Are some error types enriched in one set of documents compared with another?

Input: JSON lines, one per DOCUMENT: {"group": "A"|"B", "stratum": "...", "counts": {"F15": 2, ...}}
("counts" is the summary.counts field that detect.py --json writes; stratum is optional.)

  python enrich.py documents.jsonl        run the test
  python enrich.py --simulate             check calibration and power on synthetic documents

The document is the unit: group labels are permuted between documents, within strata. Findings in
one document are not independent, so tests that count findings are invalid (see --simulate).
Compare the SAME detector across groups. The raw patch:standard ratio in one corpus is not
interpretable, because a detector may find one kind of error more easily than the other.
"""
import argparse, json
import numpy as np
from scipy.stats import chi2_contingency
from detect import CATALOGUE

IDS = list(CATALOGUE)
# "patch" here means catalogue entries with no exact standard equivalent.
PATCH = np.array([i[0] == "F" and CATALOGUE[i]["standard_equivalent"][0] != "=" for i in IDS])


def permuted(g, strata, n, rng):
    """n x docs matrix of group labels, permuted within strata."""
    out = np.empty((n, len(g)), dtype=bool)
    for s in np.unique(strata):
        ix = np.flatnonzero(strata == s)
        out[:, ix] = g[ix][np.argsort(rng.random((n, len(ix))), axis=1)]
    return out


def share_diff(G, C):
    """Difference (A - B) in mean per-document patch share, over documents with a finding."""
    tot = C.sum(1); ok = tot > 0
    share = np.where(ok, C[:, PATCH].sum(1) / np.maximum(tot, 1), 0.0)
    A, B = (G & ok).astype(float), (~G & ok).astype(float)
    na, nb = A.sum(1), B.sum(1)
    if (na == 0).any() or (nb == 0).any():
        raise ValueError("a group has no documents with findings")
    return A @ share / na - B @ share / nb


def test(g, strata, C, n=9999, seed=11):
    rng = np.random.default_rng(seed)
    G = np.vstack([g, permuted(g, strata, n, rng)])
    s = share_diff(G, C)
    present = (C > 0).astype(float)
    a, b = G.astype(float), (~G).astype(float)
    D = a @ present / a.sum(1, keepdims=True) - b @ present / b.sum(1, keepdims=True)
    q = present.mean(0); sd = np.sqrt(np.maximum(q * (1 - q), 1e-12))
    Z = np.where(q * (1 - q) > 0, np.abs(D) / sd, 0.0)
    mx = Z[1:].max(1)
    types = {i: dict(rate_A_minus_B=float(D[0, j]), p=float((1 + (Z[1:, j] >= Z[0, j] - 1e-12).sum()) / (n + 1)),
                     p_adjusted=float((1 + (mx >= Z[0, j] - 1e-12).sum()) / (n + 1)))
             for j, i in enumerate(IDS) if present[:, j].any()}
    return dict(patch_share_A_minus_B=float(s[0]),
                p_two_sided=float((1 + (np.abs(s[1:]) >= abs(s[0]) - 1e-12).sum()) / (n + 1)),
                types=dict(sorted(types.items(), key=lambda kv: kv[1]["p"])))


def simulate(seed, reps=400, docs=40, perms=499):
    """Documents differ in how error-prone they are and in which kind of error they favour."""
    rng = np.random.default_rng(seed); k = len(IDS); res = {}
    for name, effect in (("null", 0.0), ("patch errors x2 in A", np.log(2)), ("patch errors x3 in A", np.log(3))):
        perm = naive = fwer = 0
        for _ in range(reps):
            g = np.arange(2 * docs) < docs
            rate = rng.gamma(1.0, 6.0, 2 * docs)                       # findings per document
            taste = rng.normal(0, 1.0, 2 * docs) + effect * g          # shared within a document
            w = np.where(PATCH[None, :], np.exp(taste)[:, None], 1.0)
            C = rng.poisson(rate[:, None] * w / k)
            r = test(g, np.zeros(2 * docs, int), C, perms, int(rng.integers(2 ** 31)))
            perm += r["p_two_sided"] <= .05
            fwer += min(t["p_adjusted"] for t in r["types"].values()) <= .05
            tab = [[C[x][:, PATCH].sum(), C[x][:, ~PATCH].sum()] for x in (g, ~g)]
            naive += chi2_contingency(tab, correction=False)[1] <= .05
        res[name] = dict(document_permutation=perm / reps, any_type_after_correction=fwer / reps, naive_count_test=naive / reps)
    return dict(seed=seed, repeats=reps, documents_per_group=docs, share_of_runs_with_p_below_0_05=res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?"); ap.add_argument("--simulate", action="store_true"); ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    if a.simulate:
        print(json.dumps(simulate(a.seed), indent=1))
    else:
        if not a.file:
            ap.error("give a file or --simulate")
        rows = [json.loads(l) for l in open(a.file, encoding="utf-8") if l.strip()]
        unknown = {i for r in rows for i in r["counts"]} - set(IDS) - {"other"}
        if unknown or {r["group"] for r in rows} != {"A", "B"}:
            raise SystemExit(f"need groups A and B and known ids; unknown: {sorted(unknown)}")
        print(json.dumps(test(np.array([r["group"] == "A" for r in rows]), np.array([str(r.get("stratum", "")) for r in rows]),
                              np.array([[r["counts"].get(i, 0) for i in IDS] for r in rows]), seed=a.seed), indent=1))
