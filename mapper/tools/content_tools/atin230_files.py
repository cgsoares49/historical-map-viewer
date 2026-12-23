r"""-230.4 Atintania (PAR 130/018 #323) passes from Epirus to the Illyrian Kingdom; the Epirus/Atintania line (POL 156) is a border again from -230.4.
Drafts PAR018/POL018 (130) on top of CURRENT canonical (illy230 already applied) + borders parent TSV + package atin230."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import X, EXP
from par_pol_range_edit import load, save, par_set_ranges, pol_set_ranges
from event_package import package
M = r"C:\My stuff\mapper"; D = -230.4
sp = M + r"\polareas\130\PAR018.ASC"; E = X.parse_par_full(X.read_lines(sp)); e = {x["entryIndex"]: x for x in E}[323]
rng = [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]]; assert rng == [(-255.5, -232.5, "Kingdom of Epirus", 0), (-232.5, -1.0, "Epirus", 0)], rng
new = [rng[0], (-232.5, D, "Epirus", 0), (D, -1.0, "Illyrian Kingdom", 0)]
save(EXP + r"\PAR018_130_atin230_draft.ASC", par_set_ranges(load(sp), 323, new))
sq = M + r"\pols\130\POL018.PRN"; P = X.parse_cst_pol_full(X.read_lines(sq)); w = [tuple(r) if not isinstance(r, dict) else (r["from"], r["to"]) for r in P[156]["dateRanges"]]
assert w == [(-9998.0, -9997.0), (-600.1, -283.3), (-280.6, -255.5)], w
save(EXP + r"\POL018_130_atin230_draft.PRN", pol_set_ranges(load(sq), 156, w + [(D, -1.0)]))
# ---- verify ----
Eb = X.parse_par_full(X.read_lines(EXP + r"\PAR018_130_atin230_draft.ASC")); Pb = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL018_130_atin230_draft.PRN"))
print("PAR %d -> %d | changed %s | #323 %s" % (len(E), len(Eb), [a["entryIndex"] for a, b in zip(E, Eb) if a != b], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in {x["entryIndex"]: x for x in Eb}[323]["dateRanges"]]))
print("POL %d -> %d | changed %s | 156 windows %s" % (len(P), len(Pb), [k for k in P if P[k] != Pb[k]], Pb[156]["dateRanges"]))
for f in ("PAR018_130_atin230_draft.ASC", "POL018_130_atin230_draft.PRN"):
    d = open(EXP + "\\" + f, "rb").read(); print(f, "bareLF", d.count(b"\n") - d.count(b"\r\n"), "ctrl-Z", d.endswith(b"\x1a"))
row = ["3606", "2023-10-02", "POLBND", "130/018", "156", "21", "19.67972", "40.13172", "19.9603", "40.415", "-600.1", "-283.3", "-280.6", "-255.5", "chaonia NW", "freehand per Mladjov", "", "",
       "split 12/23/26 for Atintania carve: #156 => 156, 373 ", "-230.4", ""]
open(EXP + r"\borders_sheet_edits_atin230_parents.tsv", "w", newline="", encoding="utf-8").write("\t".join(row) + "\r\n")
package("atin230", [("PAR018_130_atin230_draft.ASC", sp, "130/018: PAR #323 (Atintania) gets a third range 'Illyrian Kingdom' -230.4..-1.0 (color 0); the 'Epirus' range now ends -230.4; nothing else changes"),
                    ("POL018_130_atin230_draft.PRN", sq, "130/018: POL 156 (Epirus/Atintania line, 21 pts) gets a new draw window -230.4..-1.0 (it was internal -255.5..-230.4); nothing else changes")],
        [("borders sheet: PARENT row #156 gets a third window", "ancient index.xlsx > borders: paste over live sheet row 5587 (#156); the new window is in T/U (start -230.4, end blank)", "borders_sheet_edits_atin230_parents.tsv")],
        ["Date -230.4 is the K row's guess (Epirus cedes Atintania after the Illyrian victory at Phoenice, -230.5). No new POL: POL 374 (Macedonia line) and POL 373 stay as they are.",
         "Atintania is now an Illyrian exclave (the Illyrian Kingdom #321 further N is not adjacent). The actions row already lists 130/18 + 125/20; this edit touches only 130/018 (Atintania lies entirely N of 40N)."])
