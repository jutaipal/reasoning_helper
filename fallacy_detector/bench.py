#!/usr/bin/env python3
"""Benchmark a detector on scheme-matched pairs (one unsound, one sound argument each).

  python bench.py pairs                       lexical baseline
  python bench.py pairs --cmd "claude -p"     a model (12 calls at the default batch size)
  python bench.py leak                        can surface wording alone separate the pairs?
  python bench.py mafalda PATH/gold_standard_dataset.jsonl   outside test of the baseline
"""
import argparse, json, random
import numpy as np
from scipy.stats import binomtest
from detect import CATALOGUE, analyse, read_tsv


def flagged(findings, thr=0.5):
    return [f for f in findings if f["verdict"] == "unsound" and f["confidence"] >= thr]


def group(ident):
    r = CATALOGUE[ident]
    if ident[0] == "S":
        return "standard"
    return "patch, standard equivalent" if r["standard_equivalent"][0] == "=" else "patch only"


def run_pairs(cmd, seed, size, log):
    """The two halves of a pair never share a call, and keys carry no label."""
    rng, pairs = random.Random(seed), read_tsv("pairs.tsv")
    halves = ([], [])
    for r in pairs:
        x = [(r["id"], "fallacious"), (r["id"], "sound")]
        rng.shuffle(x)
        halves[0].append(x[0]); halves[1].append(x[1])
    text = {(r["id"], c): r[c] for r in pairs for c in ("fallacious", "sound")}
    out = {}
    for half in halves:
        rng.shuffle(half)
        for i in range(0, len(half), size):
            keys = {f"t{j + 1}": it for j, it in enumerate(half[i:i + size])}
            for k, f in analyse({k: text[it] for k, it in keys.items()}, cmd, log).items():
                out[keys[k]] = f
    return out


def score_pairs(out):
    res = {}
    ids = sorted({i for i, _ in out})
    for name in ("all", "patch only", "patch, standard equivalent", "standard"):
        use = [i for i in ids if name == "all" or group(i) == name]
        bad = np.array([bool(flagged(out[i, "fallacious"])) for i in use])
        good = np.array([bool(flagged(out[i, "sound"])) for i in use])
        typed = np.array([any(f["id"] == i for f in flagged(out[i, "fallacious"])) for i in use])
        b, c = int((bad & ~good).sum()), int((good & ~bad).sum())
        res[name] = dict(pairs=len(use), sensitivity=bad.mean(), false_positive_rate=good.mean(),
                         right_type=typed.mean(), only_unsound_flagged=b, only_sound_flagged=c,
                         p_one_sided=binomtest(b, b + c, alternative="greater").pvalue if b + c else 1.0)
    return res


def auc(pos, neg):
    d = np.subtract.outer(np.asarray(pos, float), np.asarray(neg, float))
    return float((d > 0).mean() + (d == 0).mean() / 2)


def leak(seed, perms=200):
    """Bag-of-words classifier, whole pairs held out; null = swap labels within pairs."""
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.linear_model import LogisticRegression
    P = read_tsv("pairs.tsv"); n = len(P)
    X = CountVectorizer(ngram_range=(1, 2), binary=True, token_pattern=r"(?u)\b\w+\b").fit_transform(
        [r["fallacious"] for r in P] + [r["sound"] for r in P]).tocsr()
    pid, rng = np.tile(np.arange(n), 2), np.random.default_rng(seed)
    fold = rng.permutation(n) % 8

    def acc(y):
        s = np.zeros(2 * n)
        for k in range(8):
            te = fold[pid] == k
            s[te] = LogisticRegression(C=1.0, max_iter=500).fit(X[~te], y[~te]).decision_function(X[te])
        d = np.where(y[:n] == 1, s[:n] - s[n:], s[n:] - s[:n])
        return float((d > 0).mean() + (d == 0).mean() / 2)
    y = np.r_[np.ones(n, int), np.zeros(n, int)]
    obs, null = acc(y), []
    for _ in range(perms):
        f = rng.integers(0, 2, n)
        null.append(acc(np.r_[f, 1 - f]))
    L = [[len(r[c].split()) for r in P] for c in ("fallacious", "sound")]
    return dict(word_model_pair_accuracy=obs, null_mean=float(np.mean(null)),
                p_two_sided=(1 + sum(abs(x - .5) >= abs(obs - .5) - 1e-12 for x in null)) / (perms + 1),
                length_auc_sound_longer=auc(L[1], L[0]), mean_words=[float(np.mean(x)) for x in L], permutations=perms)


# Their label -> our ids, for type agreement.
MAFALDA = {"appeal to nature": "S06", "appeal to tradition": "S05", "ad populum": "S04", "false dilemma": "S11",
           "slippery slope": "S12", "hasty generalization": "S14", "appeal to (false) authority": "S03",
           "tu quoque": "S02", "ad hominem": "S01", "false causality": "F15"}


def mafalda(path, seed, perms=10000):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    y = np.array([bool(r["labels"]) for r in rows])
    F = [flagged(analyse({"x": r["text"]})["x"]) for r in rows]
    hit = np.array([bool(f) for f in F]); words = np.array([len(r["text"].split()) for r in rows])
    rng = np.random.default_rng(seed)
    obs = hit[y].mean() - hit[~y].mean()
    null = np.array([(lambda q: hit[q].mean() - hit[~q].mean())(rng.permutation(y)) for _ in range(perms)])
    typed = [any(MAFALDA.get(l[2].lower()) == f["id"] for l in r["labels"]) for r, f in
             ((r, f[0]) for r, f, t in zip(rows, F, y) if t and f)]
    return dict(texts=len(rows), with_fallacy=int(y.sum()), without=int((~y).sum()), sensitivity=hit[y].mean(),
                false_positive_rate=hit[~y].mean(), difference=obs, p_one_sided=(1 + (null >= obs).sum()) / (perms + 1),
                right_type_among_flagged=float(np.mean(typed)), length_auc=auc(words[y], words[~y]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("pairs", "leak", "mafalda")); ap.add_argument("path", nargs="?")
    ap.add_argument("--cmd"); ap.add_argument("--seed", type=int, default=11); ap.add_argument("--batch", type=int, default=12)
    ap.add_argument("--log"); ap.add_argument("--save", help="write per-item findings here")
    a = ap.parse_args()
    if a.what == "pairs":
        out = run_pairs(a.cmd, a.seed, a.batch, a.log)
        if a.save:
            with open(a.save, "w", encoding="utf-8") as fh:
                json.dump({f"{i}/{c}": f for (i, c), f in sorted(out.items())}, fh, indent=1, ensure_ascii=False)
        r = dict(detector=a.cmd or "lexical", seed=a.seed, scores=score_pairs(out))
    elif a.what == "leak":
        r = leak(a.seed)
    else:
        if not a.path:
            ap.error("mafalda needs the path to gold_standard_dataset.jsonl")
        r = mafalda(a.path, a.seed)
    print(json.dumps(r, indent=1, default=float))
