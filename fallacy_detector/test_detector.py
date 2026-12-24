#!/usr/bin/env python3
"""Offline tests with fake models; no network or model calls. Run: python test_detector.py"""
import json, sys, tempfile
from pathlib import Path
import numpy as np
import bench, detect, enrich


def fake(rule):
    """A model that applies rule(text) -> (verdict, id)."""
    def f(passages, cmd=None, log=None):
        return {k: [dict(quote=t[:20], id=rule(t)[1], verdict=rule(t)[0], confidence=1.0, reason="")] for k, t in passages.items()}
    return f


def scores(rule, seed=1):
    real, bench.analyse = bench.analyse, fake(rule)
    try:
        return bench.score_pairs(bench.run_pairs("fake", seed, 12, None))["all"]
    finally:
        bench.analyse = real


def raises(kind, fn, *a):
    try:
        fn(*a)
    except kind:
        return True
    return False


pairs = detect.read_tsv("pairs.tsv")
assert len(pairs) == len(detect.CATALOGUE) == 72 and [r["id"] for r in pairs] == list(detect.CATALOGUE)
truth = {r["fallacious"]: r["id"] for r in pairs}
assert len(truth) == 72 and not truth.keys() & {r["sound"] for r in pairs}

oracle = scores(lambda t: ("unsound", truth[t]) if t in truth else ("sound", "other"))
assert oracle["sensitivity"] == oracle["right_type"] == 1 and oracle["false_positive_rate"] == 0
# A detector that recognises every scheme but never checks validity must earn nothing.
scheme = scores(lambda t: ("unsound", "other"))
assert scheme["sensitivity"] == scheme["false_positive_rate"] == 1 and scheme["p_one_sided"] == 1
# Coin flips: significant in no more than about 5% of runs.
rng = np.random.default_rng(3)
ps = [scores(lambda t: ("unsound" if rng.random() < .5 else "sound", "other"), s)["p_one_sided"] for s in range(200)]
assert np.mean(np.array(ps) <= .05) < .09, np.mean(np.array(ps) <= .05)

# No call may hold both halves of a pair, and labels must not reach the prompt.
seen, real = [], bench.analyse
bench.analyse = lambda p, c, l: seen.append(p) or {k: [] for k in p}
bench.run_pairs("fake", 11, 12, None); bench.analyse = real
other = {r[a]: r[b] for r in pairs for a, b in (("fallacious", "sound"), ("sound", "fallacious"))}
assert len(seen) == 12 and all(other[t] not in p.values() for p in seen for t in p.values())
assert all(set(p) == {f"t{i + 1}" for i in range(len(p))} for p in seen)

# Bad model output is an error, never silently dropped.
P = {"p1": "Sales rose after the advert. The advert therefore raised sales."}
ok = dict(quote="The advert therefore raised sales.", id="S13", verdict="unsound", confidence=.9, reason="x")
wrap = lambda **kw: json.dumps({"p1": [{**ok, **kw}]})
assert detect.parse_reply("Here:\n```json\n" + wrap() + "\n```", P)["p1"][0]["id"] == "S13"
for bad in (wrap(quote="invented words"), wrap(id="F99"), wrap(verdict="maybe"), wrap(confidence=2), "{}", "no json"):
    assert raises(ValueError, detect.parse_reply, bad, P), bad

# The command route end to end, with raw logging and escaped HTML.
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "m.py").write_text(f"import sys; sys.stdin.read(); print({wrap()!r})")
    F = detect.analyse(P, f"{sys.executable} {d / 'm.py'}", d / "log.jsonl")
    assert F["p1"][0]["verdict"] == "unsound" and (d / "log.jsonl").read_text().count("\n") == 1
    assert raises(RuntimeError, detect.analyse, P, f"{sys.executable} -c 'raise SystemExit(3)'")
s = detect.summarise(F, .5)
assert s["share_flagged"] == 1 and s["counts"] == {"S13": 1}
page = detect.to_html({"p1": "<script>x</script> The advert therefore raised sales."}, F, s, .5)
assert "<script>" not in page and '<mark class="unsound">' in page
assert "".join(detect.windows("A b. C d.\n\nE f.", 2).values()).replace(" ", "") == "Ab.Cd.Ef."

# Enrichment: same seed gives the same result; strata are respected.
r = np.random.default_rng(0); g = np.arange(40) < 20; st = np.arange(40) % 2; C = r.poisson(.2, (40, 72))
assert enrich.test(g, st, C, 199, 5) == enrich.test(g, st, C, 199, 5)
G = enrich.permuted(g, st, 50, r)
assert (G[:, st == 0].sum(1) == g[st == 0].sum()).all() and (G[:, st == 1].sum(1) == g[st == 1].sum()).all()
print("all tests passed (fake models only)")
