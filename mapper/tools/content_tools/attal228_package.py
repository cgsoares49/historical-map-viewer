"""-228 Harpasus campaign: Attalus, Hierax's march and retreat, Hierax massed at Hyde.  Package attal228."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
S = pickle.load(open(os.path.join(HERE, "attal228.pkl"), "rb"))
AT = ("Pergamon - Army of Attalus", 2); HX = ("Kingdom of Antiochus Hierax - Army of Antiochus Hierax", 6)
EVENTS = [("attalus", "pergamon0228_1", -228.7, -228.4) + AT, ("hierax", "hierax0228_1", -228.6, -228.5) + HX,
          ("retreat", "hierax0228_2", -228.5, -228.4) + HX, ("massed", "hierax0228_3", -228.4, -227.5) + HX]
WIN = {"025": box(20, 30, 30, 45), "030": box(30, 30, 35, 45), "035": box(35, 30, 40, 45)}
PIECES = []
for key, fn, a, b, nm, col in EVENTS:
    g = Polygon(S[key]); cut = [(t, g.intersection(w)) for t, w in WIN.items()]; cut = [(t, c) for t, c in cut if c.area > 1e-6]
    for j, (t, c) in enumerate(cut):
        assert c.geom_type == "Polygon", (key, t, c.geom_type)
        PIECES.append((t, key, fn + ("abc"[j] if len(cut) > 1 else ""), a, b, nm, col, c))
files, digin = [], []
for t in ("025", "030", "035"):
    mine = [p for p in PIECES if p[0] == t]
    sp = M + r"\pols\125\POL%s.PRN" % t; sq = M + r"\polareas\125\PAR%s.ASC" % t
    Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = max(Pa)
    raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
    body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); assert int(body[0].split()[-1]) == n == len(Pa)
    body[0] = body[0].replace(b"%d" % n, b"%d" % (n + len(mine)), 1)
    lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
    i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + len(mine)), 1)
    for j, (_, key, fn, a, b, nm, col, g) in enumerate(mine):
        r = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
        r = [q for i, q in enumerate(r) if q != r[i-1]]; assert Polygon(r).is_valid
        body += [b" 1             %d " % (n + 1 + j), b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(r)] + [("%.4f , %.4f" % q).encode() for q in r]
        lines += [b" %d " % (c + 1 + j), b"   1", b" 1 ", ("%.1f   ,   %.1f" % (a, b)).encode(), nm.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + n + 1 + j)]
        dg = EXP + "\\" + fn + ".txt"; open(dg, "w", newline="").write("%d\r\n" % len(r) + "".join("%.4f , %.4f\r\n" % q for q in r))
        digin.append((dg, M + r"\digin files\%s.txt" % fn, "digin backup")); print(fn, "125/" + t, "POL", n + 1 + j, "PAR", c + 1 + j, a, b)
    dp = EXP + r"\POL%s_125_attal228_draft.PRN" % t; open(dp, "wb").write(b"\r\n".join(body) + end)
    dq = EXP + r"\PAR%s_125_attal228_draft.ASC" % t; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == n + len(mine) and all(Pa[k] == Pb[k] for k in Pa)
    Eb = X.parse_par_full(X.read_lines(dq)); assert len(Eb) == c + len(mine) and Eb[:c] == Ea
    files += [(dp, sp, "125/%s: %d new army shapes" % (t, len(mine))), (dq, sq, "125/%s: %d new army entries" % (t, len(mine)))]
package("attal228", files + digin)
