"""-236.5 Qin takes Ye + Yanyu districts from Zhao (tile 125/110). Drafts only: writes exports/PAR110_125_zhao236_draft.ASC + POL110_125_zhao236_draft.PRN."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, MP); sys.path.insert(0, HERE)
import stage_edits as S
import export_polity_polygons as X
from shapely.geometry import LineString, Point
from par_pol_range_edit import load, save, locate_pol, pol_set_ranges
M = "C:/My stuff/mapper"; EXP = MP + "/exports"; XS = -236.5
T = S.Tile(M + "/polareas/125/PAR110.ASC", M + "/pols/125/POL110.PRN")
P0 = X.load_tile('125', '110')['pol_by_index']
def seg_hit(pol, a, b):
    g = LineString(P0[pol]['points']).intersection(LineString([a, b])); assert g.geom_type == 'Point', (pol, g)
    return (round(g.x, 4), round(g.y, 4))
A = next(p for p in P0[552]['points'] if abs(p[0]-113.546) < 1e-3 and abs(p[1]-37.641) < 1e-3)
B = seg_hit(551, (113.55, 36.88), (113.40, 36.68)); C = seg_hit(551, (113.65, 36.55), (114.10, 36.50)) if False else None
# C: where line2 meets POL 551 (line2 start lies in Qin, so extend slightly west)
C = seg_hit(551, (113.60, 36.553), (114.10, 36.50))
E = seg_hit(525, (114.55, 36.42), (114.98, 36.34))
print("A", A, "B", B, "C", C, "E", E)
n552 = T.pol_split(552, [A]); n551 = T.pol_split(551, [B, C]); n525 = T.pol_split(525, [E])
print("new POLs 552->", n552, "551->", n551, "525->", n525)
assert n552 == [657] and n551 == [658, 659] and n525 == [660]
cut1 = [A, (113.68, 37.50), (113.74, 37.15), (113.55, 36.88), B]
cut2 = [C, (114.10, 36.50), (114.55, 36.42), E]
blocks, term = S.parse_pol(T.pol); nxt = max(b['index'] for b in blocks) + 1
assert nxt == 661
new = []
for k, pts in enumerate((cut1, cut2)):
    new += [' 1             %d ' % (nxt+k), ' 2 ', '-9998.0  ,   -9997.0', ' %.1f  ,    -1.0' % XS, ' %d ' % len(pts)] + ['%.4f , %.4f' % p for p in pts]
T.pol[term:term] = new
# ---- PAR: parent #382 ends XS; Zhao remainder + two Qin pieces
ents, _ = S.parse_par(T.par); lab = max(e['index'] for e in ents) + 1
L1, L2, L3 = lab, lab+1, lab+2
T.par_set_ranges(382, [dict({'from': -246.5, 'to': XS, 'name': 'Zhao', 'color': 0})])
rng = lambda n: [{'from': XS, 'to': -1.0, 'name': n, 'color': 0}]
T.par_add_entry(L3, 1, rng('Qin'), [(1662, 0), (1660, 0), (1563, 0), (1555, 0), (1659, 1)], after=382)                       # S piece (Ye)
T.par_add_entry(L2, 1, rng('Qin'), [(1661, 0), (1551, 1), (1542, 0), (1553, 1), (1552, 0)], after=382)                       # W piece (Yanyu)
T.par_add_entry(L1, 1, rng('Zhao'), [(1554, 0), (1657, 1), (1661, 0), (1658, 0), (1662, 0), (1525, 1), (1476, 0), {'lit': (115, 40)}], after=382)  # Zhao remainder
T.finish()
tmp_par = EXP + "/PAR110_125_zhao236_draft.ASC"; tmp_pol = EXP + "/POL110_125_zhao236_draft.PRN"
open(tmp_par, 'wb').write('\r\n'.join(T.par).encode('latin-1')); open(tmp_pol, 'wb').write('\r\n'.join(T.pol).encode('latin-1'))
# ---- POL windows: borders now internal to Qin end at XS; 525 lower piece becomes a Qin|Zhao border from XS
LN = load(tmp_pol); loc = locate_pol(LN)
for p in (552, 553, 542, 551, 659, 555, 563):
    rs = [(a, b) for a, b, _ in loc[p]['ranges']]; a, b = rs[-1]; assert b == -1.0 and a < XS, (p, rs)
    LN = pol_set_ranges(LN, p, rs[:-1] + [(a, XS)]); loc = locate_pol(LN)
rs = [(a, b) for a, b, _ in loc[660]['ranges']]; LN = pol_set_ranges(LN, 660, rs + [(XS, -1.0)])
save(tmp_pol, LN)
print("PAR labels", L1, "(Zhao rest)", L2, "(Qin W)", L3, "(Qin S)")
print("\n".join(T.log))
