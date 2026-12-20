r"""-232 K13170 Agron/Illyrian lembi raid drafts: POL/PAR for 130/018, 125/015, 125/020 + digin + transients/actions rows.  Reads canonical, writes only exports/*agron232*."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import *
from par_pol_range_edit import load, save
M = r"C:\My stuff\mapper"
rings = pickle.load(open(HERE + r"\agron232_rings.pkl", "rb"))
NAVY, NCOL, W = "Illyrian Kingdom - Naval expedition", 12, (-232.6, -232.4)
T0, A0, DATE = 6189, 13169, "12/20/2026"
par = lambda la, lo: M + r"\polareas\%s\PAR%s.ASC" % (la, lo)
def add_pol(la, lo, ring, out):
    src = M + r"\pols\%s\POL%s.PRN" % (la, lo); raw = open(src, "rb").read()
    A = X.parse_cst_pol_full(X.read_lines(src)); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
    body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); cnt = int(body[0]); assert cnt == len(A) == max(A), (cnt, len(A), max(A))
    cnt += 1
    body += [b" 1             %d " % cnt, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    body[0] = body[0].replace(str(len(A)).encode(), str(cnt).encode(), 1)
    open(EXP + "\\" + out, "wb").write(b"\r\n".join(body) + end)
    B = X.parse_cst_pol_full(X.read_lines(EXP + "\\" + out)); d_ = open(EXP + "\\" + out, "rb").read()
    pts = B[cnt]["points"]
    print("POL %s/%s %d -> %d | old unchanged %s | new #%d %d pts match %s | range %s | bareLF %d | ends ctrl-Z %s (src %s)" % (la, lo, len(A), len(B), all(A[k] == B[k] for k in A), cnt, len(pts), [tuple(round(v, 4) for v in p) for p in pts] == [tuple(p) for p in ring], B[cnt]["dateRanges"], d_.count(b"\n") - d_.count(b"\r\n"), d_.endswith(b"\x1a"), raw.endswith(b"\x1a")))
    return cnt
def add_entry(la, lo, polno, out):
    src = par(la, lo); lines = load(src); E = X.parse_par_full(X.read_lines(src)); pc = len(E); assert max(e["entryIndex"] for e in E) == pc
    first = [i for i, l in enumerate(lines) if l.strip()][0]; assert lines[first].strip() == str(pc).encode()
    lines = list(lines); lines[first] = lines[first].replace(str(pc).encode(), str(pc + 1).encode(), 1); pc += 1
    lines += [b" %d " % pc, b"   1", b" 1 ", b"%.1f   ,   %.1f" % W, NAVY.encode(), b"%d" % NCOL, b" 1 ", b"   %d  ,  0" % (1000 + polno)]
    save(EXP + "\\" + out, lines)
    Eb = X.parse_par_full(X.read_lines(EXP + "\\" + out)); d_ = open(EXP + "\\" + out, "rb").read(); e = Eb[-1]
    print("PAR %s/%s %d -> %d | changed existing %s | new #%d refs %s ranges %s | bareLF %d | ends ctrl-Z %s (src %s)" % (la, lo, len(E), len(Eb), [a["entryIndex"] for a, b in zip(E, Eb) if a != b], e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]], d_.count(b"\n") - d_.count(b"\r\n"), d_.endswith(b"\x1a"), open(src, "rb").read().endswith(b"\x1a")))
    return pc
ids = {}
for nm, la, lo in (("illyria0232_1a", "130", "018"), ("illyria0232_1b", "125", "015"), ("illyria0232_1c", "125", "020")):
    tl, ring = rings[nm]; assert tl == "%s/%s" % (la, lo)
    p = add_pol(la, lo, ring, "POL%s_%s_agron232_draft.PRN" % (lo, la)); a = add_entry(la, lo, p, "PAR%s_%s_agron232_draft.ASC" % (lo, la)); ids[nm] = (la, lo, p, a)
    open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))
fn = "illyria0232_1a&b&c"
desc = "naval exp of Illyrian lembi (Agron) from Rhizon (guess) down the Ionian coast landing to raid the coasts of Elis (Katakolo to Pyrgos) and Messenia (Pylos) (guess route)"
cells = []
for nm in ("illyria0232_1a", "illyria0232_1b", "illyria0232_1c"):
    la, lo, p, a = ids[nm]; cells += ["%s/%d" % (la, int(lo)), str(p), str(a)]
open(EXP + r"\transients_rows_agron232.tsv", "w", newline="").write("\t".join([str(T0), DATE, fn, str(W[0]), str(W[1]), desc] + cells) + "\r\n")
open(EXP + r"\actions_rows_agron232.tsv", "w", newline="", encoding="utf-8").write("\t".join([str(A0), DATE, str(W[0]), fn, desc, str(W[1])] + [c for c in cells[0::3]]) + "\r\n")
print(ids)
