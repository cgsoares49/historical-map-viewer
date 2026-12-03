r"""Boii raid (-237.6..-237.4) draft files from boii_raid_rings.pkl (boii_raid_237.py). Never writes C:\My stuff\mapper.
 POL 130/006 new block (tail, W of lon 12.0) + POL 130/012 new block (head, E)  -> exports/POL006_130_celts237_draft.PRN, POL012_130_celts237_draft.PRN
 PAR 130/006 new entry (tail) + PAR 130/012 new entry (head), 'Celts - Army' colour 5 -> exports/PAR006_130_celts237_draft.ASC, PAR012_130_celts237_draft.ASC
 digin celts0237_1a.txt (W) / celts0237_1b.txt (E); transients cells tsv."""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
A0, A1 = -237.6, -237.4; NAME = "Celts - Army"; COL = 5
R = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "boii_raid_rings.pkl"), "rb")); Wr, Er = R["Wr"], R["Er"]
def digin(nm, ring): open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))
digin("celts0237_1a", Wr); digin("celts0237_1b", Er)
def pol_draft(tile, ring):
    src = M + r"\pols\130\POL%s.PRN" % tile; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
    body = raw[:-1].split(b"\r\n")[:-1]; cnt = int(body[0]); assert b" 1             %d " % cnt in body, "last block header format differs"
    body[0] = body[0].replace(str(cnt).encode(), str(cnt + 1).encode(), 1)
    new = [b" 1             %d " % (cnt + 1), b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    open(EXP + r"\POL%s_130_celts237_draft.PRN" % tile, "wb").write(b"\r\n".join(body + new) + b"\r\n\x1a"); return cnt + 1, src
def par_draft(tile, pol):
    src = M + r"\polareas\130\PAR%s.ASC" % tile; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
    E = X.parse_par_full(X.read_lines(src)); cnt = len(E); assert max(e["entryIndex"] for e in E) == cnt
    body = raw[:-1].split(b"\r\n")[:-1]; first = [i for i, l in enumerate(body) if l.strip()][0]; assert body[first].strip() == str(cnt).encode()
    body[first] = body[first].replace(str(cnt).encode(), str(cnt + 1).encode(), 1)
    new = [" %d " % (cnt + 1), "   1", " 1 ", "%.1f   ,   %.1f" % (A0, A1), NAME, "%d" % COL, " 1 ", "   %d  ,  0" % (1000 + pol)]
    open(EXP + r"\PAR%s_130_celts237_draft.ASC" % tile, "wb").write(b"\r\n".join(body + [l.encode() for l in new]) + b"\r\n\x1a"); return cnt + 1, src
p6, s6 = pol_draft("006", Wr); p12, s12 = pol_draft("012", Er); a6, t6 = par_draft("006", p6); a12, t12 = par_draft("012", p12)
print("POL 130/006 #%d (%d pts) PAR 130/006 #%d | POL 130/012 #%d (%d pts) PAR 130/012 #%d" % (p6, len(Wr), a6, p12, len(Er), a12))
open(EXP + r"\transients_cells_celts0237_1.tsv", "w", newline="").write("tile1\t1 POL#\t1 PAR#\tTile2\t2 POL#\t2 PAR#\r\n130/12\t%d\t%d\t130/6\t%d\t%d\r\n" % (p12, a12, p6, a6))
print("\n== verification")
for tile, pn, an, ps, ts in (("006", p6, a6, s6, t6), ("012", p12, a12, s12, t12)):
    pd = EXP + r"\POL%s_130_celts237_draft.PRN" % tile; ad = EXP + r"\PAR%s_130_celts237_draft.ASC" % tile
    A = X.parse_cst_pol_full(X.read_lines(ps)); B = X.parse_cst_pol_full(X.read_lines(pd)); d = open(pd, "rb").read()
    print("POL 130/%s: %d -> %d | old unchanged %s | new %s | bareLF %d last byte %d" % (tile, len(A), len(B), all(A[k] == B[k] for k in A), [(k, B[k]["dateRanges"], len(B[k]["points"])) for k in B if k not in A], d.count(b"\n") - d.count(b"\r\n"), d[-1]))
    Ea = X.parse_par_full(X.read_lines(ts)); Eb = X.parse_par_full(X.read_lines(ad)); d2 = open(ad, "rb").read()
    print("PAR 130/%s: %d -> %d | old unchanged %s | bareLF %d last byte %d" % (tile, len(Ea), len(Eb), Ea == Eb[:len(Ea)], d2.count(b"\n") - d2.count(b"\r\n"), d2[-1]))
    for e in Eb[len(Ea):]: print("    #%d refs %s %s | POL resolves %s | transient %s" % (e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]], all((r - 1000) in B for r, f in e["polyRefs"]), all(B[r - 1000]["dateRanges"] == [(-9999.0, -9998.0)] for r, f in e["polyRefs"])))
Wc = sorted(q for q in Wr if q[0] == 12.0); Ec = sorted(q for q in Er if q[0] == 12.0); print("chord vertices W", Wc, "E", Ec, "identical", Wc == Ec)
