r"""Saurashtra (restored) + Kutch unknown, -230.5 to -222.5 (Linn Atlas). Drafts only (never writes C:\My stuff\mapper).
New Kutch line: POL 110/065 #14 + 110/070 #27. POL 110/070 #12 split (=> 12, 26) where the line meets it."""
import sys, os, re, math, pickle, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
sys.stdout.reconfigure(encoding="utf-8")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par, pol_set_ranges, _fmt_pol_range
from event_package import package
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
SC = r"C:\Users\csoar\AppData\Local\Temp\claude\s\817721272675\scratchpad"
XS, XE, MAU, SA, UNK = -230.5, -222.5, "Maurya Empire", "Saurashtra", "UNKNOWN"
dec = lambda b: b.decode("latin-1").strip()
g = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
pt_end = lambda q: (" %s\t%s" % (g(q[0]), g(q[1]))).encode()
pt_mid = lambda q: ("%s , %s" % (g(q[0]), g(q[1]))).encode()

# ---------------------------------------------------------------- POL
line = pickle.load(open(EXP + r"\surastra230_line.pkl", "rb"))
P65, P70 = M + r"\pols\110\POL065.PRN", M + r"\pols\110\POL070.PRN"
o65, o70 = X.parse_cst_pol_full(X.read_lines(P65)), X.parse_cst_pol_full(X.read_lines(P70))
assert max(o65) == 13 and max(o70) == 25
T65, T70 = X.load_tile("110", "065"), X.load_tile("110", "070")
W = tuple(T65["cst_by_index"][57]["points"][0]); assert math.dist(W, line[0]) < 1e-4, (W, line[0])
p12 = [tuple(q) for q in o70[12]["points"]]; K = 17; V = p12[K]; assert math.dist(V, line[-1]) < 1e-4
cut = next(i for i, q in enumerate(line) if q[0] == 70.0)
A = [W] + [tuple(q) for q in line[1:cut + 1]]; B = [tuple(q) for q in line[cut:-1]] + [V]

def body(L):                                   # strip trailing blank / Ctrl-Z lines
    while L and dec(L[-1]) in ("", "\x1a"): L = L[:-1]
    return list(L)
def set_count(L, old, new):
    i = next(k for k, l in enumerate(L) if dec(l)); assert int(dec(L[i])) == old
    L[i] = re.sub(rb"\d+", b"%d" % new, L[i], count=1); return L
def block(n, windows, pts):
    return ([(" 1             %d " % n).encode(), (" %d " % (len(windows) + 1)).encode(), _fmt_pol_range(-9998.0, -9997.0)] + [_fmt_pol_range(a, b) for a, b in windows]
            + [(" %d " % len(pts)).encode(), pt_end(pts[0])] + [pt_mid(q) for q in pts[1:-1]] + [pt_end(pts[-1])])

L = set_count(body(load(P65)), 13, 14) + block(14, [(XS, XE)], A) + [b""]
save(EXP + r"\POL065_110_surastra230_draft.PRN", L)

raw70 = open(P70, "rb").read(); assert raw70.endswith(b"\r\n")
L = body(raw70.split(b"\r\n"))       # this file has no Ctrl-Z; keep it that way
h = next(k for k, l in enumerate(L) if dec(l).split() == ["1", "12"])
pc = next(k for k in range(h + 1, h + 9) if dec(L[k]) == "23"); first = pc + 1
assert math.dist(tuple(float(v) for v in re.split(r"[\s,]+", dec(L[first + K]))), V) < 1e-4
seg = L[first:first + 23]
L = L[:pc] + [b" %d " % (K + 1)] + seg[:K] + [pt_end(V)] + L[first + 23:]
L = set_count(L, 25, 27)
win12 = [(a, b) for a, b in o70[12]["dateRanges"] if a > -9000]; assert win12 == [(-610.1, -317.5)], win12
L += block(26, win12, p12[K:]) + block(27, [(XS, XE)], B) + [b""]
for p in (11, 12, 13, 16, 26):
    w = [(-9998.0, -9997.0), (-610.1, -317.5), (XS, XE)]
    if p != 26: assert [x for x in o70[p]["dateRanges"] if x[0] > -9000] == [(-610.1, -317.5)], (p, o70[p]["dateRanges"])
    L = pol_set_ranges(L, p, w)
open(EXP + r"\POL070_110_surastra230_draft.PRN", "wb").write(b"\r\n".join(L))

# ---------------------------------------------------------------- PAR
def rg(P, e): return [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[e]["ranges"]]
def window(P, e, name):
    """Maurya (a,-1.0) -> Maurya (a,XS) / name (XS,XE) / Maurya (XE,-1.0); name None = leave a gap."""
    r = rg(P, e); hit = [i for i, x in enumerate(r) if x[0] < XS and x[1] == -1.0 and x[2] == MAU]
    assert len(hit) == 1, (e, r); i = hit[0]; a, b, n, c = r[i]
    return par_set_ranges(P, e, r[:i] + [(a, XS, MAU, c)] + ([(XS, XE, name, 0)] if name else []) + [(XE, b, MAU, c)] + r[i + 1:])
def set_refs(P, e, fn):
    loc = locate_par(P)[e]; s, end = loc["nr_line"], loc["end"]
    refs = [x for x in T70["par_entries"] if x["entryIndex"] == e][0]["polyRefs"]
    idx = [k for k in range(s, end + 1) if dec(P[k])]
    at = next(k for j, k in enumerate(idx) if j and dec(P[k]).isdigit() and int(dec(P[k])) == len(refs) and len(idx) - j - 1 == len(refs))
    new = fn(list(refs))
    return P[:at] + [b" %d " % len(new)] + [b"   %d  ,  %d" % r for r in new] + P[end + 1:]
def split12(refs):
    out = []
    for r in refs:
        out += [(1012, 0), (1026, 0)] if r == (1012, 0) else [(1026, 1), (1012, 1)] if r == (1012, 1) else [r]
    return out
ref = lambda T, e: [tuple(r) for r in [x for x in T["par_entries"] if x["entryIndex"] == e][0]["polyRefs"]]

SAUR = {"065": [71, 72, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15], "070": [72, 73, 3, 21]}
UNKN = {"065": [16], "070": [29, 30, 31, 32, 33, 34, 35, 36, 37]}
r77 = ref(T65, 77); j = r77.index((57, 0)); assert r77[j - 1][0] == 32
r81 = split12(ref(T70, 81))
assert r81 == [(1020, 1), (1018, 0), (52, 1), (53, 0), (54, 1), (1011, 1), (1012, 0), (1026, 0), (1013, 1), (1016, 0), (67, 0), (70, 25)], r81
CARVE = {("065", 77): (r77[:j] + [(1014, 0)], [(1014, 1)] + r77[j:]),
         ("070", 81): ([(1027, 0), (1026, 0), (1013, 1), (1016, 0), (67, 0)], r81[:7] + [(1027, 1), (70, 25)])}
NEW = {}
for lo, T in (("065", T65), ("070", T70)):
    P = load(M + r"\polareas\110\PAR%s.ASC" % lo)
    for e in SAUR[lo]: P = window(P, e, SA)
    for e in UNKN[lo]: P = window(P, e, UNK)
    if lo == "070":
        users = [x["entryIndex"] for x in T["par_entries"] if any(tuple(r)[0] == 1012 and tuple(r)[1] in (0, 1) for r in x["polyRefs"])]
        for e in users: P = set_refs(P, e, split12)
        print("POL12 users re-pointed:", users)
    nxt = max(locate_par(P)) + 1
    for (tlo, parent), (kr, mr) in CARVE.items():
        if tlo != lo: continue
        P = window(P, parent, None)
        P = par_insert_after(P, parent, nxt, [(XS, XE, UNK, 0)], kr); P = par_insert_after(P, nxt, nxt + 1, [(XS, XE, MAU, 0)], mr)
        NEW[(lo, parent)] = (nxt, nxt + 1)
    save(EXP + r"\PAR%s_110_surastra230_draft.ASC" % lo, P)

# ---------------------------------------------------------------- NIW (river islands)
NSA = {"065": [1], "070": [34, 38, 39, 41, 44, 45]}
NUN = {"065": [], "070": [4, 5, 7, 10, 16, 22, 24, 27, 28, 30, 32, 33, 35, 36, 37]}
for lo in ("065", "070"):
    ls = open(M + r"\niw\110\NIW%s.ASC" % lo, "rb").read().split(b"\r\n")
    nz = [i for i, l in enumerate(ls) if dec(l) and dec(l) != "\x1a"]
    want = {**{e: SA for e in NSA[lo]}, **{e: UNK for e in NUN[lo]}}
    p, edits = 1, {}
    for e in range(1, int(dec(ls[nz[0]])) + 1):
        assert int(dec(ls[nz[p]])) == e; p += 1; ndl = nz[p]; nd = int(dec(ls[ndl])); p += 1
        for d in range(nd):
            a, b = [float(v) for v in re.split(r"[\s,]+", dec(ls[nz[p]]))]
            if e in want and a <= XS < b:
                assert dec(ls[nz[p + 1]]) == MAU and b == -1.0, (lo, e, a, b)
                edits[e] = (ndl, nd, nz[p], nz[p + 2], a, b)
            p += 3
        nref = int(dec(ls[nz[p]])); p += 1 + nref
    assert p == len(nz) and sorted(edits) == sorted(want), (lo, set(want) - set(edits))
    for e, (ndl, nd, i0, i2, a, b) in sorted(edits.items(), reverse=True):
        col, mau = ls[i2], ls[i0 + 1]
        ls[i0:i2 + 1] = [("%.1f   ,   %.1f " % (a, XS)).encode(), mau, col, ("%.1f   ,   %.1f " % (XS, XE)).encode(), want[e].encode(), b"0",
                         ("%.1f   ,   %.1f " % (XE, b)).encode(), mau, col]
        ls[ndl] = re.sub(rb"\d+", b"%d" % (nd + 2), ls[ndl], count=1)
    open(EXP + r"\NIW%s_110_surastra230_draft.ASC" % lo, "wb").write(b"\r\n".join(ls))

# ---------------------------------------------------------------- digin backups
for lo, pts in (("65", A), ("70", B)):
    open(EXP + r"\maurya_kaccha %s.txt" % lo, "w", newline="\r\n").write("%d\n" % len(pts) + "".join("%.5f , %.5f\n" % q for q in pts))

# ---------------------------------------------------------------- sheet rows
def tsv(name, rows): open(EXP + "\\" + name, "w", encoding="utf-8", newline="").write("".join("\t".join(str(c) for c in r) + "\r\n" for r in rows))
TODAY = "12/25/2026"
new_row = lambda a, tile, n, pts, w, desc: [a, TODAY, "POLBND", tile, n, len(pts), g(pts[0][0]), g(pts[0][1]), g(pts[-1][0]), g(pts[-1][1])] + w + [desc]
tsv("borders_sheet_new_surastra230.tsv", [
    new_row(6310, "110/065", 14, A, [XS, XE, "", ""], "maurya_kaccha 65") + ["freehand per Linn Atlas"],
    new_row(6311, "110/070", 26, p12[K:], [-610.1, -317.5, XS, XE], "anarta_saurashtra"),
    new_row(6312, "110/070", 27, B, [XS, XE, "", ""], "maurya_kaccha 70") + ["freehand per Linn Atlas"]])
import csv
sheet = {r[0]: r[1:] for r in csv.reader(open(SC + r"\ancient_index.xlsx__borders.tsv", encoding="utf-8-sig"), delimiter="\t", quoting=csv.QUOTE_NONE) if r}
import datetime
rows = []
for sr, n in (("148", 11), ("149", 12), ("150", 13), ("153", 16)):
    r = list(sheet[sr]); r += [""] * (15 - len(r)); assert r[3] == "110/070" and r[4] == str(n), r
    if r[1].isdigit(): r[1] = (datetime.date(1899, 12, 30) + datetime.timedelta(int(r[1]))).strftime("%m/%d/%Y")
    assert r[10:14] == ["-610.1", "-317.5", "", ""], r
    r[12:14] = [XS, XE]
    if n == 12: r[5], r[8], r[9] = K + 1, g(V[0]), g(V[1]); r += [""] * (16 - len(r)); r[15] = "#12 => 12, 26"
    while r and r[-1] == "": r.pop()
    rows.append(r)
tsv("borders_sheet_edits_surastra230_110070.tsv", rows)
tsv("actions_row_surastra230.tsv", [[13194, TODAY, XS, "", "Saurashtra breaks from the Maurya Empire and Kutch slips out of its control (Linn Atlas; date a guess; both regained c. -222)", XE, "110/65", "110/70"]])

files = [("POL065_110_surastra230_draft.PRN", P65, "110/065: new border #14 (Kutch line, west half)"),
         ("POL070_110_surastra230_draft.PRN", P70, "110/070: #12 split => 12, 26; new #27 (Kutch line, east half); #11 #12 #13 #16 #26 visible -230.5 to -222.5")]
for lo in ("065", "070"):
    extra = "; ".join("#%d gap -230.5 to -222.5, new #%d Unknown + #%d Maurya" % (par, a, b) for (tt, par), (a, b) in NEW.items() if tt == lo)
    files.append(("PAR%s_110_surastra230_draft.ASC" % lo, M + r"\polareas\110\PAR%s.ASC" % lo,
                  "110/%s: %s to Saurashtra; %s to Unknown; %s" % (lo, " ".join("#%d" % e for e in SAUR[lo]), " ".join("#%d" % e for e in UNKN[lo]), extra)))
for lo in ("065", "070"):
    files.append(("NIW%s_110_surastra230_draft.ASC" % lo, M + r"\niw\110\NIW%s.ASC" % lo, "110/%s: river islands, %d to Saurashtra, %d to Unknown" % (lo, len(NSA[lo]), len(NUN[lo]))))
for lo in ("65", "70"): files.append(("maurya_kaccha %s.txt" % lo, M + r"\digin files\maurya_kaccha %s.txt" % lo, "digin backup"))
manual = [("borders sheet: 3 NEW rows (A 6310, 6311, 6312)", "ancient index.xlsx > borders: after A 6309 / with the other 110 rows", "borders_sheet_new_surastra230.tsv"),
          ("borders sheet: 4 UPDATED rows, 110/070 #11 #12 #13 #16 (sheet rows 148, 149, 150, 153)", "ancient index.xlsx > borders: paste each from column A over its row", "borders_sheet_edits_surastra230_110070.tsv"),
          ("actions row A 13194", "animation actions.xlsx > data: sheet row 13195; paste from col A, K untouched", "actions_row_surastra230.tsv")]
notes = ["Saurashtra = the existing name and color. Dates -230.5 to -222.5 (guess)."]
package("surastra230", files, manual, notes)
print("new PAR:", NEW)

# ---------------------------------------------------------------- verify the drafts (overlay copy)
OV = SC + r"\ov_sur"; shutil.rmtree(OV, ignore_errors=True)
for sub in os.listdir(M):
    if os.path.isdir(M + "\\" + sub + r"\110"): shutil.copytree(M + "\\" + sub + r"\110", OV + "\\" + sub + r"\110")
for lo in ("065", "070"):
    for kind, sub, ext in (("POL", "pols", "PRN"), ("PAR", "polareas", "ASC"), ("NIW", "niw", "ASC")):
        shutil.copy(EXP + r"\%s%s_110_surastra230_draft.%s" % (kind, lo, ext), OV + r"\%s\110\%s%s.%s" % (sub, kind, lo, ext))
from shapely.ops import unary_union
km = lambda s: s.area * 111.32 * 110.57 * math.cos(math.radians(22.8))
def geoms(root, year):
    X.DATA_DIR = root; out = []
    for lo in ("065", "070"):
        T = X.load_tile("110", lo)
        for e in T["par_entries"]:
            if e["areaType"] != 1: continue
            d = [d for d in e["dateRanges"] if d["from"] <= year < d["to"]]
            if not d or d[0]["name"] not in (MAU, SA, UNK) or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
            ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])
            s = X.ring_to_polygon(ring, [0]); out.append((lo, e["entryIndex"], d[0]["name"], s.is_valid, s.buffer(0)))
    return out
new_ids = {(lo, i) for (lo, _), ids in NEW.items() for i in ids}
ours = {(lo, e) for lo in SAUR for e in SAUR[lo] + UNKN[lo]} | set(CARVE) | new_ids
before = [x for x in geoms(M, -231.0) if (x[0], x[1]) in ours]
for year in (-231.0, -230.0, -222.0):
    after = [x for x in geoms(OV, year) if (x[0], x[1]) in ours]
    U0 = unary_union([x[4] for x in before]); U1 = unary_union([x[4] for x in after])
    by = {n: km(unary_union([x[4] for x in after if x[2] == n])) for n in (MAU, SA, UNK)}
    print(year, "entries", len(after), {k: round(v) for k, v in by.items()}, "| lost %.1f gained %.1f overlap %.1f" % (km(U0.difference(U1)), km(U1.difference(U0)), sum(km(x[4]) for x in after) - km(U1)),
          "| invalid", [(x[0], x[1]) for x in after if not x[3]])
