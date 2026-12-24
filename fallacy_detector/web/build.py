"""Write index.html from template.html, ../catalogue.tsv and ../pairs.tsv."""
import csv, json
from pathlib import Path
H = Path(__file__).resolve().parent
rows = lambda n: list(csv.DictReader((H.parent / n).open(encoding="utf-8", newline=""), delimiter="\t"))
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
cat = {r["id"]: {"name": r["name"], "from": r["from"], "to": r["to"], "when": r["sound_when"], "eq": r["standard_equivalent"][:1]} for r in rows("catalogue.tsv")}
t = (H / "template.html").read_text(encoding="utf-8")
assert t.count("__CAT__") == t.count("__PAIRS__") == 1
(H / "index.html").write_text(t.replace("__CAT__", js(cat)).replace("__PAIRS__", js([[r["id"], r["fallacious"], r["sound"]] for r in rows("pairs.tsv")])), encoding="utf-8")
