exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
import glob
o = {}
for f in glob.glob(r"C:\My stuff\mapper\polareas\*\PAR*.ASC"):
    if not __import__("re").search(r"PAR\d{3}\.ASC$", f, __import__("re").I): continue
    for e in X.parse_par_full(X.read_lines(f)):
        for r in e["dateRanges"]:
            p = r["name"].split(" - ")[0].strip()
            if p in ("Kingdom of Macedonia", "Boeotia"): o.setdefault(p, {}).setdefault(r["colorIndex"], r["name"])
for p, d in o.items(): print(p, sorted(d.items()))
