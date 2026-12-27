r"""-229 siege of Helike: user's siege digin (Hamilcar, then Hasdrubal), Oretani relief march, Hamilcar's rout, battle symbol.  Drafts + copy_helike229.ps1."""
import sys, os, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon
from event_package import package, EXP
M = r"C:\My stuff\mapper"
dg = open(M + r"\digin files\carthage0229_1.txt").read().split("\n")
siege = [tuple(float(v) for v in l.split(",")) for l in dg[1:] if "," in l]; assert len(siege) == 39 and Polygon(siege).is_valid
sh = pickle.load(open(EXP + r"\helike229_shapes.pkl", "rb"))
rnd = lambda r: [q for i, q in enumerate(r) if i == 0 or q != r[i-1]]
ore = rnd([(round(a, 4), round(b, 4)) for a, b in sh["oretani"]]); rout = rnd([(round(a, 4), round(b, 4)) for a, b in sh["flee"]])
HB = "Carthage - Army of Hamilcar Barca"
items = [("siege", siege, [(-229.3, -229.1, HB, 64), (-229.1, -229.0, "Carthage - Army of Hasdrubal", 60)]),
         ("oretani", ore, [(-229.2, -229.0, "Iberians - Army of the Oretani", 1)]),
         ("rout", rout, [(-229.1, -229.0, HB, 64)])]
for _, r, _r in items: assert Polygon(r).is_valid
# POL
sp = M + r"\pols\125\POL355.PRN"; raw = open(sp, "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; Pa = X.parse_cst_pol_full(X.read_lines(sp)); cnt = int(body[0]); assert cnt == max(Pa) == len(Pa)
body[0] = body[0].replace(b"%d" % cnt, b"%d" % (cnt + 3), 1); pols = []
for k, (_, ring, _r) in enumerate(items):
    pol = cnt + 1 + k; pols.append(pol)
    body += [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
dp = EXP + r"\POL355_125_helike229_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
# PAR (appended at the physical end; later = drawn on top)
sq = M + r"\polareas\125\PAR355.ASC"; raw = open(sq, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
lines = (raw[:-1] if tail else raw).split(b"\r\n")
while not lines[-1].strip(): lines.pop()
Ea = X.parse_par_full(X.read_lines(sq)); assert int(X.read_lines(sq)[0]) == len(Ea); lab = max(e["entryIndex"] for e in Ea) + 1
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % len(Ea), b"%d" % (len(Ea) + 3), 1); labs = []
for k, (_, _ring, ranges) in enumerate(items):
    labs.append(lab + k); lines += [b" %d " % (lab + k), b"   1", b" %d " % len(ranges)]
    for a, b, name, col in ranges: lines += [b"%.1f   ,   %.1f" % (a, b), name.encode(), b"%d" % col]
    lines += [b" 1 ", b"   %d  ,  0" % (1000 + pols[k])]
dq = EXP + r"\PAR355_125_helike229_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); Pb = X.parse_cst_pol_full(X.read_lines(dp))
assert len(Pb) == len(Pa) + 3 and all(Pa[k] == Pb[k] for k in Pa) and Eb[:len(Ea)] == Ea and len(Eb) == len(Ea) + 3
for e, p in zip(Eb[-3:], pols): assert e["polyRefs"][0][0] == 1000 + p and Pb[p]
# battle symbol
sc = M + r"\cities\125\CIT355.TXT"; raw = open(sc, "rb").read(); assert raw.endswith(b"\r\n\x1a")
c = raw[:-1].split(b"\r\n")[:-1]; n = int(c[0]); assert n == 14
c[0] = c[0].replace(b"%d" % n, b"%d" % (n + 1), 1)
c += [b" %d" % (n + 1), b"1", b"-229.1  ,  -209.1", b"Helike (battle)", b"1047", b" -1", b"  7 ", b"1", b"-0.7350\t38.0950"]
dc = EXP + r"\CIT355_helike229_draft.TXT"; open(dc, "wb").write(b"\r\n".join(c) + b"\r\n\x1a")
files = [(dp, sp, "125/355: NEW POL %d siege (your digin), %d Oretani march, %d rout" % tuple(pols)),
         (dq, sq, "125/355: NEW #%d siege (Hamilcar -229.3..-229.1, then Hasdrubal -229.1..-229.0), #%d Oretani -229.2..-229.0, #%d rout -229.1..-229.0" % tuple(labs)),
         (dc, sc, "CIT355: NEW entry 15 'Helike (battle)' -229.1..-209.1")]
for name, ring, f in (("oretani0229_1", ore, "Oretani march"), ("carthage0229_2", rout, "Hamilcar rout")):
    p = EXP + "\\" + name + ".txt"; open(p, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
    files.append((p, M + r"\digin files\%s.txt" % name, "digin backup: " + f))
package("helike229", files, notes=["Claude writes the workbook rows after 'check files'; open cities.xlsx too (transients, actions, admins, cities, cards)."])
print("pols", pols, "par", labs, [len(r) for _, r, _x in items])
