r"""-229.7..-229.5 siege of Corcyra from the user's digin illyria0229_2 (125/015): new POL + PAR drafts + package illy229d."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon
from par_pol_range_edit import load, save
from event_package import package, EXP
M = r"C:\My stuff\mapper"
L = open(M + r"\digin files\illyria0229_2.txt").read().split("\n")
ring = [tuple(float(v) for v in l.split(",")) for l in L[1:] if l.strip()]
assert len(ring) == int(L[0]) and Polygon(ring).is_valid
city = (19.92, 39.62)
from shapely.geometry import Point
print("points", len(ring), "bounds", Polygon(ring).bounds, "city inside shape", Polygon(ring).contains(Point(city)), "inside outer ring", Polygon(ring).convex_hull.contains(Point(city)))
src = M + r"\pols\125\POL015.PRN"; raw = open(src, "rb").read(); A = X.parse_cst_pol_full(X.read_lines(src))
end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"; body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); cnt = int(body[0]); assert cnt == len(A) == max(A)
cnt += 1; body += [b" 1             %d " % cnt, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
body[0] = body[0].replace(str(len(A)).encode(), str(cnt).encode(), 1)
pd = EXP + r"\POL015_125_illy229d_draft.PRN"; open(pd, "wb").write(b"\r\n".join(body) + end)
B = X.parse_cst_pol_full(X.read_lines(pd)); d = open(pd, "rb").read()
assert all(A[k] == B[k] for k in A) and len(B) == len(A) + 1 and len(B[cnt]["points"]) == len(ring) and d.count(b"\n") == d.count(b"\r\n")
sp = M + r"\polareas\125\PAR015.ASC"; lines = list(load(sp)); E = X.parse_par_full(X.read_lines(sp)); pc = len(E); assert max(e["entryIndex"] for e in E) == pc
first = [i for i, l in enumerate(lines) if l.strip()][0]; assert lines[first].strip() == str(pc).encode()
lines[first] = lines[first].replace(str(pc).encode(), str(pc + 1).encode(), 1); pc += 1
lines += [b" %d " % pc, b"   1", b" 1 ", b"-229.7   ,   -229.5", b"Illyrian Kingdom - Naval expedition", b"12", b" 1 ", b"   %d  ,  0" % (1000 + cnt)]
ad = EXP + r"\PAR015_125_illy229d_draft.ASC"; save(ad, lines)
Eb = X.parse_par_full(X.read_lines(ad)); d = open(ad, "rb").read(); e = Eb[-1]
assert len(Eb) == len(E) + 1 and all(a == b for a, b in zip(E, Eb)) and d.count(b"\n") == d.count(b"\r\n") and d.endswith(b"\x1a")
print("POL #%d PAR #%d" % (cnt, pc), e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]])
package("illy229d", [(pd, src, "125/015: NEW POL %d (Corcyra siege, user drawing)" % cnt), (ad, sp, "125/015: NEW PAR #%d offset 12 -229.7..-229.5, at the physical end" % pc)])
