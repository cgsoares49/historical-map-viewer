r"""-229.4..-229.3 fleet Corcyra -> Epidamnus: rerun 125/015 PAR #69; NEW head-cut copy of 130/018 POL 72 for the siege graft.  Package epid229."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, load, save, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"; A, B, NAME, COL = -229.4, -229.3, "Illyrian Kingdom - Naval expedition", 12
pp = M + r"\pols\130\POL018.PRN"; raw = open(pp, "rb").read(); Pa = X.parse_cst_pol_full(X.read_lines(pp))
P = [tuple(q) for q in Pa[72]["points"]]; assert len(P) == 30
ring = P[:12] + P[18:]
from shapely.geometry import Polygon
assert Polygon(ring).is_valid
end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"; body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); n = int(body[0]); assert n == max(Pa) == len(Pa); pol = n + 1
body[0] = body[0].replace(b"%d" % n, b"%d" % pol, 1)
body += [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
dp = EXP + r"\POL018_130_epid229_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == len(Pa) + 1 and all(Pa[k] == Pb[k] for k in Pa) and len(Pb[pol]["points"]) == len(ring)
# 130/018 PAR: new entry at the end
sq = M + r"\polareas\130\PAR018.ASC"; lines = load(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines = list(lines); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
while not lines[-1].strip(): lines.pop()
lines += [b" %d " % (c + 1), b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A, B), NAME.encode(), b"%d" % COL, b" 1 ", b"   %d  ,  0" % (1000 + pol)]
dq = EXP + r"\PAR018_130_epid229_draft.ASC"; save(dq, lines); Eb = X.parse_par_full(X.read_lines(dq)); assert Eb[:c] == Ea and len(Eb) == c + 1
# 125/015 PAR #69: add the range
sr = M + r"\polareas\125\PAR015.ASC"; lines = load(sr); Ra = X.parse_par_full(X.read_lines(sr)); ent = locate_par(lines)[69]
rng = [(r[0], r[1], r[2], r[3]) for r in ent["ranges"]]; assert any(r[2] == "Corcyra - Naval expedition" for r in rng)
dr = EXP + r"\PAR015_125_epid229_draft.ASC"; save(dr, par_set_ranges(lines, 69, rng + [(A, B, NAME, COL)]))
Rb = X.parse_par_full(X.read_lines(dr)); assert len(Ra) == len(Rb) and [a["entryIndex"] for a, b in zip(Ra, Rb) if a != b] == [69]
dn = EXP + r"\illyria0229_4a.txt"; open(dn, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
package("epid229", [(dp, pp, "130/018: NEW POL %d = POL 72 with the head cut off" % pol), (dq, sq, "130/018: NEW PAR %d -229.4..-229.3" % (c + 1)),
                    (dr, sr, "125/015: PAR 69 gets -229.4..-229.3"), (dn, M + r"\digin files\illyria0229_4a.txt", "digin backup")])
print("POL", pol, "PAR", c + 1, "pts", len(ring))
