r"""Aria -> Maurya (-303.4) impact check. Read-only."""
import sys, re
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Point, box
PT = {"Herat": (62.20, 34.35), "Farah/Phra": (62.50, 32.38), "Zaranj": (61.90, 30.95), "Merv": (62.19, 37.60), "Kandahar": (65.70, 31.60), "Nisa": (58.0, 37.95)}
TILES = [("115", "055"), ("115", "060"), ("115", "065"), ("120", "055"), ("120", "060"), ("120", "065"), ("125", "055"), ("125", "060"), ("125", "065")]
AR = box(60.0, 29.5, 66.0, 38.5)
YA, YB = -303.4, -232.5
for la, lo in TILES:
    T = X.load_tile(la, lo)
    for e in T["par_entries"]:
        if e["areaType"] not in (1, 2): continue
        rr = [d for d in e["dateRanges"] if d["to"] > YA and d["from"] < YB]
        if not rr: continue
        try:
            ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        if not g.intersects(AR): continue
        tr = X.is_transient(e["polyRefs"], T["pol_by_index"])
        inside = [n for n, p in PT.items() if g.contains(Point(p))]
        if not tr and not (inside or re.search(r"areia|drangiana|ariaspai|arakhosia|seleucid kingdom$|baktria", " ".join(d["name"] for d in rr), re.I)): continue
        print("%s/%s #%d t%d %s refs%d | in:%s | %s" % (la, lo, e["entryIndex"], e["areaType"], "TRANSIENT" if tr else "polity", len(e["polyRefs"]), inside,
              [(d["from"], d["to"], d["name"][:42]) for d in rr][:4]))

# ---------------- reuse test: Alexander-era Areia / Drangiana vs the Seleucid 'Drangiana and Areia' entries
import math
from shapely.ops import unary_union
def poly(tile, idx):
    T = X.load_tile(*tile); e = [x for x in T["par_entries"] if x["entryIndex"] == idx][0]
    r_, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(r_, [0]).buffer(0)
km = lambda g: g.area * 111.32 * 110.57 * math.cos(math.radians(33.5))
AREIA = [(("120", "055"), 38), (("120", "060"), 40), (("120", "065"), 39), (("125", "055"), 19), (("125", "060"), 21)]
DRAN = [(("120", "060"), 44), (("120", "065"), 44), (("115", "060"), 40)]
ARIASP = [(("115", "060"), 42), (("120", "060"), 48)]
DAOLD = [(("115", "060"), 53), (("120", "060"), 58), (("120", "065"), 62), (("125", "055"), 28), (("125", "060"), 34)]
DANEW = [(("115", "060"), 53), (("120", "060"), 64), (("120", "065"), 66), (("125", "055"), 28), (("125", "060"), 39), (("125", "065"), 55)]
U = lambda L: unary_union([poly(t, i) for t, i in L])
A, D, S = U(AREIA), U(DRAN), U(ARIASP); OLD = U(DAOLD); NEW = U(DANEW[:1] + DANEW[1:4] + DANEW[4:])
print("Areia(Alex) %.0f | Drangiana %.0f | Ariaspai %.0f | D&A old(-305.5..-237.5) %.0f | D&A new(-237.5..) %.0f km2" % (km(A), km(D), km(S), km(OLD), km(NEW)))
AD = unary_union([A, D, S])
print("symdiff(Areia+Drang+Ariaspai , D&A old) %.0f ; vs D&A new %.0f km2 | Areia inside OLD %.0f, inside NEW %.0f | Areia area outside both %.0f" % (km(AD.symmetric_difference(OLD)), km(AD.symmetric_difference(NEW)), km(A.intersection(OLD)), km(A.intersection(NEW)), km(A.difference(unary_union([OLD, NEW])))))
print("Areia shared border w/ Drangiana (length deg) %.2f" % A.intersection(D.buffer(1e-4)).length if not A.intersection(D.buffer(1e-4)).is_empty else "Areia/Drangiana no touching boundary")
import pickle; pickle.dump(dict(A=A, D=D, S=S, OLD=OLD, NEW=NEW), open("aria_polys.pkl", "wb"))
