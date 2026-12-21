r"""K13173 Kasmira independent of Maurya (Linn Atlas), -232.5 (date a guess).
Range edits only on the three Maurya-held Kasmira core entries (120/070 #109, 120/075 #52, 125/070 #42) + re-light their borders vs Maurya from -232.5."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, pol_set_ranges, locate_par
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XK = -232.5
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p))
for la, lo, ent, pols in (("120", "070", 109, (86, 91)), ("120", "075", 52, (54,)), ("125", "070", 42, (53,))):
    P = load(M + r"\polareas\%s\PAR%s.ASC" % (la, lo))
    r = [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[ent]["ranges"]]; assert r[-1] == (-256.5, -1.0, "Maurya Empire", 0), r[-1]
    P = par_set_ranges(P, ent, r[:-1] + [(-256.5, XK, "Maurya Empire", 0), (XK, -1.0, "Kasmira", 0)]); save(EXP + r"\PAR%s_%s_kasmira232_draft.ASC" % (lo, la), P)
    L = load(M + r"\pols\%s\POL%s.PRN" % (la, lo)); cur = rd(M + r"\pols\%s\POL%s.PRN" % (la, lo))
    for p in pols:
        w = list(cur[p]["dateRanges"]); assert w[-1][1] <= -256.5 and not any(a >= XK for a, b in w), w
        L = pol_set_ranges(L, p, [(-9998.0, -9997.0)] + [x for x in w if x[0] > -9000 and x[0] != x[1]] + [(XK, -1.0)])      # drop dead zero-length windows (sheet has only 4 window cells)
    save(EXP + r"\POL%s_%s_kasmira232_draft.PRN" % (lo, la), L)
for f in sorted(x for x in os.listdir(EXP) if "kasmira232_draft" in x):
    raw = open(EXP + "\\" + f, "rb").read(); print(f, len(raw), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), raw.endswith(b"\x1a"))
