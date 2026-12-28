import sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
P, O = X.load_primaries_map(), X.load_offsets()
ill = X.resolve_color("Illyrian Kingdom", 12, P, O)
print("Illyrian naval", ill, " threshold 40")
seen = {}
for lat, lon in (("125", "015"), ("125", "020")):
    for e in X.parse_par_full(X.read_lines(X.DATA_DIR + r"\polareas\%s\PAR%s.ASC" % (lat, lon))):
        for r in e["dateRanges"]:
            n = r["name"]
            if r["from"] < -229.6 <= r["to"] and any(k in n for k in ("Epir", "Greek City", "Acarnan", "Illyr", "Achae", "Corcyra", "Aetol")):
                seen[(n, r["colorIndex"])] = 1
for n, ci in sorted(seen):
    c = X.resolve_color(n.split(" - ")[0], ci, P, O)
    if c: print("%-55s off %-4d %s dist %.0f" % (n, ci, c, math.dist(c, ill)))
for n in ("Achaean League", "Acarnania"):
    for ci in (0, 1, 23): 
        c = X.resolve_color(n, ci, P, O); print(n, ci, c, c and math.dist(c, ill))
