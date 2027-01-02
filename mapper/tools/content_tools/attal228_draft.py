"""-228 Attalus v Hierax on the Harpasus: draft armies and Hierax's retreat (look only: PNG + pkl)."""
import math, pickle
exec(open("attal229_look.py", encoding="utf-8").read().split("fig, ax =")[0])
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
def smooth(c, n=3):
    for _ in range(n):
        c = [c[0]] + [q for a, b in zip(c, c[1:]) for q in ((.75*a[0]+.25*b[0], .75*a[1]+.25*b[1]), (.25*a[0]+.75*b[0], .25*a[1]+.75*b[1]))] + [c[-1]]
    return c
def army(route, r=0.03):
    return unary_union([LineString(smooth(route)).buffer(r, cap_style=2, join_style=1), Point(route[-1]).buffer(r)]).simplify(0.003)
H = (28.356151, 37.80069)
ROUTES = {
 "attalus": [(28.04,38.49),(28.16,38.36),(28.36,38.27),(28.52,38.16),(28.52,38.02),(28.38,37.95),(28.34,37.87),H],
 "hierax":  [(30.17,38.07),(29.85,37.99),(29.50,37.92),(29.11,37.90),(28.85,37.93),(28.60,37.90),(28.48,37.82),H],
 "retreat": [(28.425,37.812),(28.9,37.80),(29.4,37.68),(29.75,37.61),(29.95,37.49),(30.35,37.45),(30.6,37.43),(30.9,37.55),(31.5,37.42),(32.15,37.52),(32.8,37.78),(33.6,37.96),(34.4,38.05),(35.28,38.12)]}
S = {k: army(v) for k, v in ROUTES.items()}
S["massed"] = Point(35.28, 38.12).buffer(0.09, 12)
for k, g in S.items(): assert g.geom_type == "Polygon", k
pickle.dump({k: list(g.exterior.coords)[:-1] for k, g in S.items()}, open("attal228.pkl", "wb"))
AR, OLD = [], []
for k in [("125","025"),("125","030"),("125","035"),("130","024"),("130","030"),("130","036")]:
    try: T = TL.get(k) or X.load_tile(*k)
    except Exception as ex: print(k, ex); continue
    P = T["pol_by_index"]
    for e in T["par_entries"]:
        if e["areaType"] != 1 or e["dotPoint"] or not e["polyRefs"]: continue
        trans = X.is_transient(e["polyRefs"], P)
        rs = [r for r in e["dateRanges"] if r["from"] <= -228.9 and (r["to"] == -1 or r["to"] > -228.9)]
        if not trans and (not rs or "UNKNOWN" in rs[0]["name"]): continue
        try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        if trans: OLD.append((k, e["entryIndex"], e["dateRanges"][-1]["name"], g))
        else: AR.append((rs[0]["name"], g))
for n, s in S.items():
    best = sorted(((s.intersection(g).area / s.union(g).area, k, i, nm) for k, i, nm, g in OLD if s.intersects(g)), reverse=True)[:2]
    print(n, "reuse", [(round(a, 2), k[0]+"/"+k[1], i, nm[-30:]) for a, k, i, nm in best])
    land = unary_union([g.buffer(.005) for _, g in AR])
    print(n, "off mapped areas %.1f%%" % (100 * s.difference(land).area / s.area), {nm for nm, g in AR if s.intersection(g).area > 1e-4})
fig, ax = plt.subplots(3, 1, figsize=(13, 19))
for a, title, keys in ((ax[0], "Attalus -228.7 to -228.4;  Hierax -228.6 to -228.5", ("attalus", "hierax")), (ax[1], "Hierax retreats  -228.5 to -228.4", ("retreat",)), (ax[2], "Hierax masses S of Mazaka  -228.4 to -227.5", ("massed",))):
    for n, g in AR:
        c = "#f4e8a0" if "Hierax" in n else "#a8d8a0" if "Pergam" in n else "#c9c4e8" if "Ptolem" in n else "#e4e4dc"
        for q in getattr(g, "geoms", [g]):
            if hasattr(q, "exterior"): a.fill(*q.exterior.xy, color=c, lw=0); a.plot(*q.exterior.xy, color="#666655", lw=.4)
        if "Hierax" in n or "Cappad" in n or "Seleu" in n or "Galat" in n: p = g.representative_point(); a.annotate(n.split(" - ")[-1], (p.x, p.y), fontsize=10, style="italic")
    for k in keys: a.fill(*S[k].exterior.xy, color="#1f6f2a" if k == "attalus" else "#a0522d", alpha=.85); a.plot(*S[k].exterior.xy, "k", lw=.4)
    for nm, (u, v) in {"Sardis": (28.04,38.49), "Harpasa": H, "Apamea": (30.17,38.07), "Hyde": (33.5175,37.4408), "Mazaka": (35.4833,38.7333), "Laodicea": (29.11,37.84)}.items(): a.plot(u, v, "ko", ms=3); a.annotate(nm, (u + .03, v + .02), fontsize=9, weight="bold")
    a.set_xlim(27.0, 37.0); a.set_ylim(36.0, 39.3); a.set_aspect(1.27); a.set_title(title)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\attalus228_draft5.png", dpi=90)
