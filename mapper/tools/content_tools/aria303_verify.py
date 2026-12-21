r"""Verify the aria303 drafts: tiling, overlaps, continuity, neighbours unchanged."""
import sys, os, math, itertools
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from shapely.ops import unary_union
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p))
def tile(la, lo, new):
    T = {}
    T["cst"] = rd(M + r"\coasts\%s\CST%s.PRN" % (la, lo))
    T["pol"] = rd((EXP + r"\POL%s_%s_aria303_draft.PRN" % (lo, la)) if new and os.path.exists(EXP + r"\POL%s_%s_aria303_draft.PRN" % (lo, la)) else M + r"\pols\%s\POL%s.PRN" % (la, lo))
    dp = EXP + r"\PAR%s_%s_aria303_draft.ASC" % (lo, la)
    T["par"] = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(dp if (new and os.path.exists(dp)) else M + r"\polareas\%s\PAR%s.ASC" % (la, lo)))}
    return T
TILES = [("115", "060"), ("120", "060"), ("120", "065"), ("125", "055"), ("125", "060"), ("125", "065")]
OLD = {t: tile(*t, False) for t in TILES}; NEW = {t: tile(*t, True) for t in TILES}
def poly(T, i):
    e = T["par"][i]; r_, _ = X.build_combined_ring(e["polyRefs"], T["cst"], T["pol"]); return X.ring_to_polygon(r_, [0]).buffer(0)
km = lambda g: g.area * 111.32 * 110.57 * math.cos(math.radians(33.5))
OLDDA = {("115","060"): [53], ("120","060"): [58, 64], ("120","065"): [62, 66], ("125","055"): [28], ("125","060"): [34, 39], ("125","065"): [55]}
NEWCH = {("115","060"): [53], ("120","060"): [58, 64, 65, 66, 67], ("120","065"): [62, 66, 67, 39], ("125","055"): [28], ("125","060"): [34, 39], ("125","065"): [55]}
def active(T, i, y):
    d = X.match_date(T["par"][i]["dateRanges"], y); return d
ok = True
for y in (-304.0, -303.5, -303.3, -250.0, -237.6, -237.4, -235.0, -232.6, -232.4, -200.0):
    po, pn, names = [], [], {}
    for t in TILES:
        for i in OLDDA[t]:
            d = active(OLD[t], i, y)
            if d and "Drangiana and Areia" in d["name"]: po.append(poly(OLD[t], i))
        for i in NEWCH[t]:
            d = active(NEW[t], i, y)
            if d and d["name"] in ("Seleucid Kingdom - Drangiana and Areia", "Seleucid Kingdom - Drangiana", "Maurya Empire", "Greco-Bactrian Kingdom"):
                if t in (("120","060"),("120","065")) and i in (39,) and d["name"] == "Maurya Empire" or d["name"] != "Maurya Empire" or True:
                    pn.append((t, i, d["name"], poly(NEW[t], i)))
    # exclude pre-existing unrelated entries sharing names: only ids listed in NEWCH are scanned, but 120/060 #58 stays D&A only before -303.4 (ends)
    UO = unary_union(po) if po else None; UN = unary_union([p for *_, p in pn]) if pn else None
    sd = km(UO.symmetric_difference(UN)) if (UO is not None and UN is not None) else (km(UN) if UN is not None else (km(UO) if UO is not None else 0))
    ov = sum(km(a[3].intersection(b[3])) for a, b in itertools.combinations(pn, 2))
    by = {}
    for t, i, n, p in pn: by[n] = by.get(n, 0) + km(p)
    print("y=%7.1f | old D&A %7.0f | new children %7.0f | symdiff %.3f | overlaps %.3f | %s" % (y, km(UO) if UO is not None else 0, km(UN) if UN is not None else 0, sd, ov, {k[:26]: round(v) for k, v in by.items()}))
    if sd > 0.5 or ov > 0.5: ok = False
# neighbours unchanged: every entry not in the edit list keeps the same polygon
chg = {("120","060"): {56, 58, 63, 64}, ("120","065"): {62, 66}}
bad = []
for t in TILES:
    for i, e in OLD[t]["par"].items():
        if i in NEWCH.get(t, []) and t in chg and i in chg[t]: continue
        try: a = poly(OLD[t], i); b = poly(NEW[t], i)
        except Exception: continue            # dot / empty entries have no ring
        if km(a.symmetric_difference(b)) > 0.01: bad.append((t, i, round(km(a.symmetric_difference(b)), 3)))
    # entry sets must match (no entry lost)
    assert set(OLD[t]["par"]) <= set(NEW[t]["par"]), t
print("entries whose polygon changed unexpectedly:", bad)
print("POL25-sharing entries unchanged polygon (56,58,63):", [round(km(poly(OLD[("120","060")], i).symmetric_difference(poly(NEW[("120","060")], i))), 4) for i in (56, 58, 63)])
# ring continuity of new/changed entries: gap between end of ref i and start of ref i+1
def gaps(T, i):
    out = []; refs = T["par"][i]["polyRefs"]; seq = []
    for r, f in refs:
        if f in (0, 1):
            s = T["pol"].get(r - 1000) if r >= 1000 else T["cst"].get(r)
            if s and s["points"]:
                p = s["points"]; seq.append(("P%d" % (r - 1000), p[0] if f == 0 else p[-1], p[-1] if f == 0 else p[0]))
        else: seq.append(("L", (r, f), (r, f)))
    for a, b in zip(seq, seq[1:] + seq[:1]):
        d = math.hypot(a[2][0] - b[1][0], a[2][1] - b[1][1])
        if d > 1e-3: out.append((a[0], b[0], round(d, 3), a[2], b[1]))
    return out
for t, ids in ((("120","060"), (58, 64, 65, 66, 67)), (("120","065"), (62, 66, 67, 39)), (("125","055"), (28,)), (("125","060"), (34, 39)), (("125","065"), (55,))):
    for i in ids: print("  gaps %s/%s #%d:" % (t[0], t[1], i), gaps(NEW[t], i))
print("ALL TILING CHECKS", "PASS" if ok else "FAIL")
