"""Write index.html from template.html, tasks.js and the repo's instructions."""
import hashlib, json
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parents[1]
read = lambda p: p.read_text(encoding="utf-8").strip()
docs = "\n\n".join(read(R / n) for n in ("AGENTS.md", "CHECKLIST.md", "FAILURE_MODES.md"))
tasks, t = read(H / "tasks.js"), read(H / "template.html")
js = lambda x: json.dumps(x, ensure_ascii=False).replace("<", "\\u003c")
assert "</script" not in tasks
v = hashlib.sha256((docs + tasks).encode()).hexdigest()[:8]
for k, x in (("__TASKS__", tasks), ("__DOCS__", js(docs)), ("__VERSION__", js(v))):
    assert t.count(k) == 1, k
    t = t.replace(k, x)
(H / "index.html").write_text(t + "\n", encoding="utf-8")
print("version", v)
