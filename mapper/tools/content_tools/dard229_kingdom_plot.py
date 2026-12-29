# Wiki "Dardanian Kingdom (late 3rd century BC)" outline, traced, over the current map (look only)
src = open("dard229_area.py", encoding="utf-8").read()
exec(src.replace("plt.tight_layout(); plt.savefig(EXP + r\"\\dard229_area.png\", dpi=110)", ""))
# traced pixel points; graticule of the Wiki map: lon 19/21/23 at x=454/1052/1649, lat 43/41 at y=671/1464
T = [(862,370),(940,366),(1020,393),(1100,381),(1180,393),(1260,387),(1345,413),(1430,398),(1465,425),(1462,490),(1450,520),(1450,580),(1432,640),(1430,700),(1410,760),(1408,830),(1363,910),(1378,970),(1365,1050),(1353,1085),(1352,1130),(1318,1180),(1295,1212),(1215,1222),(1140,1270),(1115,1265),(1060,1222),(1000,1197),(930,1203),(880,1150),(835,1100),(818,1035),(760,955),(737,915),(722,810),(750,750),(785,675),(780,590),(790,540),(785,490),(815,425)]
K = [(19 + (x - 454) / 298.75, 43 - (y - 671) / 396.5) for x, y in T]
x, y = zip(*(K + [K[0]])); ax.plot(x, y, "r-", lw=2.5)
dots = {"Celts": [(20.58,43.15),(21.96,43.24),(21.21,42.75),(21.87,42.78)], "Dardani": [(22.42,42.88),(20.69,42.54),(21.32,43.24)]}
for n, c in (("Celts", "#d03030"), ("Dardani", "#808020")):
    for k, p in enumerate(dots[n]): ax.plot(*p, "o", color=c, ms=13); ax.text(p[0], p[1] - .09, n + " dot", fontsize=7, ha="center")
plt.tight_layout(); plt.savefig(EXP + r"\dard229_kingdom.png", dpi=110)
