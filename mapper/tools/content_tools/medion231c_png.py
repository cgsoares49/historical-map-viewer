import sys, math, pickle; sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.stdout.reconfigure(encoding="utf-8")
from medion231_shape import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = pickle.load(open(EXP + r"\medion231c_rings.pkl", "rb")); MED = (21.125024, 38.782497); g1125 = ent(T20, 1125)
def base(ax, xl, yl, title, lab=True):
    for g in (land.geoms if hasattr(land, "geoms") else [land]):
        x, y = g.exterior.coords.xy; ax.fill(x, y, color="#e8dfc0", zorder=1); ax.plot(x, y, color="#555", lw=.6, zorder=2)
        for h in g.interiors: x, y = zip(*h.coords); ax.fill(x, y, color="white", zorder=1.5); ax.plot(x, y, color="#555", lw=.5, zorder=2)
    ax.axvspan(21.17, 22, color="#bbb", alpha=.35, zorder=1.2)
    for g, c, a in ((g326, "tab:blue", .45), (g1125, "tab:red", .40)):
        x, y = zip(*g.exterior.coords); ax.fill(x, y, color=c, alpha=a, zorder=3); ax.plot(x, y, color=c, lw=.7, zorder=3)
    for k, c, a in (("conn", "tab:cyan", .6), ("march", "tab:green", .55), ("siege", "tab:red", .45)):
        r = R[k]; x, y = zip(*(r + [r[0]])); ax.fill(x, y, color=c, alpha=a, zorder=4); ax.plot(x, y, color="navy" if k == "conn" else ("darkgreen" if k == "march" else "darkred"), lw=.8, zorder=5)
    ax.plot([MED[0]], [MED[1]], "k*", ms=13, zorder=7); ax.annotate("Medion", (MED[0] + .01, MED[1] + .012), fontsize=10, weight="bold", zorder=7)
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect(1 / math.cos(math.radians(38.7))); ax.grid(alpha=.3); ax.set_title(title, fontsize=10)
    if lab:
        for nm, x, y in (("Leukos", 20.64, 38.72), ("Taphos", 20.80, 38.64), ("Kalamos", 20.93, 38.57), ("Ithaca", 20.66, 38.40)): ax.annotate(nm, (x, y), fontsize=8, color="darkgreen", zorder=8)
fig, ax = plt.subplots(figsize=(15, 8)); base(ax, (19.85, 21.3), (38.35, 38.92), "A. Whole passage: blue = #326, cyan = new offshore connector, green = Illyrian land snake landing -> Medion, red = Aetolian army #1125 + siege crescent (grey = data edge, not sea)")
plt.tight_layout(); plt.savefig(EXP + r"\medion231c_A_overview.png", dpi=62); plt.close()
fig, axs = plt.subplots(1, 2, figsize=(16, 7.5))
base(axs[0], (20.95, 21.3), (38.62, 38.92), "B. Medion zoom: siege crescent (open to SW), Illyrian land snake arrives from SW, dot clear", lab=False)
base(axs[1], (19.9, 20.45), (38.45, 38.8), "C. Junction at the tile line (lon 20.0): #326 -> connector")
plt.tight_layout(); plt.savefig(EXP + r"\medion231c_BC_zooms.png", dpi=62); plt.close(); print("ok")
