r"""Surastra/Kutch -230.5: which areas. PNG only. Needs surastra230.pkl; reads canonical."""
exec(open("surastra230_draft.py", encoding="utf-8").read().split("atlas = Polygon(")[0])
# Atlas blank (Kutch) block: pale neutral pixels north of the gulf
kbox = np.zeros_like(cream); kbox[int(690 * k):int(800 * k), int(660 * k):int(890 * k)] = True
m = (r_ > 230) & (g_ > 230) & (b_ > 230) & (np.abs(r_ - b_) < 14) & kbox
m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=10)); lab, n = ndimage.label(m); m = lab == 1 + np.argmax(ndimage.sum(m, lab, range(1, n + 1)))
c = max(contourpy.contour_generator(z=np.pad(m, 1).astype(float)).lines(0.5), key=len)
kutch = Polygon([tuple(np.array([x - 1, y - 1, 1]) @ A) for x, y in c]).buffer(0).simplify(0.03)
d = pickle.load(open(E + r"\surastra230.pkl", "rb")); atlas, ents = d["atlas"], d["ents"]
km = lambda s: s.area * 111.32 * 110.57 * math.cos(math.radians(23.2))
SAU = [("110/070", 72), ("110/065", 71), ("110/065", 72)]
print("atlas Kutch %.0f km2" % km(kutch))
cand = []
for t, i, n, s, sau in ents:
    if not n.startswith("Maurya") or (t, i) in SAU: continue
    f = s.intersection(kutch).area / s.area
    q = s.representative_point()
    if f > 0.25 or (68.3 < q.x < 71.4 and 22.6 < q.y < 24.0): cand.append((t, i, f, s))
for t, i, f, s in sorted(cand, key=lambda x: -x[3].area): print("%s #%d area %.0f in-atlas %.2f bounds %s" % (t, i, km(s), f, [round(v, 2) for v in s.bounds]))
def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
fig, ax = plt.subplots(figsize=(14, 10), dpi=110)
for t, i, n, s, sau in ents:
    fc = "#f4a460" if n.startswith("Maurya") else "#dddddd"
    if (t, i) in SAU: fc = "#d8b878"
    for p in polys(s): ax.fill(*p.exterior.xy, fc=fc, ec="#666666", lw=0.6)
for t, i, f, s in cand:
    for p in polys(s): ax.fill(*p.exterior.xy, fc="#ffffff", ec="#0000c0", lw=1, hatch="..")
    if km(s) > 300 or i in (37,): q = s.representative_point(); ax.text(q.x, q.y, "%s #%d" % (t, i), fontsize=8, ha="center", bbox=dict(fc="white", ec="none", alpha=.8))
for t, i, n, s, sau in ents:
    if (t, i) in SAU: q = s.representative_point(); ax.text(q.x, q.y, "%s #%d" % (t, i), fontsize=8, ha="center", bbox=dict(fc="white", ec="none", alpha=.8))
for p in polys(atlas): ax.plot(*p.exterior.xy, c="#c00000", lw=1.4, ls="--", label="Atlas Surastra")
for p in polys(kutch): ax.plot(*p.exterior.xy, c="#008000", lw=1.4, ls="--", label="Atlas blank (Kutch)")
ax.set_xlim(68, 73.5); ax.set_ylim(20.5, 25); ax.set_aspect(1.08); ax.legend(loc="lower right")
ax.set_title("Proposed -230.5: tan = Saurashtra, white dotted = unknown (Kutch)")
fig.tight_layout(); fig.savefig(E + r"\surastra230_v2.png")
