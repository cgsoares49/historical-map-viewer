r"""-234 Demetrius II -> Boeotia: drafts POL020/PAR020 (2 new transients + Boeotia #200 / Opuntian Locris #232 ownership change at -234.4), digin txt, TSV rows.
Run after demetrius_boeotia_234_geom.py (rings pickle in TMPD). Never writes C:\My stuff\mapper."""
import sys, os, pickle, difflib
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_par, par_set_ranges
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; TMP = os.environ["TMPD"]
R = pickle.load(open(TMP + "/dm_rings.pkl", "rb"))
LEGS = [("macedon0234_1", R["nv"][0], -234.6, -234.5, "Kingdom of Macedonia - Naval expedition", 17,
         "naval exp of Macedon (Demetrius II and his army) from Demetrias down the Euboean Gulf to Chalcis, against Aetolian-held Boeotia"),
        ("macedon0234_2", R["a2"][0], -234.5, -234.4, "Kingdom of Macedonia - Army of Demetrius II", 35,
         "exp of Demetrius II from Chalcis over the Euripus bridge to (guess) Thebes, seizing Boeotia from the Aetolian League")]
SW = -234.4
for n, *_ in LEGS:
    for f in (EXP + "\\" + n + ".txt",): assert not os.path.exists(f), f
POL_N0, PAR_N0 = 1090, 1135
# --- digin files
for n, ring, *_ in LEGS: open(EXP + "\\" + n + ".txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))
# --- POL020
src = M + r"\pols\125\POL020.PRN"; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; cnt = int(body[0]); assert cnt == POL_N0, cnt
body[0] = body[0].replace(str(cnt).encode(), str(cnt + len(LEGS)).encode()); pols = []
for k, (n, ring, *_ ) in enumerate(LEGS):
    num = cnt + 1 + k; pols.append(num)
    body += [b" 1             %d " % num, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
open(EXP + r"\POL020_125_macedon234_draft.PRN", "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
# --- PAR020: ownership changes + 2 appended transients
srcp = M + r"\polareas\125\PAR020.ASC"; Lp = load(srcp); info = locate_par(Lp)
for e, a, b in ((200, "Aetolian League - Boeotia", ("Macedonian Ally - Boeotian League", 145)), (232, "Aetolian League - Opuntian Locris", ("Macedonian Ally - Opuntian Locris", 52))):
    old = [r[:4] for r in info[e]["ranges"]]; print("PAR #%d old ranges:" % e, old)
    assert old[-1][1] == -1.0 and old[-1][2] == a and old[-1][0] < SW, old
    new = old[:-1] + [(old[-1][0], SW, a, old[-1][3]), (SW, -1.0, b[0], b[1])]
    Lp = par_set_ranges(Lp, e, new); info = locate_par(Lp)
assert Lp[0].strip() == str(PAR_N0).encode(), Lp[0]
Lp[0] = Lp[0].replace(str(PAR_N0).encode(), str(PAR_N0 + len(LEGS)).encode()); pars = []
for k, ((n, ring, a, b, name, off, desc), pol) in enumerate(zip(LEGS, pols)):
    num = PAR_N0 + 1 + k; pars.append(num)
    Lp += [(" %d " % num).encode(), b"   1", b" 1 ", ("%-8s,   %s" % (("%.1f" % a), ("%.1f" % b))).encode(), name.encode(), str(off).encode(), b" 1 ", ("   %d  ,  0" % (1000 + pol)).encode()]
save(EXP + r"\PAR020_125_macedon234_draft.ASC", Lp)
# --- verify
A = X.parse_cst_pol_full(X.read_lines(src)); B = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL020_125_macedon234_draft.PRN")); d = open(EXP + r"\POL020_125_macedon234_draft.PRN", "rb").read()
print("POL", len(A), "->", len(B), "old unchanged", all(A[k] == B[k] for k in A), "new", [(p, B[p]["dateRanges"], len(B[p]["points"])) for p in pols], "bareLF", d.count(b"\n") - d.count(b"\r\n"), "endsCtrlZ", d[-1] == 26)
Ea = X.parse_par_full(X.read_lines(srcp)); Eb = X.parse_par_full(X.read_lines(EXP + r"\PAR020_125_macedon234_draft.ASC")); d = open(EXP + r"\PAR020_125_macedon234_draft.ASC", "rb").read()
ch = [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b]; print("PAR", len(Ea), "->", len(Eb), "changed old entries", ch, "bareLF", d.count(b"\n") - d.count(b"\r\n"), "endsCtrlZ", d[-1] == 26)
for e in Eb:
    if e["entryIndex"] in (200, 232) + tuple(pars): print("  #%d refs %s %s" % (e["entryIndex"], e["polyRefs"][:3], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]]))
sd = open(srcp, "rb").read().decode("latin-1").split("\r\n"); dd = d.decode("latin-1").split("\r\n")
print([x for x in difflib.unified_diff(sd, dd, lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))][:40])
# --- TSV rows
T0, A0 = 6168, 13137; day = "12/17/2026"
tr = [[T0 + k, day, n, a, b, desc, "125/20", pol, par] for k, ((n, ring, a, b, name, off, desc), pol, par) in enumerate(zip(LEGS, pols, pars))]
ac = [[A0 + k, day, a, n, desc, b, "125/20"] for k, (n, ring, a, b, name, off, desc) in enumerate(LEGS)]
ac += [[A0 + 2, day, SW, "", "Boeotia (Thebes etc.) from Aetolian League to Macedonian ally (guess)", "", "125/20"], [A0 + 3, day, SW, "", "Opuntian Locris from Aetolian League to Macedonian ally (guess)", "", "125/20"]]
for name, rows in (("transients_rows_macedon234.tsv", tr), ("actions_rows_macedon234.tsv", ac)): open(EXP + "\\" + name, "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in rows))
open(EXP + r"\admins_row_demetrius_army_234.tsv", "w", newline="").write("Macedon\tKingdom of Macedonia - Army of Demetrius II\t35\t\t-234.5\t\r\n")
print("POL", pols, "PAR", pars, "| transients rows from", T0, "actions rows from", A0)
