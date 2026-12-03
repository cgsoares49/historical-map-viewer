r"""A 13098 rome0237_2 draft: consular army from Ligurian dot #44 -> Bononia -> head at END (12.17, 44.25), -237.5..-237.3.
Chain = NEW west piece dot #44 -> Bononia (130/006) + REUSE PAR 130/006 #114 (POL 82, rome0238_1a Bononia..lon 12.0, rerun range) + NEW east cap (130/012) on the EXISTING chord pair of rome0238_1a&b.
Swerve (centreline clearance = body radius + margin from lakes), never pinch. Writes drafts to exports (never C:\My stuff\mapper): POL006/POL012/PAR006/PAR012 *_130_rome237b_draft.*, digin rome0237_2a/2b.txt, preview."""
import sys, os, math, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import rome237_ext as E
import export_polity_polygons as X
import shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
fw, bw, km, XB = E.fw, E.bw, E.km, E.XB
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; HERE = os.path.dirname(os.path.abspath(__file__))
A0, A1 = -237.5, -237.3; NAME = "Roman Republic - Consular army"; COL = 15
AMP, WL, PH, TOL = 2.0, 55.0, 2.1, 0.5
LAND = E.load_land(); LAK = E.load_lakes(); SEA = LAND.boundary; OBST = unary_union([SEA, LAK]) if not LAK.is_empty else SEA
ok = LAND.buffer(-E.CLR).difference(LAK.buffer(E.RNEED)); shapely.prepare(ok)
# ---- existing pieces: rome0238_1a (PAR 130/006 #114 = POL 82) and 1b (PAR 130/012 #862 = POL 864) ----
T6 = X.load_tile("130", "006"); T12 = X.load_tile("130", "012")
P114 = E.tile_poly(T6, next(e for e in T6["par_entries"] if e["entryIndex"] == 114)); P862 = E.tile_poly(T12, next(e for e in T12["par_entries"] if e["entryIndex"] == 862))
pol82 = X.parse_cst_pol_full(X.read_lines(M + r"\pols\130\POL006.PRN"))[82]["points"]
pair = sorted(q for q in pol82 if q[0] == 12.0); assert len(pair) == 2, pair
print("existing chord pair at lon 12.0:", pair, "chord length %.1f km" % km(fw(pair[0]), fw(pair[1])))
# ---- new west piece: dot #44 -> Bononia ----
way = E.astar(fw(E.DOT44), fw(E.BONONIA), ok); pts = E.dens(way); n = len(pts)
pts = E.smooth(pts, 6); cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + km(a, b))
L = cum[-1]; out = []
for i, p in enumerate(pts):
    a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
    env = math.sin(math.pi * cum[i] / L) ** 0.5
    off = AMP * env * (math.sin(2 * math.pi * cum[i] / WL + PH) + 0.5 * math.sin(2 * math.pi * cum[i] / (WL * 0.37) + PH * 2.1)) / 1.5
    q = (p[0] - dy / d * off, p[1] + dx / d * off); out.append(q if Point(q).distance(OBST) >= E.RNEED else p)
out = E.smooth(out, 4)
def swerve(pts, need, iters=400):
    pts = list(pts)
    for it in range(iters):
        bad = 0
        for i in range(1, len(pts) - 1):
            p_ = Point(pts[i]); d_ = p_.distance(OBST)
            if d_ < need:
                a_, b_ = nearest_points(p_, OBST); vx, vy = p_.x - b_.x, p_.y - b_.y; nr = math.hypot(vx, vy) or 1
                pts[i] = (pts[i][0] + vx / nr * (need - d_) * 1.1, pts[i][1] + vy / nr * (need - d_) * 1.1); bad += 1
        if bad == 0: break
        pts = E.smooth(pts, 1)
    worst = min(Point(q).distance(OBST) for q in pts[1:-1]); print("swerve: iterations %d, min centreline clearance %.2f km (need %.2f)" % (it, worst, need)); assert worst >= need - 0.05
    return pts
out = swerve(out, E.RNEED); out[0] = fw(E.DOT44); out[-1] = fw(E.BONONIA)
cum = [0]
for a, b in zip(out, out[1:]): cum.append(cum[-1] + km(a, b))
L = cum[-1]; r = []
for i in range(n):
    s = cum[i] / L; r.append(E.R0 + E.WOB * math.sin(2 * math.pi * (5 * s) + PH) + 0.5 * E.WOB * math.sin(2 * math.pi * (13 * s) + 1.7))   # constant width, never shrunk
for _ in range(8): r = [r[0]] + [(r[i - 1] + 2 * r[i] + r[i + 1]) / 4 for i in range(1, n - 1)] + [r[-1]]
for i in range(n):
    ds = cum[i]; de = L - cum[i]
    if ds < 6: f = 1 - ds / 6; r[i] = r[i] * (1 - f) + E.RTAIL * f
    if de < 6: f = 1 - de / 6; r[i] = r[i] * (1 - f) + E.RHEAD * f
r[0] = E.RTAIL; r[-1] = E.RHEAD
GW = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert GW.geom_type == "Polygon", GW.geom_type
SW = orient(GW.simplify(TOL), -1.0); co = list(SW.exterior.coords)[:-1]
k = min(range(len(co)), key=lambda i: km(co[i], (fw(E.DOT44)[0] - 1.0, fw(E.DOT44)[1] - E.RTAIL))); co = co[k:] + co[:k]
Wr = [(round(bw(q)[0], 4), round(bw(q)[1], 4)) for q in co]; PW = Polygon([fw(q) for q in Wr]).buffer(0)
# ---- new east cap on the existing chord pair ----
cen = ((pair[0][0] + pair[1][0]) / 2, (pair[0][1] + pair[1][1]) / 2); c0 = fw(cen); c1 = fw(E.END); half = km(fw(pair[0]), fw(pair[1])) / 2
circ = []
for t in [i / 40 for i in range(41)]:
    rr = half * (1 - t) + E.RHEAD * t; circ.append(Point(c0[0] + (c1[0] - c0[0]) * t, c0[1] + (c1[1] - c0[1]) * t).buffer(rr, resolution=12))
GC = unary_union(circ).intersection(box(XB, -1e5, 1e5, 1e5)); assert GC.geom_type == "Polygon", GC.geom_type
GCs = orient(GC.simplify(0.2), -1.0); cc = list(GCs.exterior.coords)[:-1]
for i, q in enumerate(cc):                                  # snap the two vertices on the tile line to the EXISTING pair
    if abs(q[0] - XB) < 0.05: cc[i] = fw(pair[0] if abs(bw(q)[1] - pair[0][1]) < abs(bw(q)[1] - pair[1][1]) else pair[1])
cc = [q for q in cc]; on = [i for i, q in enumerate(cc) if abs(q[0] - XB) < 0.01]; assert len(on) == 2, (on, [bw(q) for q in cc])
k = min(range(len(cc)), key=lambda i: km(cc[i], c1)); cc = cc[k:] + cc[:k]
Er = [(round(bw(q)[0], 4), round(bw(q)[1], 4)) for q in cc]; PE = Polygon([fw(q) for q in Er]).buffer(0)
assert sorted(q for q in Er if q[0] == 12.0) == pair, (sorted(q for q in Er if q[0] == 12.0), pair)
# ---- checks ----
def widths(O, nn, G, step=20):
    ws = []
    for i in range(0, nn, step):
        a = O[max(i - 1, 0)]; b = O[min(i + 1, nn - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
        ws.append(round(LineString([(O[i][0] + dy / d * 20, O[i][1] - dx / d * 20), (O[i][0] - dy / d * 20, O[i][1] + dx / d * 20)]).intersection(G).length, 1))
    return ws
print("WEST piece: centreline %.0f km, %d pts, valid %s, area %.0f km2, outside land %.2f, lake overlap %.3f, min dist lakes %.2f km" % (L, len(Wr), PW.is_valid, PW.area, PW.difference(LAND).area, PW.intersection(LAK).area, PW.distance(LAK) if not LAK.is_empty else 99))
print("   width samples every ~10 km:", widths(out, n, PW))
print("EAST cap: %d pts, valid %s, area %.0f km2, chord pair %s, outside land %.2f, lake overlap %.3f; head centre inside %s, head covers END %s" % (len(Er), PE.is_valid, PE.area, pair, PE.difference(LAND).area, PE.intersection(LAK).area, PE.contains(Point(fw(E.END))), PE.contains(Point(fw(E.END)))))
chain = unary_union([PW, P114, PE]); print("chain PW + #114 + cap: one connected polygon %s | PW head vs #114 overlap %.0f km2 | cap vs #114 overlap %.1f km2 | cap vs #862 overlap %.0f km2" % (chain.geom_type == "Polygon", PW.intersection(P114).area, PE.intersection(P114).area, PE.intersection(P862).area))
tot = L + km(fw(E.BONONIA), fw(E.END)); print("total march dot #44 -> Bononia -> END: about %.0f km (%.1f days at 16.09 km/d)" % (tot, tot / 16.09))
pickle.dump({"Wr": Wr, "Er": Er, "pair": pair}, open(os.path.join(HERE, "rome237_ext_rings.pkl"), "wb"))

# ---- draft files ----
sys.path.insert(0, HERE)
from par_pol_range_edit import load, save, locate_par
def digin(nm, ring): open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))
digin("rome0237_2a", Wr); digin("rome0237_2b", Er)
def pol_draft(tile, ring):
    src = M + r"\pols\130\POL%s.PRN" % tile; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
    body = raw[:-1].split(b"\r\n")[:-1]; cnt = int(body[0]); assert b" 1             %d " % cnt in body
    body[0] = body[0].replace(str(cnt).encode(), str(cnt + 1).encode(), 1)
    new = [b" 1             %d " % (cnt + 1), b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    open(EXP + r"\POL%s_130_rome237b_draft.PRN" % tile, "wb").write(b"\r\n".join(body + new) + b"\r\n\x1a"); return cnt + 1, src
import re
def add_range_like_last(lines, entry, a, b):
    loc = locate_par(lines)[entry]; last = loc["ranges"][-1]; assert last[2] == NAME and last[3] == COL and last[1] < a, (entry, last[:4])
    l1, l2, l3 = last[4]; nums = re.findall(rb"-?\d+\.\d+", lines[l1]); assert len(nums) == 2
    line1 = lines[l1].replace(nums[0], b"%.1f" % a, 1); line1 = line1[:line1.rfind(nums[1])] + b"%.1f" % b + line1[line1.rfind(nums[1]) + len(nums[1]):]
    nl = loc["nr_line"]; cnt_line = re.sub(rb"\d+", b"%d" % (len(loc["ranges"]) + 1), lines[nl], count=1); out_ = list(lines); out_[nl] = cnt_line
    return out_[:l3 + 1] + [line1, lines[l2], lines[l3]] + out_[l3 + 1:]
def par_draft(tile, pol, rerun=None):
    src = M + r"\polareas\130\PAR%s.ASC" % tile; Ex = X.parse_par_full(X.read_lines(src)); cnt = len(Ex); assert max(e["entryIndex"] for e in Ex) == cnt
    body = load(src)
    if rerun: body = add_range_like_last(body, rerun, A0, A1)
    first = [i for i, l in enumerate(body) if l.strip()][0]; assert body[first].strip() == str(cnt).encode(); body[first] = body[first].replace(str(cnt).encode(), str(cnt + 1).encode(), 1)
    body += [(" %d " % (cnt + 1)).encode(), b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A0, A1), NAME.encode(), b"%d" % COL, b" 1 ", b"   %d  ,  0" % (1000 + pol)]
    save(EXP + r"\PAR%s_130_rome237b_draft.ASC" % tile, body); return cnt + 1, src
p6, s6 = pol_draft("006", Wr); p12, s12 = pol_draft("012", Er); a6, t6 = par_draft("006", p6, rerun=114); a12, t12 = par_draft("012", p12)
print("\nPOL 130/006 #%d (%d pts) PAR 130/006 #%d (+ rerun range on #114, POL 82) | POL 130/012 #%d (%d pts) PAR 130/012 #%d" % (p6, len(Wr), a6, p12, len(Er), a12))
open(EXP + r"\transients_cells_rome0237_2.tsv", "w", newline="").write("tile1\t1 POL#\t1 PAR#\tTile2\t2 POL#\t2 PAR#\tTile3\t3 POL#\t3 PAR#\r\n130/6\t%d\t%d\t130/6\t82\t114\t130/12\t%d\t%d\r\n" % (p6, a6, p12, a12))
print("== verification")
for tile, pn, an, ps, ts in (("006", p6, a6, s6, t6), ("012", p12, a12, s12, t12)):
    pd = EXP + r"\POL%s_130_rome237b_draft.PRN" % tile; ad = EXP + r"\PAR%s_130_rome237b_draft.ASC" % tile
    A = X.parse_cst_pol_full(X.read_lines(ps)); B = X.parse_cst_pol_full(X.read_lines(pd)); d = open(pd, "rb").read()
    print("POL 130/%s: %d -> %d | old unchanged %s | new %s | bareLF %d last byte %d" % (tile, len(A), len(B), all(A[k] == B[k] for k in A), [(k, B[k]["dateRanges"], len(B[k]["points"])) for k in B if k not in A], d.count(b"\n") - d.count(b"\r\n"), d[-1]))
    Ea = X.parse_par_full(X.read_lines(ts)); Eb = X.parse_par_full(X.read_lines(ad)); d2 = open(ad, "rb").read()
    print("PAR 130/%s: %d -> %d | changed existing %s | bareLF %d last byte %d" % (tile, len(Ea), len(Eb), [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b], d2.count(b"\n") - d2.count(b"\r\n"), d2[-1]))
    for e in Eb:
        if e["entryIndex"] == an or (tile == "006" and e["entryIndex"] == 114): print("    #%d refs %s ranges %s | transient POL %s" % (e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]][-2:], all(B[r - 1000]["dateRanges"] == [(-9999.0, -9998.0)] for r, f in e["polyRefs"] if (r - 1000) in B and (r - 1000) != 82)))
# ---- preview ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(13, 6.5))
for g in (LAND.geoms if hasattr(LAND, "geoms") else [LAND]):
    xs, ys = zip(*[bw(q) for q in g.exterior.coords]); ax.fill(xs, ys, color="#eeeecc")
if not LAK.is_empty:
    for g in (LAK.geoms if hasattr(LAK, "geoms") else [LAK]):
        xs, ys = zip(*[bw(q) for q in g.exterior.coords]); ax.fill(xs, ys, color="#9ecae1")
def drawp(P, col, lab, a=.3):
    xs, ys = zip(*[bw(q) for q in P.exterior.coords]); ax.fill(xs, ys, color=col, alpha=a); ax.plot(xs, ys, color=col, lw=1, label=lab)
for T, ents, lab, col in ((T12, (807,), "Boii/Senone SE block (130/012 #807)", "tab:blue"), (T6, (99,), "Boii (130/006 #99)", "tab:blue"), (T12, (809,), "Ariminum colony", "gold")):
    for e in T["par_entries"]:
        if e["entryIndex"] in ents and e["areaType"] == 1:
            rg, h = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); xs, ys = zip(*rg); ax.fill(xs, ys, alpha=.12, color=col); ax.plot(xs, ys, color=col, lw=.5)
for T, ents in ((T6, (119, 120)), (T12, (864,))):
    for e in T["par_entries"]:
        if e["entryIndex"] in ents:
            rg, h = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); xs, ys = zip(*rg); ax.fill(xs, ys, alpha=.18, color="tab:gray"); ax.plot(xs, ys, color="gray", lw=.5)
drawp(P114, "tab:red", "REUSED #114 (rome0238_1a, rerun)", .25); drawp(PW, "tab:green", "NEW west piece dot #44 -> Bononia (%d pts)" % len(Wr), .35); drawp(PE, "tab:purple", "NEW east cap (%d pts)" % len(Er), .4)
ax.axvline(12.0, color="k", ls="--", lw=.8)
for nm, p in (("dot #44", E.DOT44), ("Bononia", E.BONONIA), ("END 12.17,44.25", E.END), ("Mutina", (10.93, 44.65)), ("Parma", (10.33, 44.80)), ("Ariminum", (12.5632, 44.059)), ("Ravenna", (12.2, 44.42))):
    ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, xytext=(3, 3), textcoords="offset points", fontsize=8)
ax.set_xlim(8.9, 12.9); ax.set_ylim(43.95, 45.0); ax.set_aspect(1 / math.cos(math.radians(44.5))); ax.grid(alpha=.3); ax.legend(loc="lower left", fontsize=7)
plt.tight_layout(); plt.savefig(EXP + r"\rome0237_2_preview.png", dpi=95)
