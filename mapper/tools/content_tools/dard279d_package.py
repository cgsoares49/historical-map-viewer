"""Light the two missing stretches of Dardania's southern border.  Package dard279d."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_pol
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sp = M + r"\pols\130\POL018.PRN"
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0]); assert n == max(Pa) == len(Pa)
R4 = lambda k: [(round(x, 4), round(y, 4)) for x, y in Pa[k]["points"]]
def walk(ring, a, b):       # the shorter way round the ring from a to b
    i, j, m = ring.index(a), ring.index(b), len(ring)
    f = [ring[(i + k) % m] for k in range((j - i) % m + 1)]; r = [ring[(i - k) % m] for k in range((i - j) % m + 1)]
    return min(f, r, key=len)
south = walk(R4(383), (22.6208, 41.2109), (22.2072, 41.1678)); print("temp south", len(south), south)
B = R4(382); link = walk(B, (21.25, 41.48), (21.175, 41.524)); print("west link", link)
pw = R4(389); assert pw[-1] == (21.25, 41.48), pw[-1]
at = locate_pol(body)[389]["ranges"][-1][2] + 1; cnt = int(body[at]); new389 = pw + link[1:]
body = body[:at] + [b"%d" % len(new389)] + [("%.4f , %.4f" % q).encode() for q in new389] + body[at + 1 + cnt:]
body[0] = body[0].replace(b"%d" % n, b"%d" % (n + 1), 1)
body += [b" 1             %d " % (n + 1), b" 2 ", b" -9998.0  ,-9997.0", b"  -229.6  ,  -229.3", b"%d" % len(south)] + [("%.4f , %.4f" % q).encode() for q in south]
dp = EXP + r"\POL018_130_dard279d_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == n + 1 and [k for k in Pa if Pa[k] != Pb[k]] == [389]
package("dard279d", [(dp, sp, "130/018: #389 extended west; new #%d south edge of temporary piece" % (n + 1))])
