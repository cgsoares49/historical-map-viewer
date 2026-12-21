import sys, os, re
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; SRC = r"C:\Users\csoar\.claude\jobs\4aa721f9\tmp\kas_rows.tsv"
g5 = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
NEWWIN = {("120/070", 86): ["-500.5", "-256.5", "-232.5", ""], ("120/070", 91): ["-337.5", "-256.5", "-232.5", ""], ("120/075", 54): ["-500.5", "-256.5", "-232.5", ""], ("125/070", 53): ["-500.5", "-256.5", "-232.5", ""]}
rows = {}
for ln in open(SRC, encoding="utf-8-sig").read().splitlines():
    c = ln.split("\t"); sheet_row = c[0]; r = c[1:]
    while r and r[-1] == "": r.pop()
    rows[(r[3], int(float(r[4])))] = (sheet_row, r)
for k, (sr, r) in rows.items(): print("sheet row", sr, k, "|", " | ".join(r)[:300])

import datetime
NOTE = "lit again -232.5 12/21/26 (Kasmira|Maurya)"
by_tile = {}
for (t, p), (sr, r) in sorted(rows.items(), key=lambda kv: int(kv[1][0])):
    r = list(r) + [""] * (19 - len(r)); r[1] = "%d/%d/%d" % tuple(int(x) if len(x) < 4 else int(x) for x in r[1].split("/")[:3]) if False else r[1]
    r[10:14] = NEWWIN[(t, p)]
    j = max(16, max(i for i, v in enumerate(r) if v) + 1); r = r + [""] * (j + 1 - len(r)); r[j] = NOTE
    while r[-1] == "": r.pop()
    by_tile.setdefault(t, []).append((sr, r))
for t, lst in by_tile.items():
    fn = EXP + r"\borders_sheet_edits_kasmira232_%s.tsv" % t.replace("/", "-")
    open(fn, "w", newline="").write("".join("\t".join(r) + "\r\n" for _, r in lst)); print(os.path.basename(fn), "sheet rows", [sr for sr, _ in lst])
open(EXP + r"\actions_rows_kasmira232.tsv", "w", newline="").write("13172\t12/21/2026\t-232.5\t\tKasmira becomes independent of Maurya Empire (Linn Atlas; date a guess)\t\t120/70\t120/75\t125/70\r\n")
