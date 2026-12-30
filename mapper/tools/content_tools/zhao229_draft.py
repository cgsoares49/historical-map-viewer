"""-229 Qin's three columns into Zhao and Li Mu's defence: draft shapes (look only: PNG + pkl)."""
import pickle
exec(open("zhao229_look.py", encoding="utf-8").read().split("plt.tight_layout")[0])
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
def smooth(c, n=3):
    for _ in range(n):
        c = [c[0]] + [q for a, b in zip(c, c[1:]) for q in ((.75*a[0]+.25*b[0], .75*a[1]+.25*b[1]), (.25*a[0]+.75*b[0], .25*a[1]+.75*b[1]))] + [c[-1]]
    return c
def army(route, r=0.07):
    return unary_union([LineString(smooth(route)).buffer(r, cap_style=2, join_style=1), Point(route[-1]).buffer(r)]).simplify(0.006)
JX = (114.15, 38.05)
ROUTES = {
 "Wang Jian": [(111.3,38.2),(111.8,38.1),(112.15,37.85),(112.55,37.82),(113.0,37.92),(113.4,37.85),(113.65,38.0),(113.9,38.0),JX],
 "Li Mu":     [(114.45,36.78),(114.55,37.07),(114.48,37.4),(114.62,37.7),(114.45,37.95),JX],
 "Yang Duanhe": [(113.85,35.4),(114.1,35.55),(114.28,35.85),(114.3,36.12),(114.45,36.35),(114.47,36.47)],
 "Qiang Hui": [(115.75,36.0),(115.45,36.25),(115.2,36.33),(114.95,36.52),(114.72,36.6)]}
S = {k: army(v) for k, v in ROUTES.items()}
for k, g in S.items(): assert g.geom_type == "Polygon", k; print(k, len(g.exterior.coords), [round(v, 2) for v in g.bounds])
pickle.dump({k: list(g.exterior.coords)[:-1] for k, g in S.items()}, open("zhao229.pkl", "wb"))
for k, g in S.items():
    ax.fill(*g.exterior.xy, color="#a0401a" if k != "Li Mu" else "#0f6b30"); ax.plot(*g.exterior.xy, "k", lw=.5)
    p = ROUTES[k][0 if k != "Li Mu" else 2]
    ax.annotate(k, (p[0] + .08, p[1] + .12), fontsize=10, color="black", weight="bold", bbox=dict(fc="white", ec="none", alpha=.7))
ax.set_xlim(110.5, 117); ax.set_ylim(35, 39.5); ax.set_title("-229 draft (orange-brown = Qin columns, dark green = Li Mu)")
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\zhao229_draft.png", dpi=100)
