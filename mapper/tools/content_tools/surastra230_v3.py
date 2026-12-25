r"""Kutch line -230.5 traced on the Atlas blank edge. PNG + pickle only."""
exec(open("surastra230_v2.py", encoding="utf-8").read().replace('exec(open("surastra230_draft.py", encoding="utf-8").read().split("atlas = Polygon(")[0])', 'exec(open("surastra230_draft.py", encoding="utf-8").read().split("atlas = Polygon(")[0])').split("def polys(g)")[0])
from shapely.geometry import LineString
from shapely.ops import split as ssplit
# finer trace of the Atlas blank block
m = (r_ > 230) & (g_ > 230) & (b_ > 230) & (np.abs(r_ - b_) < 14) & kbox
m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3)); lab, n = ndimage.label(m); m = lab == 1 + np.argmax(ndimage.sum(m, lab, range(1, n + 1)))
c = max(contourpy.contour_generator(z=np.pad(m, 1).astype(float)).lines(0.5), key=len)
ring = list(Polygon([tuple(np.array([x - 1, y - 1, 1]) @ A) for x, y in c]).buffer(0).simplify(0.012).exterior.coords)[:-1]
iw = min(range(len(ring)), key=lambda i: ring[i][0] - 0.8 * ring[i][1]); ie = max(range(len(ring)), key=lambda i: ring[i][0])
def chain(a, b, step):
    out = [ring[a]]; i = a
    while i != b: i = (i + step) % len(ring); out.append(ring[i])
    return out
up = max((chain(iw, ie, 1), chain(iw, ie, -1)), key=lambda ch: np.mean([p[1] for p in ch]))
T070 = X.load_tile("110", "070"); p12 = T070["pol_by_index"][12]["points"]
W = (68.7637, 23.8777); Ev = min(p12, key=lambda q: math.hypot(q[0] - up[-1][0], q[1] - up[-1][1])); K = p12.index(Ev)
x0, x1 = up[0][0], up[-1][0]
line = [W]
for p in up:
    t = (x1 - p[0]) / (x1 - x0)                       # 1 at the Atlas west end, 0 at the east end
    q = (p[0] + (W[0] - x0) * t ** 2, p[1] + (W[1] - up[0][1]) * t ** 4)
    if q[0] > line[-1][0] + 0.02 and q[0] < Ev[0] - 0.02: line.append((round(q[0], 4), round(q[1], 4)))
line.append(Ev)
# exact vertex on the 70E tile edge
for i in range(len(line) - 1):
    a_, b2 = line[i], line[i + 1]
    if a_[0] < 70 < b2[0]:
        line.insert(i + 1, (70.0, round(a_[1] + (b2[1] - a_[1]) * (70 - a_[0]) / (b2[0] - a_[0]), 4))); break
print("line points", len(line), "east end", Ev, "= vertex", K, "of POL12 (n=%d)" % len(p12), "| 70E at", [p for p in line if p[0] == 70.0], "| simple", LineString(line).is_simple)
ln = LineString(line)
G = {(t, i): s for t, i, n, s, sau in ents}
north = Polygon(line + [(line[-1][0] + 0.05, 22.0), (67, 22.0), (67, W[1])]).buffer(0)     # everything below the line
kset = []
for key in (("110/065", 77), ("110/070", 81)):
    part = G[key].intersection(north)
    big = max(getattr(part, "geoms", [part]), key=lambda g: g.area); kset.append(big)
    print(key, "to unknown %.0f km2, stays %.0f" % (km(big), km(G[key]) - km(big)))
SAU = SAU + [("110/070", 73)]
def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
fig, ax = plt.subplots(figsize=(14, 10), dpi=110)
for t, i, n, s, sau in ents:
    fc = "#d8b878" if (t, i) in SAU else ("#f4a460" if n.startswith("Maurya") else "#dddddd")
    for p in polys(s): ax.fill(*p.exterior.xy, fc=fc, ec="#666666", lw=0.6)
for s in kset:
    for p in polys(s): ax.fill(*p.exterior.xy, fc="#ffffff", ec="#888888", lw=0.6)
for p in polys(atlas): ax.plot(*p.exterior.xy, c="#c00000", lw=1, ls="--", label="Atlas Surastra")
for p in polys(kutch): ax.plot(*p.exterior.xy, c="#008000", lw=1, ls="--", label="Atlas blank (Kutch)")
ax.plot(*zip(*line), c="#0000c0", lw=2.5, label="new Kutch line")
for p, nm in ((line[0], "start"), (line[-1], "end")): ax.plot(*p, "ko", ms=5); ax.text(p[0], p[1] + 0.06, nm, fontsize=9)
ax.axvline(70, c="#555555", lw=0.6, ls=":")
ax.set_xlim(68, 73.5); ax.set_ylim(20.5, 25); ax.set_aspect(1.08); ax.legend(loc="lower right")
ax.set_title("-230.5: tan = Saurashtra, white = unknown (Kutch), blue = new line")
fig.tight_layout(); fig.savefig(E + r"\surastra230_v3.png")
pickle.dump(dict(line=line, pol12_vertex=K, sau=SAU), open(E + r"\surastra230_v3.pkl", "wb"))
