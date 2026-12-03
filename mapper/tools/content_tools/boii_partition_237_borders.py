r"""Border windows ended by the SE Boii -> Rome transfer (-237.4): POL 130/012 #815 (old Boii/Roman boundary; after -237.4 both sides are plain 'Roman Republic': new S piece #867 and #808) -> last window ends -237.4.
Also draws the preview. Drafts to exports (never writes C:\My stuff\mapper)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, pol_set_ranges, locate_pol
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XS = -237.4
src = M + r"\pols\130\POL012.PRN"; L = load(src); n = 815
rs = [(a, b) for a, b, _ in locate_pol(L)[n]["ranges"]]; a, b = rs[-1]; assert b == -1.0 and a < XS, rs
L2 = pol_set_ranges(L, n, rs[:-1] + [(a, XS)]); dst = EXP + r"\POL012_130_partition237_borders_draft.PRN"; save(dst, L2)
A = X.parse_cst_pol_full(X.read_lines(src)); B = X.parse_cst_pol_full(X.read_lines(dst)); raw = open(dst, "rb").read()
ch = [k for k in A if A[k] != B[k]]
print("POL 130/012: blocks %d -> %d | changed %s (expected [815]) | geometry unchanged %s | bareLF %d last byte %d" % (len(A), len(B), ch, all(A[k]["points"] == B[k]["points"] for k in A), raw.count(b"\n") - raw.count(b"\r\n"), raw[-1]))
print("   POL 815: %s -> %s" % (A[815]["dateRanges"], B[815]["dateRanges"]))
import difflib
print("   diff:", [x for x in difflib.unified_diff(open(src, "rb").read().decode("latin-1").split("\r\n"), raw.decode("latin-1").split("\r\n"), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))])
# ---- preview ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p))
cst12 = rd(EXP + r"\CST012_130_partition237_draft.PRN"); pol6 = rd(EXP + r"\POL006_130_partition237_draft.PRN"); pol12 = rd(src)
T6 = X.load_tile("130", "006"); T12 = X.load_tile("130", "012"); cst6 = T6["cst_by_index"]
P6 = X.parse_par_full(X.read_lines(EXP + r"\PAR006_130_partition237_draft.ASC")); P12 = X.parse_par_full(X.read_lines(EXP + r"\PAR012_130_partition237_draft.ASC"))
def ring(P, cs, po, e): ent = [x for x in P if x["entryIndex"] == e][0]; rg, h = X.build_combined_ring(ent["polyRefs"], cs, po); return rg
fig, ax = plt.subplots(figsize=(12, 7.5))
for P, cs, po, e, col, lab in ((P6, cst6, pol6, 122, "tab:blue", "Boii N (stays Boii)"), (P12, cst12, pol12, 866, "tab:blue", None), (P6, cst6, pol6, 123, "tab:red", "Roman Republic S (new, from -237.4)"), (P12, cst12, pol12, 867, "tab:red", None)):
    xs, ys = zip(*ring(P, cs, po, e)); ax.fill(xs, ys, color=col, alpha=.35, label=lab); ax.plot(xs, ys, color=col, lw=.6)
for p, cs_ in ((pol12[868], None), (pol6[89], None)): xs, ys = zip(*p["points"]); ax.plot(xs, ys, "k-", lw=2, label="your border (POL 868 + 89)" if p is pol12[868] else None)
for P, cs, po, e in ((P12, cst12, pol12, 809), (P12, cst12, pol12, 808)):
    xs, ys = zip(*ring(P, cs, po, e)); ax.plot(xs, ys, color="goldenrod" if e == 809 else "firebrick", lw=.6)
for P, cs, po, es in ((P6, cst6, pol6, (120, 121, 119)), (P12, cst12, pol12, (864, 865))):
    for e in es:
        try: xs, ys = zip(*ring(P, cs, po, e)); ax.plot(xs, ys, color="gray", lw=.5, ls=":")
        except Exception: pass
ax.axvline(12.0, color="k", ls="--", lw=.6)
for nm, p, mk in (("C (coast split, CST 139 => 139,158)", (12.29244, 44.46406), "s"), ("S (POL 63 => 63,90)", (11.7493, 44.2426), "s"), ("Ravenna", (12.2, 44.42), "o"), ("Ariminum", (12.5632, 44.059), "o"), ("Bononia", (11.3455, 44.4946), "o"), ("Sarsina", (12.15, 43.92), "o")):
    ax.plot(*p, "k" + mk, ms=5); ax.annotate(nm, p, xytext=(4, 4), textcoords="offset points", fontsize=8)
ax.set_xlim(11.2, 12.8); ax.set_ylim(43.85, 44.85); ax.set_aspect(1 / math.cos(math.radians(44.3))); ax.grid(alpha=.3); ax.legend(loc="upper left", fontsize=8); ax.set_title("SE Boii (Senone) to Rome at -237.4 (carve along the user's border)")
plt.tight_layout(); plt.savefig(EXP + r"\boii_partition_237_preview.png", dpi=95)
