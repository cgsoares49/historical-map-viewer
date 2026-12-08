r"""seleucus0237_1 (-237.6..-237.4): Ecbatana -> Rhagae/Europus -> Zadrakarta.
RERUNS (extra date range): PAR 120/045 #371, 125/045 #194, 125/050 #37 (Persian chain Ecbatana-Rhagae, -521) and
125/050 #44 (Alexander -330, west across Hyrcania to Zadrakarta). NEW: one link Rhagae -> west end of #44 (125/050).
Drafts only (mapper/exports)."""
import math, difflib
import par_pol_range_edit as P
import iwa_lib
X = P.X
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; X.DATA_DIR = M
NEW = (-237.6, -237.4, "Seleucid Kingdom - Army of Seleucus II", 27)
K = math.cos(math.radians(35.8))
km = lambda g: affinity.scale(g, 111.32 * K, 111.0, origin=(0, 0))
deg = lambda g: affinity.scale(g, 1 / (111.32 * K), 1 / 111.0, origin=(0, 0))
POLS = X.parse_cst_pol_full(X.read_lines(M + "/pols/125/POL050.PRN"))
P44 = Polygon(POLS[31]["points"]).buffer(0); P37 = Polygon(POLS[25]["points"]).buffer(0)

# link: centreline from inside the Rhagae end of #37 to inside the west end of #44
line = km(LineString([(51.47, 35.62), (51.545, 35.755), (51.575, 35.935), (51.655, 36.10), (51.70, 36.24), (51.80, 36.365), (51.92, 36.39)]))
half = km(P44).area / (km(P44).length / 2) / 2
U = line.buffer(half, quad_segs=5).simplify(0.25)
ring = [(round(x, 4), round(y, 4)) for x, y in deg(U).exterior.coords][:-1]
G = Polygon(ring); assert G.is_valid and 50 <= G.bounds[0] and G.bounds[2] <= 55
print("#44 mean width %.1f km | link %d pts, %.0f km long, touches #37 %s #44 %s" % (half * 2, len(ring), line.length, G.intersects(P37), G.intersects(P44)))
lakes = [Polygon(g[0]["pts"]).buffer(0) for g in iwa_lib.parse_iwa(M + "/inwaters/125/IWA050.PRN") if len(g[0]["pts"]) > 2]
print("link lake overlap km2 %.1f" % sum(km(G.intersection(l)).area for l in lakes))
open(EXP + "/seleucus0237_1.txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))

# new POL block
raw = open(M + "/pols/125/POL050.PRN", "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; first = [i for i, l in enumerate(body) if l.strip()][0]; npol = int(body[first])
assert npol == len(POLS) == max(POLS)
body[first] = body[first].replace(str(npol).encode(), str(npol + 1).encode(), 1)
body += [b" 1             %d " % (npol + 1), b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
pd = EXP + "/POL050_125_seleucus237_draft.PRN"; open(pd, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
B = X.parse_cst_pol_full(X.read_lines(pd)); print("POL 125/050 %d -> %d | old unchanged %s" % (len(POLS), len(B), all(POLS[k] == B[k] for k in POLS)))

def add_range(lines, entry):
    loc = P.locate_par(lines)[entry]; rs = loc["ranges"]
    assert not any(a < NEW[1] and NEW[0] < b and n != "UNKNOWN" for a, b, n, c, _ in rs), (entry, rs)
    assert all(r[0] < NEW[0] for r in rs), ("not the latest range", entry, rs)
    last = rs[-1][4][2]
    block = [b"%.1f   ,   %.1f" % (NEW[0], NEW[1]), NEW[2].encode(), b"%d" % NEW[3]]
    out = lines[:last + 1] + block + lines[last + 1:]
    out[loc["nr_line"]] = (" %d " % (len(rs) + 1)).encode()
    return out

for band, lo, entries in (("120", "045", [371]), ("125", "045", [194]), ("125", "050", [37, 44])):
    src = "%s/polareas/%s/PAR%s.ASC" % (M, band, lo); dst = "%s/PAR%s_%s_seleucus237_draft.ASC" % (EXP, lo, band)
    L = P.load(src); A = X.parse_par_full(X.read_lines(src)); n = len(A)
    first = P._nonblank(L)[0]; assert int(L[first]) == n and len(P.locate_par(L)) == n
    for e in entries: L = add_range(L, e)
    newlabel = None
    if (band, lo) == ("125", "050"):
        newlabel = max(a["entryIndex"] for a in A) + 1; assert newlabel == n + 1
        while not L[-1].strip(): L.pop()
        L[first] = L[first].replace(str(n).encode(), str(n + 1).encode(), 1)
        L += [s.encode() for s in (" %d " % newlabel, "   1", " 1 ", "%.1f   ,   %.1f" % NEW[:2], NEW[2], "%d" % NEW[3], " 1 ", "   %d  ,  0" % (1000 + npol + 1))]
    P.save(dst, L)
    Bp = X.parse_par_full(X.read_lines(dst)); d = open(dst, "rb").read()
    changed = [a["entryIndex"] for a, b in zip(A, Bp) if a != b]
    assert sorted(changed) == sorted(entries) and len(Bp) == n + (1 if newlabel else 0), changed
    print("PAR %s/%s: %d -> %d | changed %s%s | bare LF %d | ends ok %s" % (band, lo, n, len(Bp), changed, " | new #%d -> POL %d" % (newlabel, npol + 1) if newlabel else "",
          d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))

# preview of the whole march at -237.45
rl = [0]; fig, ax = plt.subplots(figsize=(16, 7.5))
chain = []
for band, lo, e in (("120", "045", 371), ("125", "045", 194), ("125", "050", 37), ("125", "050", 44)):
    T = X.load_tile(band, lo); E = {a["entryIndex"]: a for a in T["par_entries"]}
    chain.append(Polygon(X.build_combined_ring(E[e]["polyRefs"], T["cst_by_index"], T["pol_by_index"])[0]).buffer(0))
for lo in ("045", "050", "055"):
    for c in X.parse_cst_pol_full(X.read_lines(M + "/coasts/125/CST%s.PRN" % lo)).values(): ax.plot(*zip(*c["points"]), color="gray", lw=.6)
for lo, ids in (("050", (19, 21, 36, 37)), ("055", (28, 29))):
    Pp = X.parse_cst_pol_full(X.read_lines(M + "/pols/125/POL%s.PRN" % lo))
    for k in ids: ax.plot(*zip(*Pp[k]["points"]), color="red", lw=1.5)
for g in chain: ax.fill(*g.exterior.xy, color="#8e44ad", alpha=.75)
ax.fill(*G.exterior.xy, color="#e67e22", alpha=.85)
total = [Point(48.52, 34.80)]
for nm, p in (("Ecbatana", (48.52, 34.80)), ("Rhagae / Europus", (51.44, 35.59)), ("Hekatompylos", (54.03, 35.96)), ("Zadrakarta (guess)", (54.43, 36.84))):
    ax.plot(*p, "k*", ms=9); ax.text(p[0] - .2, p[1] + .09, nm)
ax.set_xlim(48.2, 55.4); ax.set_ylim(34.5, 37.3); ax.set_aspect(1 / K); plt.tight_layout(); plt.savefig(EXP + "/seleucus0237_1_preview.png", dpi=100)
total_km = sum(km(g).length / 2 for g in chain) + line.length
print("approx march %.0f km" % total_km)
open(EXP + "/transients_rows_seleucus0237_1.tsv", "w", newline="").write(
    "6148\t12/8/2026\tseleucus0237_1\t-237.6\t-237.4\texp of Seleucus II from (guess) Ecbatana against Parthians in Seleucid territory thru Europus to (guess) Zadrakarta\t"
    "120/45\t359\t371\t125/45\t228\t194\t125/50\t25\t37\t125/50\t%d\t%d\t125/50\t31\t44\r\n" % (npol + 1, len(Bp)))
