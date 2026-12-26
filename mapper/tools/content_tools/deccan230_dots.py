r"""Reactivate tribal dots in the land Maurya gave up at -230.5 (run AFTER copy_deccan230.ps1 is applied). Drafts only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
sys.stdout.reconfigure(encoding="utf-8")
from shapely.ops import unary_union
from shapely.geometry import Point
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, locate_par
from event_package import package
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; X.DATA_DIR = M
XS = -230.5
TILES = [("105", "070"), ("105", "075"), ("105", "080"), ("100", "070"), ("100", "075"), ("100", "080")]
T = {t: X.load_tile(*t) for t in TILES}
def areas(year, keep):
    out = []
    for t in TILES:
        for e in T[t]["par_entries"]:
            if e["areaType"] != 1: continue
            d = [d for d in e["dateRanges"] if d["from"] <= year < d["to"]]
            if d and keep(d[0]["name"]) and not X.is_transient(e["polyRefs"], T[t]["pol_by_index"]):
                ring, _ = X.build_combined_ring(e["polyRefs"], T[t]["cst_by_index"], T[t]["pol_by_index"]); out.append(X.ring_to_polygon(ring, [0]).buffer(0))
    return unary_union(out)
freed = areas(-231, lambda n: n == "Maurya Empire").difference(areas(-230, lambda n: n != "UNKNOWN"))
files, DOTS = [], {}
for t in TILES:
    path = M + r"\polareas\%s\PAR%s.ASC" % t
    P = load(path)
    for e in T[t]["par_entries"]:
        if not e["dotPoint"] or not freed.contains(Point(e["dotPoint"])): continue
        n = e["entryIndex"]
        r = [(a, b, nm, c) for a, b, nm, c, _ in locate_par(P)[n]["ranges"]]
        if any(a <= XS < b and nm != "UNKNOWN" for a, b, nm, c in r): continue          # already showing
        before = [x for x in r if x[1] <= XS and x[0] > -9000]; assert before and not any(x[0] > XS and x[0] < 1990 for x in r), (t, n, r)
        last = max(before, key=lambda x: x[1]); i = r.index(last) + 1
        P = par_set_ranges(P, n, r[:i] + [(XS, -1.0, last[2], last[3])] + r[i:]); DOTS.setdefault(t, []).append((n, last[2]))
    if t in DOTS:
        out = EXP + r"\PAR%s_%s_deccandots_draft.ASC" % (t[1], t[0]); save(out, P)
        files.append((out, path, "%s/%s: %d tribal dots back on from -230.5 (%s)" % (t + (len(DOTS[t]), " ".join("#%d" % n for n, _ in DOTS[t])))))

# ---------------------------------------------------------------- sheet: column K of 'tribal dots'
SC = r"C:\Users\csoar\AppData\Local\Temp\claude\s\817721272675\scratchpad"
rows = [l.rstrip("\r\n").split("\t") for l in open(SC + r"\dots.tsv", encoding="utf-8-sig") if l.strip()]
manual, hit = [], 0
for t in DOTS:
    tile = "%s/%s" % t; on = {n for n, _ in DOTS[t]}
    block = [(k, r) for k, r in enumerate(rows) if r[5] == tile]
    pos = [k for k, r in block if int(float(r[7])) in on]; hit += len(pos); assert len(pos) == len(on), (tile, len(pos), len(on))
    span = rows[pos[0]:pos[-1] + 1]
    assert all(r[5] == tile and (len(r) < 11 or r[10] == "") for r in span), tile
    name = "tribaldots_K_deccan230_%s_%s.tsv" % t
    open(EXP + "\\" + name, "w", newline="").write("".join(("%s" % XS if int(float(r[7])) in on else "") + "\r\n" for r in span))
    manual.append(("tribal dots sheet %s: %d rows" % (tile, len(span)), "ancient index.xlsx > tribal dots: paste into column K starting at A %d (through A %d)" % (int(float(span[0][0])), int(float(span[-1][0]))), name))
package("deccandots", files, manual, ["Adds (-230.5, -1.0) to each dot, same people as before."])
for t, v in DOTS.items(): print(t, len(v), {nm for _, nm in v}, [n for n, _ in v])
for m in manual: print(m[1], m[2])
# verify: only dot ranges changed
for out, path, _ in files:
    a, b = locate_par(load(path)), locate_par(load(out)); assert a.keys() == b.keys()
    ch = [k for k in a if [x[:4] for x in a[k]["ranges"]] != [x[:4] for x in b[k]["ranges"]]]
    t = next(t for t in TILES if "PAR%s_%s_" % (t[1], t[0]) in out)
    assert ch == sorted(n for n, _ in DOTS[t]), (t, ch)
    print("verified", t, len(ch))
