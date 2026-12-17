r"""Quick-Look build: master geojsonl -> time-bucketed, simplified static JSON for the Quick-Look viewer.

  python quicklook_build.py [--master PATH] [--out DIR] [--budget-mb 5] [--tol 0.01] [--from-year Y --to-year Y]

Output (DIR, default mapper/exports/quicklook_proto/data):
  index.json            {"buckets":[{"a":..,"b":..,"f":"b0001.json","n":rows}], "min":..,"max":..}
  b0001.json ...        {"rows":[[id,name,type,from,to,color|null,memberOf,flags,geom], ...]}
A row is in every bucket whose span [a,b) it touches. The viewer picks the bucket for the chosen date and filters from<=y<=to.
flags: 1 = 'Overlaps dot-tribe(s)' (pale containment polygon). geom = GeoJSON geometry with coords rounded to 3 decimals.
Years after MAPPER's content end come from Cliopatria v0.2.2 (Seshat Global History Databank, CC BY 4.0, doi 10.5281/zenodo.24518977):
rows get id >= 10000000 and a 10th field = Wikipedia phrase; RELATION (alliance) rows are skipped; composite rows '(Name)' are kept
(drawn under their members). User rows are clipped to end at the content end; Cliopatria rows start just after it.
Never touches the master file."""
import argparse, json, os, sys, time
import shapely
from shapely.geometry import shape, mapping

ap = argparse.ArgumentParser()
ap.add_argument("--master", default=r"C:\My stuff\ClaudeTest\mapper\exports\cliopatria_master.geojsonl")
ap.add_argument("--out", default=r"C:\My stuff\ClaudeTest\mapper\exports\quicklook_proto\data")
ap.add_argument("--budget-mb", type=float, default=5.0)
ap.add_argument("--tol", type=float, default=0.01)
ap.add_argument("--cliopatria", default=r"C:\My stuff\ClaudeTest\mapper\exports\cliopatria_v0.2.2.geojson")
ap.add_argument("--content-end", type=float, default=float(json.load(open(r"C:\My stuff\ClaudeTest\mapper\version.json"))["contentEnd"]))
ap.add_argument("--from-year", type=float, default=-9999)
ap.add_argument("--to-year", type=float, default=9999)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

def rnd(c):
    if isinstance(c[0], (int, float)): return [round(c[0], 3), round(c[1], 3)]
    return [rnd(x) for x in c]
def color(p):
    try: return "#%02x%02x%02x" % (int(float(p["ColorR"])), int(float(p["ColorG"])), int(float(p["ColorB"])))
    except (TypeError, ValueError): return None

rows = []; t0 = time.time()
with open(a.master, encoding="utf-8") as f:
    for n, line in enumerate(f):
        ft = json.loads(line); p = ft["properties"]; g = ft["geometry"]
        if not g or p["ToYear"] < a.from_year or p["FromYear"] > a.to_year: continue
        typ = p["Type"]
        # TRIBAL_AREA rows mix dot circles (51-vertex rings under 0.5 deg = areaType 0 dots) with real
        # bordered areas (Carthage, Sinope...). Dots stay "T"; real areas are drawn as polities "P".
        parts = [(typ, g)]
        if typ == "TRIBAL_AREA" and g["type"] in ("Polygon", "MultiPolygon"):
            polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
            def isdot(pl):
                r = pl[0]; xs = [q[0] for q in r]; ys = [q[1] for q in r]
                return len(r) == 51 and max(xs) - min(xs) < 0.5 and max(ys) - min(ys) < 0.5
            dots = [pl for pl in polys if isdot(pl)]; areas = [pl for pl in polys if not isdot(pl)]
            mk = lambda L: {"type": "Polygon", "coordinates": L[0]} if len(L) == 1 else {"type": "MultiPolygon", "coordinates": L}
            parts = ([("TRIBAL_AREA", mk(dots))] if dots else []) + ([("POLITY", mk(areas))] if areas else [])
        for typ, g in parts:
            if typ in ("POLITY", "TRIBAL_AREA", "TRANSIENT") and g["type"] in ("Polygon", "MultiPolygon"):
                sg = shapely.simplify(shape(g), a.tol if typ != "TRANSIENT" else a.tol * 0.3, preserve_topology=True)
                if sg.is_empty: continue
                g = mapping(sg); g = {"type": g["type"], "coordinates": rnd(g["coordinates"])}
            else:
                g = {"type": g["type"], "coordinates": rnd(g["coordinates"])}
            if typ != "CITY":
                if p["FromYear"] > a.content_end: continue
            flag = 1 if str(p.get("OverlapNote", "")).startswith("Overlaps dot-tribe") else 0
            r = [p["Index"], p["Name"], {"POLITY": "P", "TRIBAL_AREA": "T", "TRANSIENT": "X", "CITY": "C"}[typ], p["FromYear"], p["ToYear"] if typ == "CITY" else min(p["ToYear"], a.content_end), color(p),
                 (p.get("MemberOf") or "").strip("() "), flag, g]
            rows.append((r, len(json.dumps(r, separators=(",", ":")))))
        if n % 5000 == 0: print(n, "rows read", round(time.time() - t0), "s", flush=True)
# ---- Cliopatria rows for the years after the content end
import hashlib
def hcol(n):
    h = hashlib.md5(n.encode("utf-8")).digest(); return "#%02x%02x%02x" % (90 + h[0] % 140, 90 + h[1] % 140, 90 + h[2] % 140)
ncl = 0
if a.cliopatria and os.path.exists(a.cliopatria):
    with open(a.cliopatria, encoding="utf-8") as f:
        for n, line in enumerate(f):
            line = line.strip().rstrip(",")
            if not line.startswith('{ "type": "Feature"'): continue
            ft = json.loads(line); p = ft["properties"]; g = ft["geometry"]
            if p["Type"] != "POLITY" or not g: continue
            fy, ty = p["FromYear"], p["ToYear"]                       # Cliopatria year Y (negative = BCE) = our interval [Y-0.9, Y] for BCE
            f2 = fy - 0.9 if fy < 0 else float(fy); t2 = float(ty) if ty < 0 else ty + 0.99
            if f2 > a.to_year or t2 < a.from_year: continue   # all years: the viewer decides per year whether MAPPER or Cliopatria is shown
            sg = shapely.simplify(shape(g), a.tol, preserve_topology=True)
            if sg.is_empty: continue
            gg = mapping(sg); gg = {"type": gg["type"], "coordinates": rnd(gg["coordinates"])}
            name = p["Name"]; disp = name[1:-1] if name.startswith("(") and name.endswith(")") else name
            r = [10000000 + n, disp, "P", round(f2, 3), round(t2, 3), hcol(disp), (p["MemberOf"] or "").strip("() "), 0, gg, p.get("Wikipedia") or ""]
            rows.append((r, len(json.dumps(r, separators=(",", ":"))))); ncl += 1
print(ncl, "Cliopatria rows added")
print(len(rows), "rows kept;", round(sum(s for _, s in rows) / 1e6, 1), "MB simplified")

# --- adaptive buckets: extend b while the bytes of rows touching [a,b) stay under budget
budget = a.budget_mb * 1e6
events = sorted({r[3] for r, _ in rows} | {r[4] for r, _ in rows})
lo = min(r[3] for r, _ in rows); hi = max(r[4] for r, _ in rows)
buckets = []; start = lo
ev = [e for e in events if e > start]
def size(a_, b_): return sum(s for r, s in rows if r[4] >= a_ and r[3] < b_)
while start < hi + 0.0001:
    nxt = [e for e in events if e > start]
    if not nxt: end = hi + 0.1
    else:
        end = nxt[0]; l, h = 0, len(nxt) - 1              # binary search over event times for the largest end within budget
        while l <= h:
            m = (l + h) // 2
            if size(start, nxt[m]) <= budget: end = nxt[m]; l = m + 1
            else: h = m - 1
    members = [r for r, s in rows if r[4] >= start and r[3] < end]
    buckets.append((start, end, members)); start = end
    if end > hi: break
idx = []
for i, (s, e, mem) in enumerate(buckets, 1):
    fn = "b%04d.json" % i
    open(os.path.join(a.out, fn), "w", encoding="utf-8").write(json.dumps({"rows": mem}, separators=(",", ":")))
    idx.append({"a": s, "b": e, "f": fn, "n": len(mem), "mb": round(os.path.getsize(os.path.join(a.out, fn)) / 1e6, 2)})
mstart = min(r[3] for r, _ in rows if r[0] < 10000000 and r[3] > -9000)
json.dump({"buckets": idx, "min": lo, "max": hi, "mapperStart": mstart, "mapperEnd": a.content_end, "built": time.strftime("%Y-%m-%d")}, open(os.path.join(a.out, "index.json"), "w"))
print(len(idx), "buckets; total", round(sum(b["mb"] for b in idx), 1), "MB; largest", max(b["mb"] for b in idx), "MB; years", lo, "..", hi)
