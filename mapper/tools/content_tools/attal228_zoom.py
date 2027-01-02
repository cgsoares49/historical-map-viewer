exec(open("attal228_draft.py", encoding="utf-8").read().split("fig, ax = plt.subplots(3")[0])
exec(open("attal228_lakes.py", encoding="utf-8").read().split("R = Polygon")[0].replace("import pickle", ""))
fig, a = plt.subplots(figsize=(17, 8))
for n, g in AR:
    c = "#f4e8a0" if "Hierax" in n else "#a8d8a0" if "Pergam" in n else "#e4e4dc"
    for q in getattr(g, "geoms", [g]):
        if hasattr(q, "exterior"): a.fill(*q.exterior.xy, color=c, lw=0); a.plot(*q.exterior.xy, color="#666655", lw=.4)
for g in L:
    for q in getattr(g, "geoms", [g]): a.fill(*q.exterior.xy, color="#5aa0e0")
a.fill(*S["retreat"].exterior.xy, color="#a0522d"); a.plot(*S["retreat"].exterior.xy, "k", lw=.5); a.plot(*S["massed"].exterior.xy, "k", lw=1, ls="--")
for nm, (u, v) in {"Harpasa": H, "Apamea": (30.17, 38.07), "Mazaka": (35.4833, 38.7333)}.items(): a.plot(u, v, "ko", ms=3); a.annotate(nm, (u + .04, v + .02), fontsize=10, weight="bold")
a.set_xlim(27.8, 36.2); a.set_ylim(36.7, 39.3); a.set_aspect(1.27); a.set_title("Hierax retreat south of the lakes  -228.5 to -228.4")
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\attalus228_draft8.png", dpi=90)
print("lake overlap km2 %.1f" % sum(S["retreat"].intersection(g).area * 9800 for g in L))
