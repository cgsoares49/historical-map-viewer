r"""-229 battle off Paxos: POL/PAR for the two allied fleets and the Illyrians (split at lon 20), battle symbol, digins.  Package paxos229."""
import sys, os, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
D = pickle.load(open(EXP + r"\paxos229.pkl", "rb")); R = {k: [tuple(p) for p in v] for k, v in D["rings"].items()}
def piece(ring, bx):
    g = Polygon(ring).intersection(bx); assert g.geom_type == "Polygon", g.geom_type
    r = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
    return [q for i, q in enumerate(r) if q != r[i-1]]
ia, ib = piece(R["Illyrian"], box(15, 35, 20, 40)), piece(R["Illyrian"], box(20, 35, 25, 40))
chord = lambda r: sorted(q for q in r if q[0] == 20.0); assert chord(ia) == chord(ib) and len(chord(ia)) == 2, (chord(ia), chord(ib))
assert min(q[0] for k in ("Achaean", "Acarnanian") for q in R[k]) > 20
AL, IL = (-229.6, -229.4), (-229.5, -229.3)
tiles = {"020": [("achaea0229_1", R["Achaean"], AL, "Achaean League - Naval expedition", 23),
                 ("acarnania0229_1", R["Acarnanian"], AL, "Acarnania - Naval expedition", 1),
                 ("illyria0229_3b", ib, IL, "Illyrian Kingdom - Naval expedition", 12)],
         "015": [("illyria0229_3a", ia, IL, "Illyrian Kingdom - Naval expedition", 12)]}
files = []
for lon, items in tiles.items():
    for nm, ring, *_ in items: assert Polygon(ring).is_valid, nm
    sp = M + r"\pols\125\POL%s.PRN" % lon; raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
    body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); cnt = int(body[0]); assert cnt == max(Pa) == len(Pa)
    body[0] = body[0].replace(b"%d" % cnt, b"%d" % (cnt + len(items)), 1); pols = []
    for k, (nm, ring, *_) in enumerate(items):
        pols.append(cnt + 1 + k)
        body += [b" 1             %d " % pols[-1], b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    dp = EXP + r"\POL%s_125_paxos229_draft.PRN" % lon; open(dp, "wb").write(b"\r\n".join(body) + end)
    sq = M + r"\polareas\125\PAR%s.ASC" % lon; raw = open(sq, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
    lines = (raw[:-1] if tail else raw).split(b"\r\n")
    while not lines[-1].strip(): lines.pop()
    Ea = X.parse_par_full(X.read_lines(sq)); assert int(X.read_lines(sq)[0]) == len(Ea) == max(e["entryIndex"] for e in Ea)
    i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % len(Ea), b"%d" % (len(Ea) + len(items)), 1); labs = []
    for k, (nm, ring, (a, b), name, col) in enumerate(items):
        labs.append(len(Ea) + 1 + k); lines += [b" %d " % labs[-1], b"   1", b" 1 ", b"%.1f   ,   %.1f" % (a, b), name.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + pols[k])]
    dq = EXP + r"\PAR%s_125_paxos229_draft.ASC" % lon; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); Pb = X.parse_cst_pol_full(X.read_lines(dp)); n = len(items)
    assert Eb[:len(Ea)] == Ea and len(Eb) == len(Ea) + n and len(Pb) == len(Pa) + n and all(Pa[k] == Pb[k] for k in Pa)
    for e, p, (nm, ring, *_) in zip(Eb[-n:], pols, items): assert e["polyRefs"][0][0] == 1000 + p and len(Pb[p]["points"]) == len(ring)
    files += [(dp, sp, "125/%s: NEW POL %s" % (lon, pols)), (dq, sq, "125/%s: NEW PAR %s (%s)" % (lon, labs, ", ".join(i[0] for i in items)))]
    for (nm, ring, *_), p, l in zip(items, pols, labs):
        f = EXP + "\\" + nm + ".txt"; open(f, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
        files.append((f, M + r"\digin files\%s.txt" % nm, "digin backup")); print(nm, "125/%s POL %d PAR %d pts %d" % (lon, p, l, len(ring)))
sc = M + r"\cities\125\CIT020.TXT"; raw = open(sc, "rb").read(); assert raw.endswith(b"\r\n\x1a")
c = raw[:-1].split(b"\r\n")[:-1]; n = int(c[0]); c[0] = c[0].replace(b"%d" % n, b"%d" % (n + 1), 1)
last = c[-9:]; assert last[0].split() == [b"%d" % n] and last[3] == b"Phoenice (battle)", last
new = list(last); new[0] = last[0].replace(b"%d" % n, b"%d" % (n + 1)); new[2] = b"  -229.5  ,    -209.5"; new[3] = b"Paxos (battle)"; new[4] = b"1048"; new[8] = b"20.1400\t39.3150"
dc = EXP + r"\CIT020_paxos229_draft.TXT"; open(dc, "wb").write(b"\r\n".join(c + new) + b"\r\n\x1a")
files.append((dc, sc, "CIT020: NEW entry %d 'Paxos (battle)' -229.5..-209.5" % (n + 1))); print("CIT", new)
package("paxos229", files, notes=["Claude writes the workbook rows after 'check files' (open cities.xlsx too)."])
