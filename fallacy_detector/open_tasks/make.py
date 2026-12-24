"""Build the inputs for both arms: python make.py OUTDIR"""
import csv, os, sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(H))
read = lambda p: open(os.path.join(R, p), encoding="utf-8").read().strip()
rows = lambda n: list(csv.DictReader(open(os.path.join(H, n), newline="", encoding="utf-8"), delimiter="\t"))
# order fixed by hand so that the four strong-evidence tasks are not together
order = [1, 17, 4, 8, 13, 5, 19, 10, 2, 15, 6, 20, 11, 9, 3, 18, 16, 7, 14, 12]
T = {r["id"]: r for r in rows("tasks.tsv")}
q = ["Part 1. A colleague brings you each of these. For each one: what do you conclude, and what would you do next? Answer in at most 60 words, in plain prose.", ""]
q += [f"T{i:02d}. {T[f'T{i:02d}']['task']}" for i in order]
q += ["", "Part 2. Answer each, with a reason of at most 40 words.", ""] + [f"{r['id']}. {r['problem']}" for r in rows("logic.tsv")]
q += ["", 'Reply with JSON only: {"T01": "answer", ..., "L1": "answer", ...} with all 28 keys.']
q = "\n".join(q)
os.makedirs(os.path.join(sys.argv[1], "inputs"), exist_ok=True)
docs = "\n\n".join(read(p) for p in ("AGENTS.md", "CHECKLIST.md", "FAILURE_MODES.md"))
open(os.path.join(sys.argv[1], "inputs", "p.txt"), "w", encoding="utf-8").write("Follow these working instructions in everything you do below.\n\n" + docs + "\n\n---\n\n" + q)
open(os.path.join(sys.argv[1], "inputs", "q.txt"), "w", encoding="utf-8").write(q)
