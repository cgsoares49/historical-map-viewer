"""East and south Dardanian borders from -229.7 rerouted on high ground to the Macedonia-Thrace-Odrysia junction.  Package dard279c."""
import os, sys, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, locate_pol, pol_set_ranges, par_insert_after
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from event_package import package, EXP
exec(open(os.path.join(HERE, "agron232_layers.py"), encoding="utf-8").read().split("def land_polys")[0])
M = r"C:\My stuff\mapper"; sp = M + r"\pols\130\POL018.PRN"; sq = M + r"\polareas\130\PAR018.ASC"
Pa = X.parse_cst_pol_full(X.read_lines(sp)); Ea = X.parse_par_full(X.read_lines(sq)); CST = TL[("130", "018")]["cst_by_index"]
ent = {e["entryIndex"]: e for e in Ea}
def area(i):
    r, _ = X.build_combined_ring(ent[i]["polyRefs"], CST, Pa); return X.ring_to_polygon(r, [0]).buffer(0)
G = {i: area(i) for i in (247, 248, 336, 337, 338)}
for i, pol in ((337, 382), (338, 383), (247, 384), (336, 385)): assert [r for r, _ in ent[i]["polyRefs"]] == [1000 + pol], (i, ent[i]["polyRefs"])
assert not any(r in (1382, 1383, 1384, 1385) for e in Ea if e["entryIndex"] not in (247, 336, 337, 338) for r, _ in e["polyRefs"])
LN = pickle.load(open(os.path.join(HERE, "horn_lines.pkl"), "rb"))
MEET = LN["M"][0]
mask_b = Polygon(LN["M"] + LN["D"][1:] + LN["Pw"][1:] + [(20.8, 41.53), (20.8, 42.8), (MEET[0], 42.8)]); assert mask_b.is_valid
mask_c = Polygon(LN["D"] + LN["Cw"][1:] + [(22.2072, 41.0), (22.6208, 41.0)] + LN["Ce"][::-1][:-1]); assert mask_c.is_valid
old = unary_union([G[i] for i in (247, 336, 337, 338)])
parts = lambda g: sorted([p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-9], key=lambda p: -p.area)
pB, pF, p248, pC = (parts(g) for g in (old.intersection(mask_b), G[248].intersection(mask_b), G[248].difference(mask_b), old.intersection(mask_c).difference(mask_b)))
rest = parts(old.difference(unary_union([mask_b, mask_c])))
for nm, p in (("B", pB), ("F", pF), ("248", p248), ("C", pC), ("rest", rest)): print(nm, [(round(q.area, 5), [round(v, 2) for v in q.bounds]) for q in p[:5]], len(p))
print("248 in mask_c %.6f" % G[248].intersection(mask_c).area)
assert all(q.area < 2e-4 for p in (pB, pF, p248, pC) for q in p[1:]) and all(q.area < 2e-4 for q in rest[2:])
east, west = sorted(rest[:2], key=lambda p: -p.centroid.x)
def ringpts(g):
    r = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
    r = [q for i, q in enumerate(r) if q != r[i-1]]; assert Polygon(r).is_valid and not g.interiors, "bad ring"; return r
R = {"B": ringpts(pB[0]), "C": ringpts(pC[0]), "E": ringpts(east), "W": ringpts(west), "F": ringpts(pF[0]), "M248": ringpts(p248[0])}
before = unary_union([old, G[248]]); after = unary_union([Polygon(r) for r in R.values()])
print("area before %.5f after %.5f mismatch %.5f" % (before.area, after.area, before.symmetric_difference(after).area))

raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n")
def set_points(pol, pts):
    global body
    at = locate_pol(body)[pol]["ranges"][-1][2] + 1; cnt = int(body[at])
    body = body[:at] + [b"%d" % len(pts)] + [("%.4f , %.4f" % q).encode() for q in pts] + body[at + 1 + cnt:]
for pol, k in ((382, "B"), (383, "C"), (384, "E"), (385, "W")): set_points(pol, R[k])
for pol, k, lit in ((388, "M", (-229.7, -1.0)), (389, "Pw", (-229.7, -1.0)), (390, "D", (-229.3, -1.0)), (391, "Cw", (-229.7, -229.3)), (392, "Ce", (-229.7, -229.3))):
    assert [(a, b) for a, b, _ in locate_pol(body)[pol]["ranges"]][-1] == lit, pol
    set_points(pol, LN[k])
body = pol_set_ranges(body, 387, [(-9998.0, -9997.0), (-229.7, -229.7)])     # now inside the kingdom; #297 draws it before -229.7
n = int(body[0]); assert n == len(Pa); num = n; newpol = {}
for k in ("F", "M248"):
    num += 1; newpol[k] = num
    body += [b" 1             %d " % num, b" 2 ", b" -9998.0  ,-9997.0", b"  -279.2  ,  -279.2", b"%d" % len(R[k])] + [("%.4f , %.4f" % q).encode() for q in R[k]]
body[0] = body[0].replace(b"%d" % n, b"%d" % num, 1)
dp = EXP + r"\POL018_130_dard279c_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); changed = sorted(k for k in Pa if Pa[k] != Pb[k])
assert len(Pb) == num and changed == [382, 383, 384, 385, 387, 388, 389, 390, 391, 392], changed

pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
lines, tail = read_par(sq); c = len(Ea); assert c == max(ent)
hist = [r[:4] for r in locate_par(lines)[248]["ranges"]]; k = [i for i, r in enumerate(hist) if r[0] < -229.7 and (r[1] == -1.0 or -229.7 < r[1])]; assert len(k) == 1
a, b, nm, col = hist[k[0]]; assert nm == "Kingdom of Macedonia", nm
hf = hist[:k[0]] + [(a, -229.7, nm, col), (-229.7, -1.0, "Kingdom of Dardania", 0)]; assert b == -1.0 and k[0] == len(hist) - 1, hist
loc = locate_par(lines)[248]; nref = len(ent[248]["polyRefs"]); at = loc["end"] - nref; assert int(float(lines[at].decode().strip())) == nref
lines = lines[:at] + [b" 1 ", b"   %d  ,  0" % (1000 + newpol["M248"])] + lines[loc["end"] + 1:]
lines = par_insert_after(lines, 248, c + 1, hf, [(1000 + newpol["F"], 0)])
dq = EXP + r"\PAR018_130_dard279c_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); B = {e["entryIndex"]: e for e in Eb}
assert len(Eb) == c + 1 and [i for i in ent if ent[i] != B[i]] == [248]
for i in (248, c + 1): print(i, [(r["from"], r["to"], r["name"]) for r in B[i]["dateRanges"][-3:]], B[i]["polyRefs"])
files = [(dp, sp, "130/018: POL 382-385, 387-392 reshaped, new %d-%d" % (n + 1, num)), (dq, sq, "130/018: PAR #248 new outline, new #%d" % (c + 1))]
for key, nmf in (("B", "dardan0229_1"), ("C", "dardan0229_2"), ("F", "dardan0229_3")):
    d = EXP + "\\" + nmf + ".txt"; open(d, "w", newline="").write("%d\r\n" % len(R[key]) + "".join("%.4f , %.4f\r\n" % q for q in R[key]))
    files.append((d, M + "\\digin files\\" + nmf + ".txt", "digin backup"))
package("dard279c", files)

# existing lit lines that would now run inside the kingdom
inside = unary_union([Polygon(R["B"]), Polygon(R["F"])]).buffer(2e-3).buffer(-0.015)
LP = locate_pol([l.encode("latin-1") for l in X.read_lines(dp)])
for t in (-229.5, -229.0):
    for p, v in LP.items():
        if any(f > -9000 and f != -9998.0 and f < t and (to == -1 or t <= to) for f, to, _ in v["ranges"]):
            L = LineString(Pb[p]["points"]).intersection(inside).length
            if L > 0.03: print("lit line inside kingdom at", t, "POL", p, round(L, 3))
