r"""Deccan -230.5 (Linn Atlas): Maurya pulls back north; Rathikas, Andhra, Sala Kingdom. End dates -1.0 (user, 12/26).
Needs deccan230_v3.pkl. Drafts only (never writes C:\My stuff\mapper)."""
import sys, os, re, math, pickle, shutil, datetime, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
sys.stdout.reconfigure(encoding="utf-8")
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, substring
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par, _fmt_pol_range
from event_package import package
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
SC = r"C:\Users\csoar\AppData\Local\Temp\claude\s\817721272675\scratchpad"
X.DATA_DIR = M
XS, END, MAU, UNK = -230.5, -1.0, "Maurya Empire", "UNKNOWN"
RAT, AND, SAL = "Rathikas", "Andhra", "Sala Kingdom"
dec = lambda b: b.decode("latin-1").strip()
rnd = lambda q: (round(float(q[0]), 5), round(float(q[1]), 5))
g = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
TILES = [("105", "070"), ("105", "075"), ("105", "080"), ("100", "070"), ("100", "075"), ("100", "080")]
T = {t: X.load_tile(*t) for t in TILES}

# ---------------------------------------------------------------- geometry: the line and its junctions
v3 = pickle.load(open(EXP + r"\deccan230_v3.pkl", "rb"))
raw = [tuple(q) for q in v3["line"]]
i = next(k for k, q in enumerate(raw) if abs(q[0] - 80.906) < .002)
C = tuple(T["105", "080"]["cst_by_index"][11]["points"][0])          # coast vertex: east end (replaces the hook)
C0 = tuple(T["105", "080"]["cst_by_index"][6]["points"][0])          # coast vertex: Sala's western end
W = tuple(T["105", "070"]["cst_by_index"][65]["points"][0])
if math.dist(W, raw[0]) > .002: W = tuple(T["105", "070"]["cst_by_index"][65]["points"][-1])
assert math.dist(W, raw[0]) < .002, (W, raw[0])
line = [W] + raw[1:i + 1] + [(80.96, 16.10), C]
L = LineString(line)
def at_lon(lon):
    I = L.intersection(LineString([(lon, 10), (lon, 25)])); assert I.geom_type == "Point", (lon, I); return rnd((I.x, I.y))
def cross(tile, pol):
    p = [tuple(q) for q in T[tile]["pol_by_index"][pol]["points"]]
    I = L.intersection(LineString(p)); assert I.geom_type == "Point", (tile, pol, I); return rnd((I.x, I.y)), p
X6, p6 = cross(("105", "070"), 6); X4, p4 = cross(("105", "070"), 4); X12, p12 = cross(("105", "080"), 12)
J = at_lon(74.02); K = at_lon(75.12); E75 = at_lon(75.0); A1 = at_lon(78.2); E80 = at_lon(80.0); A2 = at_lon(80.85)
def seg(a, b):
    s = substring(L, L.project(Point(a)), L.project(Point(b)))
    return [a] + [rnd(q) for q in list(s.coords)[1:-1] if math.dist(q, a) > 2e-4 and math.dist(q, b) > 2e-4] + [b]
def on_x(a, b, x): return rnd((x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])))
R75 = on_x((74.874, 17.406), (75.026, 17.592), 75.0)
S80 = on_x((79.859, 15.851), (80.09, 15.914), 80.0); O80 = on_x((79.735, 15.649), (80.225, 15.563), 80.0)
D = (79.457, 15.897)
SEG = {  # key: (tile, points)
    "L1": (("105", "070"), seg(W, X6)), "L2": (("105", "070"), seg(X6, J)), "L3": (("105", "070"), seg(J, X4)), "L4": (("105", "070"), seg(X4, E75)),
    "R70": (("105", "070"), [J, (74.008, 19.104), (73.923, 19.093), (74.02, 18.962), (74.011, 18.316), (73.965, 18.268), (74.109, 18.065), (73.96, 17.92),
                             (74.007, 17.843), (74.003, 17.712), (73.956, 17.673), (74.279, 17.429), (74.874, 17.406), R75]),
    "L5": (("105", "075"), seg(E75, K)), "L6": (("105", "075"), seg(K, A1)), "L7": (("105", "075"), seg(A1, E80)),
    "R75": (("105", "075"), [R75, (75.026, 17.592), (75.0, 17.878), (75.1, 18.047), (75.165, 18.191), (75.184, 18.333), (75.117, 18.428), K]),
    "AO": (("105", "075"), [D, (79.084, 15.684), (78.96, 15.71), (78.925, 15.857), (78.696, 16.029), (78.49, 16.093), (78.201, 16.032), (77.976, 16.052),
                            (77.806, 16.19), (77.927, 16.299), (77.928, 16.472), (77.996, 16.569), (78.105, 16.464), (78.227, 16.523), (78.114, 16.688),
                            (77.978, 16.685), (78.004, 16.931), (78.193, 17.111), A1]),
    "SH75": (("105", "075"), [D, (79.544, 15.884), (79.567, 15.846), (79.447, 15.755), (79.745, 15.86), (79.728, 15.913), (79.793, 15.955), (79.853, 15.928), (79.859, 15.851), S80]),
    "SO75": (("105", "075"), [D, (79.379, 15.852), (79.311, 15.78), (79.29, 15.707), (79.305, 15.632), (79.453, 15.595), (79.585, 15.634), (79.635, 15.619), (79.735, 15.649), O80]),
    "L8": (("105", "080"), seg(E80, X12)), "L9": (("105", "080"), seg(X12, A2)), "L10": (("105", "080"), seg(A2, C)),
    "SH80": (("105", "080"), [S80, (80.09, 15.914), (80.246, 16.03), (80.557, 16.094), (80.691, 16.032), (80.77, 16.045), (80.751, 16.107), (80.85, 16.15), A2]),
    "SO80": (("105", "080"), [O80, C0]),
}

# ---------------------------------------------------------------- POL
def body(Ls):
    while Ls and dec(Ls[-1]) in ("", "\x1a"): Ls = Ls[:-1]
    return list(Ls)
def block(n, windows, pts):
    pt_end = lambda q: (" %s\t%s" % (g(q[0]), g(q[1]))).encode()
    return ([(" 1             %d " % n).encode(), (" %d " % (len(windows) + 1)).encode(), _fmt_pol_range(-9998.0, -9997.0)] + [_fmt_pol_range(a, b) for a, b in windows]
            + [(" %d " % len(pts)).encode(), pt_end(pts[0])] + [("%s , %s" % (g(q[0]), g(q[1]))).encode() for q in pts[1:-1]] + [pt_end(pts[-1])])
def header(Ls, n):
    hit = [k for k, l in enumerate(Ls) if dec(l).split() == ["1", str(n)]]; assert len(hit) == 1, (n, hit); return hit[0]
SPLIT = {("105", "070"): {4: (X4, p4), 6: (X6, p6)}, ("105", "080"): {12: (X12, p12)}}
NUM, HALF, polfile = {}, {}, {}
for tile in (("105", "070"), ("105", "075"), ("105", "080")):
    path = M + r"\pols\%s\POL%s.PRN" % tile
    data = open(path, "rb").read(); ctrlz = data.endswith(b"\x1a")
    Ls = body(data.split(b"\r\n"))
    n = max(T[tile]["pol_by_index"])
    ci = next(k for k, l in enumerate(Ls) if dec(l)); assert int(dec(Ls[ci])) == n, (tile, n, dec(Ls[ci]))
    for key, (tt, pts) in SEG.items():
        if tt != tile: continue
        n += 1; NUM[key] = n; Ls += block(n, [(XS, END)], pts)
    for p, (Xp, pts) in SPLIT.get(tile, {}).items():
        # nearest segment of the old border takes the crossing point
        d = [LineString(pts[k:k + 2]).distance(Point(Xp)) for k in range(len(pts) - 1)]; k = d.index(min(d))
        a = pts[:k + 1] + [Xp]; b = [Xp] + pts[k + 1:]
        wins = [(x, y) for x, y in T[tile]["pol_by_index"][p]["dateRanges"] if x > -9000]
        n += 1; HALF[tile, p] = dict(new=n, a=a, b=b)
        h = header(Ls, p); nw = int(dec(Ls[h + 1])); pc = h + 2 + nw; cnt = int(dec(Ls[pc])); assert cnt == len(pts), (tile, p, cnt, len(pts))
        Ls = Ls[:h] + block(p, wins, a) + Ls[pc + 1 + cnt:] + block(n, wins, b)
    Ls[ci] = re.sub(rb"\d+", b"%d" % n, Ls[ci], count=1)
    out = EXP + r"\POL%s_%s_deccan230_draft.PRN" % (tile[1], tile[0])
    open(out, "wb").write(b"\r\n".join(Ls) + (b"\r\n\x1a" if ctrlz else b"\r\n"))
    polfile[tile] = (out, path)

# ---------------------------------------------------------------- PAR
def ref(tile, e): return [tuple(r) for r in next(x for x in T[tile]["par_entries"] if x["entryIndex"] == e)["polyRefs"]]
def rng(P, e): return [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[e]["ranges"]]
def stop_at_xs(P, e):
    r = rng(P, e); hit = [i for i, x in enumerate(r) if x[0] < XS < x[1] or (x[0] < XS and x[1] == -1.0)]
    assert len(hit) == 1 and r[hit[0]][2] == MAU and r[hit[0]][1] == -1.0, (e, r)
    i = hit[0]; a, b, n, c = r[i]
    return par_set_ranges(P, e, r[:i] + [(a, XS, n, c)] + r[i + 1:])
def set_refs(P, e, refs):
    loc = locate_par(P)[e]; s, end = loc["nr_line"], loc["end"]
    old = next(x for x in T[CUR]["par_entries"] if x["entryIndex"] == e)["polyRefs"]
    idx = [k for k in range(s, end + 1) if dec(P[k])]
    at = next(k for j, k in enumerate(idx) if j and dec(P[k]).isdigit() and int(dec(P[k])) == len(old) and len(idx) - j - 1 == len(old))
    return P[:at] + [b" %d " % len(refs)] + [b"   %d  ,  %d" % r for r in refs] + P[end + 1:]
def repoint(refs, tile):
    out = []
    for r in refs:
        p = r[0] - 1000
        if (tile, p) in HALF and r[1] in (0, 1):
            h = 1000 + HALF[tile, p]["new"]; out += [(r[0], 0), (h, 0)] if r[1] == 0 else [(h, 1), (r[0], 1)]
        else: out.append(r)
    return out
def S(key, flag): return (1000 + NUM[key], flag)
def h(tile, p): return 1000 + HALF[tile, p]["new"]
t70, t75, t80 = ("105", "070"), ("105", "075"), ("105", "080")
NORTH = {  # north remainder of each carved Maurya entry
    (t70, 38): [(1004, 0), S("L3", 1), S("L2", 1), (h(t70, 6), 0)],
    (t70, 40): [(h(t70, 6), 1), S("L1", 1), (65, 1), (68, 1), (69, 0)],
    (t70, 41): [(1004, 1), (1005, 0), S("L4", 1)],
    (t75, 49): [(1013, 1), (1012, 1), (1014, 0), S("L7", 1), S("L6", 1), S("L5", 1)],
    (t80, 31): [(1013, 0), (1021, 1), (1015, 1), (1012, 0), S("L9", 0), S("L10", 0), (11, 0)],
    (t80, 34): [(1017, 1), (1018, 0), (1016, 0), (1012, 0), S("L8", 1)],
}
NEWST = {t70: [(RAT, [S("R70", 0), S("L4", 1), S("L3", 1)])],
         t75: [(RAT, [S("R75", 0), S("L5", 1)]),
               (AND, [S("L7", 0), S("SH75", 1), S("AO", 0)]),
               (SAL, [S("SH75", 0), S("SO75", 1)])],
         t80: [(AND, [S("L8", 0), S("L9", 0), S("SH80", 1)]),
               (SAL, [(6, 0), (9, 0), (7, 0), (8, 0), (10, 0), S("L10", 1), S("SH80", 1), S("SO80", 0)])]}

# classify the Maurya area entries against the line
north_of = Polygon(line + [(95, C[1]), (95, 26), (68, 26), (68, W[1])]).buffer(0)
def ring_poly(refs, tile, pols=None):
    ring, _ = X.build_combined_ring(refs, T[tile]["cst_by_index"], pols or T[tile]["pol_by_index"]); return X.ring_to_polygon(ring, [0]).buffer(0)
ENDED, CARVED = {}, {}
for tile in TILES:
    for e in T[tile]["par_entries"]:
        d = [d for d in e["dateRanges"] if d["from"] <= XS < d["to"]]
        if not d or d[0]["name"] != MAU or X.is_transient(e["polyRefs"], T[tile]["pol_by_index"]): continue
        assert e["areaType"] == 1, (tile, e["entryIndex"], e["areaType"])
        s = ring_poly(e["polyRefs"], tile); n = e["entryIndex"]
        frac = s.difference(north_of).area / s.area
        if (tile, n) in NORTH: CARVED.setdefault(tile, []).append(n)
        elif frac > .95: ENDED.setdefault(tile, []).append(n)
        else: assert frac < .05, (tile, n, frac)
assert sorted((t, n) for t, v in CARVED.items() for n in v) == sorted(NORTH), CARVED
NEWIDS, parfile = {}, {}
for tile in TILES:
    if not (ENDED.get(tile) or CARVED.get(tile) or NEWST.get(tile)): continue
    CUR = tile
    path = M + r"\polareas\%s\PAR%s.ASC" % tile
    P = load(path)
    for x in T[tile]["par_entries"]:          # re-point users of split borders
        refs = [tuple(r) for r in x["polyRefs"]]; new = repoint(refs, tile)
        if new != refs: P = set_refs(P, x["entryIndex"], new)
    for e in ENDED.get(tile, []): P = stop_at_xs(P, e)
    nxt = max(locate_par(P)) + 1; after = None
    for e in CARVED.get(tile, []):
        P = stop_at_xs(P, e); P = par_insert_after(P, e, nxt, [(XS, END, MAU, 0)], NORTH[tile, e]); NEWIDS[tile, nxt] = (MAU, e); after = nxt; nxt += 1
    for name, refs in NEWST.get(tile, []):
        P = par_insert_after(P, after, nxt, [(XS, END, name, 0)], refs); NEWIDS[tile, nxt] = (name, None); after = nxt; nxt += 1
    out = EXP + r"\PAR%s_%s_deccan230_draft.ASC" % (tile[1], tile[0]); save(out, P); parfile[tile] = (out, path)
print("ended:", ENDED); print("carved:", CARVED); print("new:", NEWIDS)

# ---------------------------------------------------------------- islands (NIW)
src = open(SC + r"\n.py").read()
nsrc = {"re": re}
for fn in ("niw", "iwa"):
    m = re.search(r"^def %s\(path\):\n(?:[ \t].*\n|\s*\n)+" % fn, src, re.M); assert m, fn
    exec(m.group(0).replace("40<float(m[1])<100 and 20<float(m[2])<50", "40<float(m[1])<100 and 0<float(m[2])<50"), nsrc)
atl = {RAT: v3["Rathikas"], AND: v3["Satavahanas"], SAL: v3["Sala"]}
niwfile, NIWN, cut = {}, {}, []
for tile in TILES:
    path = M + r"\niw\%s\NIW%s.ASC" % tile; wpath = M + r"\inwaters\%s\IWA%s.PRN" % tile
    if not os.path.exists(path) or not os.path.exists(wpath): continue
    E = nsrc["niw"](path); I = nsrc["iwa"](wpath)
    for k, pts in I.items():
        if len(pts) > 2:
            poly = Polygon(pts).buffer(0)
            if any(LineString(s).intersects(poly) for t, s in SEG.values() if t == tile): cut.append((tile, k))
    want = {}
    for x in E:
        a = [r for r in x["ranges"] if r[0] <= XS < r[1]]
        if not a or a[0][2] != MAU: continue
        pts = []
        for r in x["refs"]: pts += I[r]
        s = Polygon(pts).buffer(0); c = s.representative_point() if s.area else Point(pts[0])
        if north_of.contains(c): continue
        want[x["e"]] = next((n for n, z in atl.items() if z.contains(c)), UNK)
    if not want: continue
    ls = open(path, "rb").read().split(b"\r\n")
    nz = [i for i, l in enumerate(ls) if dec(l) and dec(l) != "\x1a"]
    p, edits = 1, {}
    for e in range(1, int(dec(ls[nz[0]])) + 1):
        assert int(dec(ls[nz[p]])) == e; p += 1; ndl = nz[p]; nd = int(dec(ls[ndl])); p += 1
        for d in range(nd):
            a, b = [float(v) for v in re.split(r"[\s,]+", dec(ls[nz[p]]))]
            if e in want and a <= XS < b:
                assert dec(ls[nz[p + 1]]) == MAU and b == -1.0, (tile, e, a, b)
                edits[e] = (ndl, nd, nz[p], nz[p + 2], a, b)
            p += 3
        nref = int(dec(ls[nz[p]])); p += 1 + nref
    assert p == len(nz) and sorted(edits) == sorted(want), (tile, set(want) - set(edits))
    for e, (ndl, nd, i0, i2, a, b) in sorted(edits.items(), reverse=True):
        col, mau = ls[i2], ls[i0 + 1]
        ls[i0:i2 + 1] = [("%.1f   ,   %.1f " % (a, XS)).encode(), mau, col, ("%.1f   ,   %.1f " % (XS, b)).encode(), want[e].encode(), b"0"]
        ls[ndl] = re.sub(rb"\d+", b"%d" % (nd + 1), ls[ndl], count=1)
    out = EXP + r"\NIW%s_%s_deccan230_draft.ASC" % (tile[1], tile[0]); open(out, "wb").write(b"\r\n".join(ls)); niwfile[tile] = (out, path)
    NIWN[tile] = {n: sorted(e for e in want if want[e] == n) for n in set(want.values())}
print("islands:", {k: {n: len(v) for n, v in d.items()} for k, d in NIWN.items()}); print("borders crossing water bodies/islands:", cut)

# ---------------------------------------------------------------- digin backups
full = lambda keys: [q for n, k in enumerate(keys) for q in SEG[k][1][(1 if n else 0):]]
digin = {"maurya_deccan 70": full(["L1", "L2", "L3", "L4"]), "maurya_deccan 75": full(["L5", "L6", "L7"]), "maurya_deccan 80": full(["L8", "L9", "L10"]),
         "rathikas230 70": SEG["R70"][1], "rathikas230 75": SEG["R75"][1], "andhra230 75": SEG["AO"][1],
         "sala230 75": SEG["SO75"][1], "sala230 80": SEG["SO80"][1], "andhra_sala 75": SEG["SH75"][1], "andhra_sala 80": SEG["SH80"][1]}
for n, pts in digin.items():
    assert not os.path.exists(M + r"\digin files\%s.txt" % n), n
    open(EXP + r"\%s.txt" % n, "w", newline="\r\n").write("%d\n" % len(pts) + "".join("%.5f , %.5f\n" % q for q in pts))

# ---------------------------------------------------------------- sheet rows
def tsv(name, rows): open(EXP + "\\" + name, "w", encoding="utf-8", newline="").write("".join("\t".join(str(c) for c in r) + "\r\n" for r in rows))
TODAY = "12/26/2026"
DESC = {"L1": "maurya_deccan 70", "L2": "maurya_deccan 70", "L3": "maurya_deccan 70", "L4": "maurya_deccan 70", "L5": "maurya_deccan 75", "L6": "maurya_deccan 75",
        "L7": "maurya_deccan 75", "L8": "maurya_deccan 80", "L9": "maurya_deccan 80", "L10": "maurya_deccan 80", "R70": "rathikas230 70", "R75": "rathikas230 75",
        "AO": "andhra230 75", "SH75": "andhra_sala 75", "SH80": "andhra_sala 80", "SO75": "sala230 75", "SO80": "sala230 80"}
new = []
def row(a, tile, n, pts, w, desc, note): return [a, TODAY, "POLBND", "%s/%s" % tile, n, len(pts), g(pts[0][0]), g(pts[0][1]), g(pts[-1][0]), g(pts[-1][1])] + w + [desc, note]
A = 6313
for key, (tile, pts) in SEG.items():
    new.append(row(A, tile, NUM[key], pts, [XS, "", "", ""], DESC[key], "freehand per Linn Atlas")); A += 1
sheet = {r[1]: r[1:] for r in csv.reader(open(SC + r"\ancient_index.xlsx__borders.tsv", encoding="utf-8-sig"), delimiter="\t", quoting=csv.QUOTE_NONE) if len(r) > 6}
edits, oldA = [], []
for (tile, p), ha in HALF.items():
    r = next(x for x in sheet.values() if x[3] == "%s/%s" % tile and x[4] == str(p)); r = list(r) + [""] * max(0, 19 - len(r))
    assert int(r[5]) == len(T[tile]["pol_by_index"][p]["points"]), (r[:12])
    if r[1].isdigit(): r[1] = (datetime.date(1899, 12, 30) + datetime.timedelta(int(r[1]))).strftime("%m/%d/%Y")
    other = list(r)
    r[5], r[8], r[9] = len(ha["a"]), g(ha["a"][-1][0]), g(ha["a"][-1][1])
    r[18] = (r[18] + "; " if r[18] else "") + "split 12/26/26 for exp Deccan: #%d => %d, %d" % (p, p, ha["new"])
    while r and r[-1] == "": r.pop()
    edits.append(r); oldA.append(r[0])
    other[0], other[1], other[4], other[5] = A, TODAY, ha["new"], len(ha["b"])
    other[6], other[7] = g(ha["b"][0][0]), g(ha["b"][0][1]); other[18] = "split from #%d" % p
    while other and other[-1] == "": other.pop()
    new.append(other); A += 1
tsv("borders_sheet_new_deccan230.tsv", new)
for r in edits: tsv("borders_sheet_edit_deccan230_A%s.tsv" % r[0], [r])
desc = ("Maurya loses the Deccan south of roughly 19N-16N; Rathikas, Andhra (Satavahanas) and the Sala Kingdom appear (Linn Atlas; date a guess)")
tsv("actions_rows_deccan230.tsv", [[13195, TODAY, XS, "", desc, "", "105/70", "105/75", "105/80", "100/70"],
                                   [13196, TODAY, XS, "", "(cont.) Maurya loses the Deccan", "", "100/75", "100/80"]])

files = []
for tile in polfile: files.append((polfile[tile][0], polfile[tile][1], "%s/%s: new Deccan borders%s" % (tile + (" ; split " + ", ".join("#%d" % p for t, p in HALF if t == tile) if any(t == tile for t, p in HALF) else "",))))
for tile in parfile:
    d = "; ".join(x for x in (
        "%s Maurya stops -230.5" % " ".join("#%d" % e for e in ENDED[tile]) if ENDED.get(tile) else "",
        "%s cut back to the new line" % " ".join("#%d" % e for e in CARVED[tile]) if CARVED.get(tile) else "",
        " ".join("new #%d %s" % (n, nm) for (t, n), (nm, _) in NEWIDS.items() if t == tile)) if x)
    files.append((parfile[tile][0], parfile[tile][1], "%s/%s: %s" % (tile + (d,))))
for tile in niwfile: files.append((niwfile[tile][0], niwfile[tile][1], "%s/%s: river islands %s" % (tile + (", ".join("%d to %s" % (len(v), n) for n, v in NIWN[tile].items()),))))
for n in digin: files.append((n + ".txt", M + r"\digin files\%s.txt" % n, "digin backup"))
manual = [("borders sheet: %d NEW rows (A 6313-%d)" % (len(new), A - 1), "ancient index.xlsx > borders: after A 6312", "borders_sheet_new_deccan230.tsv")]
manual += [("borders sheet: UPDATED row A %s" % a, "ancient index.xlsx > borders: paste from column A over A %s" % a, "borders_sheet_edit_deccan230_A%s.tsv" % a) for a in oldA]
manual += [("actions rows A 13195-13196", "animation actions.xlsx > data: after A 13194; paste from col A, K untouched", "actions_rows_deccan230.tsv")]
package("deccan230", files, manual, ["Dates -230.5 to -1.0. Sala Kingdom = your primary #1219."])

# ---------------------------------------------------------------- verify the drafts (overlay copy)
OV = SC + r"\ov_dec"; shutil.rmtree(OV, ignore_errors=True)
for sub in ("cst", "coasts", "pols", "polareas", "niw", "inwaters"):
    for la in ("105", "100"):
        if os.path.isdir(M + "\\" + sub + "\\" + la): shutil.copytree(M + "\\" + sub + "\\" + la, OV + "\\" + sub + "\\" + la)
for d, sub in ((polfile, "pols"), (parfile, "polareas"), (niwfile, "niw")):
    for tile, (out, path) in d.items(): shutil.copy(out, OV + path[len(M):])
km = lambda s: s.area * 111.32 * 110.57 * math.cos(math.radians(16))
NAMES = (MAU, RAT, AND, SAL)
def geoms(root, year):
    X.DATA_DIR = root; out = []
    for tile in TILES:
        t = X.load_tile(*tile)
        for e in t["par_entries"]:
            if e["areaType"] != 1: continue
            d = [d for d in e["dateRanges"] if d["from"] <= year < d["to"]]
            if not d or d[0]["name"] not in NAMES or X.is_transient(e["polyRefs"], t["pol_by_index"]): continue
            ring, _ = X.build_combined_ring(e["polyRefs"], t["cst_by_index"], t["pol_by_index"])
            s = X.ring_to_polygon(ring, [0]); out.append((tile, e["entryIndex"], d[0]["name"], s.is_valid, s.buffer(0)))
    return out
ours = {(t, e) for t in TILES for e in ENDED.get(t, []) + CARVED.get(t, [])} | set(NEWIDS)
base = geoms(M, -231.0)
U0 = unary_union([x[4] for x in base if (x[0], x[1]) in ours or (x[0], x[1]) in {(t, e) for t in TILES for e in CARVED.get(t, [])}])
for year in (-231.0, -230.0, -2.0):
    after = geoms(OV, year); mine = [x for x in after if (x[0], x[1]) in ours]
    U1 = unary_union([x[4] for x in mine])
    by = {n: round(km(unary_union([x[4] for x in mine if x[2] == n]))) for n in NAMES}
    print(year, "entries", len(mine), by, "| gained outside old Maurya %.0f | overlap %.0f" % (km(U1.difference(U0)), sum(km(x[4]) for x in mine) - km(U1)), "| invalid", [(x[0], x[1]) for x in mine if not x[3]])
