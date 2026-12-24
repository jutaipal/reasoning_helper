"""Write index.html from template.html, ../../prompts/INFERENCE_CHECK.md and the TSV files in .."""
import csv, hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent
rows = lambda n: list(csv.DictReader((H.parent / n).open(encoding="utf-8", newline=""), delimiter="\t"))
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
cat = {r["id"]: {"name": r["name"], "from": r["from"], "to": r["to"], "when": r["sound_when"], "eq": r["standard_equivalent"][:1], "sup": r["support"]} for r in rows("catalogue.tsv")}
t = (H / "template.html").read_text(encoding="utf-8")
prompt = (H.parents[1] / "prompts" / "INFERENCE_CHECK.md").read_text(encoding="utf-8").strip()
assert all(prompt.count(k) == 1 for k in ("{{FORMS}}", "{{PASSAGES}}", "{{KIND}}"))
compare = (H.parents[1] / "prompts" / "COMPARE_TEXTS.md").read_text(encoding="utf-8").strip()
assert compare.count("{{TEXTS}}") == 1 and t.count("__COMPARE__") == 1
t = t.replace("__COMPARE__", js(compare))
rephrase = (H.parents[1] / "prompts" / "REPHRASE.md").read_text(encoding="utf-8").strip()
assert all(rephrase.count(k) == 1 for k in ("{{LENGTH}}", "{{DATA}}")) and t.count("__REPHRASE__") == 1
t = t.replace("__REPHRASE__", js(rephrase))
assert all(t.count(k) == 1 for k in ("__CAT__", "__PAIRS__", "__PROMPT__", "__VERSION__", "__GRADED__"))
t = (t.replace("__PROMPT__", js(prompt)).replace("__VERSION__", js(hashlib.sha256((prompt + js(cat)).encode()).hexdigest()[:8]))
     .replace("__GRADED__", js([r["sound"] for r in rows("graded_controls.tsv")])))
(H / "index.html").write_text(t.replace("__CAT__", js(cat)).replace("__PAIRS__", js([[r["id"], r["fallacious"], r["sound"]] for r in rows("pairs.tsv")])), encoding="utf-8")
