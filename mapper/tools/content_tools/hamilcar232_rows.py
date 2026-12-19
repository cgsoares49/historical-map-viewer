r"""Hamilcar -232.5: borders-sheet rows (A 6295-6299 + parents POL355 #12/#13), digin exp files, transients rows #6187-6188, action rows A 13166-13168, K cell."""
import sys, os, pickle, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X, xlsx_shared as x
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; D = "12/19/2026"
lab = pickle.load(open(HERE + r"\hamilcar232_labels.pkl", "rb"))
P5 = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL355_125_hamilcar232_draft.PRN")); P0 = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL000_125_hamilcar232_draft.PRN"))
g5 = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
def geo(P, p): q = P[p]["points"]; return [str(len(q)), g5(q[0][0]), g5(q[0][1]), g5(q[-1][0]), g5(q[-1][1])]
def win(P, p):
    out = []
    for a, b in P[p]["dateRanges"]:
        if a > -9000: out += [g5(a), "" if b == -1.0 else g5(b)]
    return (out + [""] * 4)[:4]
def row(a, t, P, p, desc, note): return [str(a), D, "POLBND", "125/" + t, str(p)] + geo(P, p) + win(P, p) + [desc, note]
NOTE = "Claude route along the first coastal ranges (contours CTR355/000), 15-17 km from the coast; guess"
new = [row(6295, "355", P5, 33, "exp carthage_bastetani", "Carthage SE coast belt Abdera-Mastia, inland edge. " + NOTE),
       row(6296, "355", P5, 34, "exp carthage_contestani 1", "Carthage belt Mastia-Alicante-C. Nao, inland edge (passes E of Elche/Helike). " + NOTE),
       row(6297, "000", P0, 12, "exp carthage_contestani 2", "Carthage belt, N limit at C. Nao (E of 0.0). " + NOTE),
       row(6298, "355", P5, 31, "exp mastia N", "split from #12"),
       row(6299, "355", P5, 32, "exp mastia W", "split from #13")]
cols = [chr(ord("A") + i) for i in range(26)] + ["A" + chr(ord("A") + i) for i in range(11)]
def day(v): d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v))); return "%d/%d/%d" % (d.month, d.day, d.year)
parents, prow = [], {}
for n, d in x.rows("ancient index.xlsx", "borders"):
    if d.get("C") == "POLBND" and d.get("D") == "125/355" and d.get("E") in ("12", "13"):
        p = int(d["E"]); k = {12: 31, 13: 32}[p]; r = [d.get(c, "") for c in cols]; r[1] = day(r[1]); r[5:10] = geo(P5, p); r[10:14] = win(P5, p)
        j = 16
        while r[j]: j += 1
        r[j] = "split 12/19/26 for Carthage: #%d => %d, %d" % (p, p, k)
        for q in (6, 7, 8, 9): r[q] = g5(float(r[q]))
        while r and r[-1] == "": r.pop()
        parents.append(r); prow[p] = n
open(EXP + r"\borders_sheet_edits_hamilcar232_new.tsv", "w", newline="", encoding="utf-8").write("".join("\t".join(r) + "\r\n" for r in new))
open(EXP + r"\borders_sheet_edits_hamilcar232_parents.tsv", "w", newline="", encoding="utf-8").write("".join("\t".join(r) + "\r\n" for r in parents))
print("parent sheet rows", prow)
for r in new + parents: print(" | ".join(r)[:260])
# ---- digin exp files (count line, then 'lon , lat' 4 dp, LF)
for nm, P, p in (("exp carthage_bastetani", P5, 33), ("exp carthage_contestani 1", P5, 34), ("exp carthage_contestani 2", P0, 12), ("exp mastia N", P5, 31), ("exp mastia W", P5, 32)):
    q = P[p]["points"]; open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(q) + "".join("%.4f , %.4f\n" % (a, b) for a, b in q))
for nm, ring in (("carthage0232_1a", lab["T1a"]), ("carthage0232_1b", lab["T1b"]), ("carthage0232_2a", lab["T2a"]), ("carthage0232_2b", lab["T2b"])):
    open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))
# ---- transients + actions
W1, W2, XS = (-232.8, -232.6), (-232.6, -232.5), -232.5
d1 = "exp of Hamilcar Barca from Gades along the S and SE coast of Spain to Mastia (guess: coastal route and dates)"
d2 = "exp of Hamilcar Barca from Mastia up the coast to Akra Leuke (Alicante) and C. Nao (guess)"
d3 = "Carthage takes the SE coast of Spain from Abdera to C. Nao (Mastia to Akra Leuke), founding Akra Leuke (guess: extent of the coastal belts)"
tr = [[6187, D, "carthage0232_1a&b", W1[0], W1[1], d1, "125/350", 27, lab["a_t1a"], "125/355", 35, lab["a_t1b"]],
      [6188, D, "carthage0232_2a&b", W2[0], W2[1], d2, "125/355", 36, lab["a_t2a"], "125/000", 13, lab["a_t2b"]]]
open(EXP + r"\transients_rows_hamilcar232.tsv", "w", newline="", encoding="utf-8").write("".join("\t".join(map(str, r)) + "\r\n" for r in tr))
K = ("(-232) (guess) Hamilcar transfers operations to the east coast of Spain: he marches from Gades along the coast to Mastia (Cartagena, the old Punic limit at C. Palos), "
     "reduces the Iberians as far as C. Nao, and founds Akra Leuke, usually placed at Alicante, which Wikipedia dates to the mid-230s (Diodorus xxv.10; NCAH VIII.2 pp 21, 23-4). "
     "Helike (Elche) stays unconquered; he dies besieging it c. 229. Sumner 1967 would put Akra Leuke in the Castulo area, and Massilia's colonies Alonis and Hemeroscopium (Denia) lie just beyond C. Nao "
     "(CAH VII.24 pp 780, 787: Akra Leuke, later Lucentum, perhaps an older Massiliote colony). The year, the route and the depth of the coastal belts are guesses.")
ac = [[13166, D, W1[0], "carthage0232_1a&b", d1, W1[1], "125/350", "125/355", "", "", K],
      [13167, D, W2[0], "carthage0232_2a&b", d2, W2[1], "125/355", "125/000", "", ""],
      [13168, D, XS, "", d3, "", "125/355", "125/000", "", ""]]
open(EXP + r"\actions_rows_hamilcar232.tsv", "w", newline="", encoding="utf-8").write("".join("\t".join(map(str, r)) + "\r\n" for r in ac))
open(EXP + r"\k_cell_hamilcar_232.txt", "w", newline="", encoding="utf-8").write(K)
