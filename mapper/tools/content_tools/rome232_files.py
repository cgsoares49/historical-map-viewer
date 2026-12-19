r"""-232 Rome/Sardinia/Corsica drafts: 3 new shapes (5 pieces) + date-range reruns.  Reads canonical, writes only to exports/*rome232*."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rome232_layers import *
from par_pol_range_edit import load, save, locate_par, par_set_ranges
M = r"C:\My stuff\mapper"
rings = pickle.load(open(HERE + r"\rome232_rings.pkl", "rb"))
NAVY, NCOL, ARMY, ACOL = "Roman Republic - Consular naval expedition", 56, "Roman Republic - Consular army", 15
W_OUT, W_ARMY_IN, W_MARCH, W_OLB, W_HOME = (-232.8, -232.5), (-232.7, -232.5), (-232.5, -232.3), (-232.3, -232.2), (-232.2, -232.1)
par = lambda la, lo: M + r"\polareas\%s\PAR%s.ASC" % (la, lo)
def add_pols(la, lo, rs, out):
    src = M + r"\pols\%s\POL%s.PRN" % (la, lo); raw = open(src, "rb").read()
    A = X.parse_cst_pol_full(X.read_lines(src)); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
    body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); cnt = int(body[0]); assert cnt == len(A) == max(A), (cnt, len(A), max(A))
    ids = []
    for ring in rs:
        cnt += 1; ids.append(cnt)
        body += [b" 1             %d " % cnt, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    body[0] = body[0].replace(str(len(A)).encode(), str(cnt).encode(), 1)
    open(EXP + "\\" + out, "wb").write(b"\r\n".join(body) + end)
    B = X.parse_cst_pol_full(X.read_lines(EXP + "\\" + out)); d_ = open(EXP + "\\" + out, "rb").read()
    print("POL %s/%s %d -> %d | old unchanged %s | new %s | bareLF %d" % (la, lo, len(A), len(B), all(A[k] == B[k] for k in A), ids, d_.count(b"\n") - d_.count(b"\r\n")))
    return ids
def add_range(lines, entry, w, name, col):
    old = [r[:4] for r in locate_par(lines)[entry]["ranges"]]
    assert not any(r[0] < w[1] and w[0] < r[1] for r in old), (entry, old, w)
    return par_set_ranges(lines, entry, sorted(old + [(w[0], w[1], name, col)]))
def add_entries(lines, src, items):
    E = X.parse_par_full(X.read_lines(src)); pc = len(E); assert max(e["entryIndex"] for e in E) == pc
    first = [i for i, l in enumerate(lines) if l.strip()][0]; assert lines[first].strip() == str(pc).encode()
    lines = list(lines); lines[first] = lines[first].replace(str(pc).encode(), str(pc + len(items)).encode(), 1); ids = []
    for polno, w, name, col in items:
        pc += 1; ids.append(pc)
        lines += [b" %d " % pc, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (w[0], w[1]), name.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + polno)]
    return lines, ids
def check(src, out, show):
    p = EXP + "\\" + out; Ea, Eb = X.parse_par_full(X.read_lines(src)), X.parse_par_full(X.read_lines(p)); d_ = open(p, "rb").read()
    print("%s %d -> %d | changed existing %s | bareLF %d, ends ctrl-Z %s (src %s)" % (out, len(Ea), len(Eb), [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b], d_.count(b"\n") - d_.count(b"\r\n"), d_.endswith(b"\x1a"), open(src, "rb").read().endswith(b"\x1a")))
    for e in Eb:
        if e["entryIndex"] in show: print("    #%d refs %s last %s" % (e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["colorIndex"]) for r in e["dateRanges"][-2:]]))
# ---------------- 125/005: army march south piece (POL/PAR new), reruns on #32 (out + to-Olbia) and #76
p005 = add_pols("125", "005", [rings["rome0232_1a"][1]], "POL005_125_rome232_draft.PRN")
L = load(par("125", "005")); L = add_range(L, 32, W_OUT, NAVY, NCOL); L = add_range(L, 32, W_MARCH, NAVY, NCOL); L = add_range(L, 76, W_ARMY_IN, ARMY, ACOL)
L, a005 = add_entries(L, par("125", "005"), [(p005[0], W_MARCH, ARMY, ACOL)]); save(EXP + r"\PAR005_125_rome232_draft.ASC", L); check(par("125", "005"), "PAR005_125_rome232_draft.ASC", (32, 76, a005[0]))
# ---------------- 130/006: army march north piece, fleet to Olbia, Aleria>12E; reruns #126 (out) and #109 (Olbia>Aleria)
p006 = add_pols("130", "006", [rings["rome0232_1b"][1], rings["rome0232_2"][1], rings["rome0232_3a"][1]], "POL006_130_rome232_draft.PRN")
L = load(par("130", "006")); L = add_range(L, 126, W_OUT, NAVY, NCOL); L = add_range(L, 109, W_OLB, NAVY, NCOL)
L, a006 = add_entries(L, par("130", "006"), [(p006[0], W_MARCH, ARMY, ACOL), (p006[1], W_MARCH, NAVY, NCOL), (p006[2], W_HOME, NAVY, NCOL)])
save(EXP + r"\PAR006_130_rome232_draft.ASC", L); check(par("130", "006"), "PAR006_130_rome232_draft.ASC", (126, 109) + tuple(a006))
# ---------------- 130/012: 12E>Ostia piece; rerun #863 (out)
p012 = add_pols("130", "012", [rings["rome0232_3b"][1]], "POL012_130_rome232_draft.PRN")
L = load(par("130", "012")); L = add_range(L, 863, W_OUT, NAVY, NCOL); L, a012 = add_entries(L, par("130", "012"), [(p012[0], W_HOME, NAVY, NCOL)])
save(EXP + r"\PAR012_130_rome232_draft.ASC", L); check(par("130", "012"), "PAR012_130_rome232_draft.ASC", (863, a012[0]))
# ---------------- digin backups
for nm in ("rome0232_1a", "rome0232_1b", "rome0232_2", "rome0232_3a", "rome0232_3b"):
    r = rings[nm][1]; open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(r) + "".join("%.4f , %.4f\n" % q for q in r))
# ---------------- transients + actions rows
D = "12/19/2026"; T0, A0 = 6181, 13160
f1, f2, f3, f4, f5, f6 = "revolt0238_1a&b & rome0235_2 & carthage0537", "rome0235_3", "rome0232_1a&b", "rome0232_2 & carthage0537", "rome0259_3", "rome0232_3a&b"
d1 = "rerun naval exp of the consuls (M. Aemilius Lepidus and M. Publicius Malleolus) from (guess) Ostia to Caralis"
d2 = "rerun exp of consular army from Caralis into the native interior of Sardinia (guess)"
d3 = "ext exp of consular army from the interior (guess) north through Sardinia to Olbia"
d4 = "naval exp of the consuls from Caralis up the E coast of Sardinia to Olbia (guess), to re-embark the army"
d5 = "rerun naval exp of the consuls from Olbia to Aleria; they touch at Corsica, where the Corsicans take the Sardinian spoils"
d6 = "naval exp of the consuls from Aleria home to Ostia (guess)"
tr = [[T0,     D, f1, W_OUT[0], W_OUT[1], d1, "130/12", 865, 863, "130/6", 93, 126, "125/5", 11, 32],
      [T0 + 1, D, f2, W_ARMY_IN[0], W_ARMY_IN[1], d2, "125/5", 52, 76],
      [T0 + 2, D, f3, W_MARCH[0], W_MARCH[1], d3, "125/5", p005[0], a005[0], "130/6", p006[0], a006[0]],
      [T0 + 3, D, f4, W_MARCH[0], W_MARCH[1], d4, "125/5", 11, 32, "130/6", p006[1], a006[1]],
      [T0 + 4, D, f5, W_OLB[0], W_OLB[1], d5, "130/6", 74, 109],
      [T0 + 5, D, f6, W_HOME[0], W_HOME[1], d6, "130/6", p006[2], a006[2], "130/12", p012[0], a012[0]]]
open(EXP + r"\transients_rows_rome232.tsv", "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in tr))
K = ("(-232) Consuls: M. Aemilius Lepidus, M. Publicius Malleolus. Both consuls take the field against the renewed Sardinian rising and secure much plunder, "
     "but the Corsicans take it from them when they touch at Corsica (on the voyage home) (Zonaras 8.18, in Cassius Dio Bk 12, LacusCurtius 12/10/26).")
ac = [[A0 + i, D, r[3], r[2], r[5], r[4]] + [t for t in (r[6], r[9] if len(r) > 9 else None, r[12] if len(r) > 12 else None)] for i, r in enumerate(tr)]
rows = ["\t".join(str(x) if x is not None else "" for x in (a + [None] * (9 - len(a))) + ([K] if i == 0 else [])) for i, a in enumerate(ac)]
# action rows: A, date, start, file, desc, end, tile1, tile2, tile3, (tile4 col), K
rows = []
for i, r in enumerate(tr):
    tiles = [r[k] for k in (6, 9, 12) if len(r) > k]; tiles += [""] * (4 - len(tiles))
    rows.append("\t".join([str(A0 + i), D, str(r[3]), r[2], r[5], str(r[4])] + tiles + ([K] if i == 0 else [])))
open(EXP + r"\actions_rows_rome232.tsv", "w", newline="", encoding="utf-8").write("\r\n".join(rows) + "\r\n")
open(EXP + r"\k_cell_rome_232.txt", "w", newline="", encoding="utf-8").write(K)
print("POL ids", p005, p006, p012, "| PAR ids", a005, a006, a012)
