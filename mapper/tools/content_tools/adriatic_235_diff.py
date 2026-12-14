"""Diff canonical PAR 130/012 and POL 130/012 against the last known copies; then who holds each Adriatic island at -235.4."""
import sys, os
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
M = r"C:\My stuff\mapper"
for label, old, new, parse in (("PAR012", r"C:\My stuff\ClaudeTest\mapper\exports\PAR012_130_rome235s_draft.ASC", M + r"\polareas\130\PAR012.ASC", X.parse_par_full),
                               ("POL012", r"C:\My stuff\ClaudeTest\dist\mapper\pols\130\POL012.PRN", M + r"\pols\130\POL012.PRN", X.parse_cst_pol_full)):
    if not os.path.exists(old): print(label, "no old copy at", old); continue
    a, b = parse(X.read_lines(old)), parse(X.read_lines(new))
    if isinstance(a, dict):
        print(label, len(a), "->", len(b), "changed", [k for k in a if k in b and a[k] != b[k]], "added", [k for k in b if k not in a], "gone", [k for k in a if k not in b])
        for k in b:
            if k not in a or a[k] != b[k]: print("   #%s windows %s npts %d (was %s)" % (k, b[k]["dateRanges"], len(b[k]["points"]), len(a[k]["points"]) if k in a else "-"))
    else:
        print(label, len(a), "->", len(b))
        import difflib
        sig = lambda e: repr((e["areaType"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]]))
        A, B = [sig(e) for e in a], [sig(e) for e in b]
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
            if tag == "equal": continue
            print(" ", tag, "old #%s -> new #%s" % ([a[i]["entryIndex"] for i in range(i1, i2)], [b[j]["entryIndex"] for j in range(j1, j2)]))
            for j in range(j1, j2): print("     new #%d type %d refs %s %s" % (b[j]["entryIndex"], b[j]["areaType"], b[j]["polyRefs"][:5], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in b[j]["dateRanges"]][-5:]))
            if tag != "insert":
                for i in range(i1, i2): print("     was #%d %s %s" % (a[i]["entryIndex"], a[i]["polyRefs"][:5], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in a[i]["dateRanges"]][-4:]))

# ---- PAR 130/018 (saved today) vs last deploy copy
import difflib
a = open(r"C:\My stuff\ClaudeTest\dist\mapper\polareas\130\PAR018.ASC", "rb").read().decode("latin-1").splitlines()
b = open(M + r"\polareas\130\PAR018.ASC", "rb").read().decode("latin-1").splitlines()
d = [x for x in difflib.unified_diff(a, b, lineterm="", n=0)]
print("PAR018 vs last deploy: %d diff lines" % len(d)); print("\n".join(d[:40]))
# ---- islands off Dalmatia still not Illyrian at -235.4
from shapely.geometry import Polygon
T = X.load_tile("130", "012")
print("-- island areas in lon 15.8..18.5, lat 42.3..43.6 and their holder at -235.4")
for e in T["par_entries"]:
    if e["areaType"] == 0 or not e["polyRefs"]: continue
    d_ = [r for r in e["dateRanges"] if r["from"] <= -235.4 <= r["to"]]
    if not d_ or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    try:
        ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); P = X.ring_to_polygon(ring, [0]).buffer(0)
    except Exception: continue
    x0, y0, x1, y1 = P.bounds
    if len(e["polyRefs"]) == 1 and x0 > 15.8 and x1 < 18.5 and y0 > 42.3 and y1 < 43.6 and P.area < 0.06:
        c = P.representative_point(); now = e["dateRanges"][-1]["name"]
        print("  #%d %.2f,%.2f %.0f km2 | %s | modern %s" % (e["entryIndex"], c.x, c.y, P.area * 9100, d_[-1]["name"], now))
