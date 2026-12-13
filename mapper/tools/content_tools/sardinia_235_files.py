r"""-235 Sardinia drafts. Sea: Ostia stub (130/012 #863) + NEW 130/006 piece + old 125/005 #32 (40N->Caralis). Army: ring from
sardinia_army_235.py into 125/005. Never writes C:\My stuff\mapper."""
import sys, os, math, pickle, difflib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from par_pol_range_edit import load, save, locate_par, par_set_ranges
from shapely.geometry import Polygon
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
S0, S1, A0, A1 = -235.7, -235.3, -235.6, -235.4   # fleet stays until the army has left
NAVY, NCOL, ARMY, ACOL = "Roman Republic - Consular naval expedition", 56, "Roman Republic - Consular army", 15
KX, KY = 111.32 * math.cos(math.radians(40.7)), 110.57
fw = lambda p: (p[0] * KX, p[1] * KY); bw = lambda p: (round(p[0] / KX, 4), round(p[1] / KY, 4))

# ---- new sea piece: cubic Bezier between the two existing chords ----
AN, AS = (12.0, 41.4366), (12.0, 41.3324)      # chord shared with #863
BW, BE = (9.7833, 40.0), (9.8767, 40.0)        # chord shared with #32
P0 = fw((12.0, 41.3845)); P3 = fw((9.83, 40.0))
d = (fw((12.0, 41.3845))[0] - fw((12.29, 41.73))[0], fw((12.0, 41.3845))[1] - fw((12.29, 41.73))[1]); d = (d[0] / math.hypot(*d), d[1] / math.hypot(*d))
P1 = (P0[0] + d[0] * 90, P0[1] + d[1] * 90); P2 = (P3[0] + 0.01 * 80, P3[1] + 80)
def bez(t): return tuple((1-t)**3*P0[i] + 3*(1-t)**2*t*P1[i] + 3*(1-t)*t*t*P2[i] + t**3*P3[i] for i in range(2))
N = 16; nw, se = [], []
for k in range(1, N):
    t = k / N; p, a, b = bez(t), bez(t - 0.005), bez(t + 0.005); dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy); h = 4.3
    nw.append(bw((p[0] + dy/L*h, p[1] - dx/L*h))); se.append(bw((p[0] - dy/L*h, p[1] + dx/L*h)))
if nw[0][1] < se[0][1]: nw, se = se, nw
sea = [AN] + nw + [BW, BE] + se[::-1] + [AS]
army = pickle.load(open(os.path.join(HERE, "sardinia_army_235_ring.pkl"), "rb"))["ring"]
assert Polygon(sea).is_valid, "sea ring invalid"
T6 = X.load_tile("130", "006")
land = 0.0
for c in T6["cst_by_index"].values():
    if len(c["points"]) > 2: land += Polygon(c["points"]).buffer(0).intersection(Polygon(sea)).area
S = Polygon([fw(q) for q in sea])
print("sea piece: %d pts, %.0f km long, mean width %.1f km, coast-ring overlap %.5f deg2, lon %.2f..%.2f lat %.2f..%.2f" % (
    len(sea), sum(math.dist(bez(k/50), bez((k+1)/50)) for k in range(50)), 2*S.area/S.length, land, min(q[0] for q in sea), max(q[0] for q in sea), min(q[1] for q in sea), max(q[1] for q in sea)))
for nm, ring in (("rome0235_2", sea), ("rome0235_3", army)):
    open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))

def add_pol(la, lo, ring, out):
    src = M + r"\pols\%s\POL%s.PRN" % (la, lo); raw = open(src, "rb").read()
    A = X.parse_cst_pol_full(X.read_lines(src)); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
    body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); cnt = int(body[0]); assert cnt == len(A) == max(A), (cnt, len(A), max(A))
    body[0] = body[0].replace(str(cnt).encode(), str(cnt + 1).encode(), 1); no = cnt + 1
    body += [b" 1             %d " % no, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    p = EXP + "\\" + out; open(p, "wb").write(b"\r\n".join(body) + end)
    B = X.parse_cst_pol_full(X.read_lines(p)); d_ = open(p, "rb").read()
    print("POL %s/%s %d -> %d | old unchanged %s | new #%d %d pts | bareLF %d, src ends ctrl-Z %s" % (la, lo, len(A), len(B), all(A[k] == B[k] for k in A), no, len(B[no]["points"]), d_.count(b"\n") - d_.count(b"\r\n"), raw.endswith(b"\x1a")))
    return no

def add_range(lines, entry, a, b, name, col):
    old = [r[:4] for r in locate_par(lines)[entry]["ranges"]]
    assert not any(r[0] < b and a < r[1] for r in old), (entry, old)
    return par_set_ranges(lines, entry, sorted(old + [(a, b, name, col)]))

def add_entry(lines, src, polno, a, b, name, col):
    E = X.parse_par_full(X.read_lines(src)); pc = len(E); assert max(e["entryIndex"] for e in E) == pc
    first = [i for i, l in enumerate(lines) if l.strip()][0]; assert lines[first].strip() == str(pc).encode()
    lines = list(lines); lines[first] = lines[first].replace(str(pc).encode(), str(pc + 1).encode(), 1)
    return lines + [b" %d " % (pc + 1), b"   1", b" 1 ", b"%.1f   ,   %.1f" % (a, b), name.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + polno)], pc + 1

def check(src, out, show):
    p = EXP + "\\" + out; Ea, Eb = X.parse_par_full(X.read_lines(src)), X.parse_par_full(X.read_lines(p)); d_ = open(p, "rb").read()
    print("%s %d -> %d | changed existing %s | bareLF %d, ends ctrl-Z %s (src %s)" % (out, len(Ea), len(Eb), [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b], d_.count(b"\n") - d_.count(b"\r\n"), d_.endswith(b"\x1a"), open(src, "rb").read().endswith(b"\x1a")))
    for e in Eb:
        if e["entryIndex"] in show: print("    #%d refs %s last %s" % (e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["colorIndex"]) for r in e["dateRanges"][-2:]]))

sea_pol = add_pol("130", "006", sea, "POL006_130_rome235s_draft.PRN")
army_pol = add_pol("125", "005", army, "POL005_125_rome235s_draft.PRN")
par = lambda la, lo: M + r"\polareas\%s\PAR%s.ASC" % (la, lo)
L, sea_par = add_entry(load(par("130", "006")), par("130", "006"), sea_pol, S0, S1, NAVY, NCOL)
save(EXP + r"\PAR006_130_rome235s_draft.ASC", L); check(par("130", "006"), "PAR006_130_rome235s_draft.ASC", (sea_par,))
save(EXP + r"\PAR012_130_rome235s_draft.ASC", add_range(load(par("130", "012")), 863, S0, S1, NAVY, NCOL)); check(par("130", "012"), "PAR012_130_rome235s_draft.ASC", (863,))
L = add_range(load(par("125", "005")), 32, S0, S1, NAVY, NCOL)
L, army_par = add_entry(L, par("125", "005"), army_pol, A0, A1, ARMY, ACOL)
save(EXP + r"\PAR005_125_rome235s_draft.ASC", L); check(par("125", "005"), "PAR005_125_rome235s_draft.ASC", (32, army_par))

d1 = "naval exp of consul (T. Manlius Torquatus) from (guess) Ostia to Caralis"
d2 = "exp of consular army from Caralis into the native interior of Sardinia (guess)"
f1 = "revolt0238_1a&b & rome0235_2 & carthage0537"
rows = [[6157, "12/13/2026", f1, S0, S1, d1, "130/12", 865, 863, "130/6", sea_pol, sea_par, "125/5", 11, 32],
        [6158, "12/13/2026", "rome0235_3", A0, A1, d2, "125/5", army_pol, army_par]]
open(EXP + r"\transients_rows_rome0235s.tsv", "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in rows))
rows = [[13121, "12/13/2026", S0, f1, d1, S1, "130/12", "130/6", "125/5"], [13122, "12/13/2026", A0, "rome0235_3", d2, A1, "125/5"]]
open(EXP + r"\actions_rows_rome0235s.tsv", "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in rows))
print("sea POL/PAR", sea_pol, sea_par, "| army POL/PAR", army_pol, army_par)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(10, 8))
for la, lo in (("125", "005"), ("130", "006"), ("130", "012")):
    for c in X.load_tile(la, lo)["cst_by_index"].values(): ax.plot([p[0] for p in c["points"]], [p[1] for p in c["points"]], color="#888866", lw=.6)
def fill(r, **kw): xs, ys = zip(*(list(r) + [r[0]])); ax.fill(xs, ys, **kw)
for la, lo, i, lab in (("130", "012", 863, "Ostia stub (existing)"), ("125", "005", 32, "old leg to Caralis (existing)")):
    T = X.load_tile(la, lo); e = next(e for e in T["par_entries"] if e["entryIndex"] == i)
    fill(X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])[0], alpha=.6, label=lab)
fill(sea, color="tab:green", alpha=.7, label="new sea piece"); fill(army, color="tab:red", alpha=.8, label="new army")
for nm, p in (("Ostia", (12.29, 41.73)), ("Caralis", (9.11, 39.22))): ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, xytext=(4, 3), textcoords="offset points")
ax.set_xlim(7.8, 13); ax.set_ylim(38.7, 42.3); ax.set_aspect(1 / math.cos(math.radians(40.5))); ax.legend(loc="lower right")
plt.tight_layout(); plt.savefig(EXP + r"\sardinia235_preview.png", dpi=100)
