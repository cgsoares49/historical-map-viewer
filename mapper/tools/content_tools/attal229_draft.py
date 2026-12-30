"""-229 Attalus v Hierax: draft armies (look only: PNG + pkl)."""
import math, pickle
exec(open("attal229_look.py", encoding="utf-8").read().split("fig, ax =")[0])
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
def smooth(c, n=3):
    for _ in range(n):   # Chaikin, ends kept
        c = [c[0]] + [q for a, b in zip(c, c[1:]) for q in ((.75*a[0]+.25*b[0], .75*a[1]+.25*b[1]), (.25*a[0]+.75*b[0], .25*a[1]+.75*b[1]))] + [c[-1]]
    return c
def army(route, r=0.03):
    ln = LineString(smooth(route))
    return unary_union([ln.buffer(r, cap_style=2, join_style=1), Point(route[-1]).buffer(r)]).simplify(0.003)
HP, KOLOE = (27.52, 39.855), (27.90, 38.66)   # battle sites: both heads of a pair are centred here
ROUTES = {
 "attalus_hp": [(27.18,39.135),(27.10,39.26),(27.19,39.40),(27.13,39.55),(27.20,39.70),(27.33,39.80),HP],
 "hierax_hp":  [(28.04,38.49),(27.92,38.66),(27.86,38.90),(27.99,39.13),(27.93,39.38),(28.00,39.60),(27.82,39.79),(27.68,39.85),HP],
 "attalus_koloe": [(27.19,39.11),(27.36,39.06),(27.55,39.09),(27.74,39.01),(27.83,38.91),(27.82,38.79),(27.85,38.71),KOLOE],
 "hierax_koloe": [(28.04,38.49),(27.97,38.54),(27.91,38.57),(27.885,38.62),KOLOE]}
S = {k: army(v) for k, v in ROUTES.items()}
for k, g in S.items(): assert g.geom_type == "Polygon", k
print("gap HP %.3f  Koloe %.3f" % (S["attalus_hp"].distance(S["hierax_hp"]), S["attalus_koloe"].distance(S["hierax_koloe"])))
pickle.dump({k: list(g.exterior.coords)[:-1] for k, g in S.items()}, open("attal229.pkl", "wb"))
AR = []
for k in [("125","025"),("125","030"),("130","024")]:
    T = TL.get(k) or X.load_tile(*k); P = T["pol_by_index"]
    for e in T["par_entries"]:
        if e["areaType"] != 1 or e["dotPoint"] or not e["polyRefs"] or X.is_transient(e["polyRefs"], P): continue
        rs = [r for r in e["dateRanges"] if r["from"] <= -229.8 and (r["to"] == -1 or r["to"] > -229.8)]
        if not rs or "UNKNOWN" in rs[0]["name"]: continue
        try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        AR.append((rs[0]["name"], g))
for n, g in AR:
    for k, s in S.items():
        if n.startswith("Ptolemaic") and s.intersection(g).area > 1e-5: print("touches", n, k)
land = unary_union([g.buffer(0.005) for n, g in AR])
for k, s in S.items(): print(k, "off land %.1f%%" % (100 * s.difference(land).area / s.area), "pts", len(s.exterior.coords))
fig, ax = plt.subplots(1, 3, figsize=(20, 8))
for a, (title, stage) in zip(ax, [("-229.7 to -229.5", 1), ("-229.4 to -229.2", 2), ("from -229.2", 3)]):
    for n, g in AR:
        c = "#f4e8a0" if "Hierax" in n else "#a8d8a0" if "Pergam" in n else "#e4e4dc"
        if "Hierax" in n and ((stage >= 2 and "Hellespontine" in n) or (stage == 3 and "Lydia" in n)): c = "#a8d8a0"
        for q in getattr(g, "geoms", [g]):
            if hasattr(q, "exterior"): a.fill(*q.exterior.xy, color=c, lw=0); a.plot(*q.exterior.xy, color="#666655", lw=.4)
    if stage < 3:
        for k in (("attalus_hp", "hierax_hp") if stage == 1 else ("attalus_koloe", "hierax_koloe")):
            a.fill(*S[k].exterior.xy, color="#1f6f2a" if "attalus" in k else "#a0522d"); a.plot(*S[k].exterior.xy, "k", lw=.4)
    for nm, (u, v) in {"Pergamum": (27.18,39.12), "Sardis": (28.04,38.49), "Koloe": (28.0,38.63), "Thyatira": (27.84,38.92), "Cyzicus": (27.87,40.38)}.items(): a.plot(u, v, "ko", ms=3); a.annotate(nm, (u + .03, v), fontsize=9, weight="bold")
    if stage < 3: a.set_xlim(26.4, 29.0); a.set_ylim(38.2, 40.5)
    else: a.set_xlim(26.0, 31.5); a.set_ylim(36.8, 40.8)
    a.set_aspect(1.29); a.set_title(title)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\attalus229_draft.png", dpi=85)
