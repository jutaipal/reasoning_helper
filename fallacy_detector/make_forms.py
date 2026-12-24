"""Write ARGUMENT_FORMS.md from catalogue.tsv."""
import csv
from pathlib import Path
H = Path(__file__).resolve().parent
r = list(csv.DictReader((H / "catalogue.tsv").open(encoding="utf-8", newline=""), delimiter="\t"))
o = ["# Argument forms", "", "Generated from `catalogue.tsv` by `make_forms.py`. Each form is a fallacy only when its \"sound when\" condition fails. F01–F44 are the repository's patch set (see `../FAILURE_MODES.md`); S01–S28 are standard fallacies for reference.", "",
     "**These are not verdicts.** `Graded` means that the reason usually gives some support, so the error is claiming too much: a correlation is evidence for a cause, but does not establish one. `None` means a wrong quantity, a wrong step or an irrelevant reason, which gives no support as stated. See `../theory/GRADED_RULES.md`. The split, and the nearest-standard mapping (`=` equivalent, `~` partly overlapping, `-` none in the S list), are this project's judgement.", ""]
for t, p in (("Patch set", "F"), ("Standard set", "S")):
    f = p == "F"
    o += [f"## {t}", "", "| ID | Name | Argument from … | to … | Support | Sound when |" + (" Nearest standard |" if f else ""), "|---|---|---|---|---|---|" + ("---|" if f else "")]
    o += [f"| {x['id']} | {x['name']} | {x['from']} | {x['to']} | {x['support'].capitalize()} | {x['sound_when']} |" + (f" {x['standard_equivalent'].replace('~', '~ ').replace('=', '= ')} |" if f else "") for x in r if x["id"][0] == p] + [""]
(H / "ARGUMENT_FORMS.md").write_text("\n".join(o), encoding="utf-8")
