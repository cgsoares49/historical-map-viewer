r"""Padanian Etruria termination at -266.5 (user decision 2026-12-03).
 - PAR 130/006 #98 and PAR 130/012 #776: last range (-288.5,-1.0,'Etruria - Padanian Etruria') -> (-288.5,-266.5,...) , NO UNKNOWN after (land below is already UNKNOWN).
 - NIW islands (Po-river islands) still coloured Padanian to -1.0: NIW 130/006 entry 1, NIW 135/006 entries 1,2,8:
   (-515.5,-1.0,Padanian,col) -> (-515.5,-266.5,Padanian,col),(-266.5,-1.0,UNKNOWN,0)  (islands need an UNKNOWN range or they do not display).
Drafts go to mapper/exports (never writes C:\My stuff\mapper)."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, locate_par
import niw_lib as N
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; XS = -266.5; XN = -400.1
NAME = "Etruria - Padanian Etruria"

def diff_lines(a, b):
    import difflib
    return [d for d in difflib.unified_diff([x.decode("latin-1") for x in a], [x.decode("latin-1") for x in b], lineterm="", n=0) if not d.startswith(("---", "+++", "@@"))]

# ---- PAR ----
for lo, entry in (("006", 98), ("012", 776)):
    src = M + "/polareas/130/PAR%s.ASC" % lo; L = load(src)
    loc = locate_par(L)[entry]; rs = [(a, b, n, c) for a, b, n, c, _ in loc["ranges"]]
    assert rs == [(-288.5, -1.0, NAME, rs[0][3])], (lo, entry, rs)
    col = rs[0][3]
    l1 = loc["ranges"][0][4][0]; L2 = list(L)
    assert L2[l1].decode("latin-1").split(",")[1].strip() == "-1.0"
    L2[l1] = L2[l1].replace(b"-1.0", b"%.1f" % XS)      # change ONLY the end year; name + colour lines untouched
    dst = EXP + "/PAR%s_130_padan266_draft.ASC" % lo; save(dst, L2)
    raw = open(dst, "rb").read()
    print("PAR 130/%s #%d: %s -> %s | bareLF %d last byte %d" % (lo, entry, rs, [(a, b, n, c) for a, b, n, c, _ in locate_par(L2)[entry]["ranges"]], raw.count(b"\n") - raw.count(b"\r\n"), raw[-1]))
    for d in diff_lines(L, L2): print("   ", d)
    # parser-level check: only this entry changed
    A = X.parse_par_full(X.read_lines(src))
    B = X.parse_par_full(X.read_lines(dst))
    if A is not None:
        ka = {e["entryIndex"]: e for e in A}; kb = {e["entryIndex"]: e for e in B}
        ch = [k for k in ka if ka[k] != kb.get(k)]
        print("   entries %d -> %d | changed entries by parser: %s" % (len(ka), len(kb), ch))

# ---- NIW ----
for tl, entries in (("130", [1]), ("135", [1, 2, 8])):
    src = M + "/niw/%s/NIW006.ASC" % tl; L = N.load(src); loc = N.locate_niw(L)
    L2 = L
    for e in entries:
        rs = [(a, b, n, c) for a, b, n, c, _ in N.locate_niw(L2)[e]["ranges"]]
        assert rs == [(-9999.0, -515.5, "UNKNOWN", 0), (-515.5, -1.0, NAME, rs[1][3]), (-1.0, 1990.0, "UNKNOWN", 0), (1990.0, 9999.0, "Italy", 0)], (tl, e, rs)
        col = rs[1][3]
        d = N.locate_niw(L2)[e]; R = d["ranges"]
        l1p, l2p, l3p = R[1][4]; l2u = R[2][4][1]; l3z = R[0][4][2]
        assert L2[l1p].decode("latin-1").split(",")[1].strip() == "-1.0"
        new = list(L2)
        new[l1p] = L2[l1p].replace(b"-1.0", b"%.1f" % XN)           # Padanian range now ends at -400.1 (islands: user correction) (name + colour lines untouched)
        ins = [L2[l1p].replace(b"-515.5", b"%.1f" % XN), L2[l2u], L2[l3z]]   # new (-400.1,-1.0,UNKNOWN,0): UNKNOWN name line + colour-0 line copied from this entry
        assert [t.strip() for t in ins[0].decode("latin-1").split(",")] == ["-400.1", "-1.0"]
        new = new[:l3p + 1] + ins + new[l3p + 1:]
        nl = d["nr_line"]; new[nl] = re.sub(rb"\d+", b"5", new[nl], count=1)   # range count 4 -> 5
        L2 = new
    dst = EXP + "/NIW006_%s_padan400_draft.ASC" % tl; N.save(dst, L2)
    raw = open(dst, "rb").read(); loc2 = N.locate_niw(L2)
    print("NIW %s/006: entries %d -> %d | bareLF %d last byte %d" % (tl, len(loc), len(loc2), raw.count(b"\n") - raw.count(b"\r\n"), raw[-1]))
    for e in loc:
        a = [(x[0], x[1], x[2], x[3]) for x in loc[e]["ranges"]]; b = [(x[0], x[1], x[2], x[3]) for x in loc2[e]["ranges"]]
        assert loc[e]["refs"] == loc2[e]["refs"]
        if a != b: print("   entry %d changed: %s" % (e, b))
        else: assert e not in entries
    for d in diff_lines(L, L2): print("   ", d)

# ---- POL borders orphaned by the termination (user: "you forgot to remove some Padanian borders") ----
# Audit (audit_borders2.py logic): of all POLs used by any Padanian entry in 130/006, 130/012, 135/006, 135/012, only POL 39 and POL 45 (130/006)
# are used by Padanian entries ONLY and still have windows to -1.0 -> end them at -266.5. All others are shared with live neighbours
# (Arretium, Volaterrae, Umbria, Boii) or already end with their last user.
from par_pol_range_edit import pol_set_ranges, locate_pol
src = M + "/pols/130/POL006.PRN"; L = load(src); L2 = L
for n in (39, 45):
    rs = [(a, b) for a, b, _ in locate_pol(L2)[n]["ranges"]]; a, b = rs[-1]; assert b == -1.0 and a < XS, (n, rs)
    L2 = pol_set_ranges(L2, n, rs[:-1] + [(a, XS)])
dst = EXP + "/POL006_130_padan266_borders_draft.PRN"; save(dst, L2)
A = X.parse_cst_pol_full(X.read_lines(src)); B = X.parse_cst_pol_full(X.read_lines(dst)); raw = open(dst, "rb").read()
ch = [k for k in A if A[k] != B[k]]
print("POL 130/006: blocks %d -> %d | changed %s (expected [39, 45]) | geometry unchanged %s | bareLF %d last byte %d" % (len(A), len(B), ch, all(A[k]["points"] == B[k]["points"] for k in A), raw.count(b"\n") - raw.count(b"\r\n"), raw[-1]))
for k in (39, 45): print("   POL %d: %s -> %s" % (k, A[k]["dateRanges"], B[k]["dateRanges"]))
for d in diff_lines(L, L2): print("   ", d)
