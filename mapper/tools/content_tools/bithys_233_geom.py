# -233 Bithys / Aratus (tile 125/020 only). Drafts only; never writes C:\My stuff\mapper.
#  fleet rerun  : Piraeus->Argos shape (PAR #534) -233.6..-233.5
#  new armies   : Bithys Argos->Phylace (S of Tegea) -233.5..-233.3 ; Aratus Megalopolis->Phylace -233.4..-233.3 (both heads centred on Phylace; Bithys head wider)
#  Aratus raid  : rerun sparta0446 (PAR #403) -233.3..-233.1 + new short extension Eleusis -> the Academy -233.2..-233.1
import sys, os, math
H = r"C:\My stuff\ClaudeTest\mapper"; sys.path.insert(0, H + r"\tools\content_tools"); sys.path.insert(0, H)
import export_polity_polygons as X
from iwa_lib import parse_iwa
from par_pol_range_edit import load, save, locate_par, par_set_ranges
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = H + r"\exports"
KY = 111.2; KX = 111.32*math.cos(math.radians(37.7)); fw = lambda p: (p[0]*KX, p[1]*KY); bw = lambda q: (q[0]/KX, q[1]/KY)
ARGOS = (22.7195, 37.6316); PHYLACE = (22.43, 37.31); MEGALOPOLIS = (22.1264, 37.4143); ELEUSIS = (23.5374, 38.0411); ACADEMY = (23.712, 38.003)
SHAPES = {   # key: (waypoints, base radius, head radius, file, name, colour, start, end, description)
 "bithys": ([ARGOS, (22.64, 37.54), (22.55, 37.50), (22.47, 37.455), (22.43, 37.40), PHYLACE], 4.9, 5.8, "macedon0233_1", "Kingdom of Macedonia - Army of Bithys", 36, -233.5, -233.3,
            "exp of Bithys (Macedonian general landed at Argos) from Argos via Tegea to (guess) Phylace, S of Tegea, against Aratus"),
 "aratus": ([MEGALOPOLIS, (22.22, 37.37), (22.33, 37.33), PHYLACE], 4.7, 4.6, "achaea0233_1", "Achaean League - Army of Aratus", 3, -233.4, -233.3,
            "exp of Aratus from (guess) Megalopolis to (guess) Phylace, defeated by Bithys"),
 "ext":    ([ELEUSIS, (23.60, 38.03), (23.66, 38.015), ACADEMY], 4.8, 4.8, "achaea0233_2", "Achaean League - Army of Aratus", 3, -233.2, -233.1,
            "ext exp of Aratus from Eleusis to the Academy near Athens (guess; extends the Eleusis raid shape)")}
def centreline(WAY):
    pts = [fw(WAY[0])]
    for a, b in zip(WAY, WAY[1:]):
        a, b = fw(a), fw(b); n = max(1, int(math.dist(a, b)/0.5)); pts += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(1, n+1)]
    for _ in range(80): pts = [pts[0]] + [((pts[i-1][0]+2*pts[i][0]+pts[i+1][0])/4, (pts[i-1][1]+2*pts[i][1]+pts[i+1][1])/4) for i in range(1, len(pts)-1)] + [pts[-1]]
    return pts
T = X.load_tile("125", "020"); land = []; lk = []
for e in T["par_entries"]:
    if e["areaType"] == 0 or not e["polyRefs"] or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    if any(d["from"] <= -233.3 < d["to"] for d in e["dateRanges"]):
        try:
            rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0])
            if g is not None and g.area*9800 < 150000: land.append(g.buffer(0))
        except Exception: pass
for grp in parse_iwa(M + r"\inwaters\125\IWA020.PRN"):
    if len(grp[0]["pts"]) > 2: lk.append(Polygon(grp[0]["pts"]).buffer(0))
to = lambda g: Polygon([fw(q) for q in g.exterior.coords]).buffer(0)
LANDK = unary_union([to(h) for g in land for h in getattr(g, "geoms", [g])]); LAKK = unary_union([to(h) for g in lk for h in getattr(g, "geoms", [g])])
OB = unary_union([box(*fw((21.8, 37.0)), *fw((24.0, 38.4))).difference(LANDK).buffer(-0.3).buffer(0.3), LAKK])
rings = {}; info = {}
for key, (WAY, R0, RH, fn, nm, col, a0, b0, desc) in SHAPES.items():
    pts = centreline(WAY); cum = [0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+math.dist(a, b))
    L = cum[-1]; out = []
    for i, p in enumerate(pts):
        a, b = pts[max(i-1, 0)], pts[min(i+1, len(pts)-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
        off = 1.2*max(0.0, math.sin(math.pi*cum[i]/L))**0.5*math.sin(2*math.pi*cum[i]/40+1.1); out.append((p[0]-dy/d*off, p[1]+dx/d*off))
    NEED = R0+0.4
    for it in range(400):
        bad = 0
        for i in range(1, len(out)-1):
            if cum[i] < 10 or cum[i] > L-6: continue
            p = Point(out[i]); d = p.distance(OB); inside = d == 0
            if inside or d < NEED:
                q = nearest_points(p, OB.boundary)[1]; vx, vy = p.x-q.x, p.y-q.y; n = math.hypot(vx, vy) or 1
                step = min(1.0, n+NEED) if inside else min(0.6, NEED-d); sg = -1 if inside else 1
                out[i] = (out[i][0]+sg*vx/n*step, out[i][1]+sg*vy/n*step); bad += 1
        if not bad: break
        out = [out[0]] + [((out[i-1][0]+2*out[i][0]+out[i+1][0])/4, (out[i-1][1]+2*out[i][1]+out[i+1][1])/4) for i in range(1, len(out)-1)] + [out[-1]]
    cum = [0]
    for a, b in zip(out, out[1:]): cum.append(cum[-1]+math.dist(a, b))
    L = cum[-1]
    rad = lambda s: R0 + (RH-R0)*max(0, (s-(L-12)))/12 + 0.25*math.sin(2*math.pi*4*s/L) if s > L-12 else R0 + 0.25*math.sin(2*math.pi*4*s/L)
    G = unary_union([Point(p).buffer(rad(s), resolution=10) for p, s in zip(out, cum)])
    S = orient(G.simplify(0.45), -1.0); assert S.geom_type == "Polygon" and not S.interiors, S.geom_type
    ring = [tuple(round(v, 4) for v in bw(q)) for q in list(S.exterior.coords)[:-1]]
    ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; rings[key] = ring
    P = Polygon([fw(q) for q in ring])
    info[key] = (L, len(ring), P.difference(LANDK).area, P.intersection(LAKK).area, 2*P.area/P.length)
    print("%-6s centreline %.0f km (%.1f d) pts %d sea overlap %.1f km2 lake overlap %.1f km2 mean width %.1f km, tight %d" % ((key,) + (L, L/16.09) + info[key][1:] + (bad,)))
fig, ax = plt.subplots(figsize=(11, 9))
for g in getattr(unary_union([Polygon(bw(q) for q in (list(h.exterior.coords))) for h in getattr(LANDK, "geoms", [LANDK])]), "geoms", []): ax.fill(*g.exterior.xy, color="#eeeecc")
for g in getattr(LAKK, "geoms", [LAKK]):
    if not g.is_empty: ax.fill(*zip(*[bw(q) for q in g.exterior.coords]), color="#9ecae1")
for k, c in (("bithys", "tab:red"), ("aratus", "tab:blue"), ("ext", "tab:green")): ax.fill(*zip(*rings[k]), color=c, alpha=.55, label=k)
for nm, p in (("Argos", ARGOS), ("Phylace?", PHYLACE), ("Megalopolis", MEGALOPOLIS), ("Eleusis", ELEUSIS), ("Academy", ACADEMY), ("Tegea", (22.4207, 37.4553))): ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=8, xytext=(3, 3), textcoords="offset points")
ax.legend(); ax.set_xlim(21.9, 23.9); ax.set_ylim(37.1, 38.2); ax.set_aspect(KY/KX); plt.savefig(EXP + r"\bithys_233_preview.png", dpi=100)
import pickle; pickle.dump(rings, open(os.path.join(os.environ.get("TMPD", EXP), "bithys_rings.pkl"), "wb")) if False else None
if "--write" not in sys.argv: sys.exit()
FLEET = (-233.6, -233.5, "Kingdom of Macedonia - Naval expedition", 17); RAID = (-233.3, -233.1, "Achaean League - Army of Aratus", 3)
src_p = M + r"\pols\125\POL020.PRN"; src_a = M + r"\polareas\125\PAR020.ASC"
raw = open(src_p, "rb").read(); assert raw.endswith(b"\r\n\x1a"); body = raw[:-1].split(b"\r\n")[:-1]
Pa = X.parse_cst_pol_full(X.read_lines(src_p)); cnt = int(body[0]); assert cnt == max(Pa) == len(Pa)
lines = load(src_a); Ea = X.parse_par_full(X.read_lines(src_a)); hdr = int(lines[next(i for i, l in enumerate(lines) if l.strip())]); assert hdr == len(Ea)
for en, new in ((534, FLEET), (403, RAID)):
    old = [r[:4] for r in locate_par(lines)[en]["ranges"]]; assert not any(r[0] < new[1] and new[0] < r[1] for r in old), (en, old)
    lines = par_set_ranges(lines, en, sorted(old + [new]))
first = next(i for i, l in enumerate(lines) if l.strip()); lab = max(e["entryIndex"] for e in Ea)
lines[first] = lines[first].replace(b"%d" % hdr, b"%d" % (hdr+3), 1); body[0] = body[0].replace(b"%d" % cnt, b"%d" % (cnt+3), 1)
while not lines[-1].strip(): lines.pop()
rows = {}
for n, key in enumerate(("bithys", "aratus", "ext")):
    WAY, R0, RH, fn, nm, col, a0, b0, desc = SHAPES[key]; ring = rings[key]; pol = cnt+1+n; lab += 1
    open(EXP + "\\" + fn + ".txt", "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
    body += [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    lines += [b" %d " % lab, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (a0, b0), nm.encode(), (b"%d" % col), b" 1 ", b"   %d  ,  0" % (1000+pol)]
    rows[key] = (pol, lab)
dp = EXP + r"\POL020_125_bithys233_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
dq = EXP + r"\PAR020_125_bithys233_draft.ASC"; save(dq, lines)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); Eb = X.parse_par_full(X.read_lines(dq))
print("POL", len(Pa), "->", len(Pb), all(Pa[k] == Pb[k] for k in Pa), "| PAR", len(Ea), "->", len(Eb), "old entries changed:", [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b], "new:", rows)
D = "12/18/2026"; S = SHAPES
tr = [[6176, D, "greeks0418_1", FLEET[0], FLEET[1], "rerun naval exp of Macedon (Bithys' army) from (guess) Piraeus to Argos", "125/20", 448, 534],
      [6177, D, S["bithys"][3], S["bithys"][6], S["bithys"][7], S["bithys"][8], "125/20", rows["bithys"][0], rows["bithys"][1]],
      [6178, D, S["aratus"][3], S["aratus"][6], S["aratus"][7], S["aratus"][8], "125/20", rows["aratus"][0], rows["aratus"][1]],
      [6179, D, "sparta0446", RAID[0], RAID[1], "rerun exp of Aratus from (Corinth) thru Megara into Attica to Eleusis (fourth of several)", "125/20", 303, 403],
      [6180, D, S["ext"][3], S["ext"][6], S["ext"][7], S["ext"][8], "125/20", rows["ext"][0], rows["ext"][1]]]
ac = [[13153 + i, D, r[3], r[2], r[5], r[4], "125/20"] for i, r in enumerate(tr)]
open(EXP + r"\transients_rows_bithys233.tsv", "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in tr))
open(EXP + r"\actions_rows_bithys233.tsv", "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in ac))
open(EXP + r"\admins_row_bithys233.tsv", "w", newline="").write("Macedon\tKingdom of Macedonia - Army of Bithys\t36\t\t-233.5\t\r\n")
