#!/usr/bin/env python3
"""Offline prompt renderer and exact-key scorer. Does not call a model."""
import argparse
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = {
    "control": "",
    "generic": "Check your reasoning carefully.",
    "purpose": "Establish why, then what, then how.",
    "purpose_information": "Establish why, then what, then how. Preserve distinctions needed for the conclusion.",
}
COMMON = 'Answer each question under its stated assumptions. Select exactly one option. Return only a JSON array of records with fields "id", "answer" (A, B, C or D), and "reason" (one short sentence, at most 20 words).'
def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))

def render(arm):
    prefix = ARMS[arm]
    parts = [prefix, COMMON] if prefix else [COMMON]
    for q in load("questions.json"):
        parts.append(q["id"] + ". " + q["question"] + "\n" +
                     "\n".join(k + ". " + v for k, v in q["options"].items()))
    return "\n\n".join(parts) + "\n"

def grade(records, key):
    if not isinstance(records, list):
        raise ValueError("Expected a JSON array")
    expected = {k["id"]: k for k in key}
    seen = {}
    for row in records:
        if not isinstance(row, dict) or row.get("id") not in expected:
            raise ValueError("Invalid or unknown id: " + repr(row))
        ident = row["id"]
        if ident in seen:
            raise ValueError("Duplicate id: " + ident)
        if row.get("answer") not in ("A", "B", "C", "D"):
            raise ValueError("Invalid answer at " + ident)
        if not isinstance(row.get("reason"), str):
            raise ValueError("Missing or invalid reason at " + ident)
        seen[ident] = row
    hits = {i: i in seen and seen[i]["answer"] == k["answer"]
            for i, k in expected.items()}
    groups = {}
    for item in key:
        groups.setdefault(item["family"], []).append(hits[item["id"]])
    return {
        "n": len(key),
        "correct": sum(hits.values()),
        "accuracy": sum(hits.values()) / len(key),
        "missing": [i for i in expected if i not in seen],
        "by_family": {f: {"correct": sum(values), "n": len(values)}
                      for f, values in groups.items()},
        "families_all_correct": sum(all(v) for v in groups.values()),
        "item_correct": hits,
    }

def compare(baseline, arm):
    a, b = baseline["item_correct"], arm["item_correct"]
    return {
        "wrong_to_right": [i for i in a if not a[i] and b[i]],
        "right_to_wrong": [i for i in a if a[i] and not b[i]],
        "net_correct": arm["correct"] - baseline["correct"],
    }

def selftest():
    qs, key = load("questions.json"), load("key.json")
    assert len(qs) == len(key) == 20
    assert [q["id"] for q in qs] == [k["id"] for k in key]
    assert Counter(k["answer"] for k in key) == Counter(dict.fromkeys("ABCD", 5))
    assert all(set(q["options"]) == set("ABCD") and len(set(q["options"].values())) == 4 for q in qs)
    assert Counter(k["family"] for k in key).most_common()[0][1] == 2
    assert len({k["family"] for k in key}) == 10
    gold = [{"id": k["id"], "answer": k["answer"], "reason": "Synthetic test fixture."} for k in key]
    full = grade(gold, key)
    assert full["correct"] == 20 and full["families_all_correct"] == 10
    partial = grade(gold[:-1], key)
    assert partial["correct"] == 19 and len(partial["missing"]) == 1
    assert compare(full, partial)["net_correct"] == -1
    for bad in (gold + gold[:1], [{"id": "unknown", "answer": "A", "reason": "x"}],
                [{"id": gold[0]["id"], "answer": "Z", "reason": "x"}]):
        try:
            grade(bad, key)
        except ValueError:
            pass
        else:
            raise AssertionError("Malformed fixture wrongly accepted")
    for name, prefix in ARMS.items():
        p = render(name)
        assert p.startswith(prefix + "\n\n" if prefix else COMMON)
    print("Scorer self-test passed; no model inference.")

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render")
    r.add_argument("arm", choices=ARMS)
    s = sub.add_parser("score")
    s.add_argument("files", nargs=4)
    sub.add_parser("selftest")
    args = parser.parse_args()
    if args.cmd == "render":
        print(render(args.arm), end="")
    elif args.cmd == "selftest":
        selftest()
    else:
        key = load("key.json")
        report = {arm: grade(json.loads(Path(file).read_text(encoding="utf-8")), key)
                  for arm, file in zip(ARMS, args.files)}
        print(json.dumps({"scores": report,
                          "versus_control": {arm: compare(report["control"], report[arm])
                                             for arm in ARMS if arm != "control"}},
                         indent=2))

if __name__ == "__main__":
    main()
