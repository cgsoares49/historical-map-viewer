import pickle
from shapely.geometry import Polygon, LineString
def lakes(t):
    out, cur = [], []
    for l in open(r"C:\My stuff\mapper\inwaters\125\IWA%s.PRN" % t, encoding="latin-1").read().split("\n") + [""]:
        v = l.replace(",", " ").split()
        try: assert len(v) == 2; p = (float(v[0]), float(v[1])); assert 20 < p[0] < 40 and 30 < p[1] < 45
        except Exception:
            if len(cur) > 3: out.append(Polygon(cur).buffer(0))
            cur = []; continue
        cur.append(p)
    return out
L = lakes("025") + lakes("030") + lakes("035")
R = Polygon(pickle.load(open("attal228.pkl", "rb"))["retreat"])
for g in sorted(L, key=lambda g: -g.area):
    c = g.centroid
    if 29 < c.x < 34.5 and g.area > 0.005: print("lake at %.2f,%.2f area km2 %d lat %.2f..%.2f overlaps retreat %s" % (c.x, c.y, g.area * 9800, g.bounds[1], g.bounds[3], g.intersects(R)))
