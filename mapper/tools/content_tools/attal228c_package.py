"""-228: Hierax's retreat rerouted south of the lakes, massed circle moved with its end (POL 125/025 685, 030 385, 035 551-552).  Package attal228c."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
S = {k: Polygon(v) for k, v in pickle.load(open(os.path.join(HERE, "attal228.pkl"), "rb")).items()}
JOBS = {"025": [(685, "hierax0228_2a", S["retreat"].intersection(box(20, 30, 30, 45)))],
        "030": [(385, "hierax0228_2b", S["retreat"].intersection(box(30, 30, 35, 45)))],
        "035": [(551, "hierax0228_2c", S["retreat"].intersection(box(35, 30, 40, 45))), (552, "hierax0228_3", S["massed"])]}
files, digin = [], []
for t, jobs in JOBS.items():
    sp = M + r"\pols\125\POL%s.PRN" % t; Pa = X.parse_cst_pol_full(X.read_lines(sp))
    raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
    body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n")
    for pol, fn, g in jobs:
        assert g.geom_type == "Polygon" and g.area > 1e-5, (fn, g.geom_type)
        r = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
        r = [q for i, q in enumerate(r) if q != r[i-1]]; assert Polygon(r).is_valid
        h = max(i for i, l in enumerate(body) if l.split() == [b"1", b"%d" % pol]); assert body[h+2].split()[0] == b"-9999.0"
        body = body[:h+3] + [b"%d" % len(r)] + [("%.4f , %.4f" % q).encode() for q in r] + body[h+4+int(body[h+3]):]
        dg = EXP + "\\" + fn + ".txt"; open(dg, "w", newline="").write("%d\r\n" % len(r) + "".join("%.4f , %.4f\r\n" % q for q in r))
        digin.append((dg, M + r"\digin files\%s.txt" % fn, "digin backup"))
    dp = EXP + r"\POL%s_125_attal228c_draft.PRN" % t; open(dp, "wb").write(b"\r\n".join(body) + end)
    Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pa) == len(Pb) and sorted(k for k in Pa if Pa[k] != Pb[k]) == [j[0] for j in jobs]
    files.append((dp, sp, "125/%s: POL %s rerouted" % (t, [j[0] for j in jobs])))
package("attal228c", files + digin)
