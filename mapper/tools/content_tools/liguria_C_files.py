r"""Liguria route 3 (-235) draft files from liguria_C_ring.pkl (liguria_C_build.py). Never writes C:\My stuff\mapper.
New POL + PAR in 130/006; the common Rome->Pisa piece (130/006 #115, 130/012 #430) gets one more date range; digin + TSV rows."""
import sys, os, pickle, difflib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_par, par_set_ranges
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
A0, A1 = -235.6, -235.4; NAME = "Roman Republic - Consular army"; COL = 15
ring = pickle.load(open(os.path.join(HERE, "liguria_C_ring.pkl"), "rb"))["ring"]
open(EXP + r"\rome0235_1.txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))

src = M + r"\pols\130\POL006.PRN"; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; A = X.parse_cst_pol_full(X.read_lines(src)); cnt = int(body[0]); assert cnt == len(A) == max(A), (cnt, len(A), max(A))
body[0] = body[0].replace(str(cnt).encode(), str(cnt + 1).encode(), 1); polno = cnt + 1
new = [b" 1             %d " % polno, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
pol_out = EXP + r"\POL006_130_rome235_draft.PRN"
open(pol_out, "wb").write(b"\r\n".join(body + new) + b"\r\n\x1a")

def rerun(lines, entry):
    old = [r[:4] for r in locate_par(lines)[entry]["ranges"]]
    assert any(r[2] == NAME and r[3] == COL for r in old) and not any(r[0] < A1 and A0 < r[1] for r in old), (entry, old)
    return par_set_ranges(lines, entry, sorted(old + [(A0, A1, NAME, COL)]))

src6 = M + r"\polareas\130\PAR006.ASC"; L = rerun(load(src6), 115)
E6 = X.parse_par_full(X.read_lines(src6)); pc = len(E6); assert max(e["entryIndex"] for e in E6) == pc
first = [i for i, l in enumerate(L) if l.strip()][0]; assert L[first].strip() == str(pc).encode(); L[first] = L[first].replace(str(pc).encode(), str(pc + 1).encode(), 1)
parno = pc + 1
L += [b" %d " % parno, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A0, A1), NAME.encode(), b"%d" % COL, b" 1 ", b"   %d  ,  0" % (1000 + polno)]
out6 = EXP + r"\PAR006_130_rome235_draft.ASC"; save(out6, L)
src12 = M + r"\polareas\130\PAR012.ASC"; out12 = EXP + r"\PAR012_130_rome235_draft.ASC"; save(out12, rerun(load(src12), 430))

desc = "exp of consular army from Rome thru W Etruria thru Pisa and (guess) Genua into the western Ligurian hills (route 3 of 3)"
f = "rome0238_2 & rome0235_1"
open(EXP + r"\transients_rows_rome0235.tsv", "w", newline="").write("\t".join(map(str, [6156, "12/13/2026", f, A0, A1, desc, "130/12", 362, 430, "130/6", 83, 115, "130/6", polno, parno])) + "\r\n")
open(EXP + r"\actions_rows_rome0235.tsv", "w", newline="").write("\t".join(map(str, [13120, "12/13/2026", A0, f, desc, A1, "130/12", "130/6"])) + "\r\n")

print("POL 130/006 #%d (%d pts), PAR 130/006 #%d" % (polno, len(ring), parno))
B = X.parse_cst_pol_full(X.read_lines(pol_out)); d = open(pol_out, "rb").read()
print("POL006 %d -> %d | old unchanged %s | bareLF %d, ends ctrl-Z %s" % (len(A), len(B), all(A[k] == B[k] for k in A), d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
for nm, p0, p1, ents in (("PAR006", src6, out6, (115, parno)), ("PAR012", src12, out12, (430,))):
    Ea, Eb = X.parse_par_full(X.read_lines(p0)), X.parse_par_full(X.read_lines(p1)); d = open(p1, "rb").read()
    print("%s %d -> %d | changed existing %s | bareLF %d, ends ctrl-Z %s" % (nm, len(Ea), len(Eb), [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b], d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
    for e in Eb:
        if e["entryIndex"] in ents: print("    #%d refs %s last ranges %s" % (e["entryIndex"], e["polyRefs"], [(r["from"], r["to"]) for r in e["dateRanges"][-3:]]))
    a = open(p0, "rb").read().decode("latin-1").split("\r\n"); b = d.decode("latin-1").split("\r\n")
    print("   diff", [x for x in difflib.unified_diff(a, b, lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))])
