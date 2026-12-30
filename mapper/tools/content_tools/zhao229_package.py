"""-229 Qin's three columns into Zhao and Li Mu's defence (armies only).  Package zhao229."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
shapes = pickle.load(open(os.path.join(HERE, "zhao229.pkl"), "rb"))
QIN, ZHAO = ("Qin - Army", 3), ("Zhao - Army", 1)
ARMIES = [("Wang Jian", "qin0229_1", -229.6, -229.0) + QIN, ("Yang Duanhe", "qin0229_2", -229.6, -229.0) + QIN,
          ("Qiang Hui", "qin0229_3", -229.6, -229.0) + QIN, ("Li Mu", "zhao0229_1", -229.5, -229.1) + ZHAO]
files, digin, made = [], [], {}
for tile, win in (("110", box(110, 35, 115, 40)), ("115", box(115, 35, 120, 40))):
    pieces = []
    for k, fn, a, b, nm, col in ARMIES:
        g = Polygon(shapes[k]).intersection(win)
        if g.is_empty: continue
        assert g.geom_type == "Polygon", (k, tile, g.geom_type)
        split = Polygon(shapes[k]).bounds[0] < 115 < Polygon(shapes[k]).bounds[2]
        pieces.append((k, fn + (("a" if tile == "110" else "b") if split else ""), a, b, nm, col, g))
    sp = M + r"\pols\125\POL%s.PRN" % tile; sq = M + r"\polareas\125\PAR%s.ASC" % tile
    raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
    body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0].split()[0]); assert n == max(Pa) == len(Pa), (n, len(Pa))
    lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea); assert not tail.strip(b"\x1a\r\n "), ("parked lines after PAR count", tail[:80])
    for i, (k, fn, a, b, nm, col, g) in enumerate(pieces):
        ring = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
        ring = [q for j, q in enumerate(ring) if q != ring[j-1]]; assert Polygon(ring).is_valid
        new = n + i + 1
        body[0] = body[0].replace(b"%d" % (new - 1), b"%d" % new, 1)
        body += [b" 1             %d " % new, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
        i0 = next(j for j, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % (c + i), b"%d" % (c + i + 1), 1)
        lines += [b" %d " % (c + i + 1), b"   1", b" 1 ", ("%.1f   ,   %.1f" % (a, b)).encode(), nm.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + new)]
        made.setdefault(k, []).append((tile, new, c + i + 1))
        dg = EXP + "\\" + fn + ".txt"; open(dg, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring)); digin.append((dg, M + r"\digin files\%s.txt" % fn, "digin backup"))
    dp = EXP + r"\POL%s_125_zhao229_draft.PRN" % tile; open(dp, "wb").write(b"\r\n".join(body) + end)
    dq = EXP + r"\PAR%s_125_zhao229_draft.ASC" % tile; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == n + len(pieces) and all(Pa[k] == Pb[k] for k in Pa)
    Eb = X.parse_par_full(X.read_lines(dq)); assert len(Eb) == c + len(pieces) and Eb[:c] == Ea
    for e in Eb[c:]: print(tile, e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]])
    files += [(dp, sp, "125/%s: %d new army shapes" % (tile, len(pieces))), (dq, sq, "125/%s: %d new army entries" % (tile, len(pieces)))]
print(made)
pickle.dump(made, open(os.path.join(HERE, "zhao229_made.pkl"), "wb"))
package("zhao229", files + digin)
