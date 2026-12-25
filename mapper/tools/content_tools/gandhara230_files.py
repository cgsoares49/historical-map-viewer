r"""Gandhara breaks from Maurya, -230.5 (Linn Atlas). Drafts only (never writes C:\My stuff\mapper).
User's POL 120/065 #33 already applied. New POL 120/070 #116/#117 (line through the river junction, no splits); light 120/070 borders.
Whole entries: date split. Carved: 120/065 #64, 120/070 #107 #82. NIW 120/070: river islands inside Gandhara."""
import sys, os, re, math, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
sys.stdout.reconfigure(encoding="utf-8")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par, locate_pol, pol_set_ranges, _fmt_pol_range
from event_package import package
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
XG, MAU, GA = -230.5, "Maurya Empire", "Gandhara"
P70 = M + r"\pols\120\POL070.PRN"
dec = lambda b: b.decode("latin-1").strip()

# ---------------------------------------------------------------- POL 120/070
line = pickle.load(open(EXP + r"\gandhara230_line70.pkl", "rb"))
old = X.parse_cst_pol_full(X.read_lines(P70)); assert max(old) == 115
C, J1, J = (70.0, 31.7134), tuple(old[16]["points"][-1]), tuple(old[34]["points"][-1])
assert J1 == (70.83466, 31.53692) and J == (72.13545, 31.18561)
A = [C] + line[1:4] + [J1]; B = [J1] + line[4:-1] + [J]
g = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
def ptlines(p): return [(" %s\t%s" % (g(p[0][0]), g(p[0][1]))).encode()] + [("%.4f , %.4f" % q).encode() for q in p[1:-1]] + [(" %s\t%s" % (g(p[-1][0]), g(p[-1][1]))).encode()]
L = load(P70)
for n, pts in ((116, A), (117, B)):
    i = next(k for k, l in enumerate(L) if dec(l)); assert int(dec(L[i])) == n - 1
    L[i] = re.sub(rb"\d+", b"%d" % n, L[i], count=1)
    L += [(" 1             %d " % n).encode(), b" 2 ", _fmt_pol_range(-9998.0, -9997.0), _fmt_pol_range(XG, -1.0), b" %d " % len(pts)] + ptlines(pts)
LIGHT = (24, 56, 63, 93, 115)
for p in LIGHT:
    w = list(old[p]["dateRanges"]); assert all(b <= -323 for a, b in w), (p, w)
    L = pol_set_ranges(L, p, w + [(XG, -1.0)])
save(EXP + r"\POL070_120_gandhara230_draft.PRN", L)

# ---------------------------------------------------------------- PAR
def rg(P, e): return [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[e]["ranges"]]
def split_range(P, e, new_name):
    r = rg(P, e); a, b, n, c = r[-1]; assert n == MAU and a < XG and b == -1.0, (e, r[-1])
    return par_set_ranges(P, e, r[:-1] + [(a, XG, MAU, c)] + ([(XG, b, new_name, 0)] if new_name else []))
WHOLE = {("120", "065"): [63], ("120", "070"): [41, 44, 85, 87, 97, 98, 99, 100, 106], ("120", "075"): [47], ("125", "065"): [52], ("125", "070"): [40]}
# parent -> (Gandhara refs, Maurya refs); refs are (1000+POL, reversed) or (lon, lat) tile points
CARVE = {("120", "065"): {64: ([(1030, 0), (1033, 0)], [(1027, 0), (1033, 1), (1013, 1), (65, 30)])},
         ("120", "070"): {82: ([(1059, 1), (1117, 0), (1058, 1), (1048, 0)], [(1016, 1), (1032, 1), (1033, 0), (1034, 0), (1117, 1)]),
                          107: ([(1116, 0), (1112, 1), (1014, 0)], [(1015, 0), (1016, 0), (1116, 1)])}}
NEW = {}
for t, whole in WHOLE.items():
    P = load(M + r"\polareas\%s\PAR%s.ASC" % t)
    for e in whole: P = split_range(P, e, GA)
    nxt = max(locate_par(P)) + 1
    for parent, (gr, mr) in sorted(CARVE.get(t, {}).items()):
        P = split_range(P, parent, None)
        P = par_insert_after(P, parent, nxt, [(XG, -1.0, GA, 0)], gr); P = par_insert_after(P, nxt, nxt + 1, [(XG, -1.0, MAU, 0)], mr)
        NEW[(t, parent)] = (nxt, nxt + 1); nxt += 2
    save(EXP + r"\PAR%s_%s_gandhara230_draft.ASC" % (t[1], t[0]), P)

# ---------------------------------------------------------------- NIW 120/070 (river islands)
ISL = [7, 8, 11, 12, 14, 15, 19, 21, 22, 23, 26, 27, 28, 29, 33, 35, 36, 38, 39, 43, 45, 46, 48, 49, 50, 51, 74] + list(range(90, 109))
raw = open(M + r"\niw\120\NIW070.ASC", "rb").read(); ls = raw.split(b"\r\n")
nz = [i for i, l in enumerate(ls) if dec(l) and dec(l) != "\x1a"]
p, edits = 1, {}
for e in range(1, int(dec(ls[nz[0]])) + 1):
    assert int(dec(ls[nz[p]])) == e; p += 1; ndl = nz[p]; nd = int(dec(ls[ndl])); p += 1
    for d in range(nd):
        a, b = [float(v) for v in re.split(r"[\s,]+", dec(ls[nz[p]]))]
        if e in ISL and a <= XG < b:
            assert dec(ls[nz[p + 1]]) == MAU and b == -1.0, (e, a, b, ls[nz[p + 1]])
            edits[e] = (ndl, nd, nz[p], nz[p + 2], a, b)
        p += 3
    nref = int(dec(ls[nz[p]])); p += 1 + nref
assert p == len(nz) and sorted(edits) == sorted(ISL), (p, len(nz), set(ISL) - set(edits))
for e, (ndl, nd, i0, i2, a, b) in sorted(edits.items(), reverse=True):
    col = ls[i2]
    ls[i0:i2 + 1] = [("%.1f   ,   %.1f " % (a, XG)).encode(), ls[i0 + 1], col, ("%.1f   ,   %.1f " % (XG, b)).encode(), GA.encode(), b"0"]
    ls[ndl] = re.sub(rb"\d+", b"%d" % (nd + 1), ls[ndl], count=1)
open(EXP + r"\NIW070_120_gandhara230_draft.ASC", "wb").write(b"\r\n".join(ls))

# ---------------------------------------------------------------- digin backups
for s, pts in (("a", A), ("b", B)):
    open(EXP + r"\maurya_gandhara 70%s.txt" % s, "w", newline="\r\n").write("%d\n" % len(pts) + "".join("%.5f , %.5f\n" % q for q in pts))

# ---------------------------------------------------------------- sheet rows
def tsv(name, rows): open(EXP + "\\" + name, "w", encoding="utf-8", newline="").write("".join("\t".join(str(c) for c in r) + "\r\n" for r in rows))
tsv("borders_sheet_edits_gandhara230_new.tsv", [[6308 + i, "12/25/2026", "POLBND", "120/070", 116 + i, len(pts), g(pts[0][0]), g(pts[0][1]), g(pts[-1][0]), g(pts[-1][1]), XG, "", "", "", "maurya_gandhara 70" + "ab"[i], "freehand per Linn Atlas"] for i, pts in enumerate((A, B))])
tsv("actions_row_gandhara230.tsv", [[13193, "12/25/2026", XG, "", "Gandhara (ruler Virasena) breaks away from the Maurya Empire (Linn Atlas; date a guess)", "", "120/65", "120/70", "120/75", "125/65", "125/70"]])

files = [("POL070_120_gandhara230_draft.PRN", P70, "120/070: new borders #116, #117; #24 #56 #63 #93 #115 visible from -230.5; count 115 -> 117")]
for t in WHOLE:
    extra = "; ".join("#%d ends -230.5, new #%d Gandhara + #%d Maurya" % (par, a, b) for (tt, par), (a, b) in NEW.items() if tt == t)
    files.append(("PAR%s_%s_gandhara230_draft.ASC" % (t[1], t[0]), M + r"\polareas\%s\PAR%s.ASC" % t,
                  "%s/%s: %s to Gandhara from -230.5%s" % (t[0], t[1], " ".join("#%d" % e for e in WHOLE[t]), ("; " + extra) if extra else "")))
files.append(("NIW070_120_gandhara230_draft.ASC", M + r"\niw\120\NIW070.ASC", "120/070: %d river islands to Gandhara from -230.5" % len(ISL)))
for s in "ab": files.append(("maurya_gandhara 70%s.txt" % s, M + r"\digin files\maurya_gandhara 70%s.txt" % s, "digin backup"))
manual = [("borders sheet: 2 NEW rows (A 6308, 6309)", "ancient index.xlsx > borders: after your row 6307", "borders_sheet_edits_gandhara230_new.tsv"),
          ("borders sheet: type -230.5 in 5 existing rows (120/070): #24 col X (row 1401), #56 col X (row 1431), #63 col M (row 1438), #93 col M (row 1466), #115 col V (row 1477); leave the stop cell blank", "ancient index.xlsx > borders", "(typed by hand)"),
          ("actions row A 13193", "animation actions.xlsx > data: on the Linn India K cell row (sheet row 13194); paste from col A, K untouched", "actions_row_gandhara230.tsv")]
notes = ["Gandhara = primaries #591, color 0. Date -230.5 matches your border row.",
         "Island NIW070 #4 (14% inside) stays Maurya.", "POL065 #33 is your border, already in place."]
package("gandhara230", files, manual, notes)

# ---------------------------------------------------------------- verify the drafts
from shapely.ops import unary_union
def tile(la, lo, draft):
    d = (lambda kind, sub, ext: (EXP + r"\%s%s_%s_gandhara230_draft.%s" % (kind, lo, la, ext)) if draft and os.path.exists(EXP + r"\%s%s_%s_gandhara230_draft.%s" % (kind, lo, la, ext)) else M + r"\%s\%s\%s%s.%s" % (sub, la, kind, lo, ext))
    T = X.load_tile(la, lo)
    pol = X.parse_cst_pol_full(X.read_lines(d("POL", "pols", "PRN")))
    par = X.parse_par(X.read_lines(d("PAR", "polareas", "ASC"))) if hasattr(X, "parse_par") else None
    return T, pol, par
km = lambda s: s.area * 111.32 * 110.57 * math.cos(math.radians(33.5))
X.DATA_DIR = M
def geoms(draft, year):
    out = []
    for t in WHOLE:
        T = X.load_tile(*t); pol = T["pol_by_index"]; ents = T["par_entries"]
        if draft:
            pf = EXP + r"\POL%s_%s_gandhara230_draft.PRN" % (t[1], t[0])
            if os.path.exists(pf): pol = X.parse_cst_pol_full(X.read_lines(pf))
            P = load(EXP + r"\PAR%s_%s_gandhara230_draft.ASC" % (t[1], t[0]))
            fn = X.parse_par_full
            ents = fn(X.read_lines(EXP + r"\PAR%s_%s_gandhara230_draft.ASC" % (t[1], t[0])))
        for e in ents:
            if e["areaType"] != 1: continue
            d = [d for d in e["dateRanges"] if d["from"] <= year < d["to"]]
            if not d or d[0]["name"] not in (MAU, GA) or X.is_transient(e["polyRefs"], pol): continue
            ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], pol)
            s = X.ring_to_polygon(ring, [0]); out.append((t, e["entryIndex"], d[0]["name"], s.is_valid, s.buffer(0)))
    return out
before, after = geoms(False, -231.0), geoms(True, -230.0)
U0 = unary_union([x[4] for x in before]); U1 = unary_union([x[4] for x in after])
Ga = unary_union([x[4] for x in after if x[2] == GA]); Ma = unary_union([x[4] for x in after if x[2] == MAU])
print("invalid rings:", [(x[0], x[1]) for x in after if not x[3]])
print("Maurya before %.0f = Gandhara %.0f + Maurya %.0f | lost %.1f gained %.1f" % (km(U0), km(Ga), km(Ma), km(U0.difference(U1)), km(U1.difference(U0))))
print("Gandhara|Maurya overlap %.1f | sum of entries minus union %.1f | Gandhara pieces %d" % (km(Ga.intersection(Ma)), sum(km(x[4]) for x in after) - km(U1),
      len([q for q in getattr(Ga.buffer(0.003), "geoms", [Ga])])))
