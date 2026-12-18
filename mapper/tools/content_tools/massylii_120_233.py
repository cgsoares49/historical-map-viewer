# -233 Massylii ownership, 120-band piece: PAR 120/005 #21 (same ranges as 125/005 #54, #56 in hasdrubal_233_geom.py).
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_par, par_set_ranges
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; src = r"C:\My stuff\mapper\polareas\120\PAR005.ASC"; out = EXP + r"\PAR005_120_carthage233_draft.ASC"
lines = load(src); old = [r[:4] for r in locate_par(lines)[21]["ranges"]]
assert old[-1][:4] == (-256.0, -1.0, "Massylii", 0), old[-1]
new = old[:-1] + [(-256.0, -238.5, "Massylii", 0), (-238.5, -233.8, "Carthaginian Ally - Massylii", 8), (-233.8, -233.2, "Massylii", 0), (-233.2, -1.0, "Carthaginian Ally - Massylii", 8)]
save(out, par_set_ranges(lines, 21, new))
A, B = X.parse_par_full(X.read_lines(src)), X.parse_par_full(X.read_lines(out)); d = open(out, "rb").read()
print("entries", len(A), len(B), "changed", [a["entryIndex"] for a, b in zip(A, B) if a != b], "bareLF", d.count(b"\n") - d.count(b"\r\n"), "ctrlZ", d.endswith(b"\x1a"))
print([(r["from"], r["to"], r["name"], r["colorIndex"]) for r in next(e for e in B if e["entryIndex"] == 21)["dateRanges"]][-5:])
# add the 120/5 tile cell to the three Massylii action rows
p = EXP + r"\actions_rows_carthage233.tsv"; rows = [l.split("\t") for l in open(p, encoding="utf-8").read().split("\r\n") if l]
for r in rows:
    if r[0] in ("13147", "13148", "13152") and "120/5" not in r: r[-1] = r[-1].rstrip(); r.append("120/5")
open(p, "w", newline="", encoding="utf-8").write("".join("\t".join(r) + "\r\n" for r in rows))
print([r[-3:] for r in rows if r[0] in ("13147", "13148", "13152")])
