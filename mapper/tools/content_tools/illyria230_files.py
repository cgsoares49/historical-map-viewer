r"""-230 Illyrian War (first part): Scerdilaidas army, Epirote blob, Pylos->Phoenice fleet, Elis/Messenia raid RERUN.
Drafts POL/PAR for 130/018, 125/015, 125/020 + digin files + transients rows.  Reads canonical, writes only exports/*illy230*, digin names, transients_rows_illy230.tsv."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import X, EXP, Polygon, box
from par_pol_range_edit import load, save, par_set_ranges
from shapely.geometry.polygon import orient
M = r"C:\My stuff\mapper"; TAG = "illy230"; T0, DATE = 6200, "12/23/26"
KX = 111.32 * math.cos(math.radians(40.0)); KY = 110.57
r4 = lambda g: Polygon([(round(x, 4), round(y, 4)) for x, y in g.exterior.coords])
def piece(poly, bx):
    g = poly.intersection(bx); assert g.geom_type == "Polygon", g.geom_type
    return orient(r4(g), -1.0)
def chords(g, axis, v): return sorted({q for q in g.exterior.coords if abs(q[axis] - v) < 1e-9})
# ---- source shapes (all PNG-approved) ----
army = orient(r4(Polygon([tuple(p) for p in pickle.load(open(HERE + r"\scerd230_ring.pkl", "rb"))["ring"]])), -1.0)
blob = orient(r4(Polygon([tuple(map(float, l.split(" , "))) for l in open(EXP + r"\epirus0230_1.txt").read().split("\n")[1:] if l.strip()])), -1.0)
fleet = Polygon([tuple(map(float, l.split(" , "))) for l in open(EXP + r"\fleet0230_ring_unsplit.txt").read().split("\n")[1:] if l.strip()])
armyN = piece(army, box(10, 40.0, 30, 50)); armyS = piece(army, box(10, 30, 30, 40.0))
assert chords(armyN, 1, 40.0) == chords(armyS, 1, 40.0) and len(chords(armyS, 1, 40.0)) == 2
fW = piece(fleet, box(10, 30, 20.0, 41)); fE = fleet.intersection(box(20.0, 30, 30, 41)); assert fE.geom_type == "MultiPolygon" and len(fE.geoms) == 2
fE = sorted(fE.geoms, key=lambda g: g.bounds[1]); fSE, fTIP = [orient(r4(g), -1.0) for g in fE]       # SE (Pylos end) first, then Phoenice tip
assert sorted(chords(fW, 0, 20.0)) == sorted(chords(fSE, 0, 20.0) + chords(fTIP, 0, 20.0)) and len(chords(fW, 0, 20.0)) == 4, (chords(fW, 0, 20.0), chords(fSE, 0, 20.0), chords(fTIP, 0, 20.0))
NAV = ("Illyrian Kingdom - Naval expedition", 12); ARM = ("Illyrian Kingdom - Army of Scerdilaidas", 14); EPI = ("Epirus - Epirote army", 2)
# (digin name, tile, ring, window, (area name, colour))  -- list order = PAR append order = draw order (army last so its head covers the blob)
NEW = [("epirus0230_1",   ("125", "020"), blob,  (-230.7, -230.5), EPI),
       ("illyria0230_2a", ("125", "020"), fSE,   (-230.6, -230.4), NAV),
       ("illyria0230_2b", ("125", "015"), fW,    (-230.6, -230.4), NAV),
       ("illyria0230_2c", ("125", "020"), fTIP,  (-230.6, -230.4), NAV),
       ("illyria0230_1a", ("130", "018"), armyN, (-230.6, -230.4), ARM),
       ("illyria0230_1b", ("125", "020"), armyS, (-230.6, -230.4), ARM)]
RERUN = {("130", "018"): 322, ("125", "015"): 326, ("125", "020"): 1141}; RW = (-230.7, -230.5)
ids = {}
for la, lo in (("130", "018"), ("125", "015"), ("125", "020")):
    # ---------- POL ----------
    src = M + r"\pols\%s\POL%s.PRN" % (la, lo); raw = open(src, "rb").read(); A = X.parse_cst_pol_full(X.read_lines(src))
    end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"; body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); cnt = int(body[0]); assert cnt == len(A) == max(A), (cnt, len(A))
    mine = [n for n in NEW if n[1] == (la, lo)]; pols = {}
    for nm, _, g, w, col in mine:
        ring = list(g.exterior.coords)[:-1]; cnt += 1; pols[nm] = cnt
        body += [b" 1             %d " % cnt, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    body[0] = body[0].replace(str(len(A)).encode(), str(cnt).encode(), 1); out = "POL%s_%s_%s_draft.PRN" % (lo, la, TAG); open(EXP + "\\" + out, "wb").write(b"\r\n".join(body) + end)
    B = X.parse_cst_pol_full(X.read_lines(EXP + "\\" + out)); d_ = open(EXP + "\\" + out, "rb").read()
    ok = all(tuple(round(v, 4) for v in p) == tuple(q) for nm, _, g, w, col in mine for p, q in zip(B[pols[nm]]["points"], list(g.exterior.coords)[:-1]))
    print("POL %s/%s %d -> %d | old unchanged %s | new %s | new pts match %s | ranges %s | bareLF %d | ctrl-Z %s (src %s)" % (la, lo, len(A), len(B), all(A[k] == B[k] for k in A), pols, ok, {nm: B[p]["dateRanges"] for nm, p in pols.items()}, d_.count(b"\n") - d_.count(b"\r\n"), d_.endswith(b"\x1a"), raw.endswith(b"\x1a")))
    # ---------- PAR ----------
    sp = M + r"\polareas\%s\PAR%s.ASC" % (la, lo); lines = load(sp); E = X.parse_par_full(X.read_lines(sp)); pc = len(E); assert max(e["entryIndex"] for e in E) == pc
    old = {e["entryIndex"]: e for e in E}[RERUN[(la, lo)]]
    assert all(r["name"] == NAV[0] and r["colorIndex"] == 12 for r in old["dateRanges"]), old["dateRanges"]
    lines = par_set_ranges(lines, RERUN[(la, lo)], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in old["dateRanges"]] + [(RW[0], RW[1], NAV[0], 12)])
    first = [i for i, l in enumerate(lines) if l.strip()][0]; assert lines[first].strip() == str(pc).encode()
    lines = list(lines); nstart = pc
    for nm, _, g, w, col in mine:
        pc += 1; pars = ids.setdefault(nm, {}); pars["par"] = pc; pars["pol"] = pols[nm]
        lines += [b" %d " % pc, b"   1", b" 1 ", b"%.1f   ,   %.1f" % w, col[0].encode(), b"%d" % col[1], b" 1 ", b"   %d  ,  0" % (1000 + pols[nm])]
    lines[first] = lines[first].replace(str(nstart).encode(), str(pc).encode(), 1)
    out = "PAR%s_%s_%s_draft.ASC" % (lo, la, TAG); save(EXP + "\\" + out, lines)
    Eb = X.parse_par_full(X.read_lines(EXP + "\\" + out)); d_ = open(EXP + "\\" + out, "rb").read(); ob = {e["entryIndex"]: e for e in Eb}
    chg = [a["entryIndex"] for a, b in zip(E, Eb) if a != b]
    print("PAR %s/%s %d -> %d | changed existing %s (expect [%d]) | rerun ranges %s | bareLF %d | ctrl-Z %s" % (la, lo, len(E), len(Eb), chg, RERUN[(la, lo)], [(r["from"], r["to"]) for r in ob[RERUN[(la, lo)]]["dateRanges"]], d_.count(b"\n") - d_.count(b"\r\n"), d_.endswith(b"\x1a")))
    for nm in pols:
        e = ob[ids[nm]["par"]]; print("   new #%d %-15s refs %s %s" % (e["entryIndex"], nm, e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]]))
for nm, tl, g, w, col in NEW:
    ring = list(g.exterior.coords)[:-1]; Q = Polygon([((x - 19.5) * KX, (y - 40) * KY) for x, y in ring])
    open(EXP + "\\" + nm + ".txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))
    print("%-15s %s %3d pts area %5.0f km2 width %.1f km valid %s" % (nm, "/".join(tl), len(ring), Q.area, 2 * Q.area / Q.length, Q.is_valid))
# ---------- transients rows (#, date, file, start, end, description, tile/POL/PAR ...) ----------
D = {"raid": "rerun naval exp of Illyrian lembi (Teuta) from Rhizon down the Ionian coast landing to raid the coasts of Elis and Messenia (guess dates)",
     "army": "exp of Scerdilaidas' army of 5,000 by land from Rhizon south through the passes of Antigoneia (Jerme) to near Phoenice (guess route and dates)",
     "fleet": "naval exp of Illyrian lembi from Pylos up the Ionian coast, outside the islands, to Phoenice, which they seize with the help of Gaulish mercenaries (guess route)",
     "blob": "mass Epirote army near Phoenice"}
t = lambda la, lo: "%s/%d" % (la, int(lo))
rows = [("illyria0232_1a&b&c", RW, D["raid"], [(t("130", "018"), 372, 322), (t("125", "015"), 291, 326), (t("125", "020"), 1096, 1141)]),
        ("illyria0230_1a&b", (-230.6, -230.4), D["army"], [(t(*NEW[4][1]), ids["illyria0230_1a"]["pol"], ids["illyria0230_1a"]["par"]), (t(*NEW[5][1]), ids["illyria0230_1b"]["pol"], ids["illyria0230_1b"]["par"])]),
        ("illyria0230_2a&b&c", (-230.6, -230.4), D["fleet"], [(t(*n[1]), ids[n[0]]["pol"], ids[n[0]]["par"]) for n in NEW[1:4]]),
        ("epirus0230_1", (-230.7, -230.5), D["blob"], [(t("125", "020"), ids["epirus0230_1"]["pol"], ids["epirus0230_1"]["par"])])]
with open(EXP + r"\transients_rows_%s.tsv" % TAG, "w", newline="") as f:
    for i, (fn, w, d, cells) in enumerate(rows):
        f.write("\t".join([str(T0 + i), DATE, fn, str(w[0]), str(w[1]), d] + [str(c) for cell in cells for c in cell]) + "\r\n")
print(open(EXP + r"\transients_rows_%s.tsv" % TAG).read())
