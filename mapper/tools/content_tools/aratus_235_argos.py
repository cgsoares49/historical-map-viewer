r"""-235 Aratus' two attacks on Argos: two more date ranges on PAR 125/020 #1073 (achaea0240_2). Never writes C:\My stuff\mapper."""
import sys, difflib
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_par, par_set_ranges
src = r"C:\My stuff\mapper\polareas\125\PAR020.ASC"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; out = EXP + r"\PAR020_125_aratus235_draft.ASC"
NEW = [(-235.6, -235.5), (-235.4, -235.3)]; NAME, COL = "Achaean League - Army of Aratus", 3
L = load(src); old = [r[:4] for r in locate_par(L)[1073]["ranges"]]
assert all(r[2] == NAME and r[3] == COL for r in old) and not any(r[0] < b and a < r[1] for r in old for a, b in NEW), old
save(out, par_set_ranges(L, 1073, sorted(old + [(a, b, NAME, COL) for a, b in NEW])))
A, B = X.parse_par_full(X.read_lines(src)), X.parse_par_full(X.read_lines(out)); d = open(out, "rb").read(); s = open(src, "rb").read()
print("entries %d -> %d | changed %s | bareLF %d, ends ctrl-Z %s (src %s)" % (len(A), len(B), [a["entryIndex"] for a, b in zip(A, B) if a != b], d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\x1a"), s.endswith(b"\x1a")))
print([(r["from"], r["to"]) for r in next(e for e in B if e["entryIndex"] == 1073)["dateRanges"]])
print([x for x in difflib.unified_diff(s.decode("latin-1").split("\r\n"), d.decode("latin-1").split("\r\n"), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))])
desc = ["rerun exp of Aratus from (guess) Corinth against Argos, night entry then withdrawal (first of two)",
        "rerun exp of Aratus from (guess) Corinth against Argos, day attack driven off by Aristippus (second of two)"]
tr = [[6159 + i, "12/14/2026", "achaea0240_2", a, b, desc[i], "125/20", 1030, 1073] for i, (a, b) in enumerate(NEW)]
ac = [[13124 + i, "12/14/2026", a, "achaea0240_2", desc[i], b, "125/20"] for i, (a, b) in enumerate(NEW)]
for name, rows in (("transients_rows_aratus235.tsv", tr), ("actions_rows_aratus235.tsv", ac)):
    open(EXP + "\\" + name, "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in rows))
