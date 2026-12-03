r"""Liguria branch B (-237) draft files (reads liguria_B_ring.pkl from liguria_B_build.py). Never writes C:\My stuff\mapper.
 - POL 130/006: new transient block #86 (branch B ring)               -> exports/POL006_130_rome237_draft.PRN
 - PAR 130/006: new entry #119 (branch B) + #115 (common piece, 130/006 part) gets a 2nd range -> exports/PAR006_130_rome237_draft.ASC
 - PAR 130/012: #430 (common piece Rome->Tarquinii/W Etruria, 130/012 part) gets a 9th range    -> exports/PAR012_130_rome237_draft.ASC
 - transients rows (#6141 common rerun, #6142 branch B) -> exports/transients_rows_rome0237_1.tsv ; digin -> exports/rome0237_1.txt"""
import sys, os, re, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_par
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
A0, A1 = -237.7, -237.5; NAME = "Roman Republic - Consular army"; COL = 15
ring = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "liguria_B_ring.pkl"), "rb"))["ring"]
open(EXP + r"\rome0237_1.txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))

# ---- POL 130/006: append block ----
src = M + r"\pols\130\POL006.PRN"; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; cnt = int(body[0]); assert cnt == 85
body[0] = body[0].replace(str(cnt).encode(), str(cnt + 1).encode(), 1); polno = cnt + 1
new = [b" 1             %d " % polno, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
open(EXP + r"\POL006_130_rome237_draft.PRN", "wb").write(b"\r\n".join(body + new) + b"\r\n\x1a")

# ---- PAR helper: add a range after the last one by copying its 3 lines (same formatting), bump the range count ----
def add_range_like_last(lines, entry, a, b):
    loc = locate_par(lines)[entry]; last = loc["ranges"][-1]; assert last[2] == NAME and last[3] == COL and last[1] < a, (entry, last[:4])
    l1, l2, l3 = last[4]
    nums = re.findall(rb"-?\d+\.\d+", lines[l1]); assert len(nums) == 2
    line1 = lines[l1].replace(nums[0], b"%.1f" % a, 1); line1 = line1[:line1.rfind(nums[1])] + b"%.1f" % b + line1[line1.rfind(nums[1]) + len(nums[1]):]
    nl = loc["nr_line"]; n_old = len(loc["ranges"]); cnt_line = re.sub(rb"\d+", b"%d" % (n_old + 1), lines[nl], count=1)
    out = list(lines); out[nl] = cnt_line
    return out[:l3 + 1] + [line1, lines[l2], lines[l3]] + out[l3 + 1:]

# ---- PAR 130/006 ----
src6 = M + r"\polareas\130\PAR006.ASC"; L = load(src6); E6 = X.parse_par_full(X.read_lines(src6)); pc = len(E6); assert pc == 118 and max(e["entryIndex"] for e in E6) == pc
L = add_range_like_last(L, 115, A0, A1)
first = [i for i, l in enumerate(L) if l.strip()][0]; assert L[first].strip() == str(pc).encode(); L[first] = L[first].replace(str(pc).encode(), str(pc + 1).encode(), 1)
parno = pc + 1
L += [b" %d " % parno, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A0, A1), NAME.encode(), b"%d" % COL, b" 1 ", b"   %d  ,  0" % (1000 + polno)]
save(EXP + r"\PAR006_130_rome237_draft.ASC", L)
# ---- PAR 130/012 ----
src12 = M + r"\polareas\130\PAR012.ASC"; L12 = add_range_like_last(load(src12), 430, A0, A1); save(EXP + r"\PAR012_130_rome237_draft.ASC", L12)

# ---- transients rows ----
d1 = "rerun exp of consular army from Rome thru W Etruria to Pisa (common piece of the 3 Ligurian routes)"
d2 = "exp of consular army from Pisa into the Apennines against the Ligurians, to dot at 9.23E 44.63N (route 2 of 3)"
rows = "6141\t12/3/2026\trome0238_2\t%.1f\t%.1f\t%s\t130/12\t362\t430\t130/6\t83\t115\r\n" % (A0, A1, d1)
rows += "6142\t12/3/2026\trome0237_1\t%.1f\t%.1f\t%s\t130/6\t%d\t%d\r\n" % (A0, A1, d2, polno, parno)
open(EXP + r"\transients_rows_rome0237_1.tsv", "w", newline="").write(rows)
print("POL 130/006 #%d (%d pts), PAR 130/006 #%d" % (polno, len(ring), parno))

# ---- verification ----
print("\n== verification")
A = X.parse_cst_pol_full(X.read_lines(src)); B = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL006_130_rome237_draft.PRN")); d = open(EXP + r"\POL006_130_rome237_draft.PRN", "rb").read()
print("POL006: %d -> %d | old unchanged %s | new %s | bareLF %d last byte %d" % (len(A), len(B), all(A[k] == B[k] for k in A), [(k, B[k]["dateRanges"], len(B[k]["points"])) for k in B if k not in A], d.count(b"\n") - d.count(b"\r\n"), d[-1]))
for nm, p0, p1, ents in (("PAR 130/006", src6, EXP + r"\PAR006_130_rome237_draft.ASC", (115, 119)), ("PAR 130/012", src12, EXP + r"\PAR012_130_rome237_draft.ASC", (430,))):
    Ea = X.parse_par_full(X.read_lines(p0)); Eb = X.parse_par_full(X.read_lines(p1)); d2_ = open(p1, "rb").read()
    ch = [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b]
    print("%s: entries %d -> %d | changed existing %s | bareLF %d last byte %d" % (nm, len(Ea), len(Eb), ch, d2_.count(b"\n") - d2_.count(b"\r\n"), d2_[-1]))
    for e in Eb:
        if e["entryIndex"] in ents: print("    #%d refs %s last ranges %s" % (e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"][-2:]]))
import difflib
for nm, p0, p1 in (("PAR006", src6, EXP + r"\PAR006_130_rome237_draft.ASC"), ("PAR012", src12, EXP + r"\PAR012_130_rome237_draft.ASC")):
    a = open(p0, "rb").read().decode("latin-1").split("\r\n"); b = open(p1, "rb").read().decode("latin-1").split("\r\n")
    print("diff", nm, [x for x in difflib.unified_diff(a, b, lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))])
