r"""Preview of the -234.4 Tartessos/Carthage split drafts -> exports/tartessos_carthage_split_preview.png; also writes the admins row."""
import sys; sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p))
fig, ax = plt.subplots(figsize=(12, 7))
def draw(par, cst, pol, labels, col):
    for e in X.parse_par_full(X.read_lines(par)):
        d = [r for r in e["dateRanges"] if r["from"] <= -234.3 <= r["to"]]
        if not d or d[-1]["name"] not in ("Tartessos", "Carthage - Andalusia") or X.is_transient(e["polyRefs"], pol): continue
        try: rg, _ = X.build_combined_ring(e["polyRefs"], cst, pol); g = X.ring_to_polygon(rg, [0])
        except Exception: continue
        c = "#d9534f" if d[-1]["name"].startswith("Carthage") else "#7aa6d9"
        for h in getattr(g, "geoms", [g]):
            x, y = h.exterior.xy; ax.fill(x, y, color=c, alpha=.55, lw=0); ax.plot(x, y, color="k", lw=.4)
for t, cs in (("350", rd(EXP + r"\CST350_125_tartessos234_draft.PRN")), ("355", rd(M + r"\coasts\125\CST355.PRN"))):
    draw(EXP + r"\PAR%s_125_tartessos234_draft.ASC" % t, cs, rd(EXP + r"\POL%s_125_tartessos234_draft.PRN" % t), None, None)
for t, k in (("350", 26), ("355", 30)):
    p = rd(EXP + r"\POL%s_125_tartessos234_draft.PRN" % t)[k]["points"]; ax.plot(*zip(*p), "-", color="red", lw=2)
for nm, x, y in (("Hispalis", -5.99, 37.39), ("Corduba", -4.779, 37.888), ("Gades", -6.29, 36.53), ("Castulo", -3.63, 38.04)): ax.plot(x, y, "ko", ms=3); ax.text(x + .03, y + .02, nm, fontsize=8)
ax.set_xlim(-9.2, -0.5); ax.set_ylim(36.0, 39.2); ax.set_aspect(1 / .79); ax.set_title("-234.4: Carthage - Andalusia (red) | Tartessos remainder (blue); border in bold red")
fig.savefig(EXP + r"\tartessos_carthage_split_preview.png", dpi=110)
open(EXP + r"\admins_rows_carthage_andalusia234.tsv", "w", newline="").write("Carthage\tCarthage - Andalusia\t66\t\t-234.4\r\n")
