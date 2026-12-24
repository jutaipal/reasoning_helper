"""Build the reader inputs and key from items.txt: python make.py OUTDIR"""
import csv, json, os, random, re, sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(H)


def items():
    out = []
    for line in open(os.path.join(H, "items.txt"), encoding="utf-8"):
        i, t = line.rstrip("\n").split("|", 1)
        for v, g in (("unsound", 1), ("sound", 2)):
            s = re.sub(r"\[\[(.*?)\|\|(.*?)\]\]", lambda m: m.group(g), t)
            out.append((i, v, s.replace("<<", "").replace(">>", ""), re.search(r"<<(.*?)>>", s).group(1)))
    return out


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(os.path.join(out, "inputs"), exist_ok=True)
    g = random.Random(8128)
    X = items()
    ids = sorted({x[0] for x in X})
    assert len(ids) == 39 and len(X) == 78
    first = set(g.sample(ids, 20))
    read = lambda p: open(os.path.join(R, p), encoding="utf-8").read()
    rows = list(csv.DictReader(open(os.path.join(R, "catalogue.tsv"), newline="", encoding="utf-8"), delimiter="\t"))
    forms = "\n".join(f"{r['id']} ({'graded' if r['support'] == 'graded' else 'no support'}): from {r['from']} to {r['to']} [sound when: {r['sound_when']}]" for r in rows)
    kind = re.search(r"other:'([^']+)'", read("web/template.html")).group(1)
    prompts = {"long": read("../prompts/INFERENCE_CHECK.md").strip().replace("{{KIND}}", kind).replace("{{FORMS}}", forms),
               "short": read("mafalda_test/PLAIN_PROMPT.md").strip()}
    key = {}
    for h in (1, 2):
        part = [x for x in X if (x[1] == "unsound") == ((x[0] in first) == (h == 1))]
        g.shuffle(part)
        key[h] = {f"t{n + 1}": [x[0], x[1]] for n, x in enumerate(part)}
        d = json.dumps({f"t{n + 1}": x[2] for n, x in enumerate(part)}, ensure_ascii=False, indent=0)
        for p in prompts:
            open(os.path.join(out, "inputs", f"{p}{h}.txt"), "w", encoding="utf-8").write(prompts[p].replace("{{PASSAGES}}", d))
        print(h, len(part), sum(x[1] == "unsound" for x in part), "unsound")
    json.dump(key, open(os.path.join(H, "key.json"), "w"))
