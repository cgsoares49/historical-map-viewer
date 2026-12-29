# render the dard279 DRAFT files at three dates with lit borders (look only)
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from par_pol_range_edit import locate_pol
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
E = X.parse_par_full(X.read_lines(EXP + r"\PAR018_130_dard279c_draft.ASC"))
L = X.read_lines(EXP + r"\POL018_130_dard279c_draft.PRN"); P = X.parse_cst_pol_full(L); LP = locate_pol([l.encode("latin-1") for l in L])
CST = TL[("130", "018")]["cst_by_index"]
fig, ax = plt.subplots(1, 3, figsize=(18, 6))
def colr(n):
    for k, c in (("Kingdom of Dardania", "#34708f"), ("Scordisci", "#e0a0a0"), ("Illyrian", "#b0c8e8"), ("Macedon", "#e8e4a8"), ("Odrysia", "#d8c0d8"), ("Thrace", "#b8a080")):
        if k in n: return c
for a, t in zip(ax, (-279.0, -229.5, -229.0)):
    for e in E:
        if e["areaType"] != 1 or e["dotPoint"] or not e["polyRefs"] or X.is_transient(e["polyRefs"], P): continue
        d = [r for r in e["dateRanges"] if r["from"] < t and (r["to"] == -1 or t <= r["to"])]
        if not d or not colr(d[0]["name"]): continue
        r, _ = X.build_combined_ring(e["polyRefs"], CST, P); g = X.ring_to_polygon(r, [0])
        if g is None or g.is_empty: continue
        for q in getattr(g.buffer(0), "geoms", [g.buffer(0)]): a.fill(*zip(*q.exterior.coords), color=colr(d[0]["name"]), lw=0)
    for n, v in LP.items():
        if any(f > -9000 and f != -9998.0 and f < t and (to == -1 or t <= to) for f, to, _ in v["ranges"]): a.plot(*zip(*P[n]["points"]), color="black", lw=.8)
    for e in E:
        if e["dotPoint"] and any(r["from"] < t and (r["to"] == -1 or t <= r["to"]) and r["name"] in ("Celts", "Dardani") for r in e["dateRanges"]):
            a.plot(*e["dotPoint"], "o", color="white", mec="black")
    a.set_xlim(20.6, 23.6); a.set_ylim(40.8, 43.0); a.set_aspect(1.35); a.set_title("date %.1f" % t)
plt.tight_layout(); plt.savefig(EXP + r"\dard279c_verify.png", dpi=80)
