r"""Quick-Look build: master geojsonl -> time-bucketed, simplified static JSON for the Quick-Look viewer.

  python quicklook_build.py [--master PATH] [--out DIR] [--budget-mb 5] [--tol 0.01] [--from-year Y --to-year Y]

Output (DIR, default mapper/exports/quicklook_proto/data):
  index.json            {"buckets":[{"a":..,"b":..,"f":"b0001.json","n":rows}], "min":..,"max":..}
  b0001.json ...        {"rows":[[id,name,type,from,to,color|null,memberOf,flags,geom], ...]}
A row is in every bucket whose span [a,b) it touches. The viewer picks the bucket for the chosen date and filters from<=y<=to.
flags: 1 = 'Overlaps dot-tribe(s)' (pale containment polygon). geom = GeoJSON geometry with coords rounded to 3 decimals.
Never touches the master file."""
import argparse, json, os, sys, time
import shapely
from shapely.geometry import shape, mapping

ap = argparse.ArgumentParser()
ap.add_argument("--master", default=r"C:\My stuff\ClaudeTest\mapper\exports\cliopatria_master.geojsonl")
ap.add_argument("--out", default=r"C:\My stuff\ClaudeTest\mapper\exports\quicklook_proto\data")
ap.add_argument("--budget-mb", type=float, default=5.0)
ap.add_argument("--tol", type=float, default=0.01)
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
        if typ in ("POLITY", "TRIBAL_AREA", "TRANSIENT") and g["type"] in ("Polygon", "MultiPolygon"):
            sg = shapely.simplify(shape(g), a.tol if typ != "TRANSIENT" else a.tol * 0.3, preserve_topology=True)
            if sg.is_empty: continue
            g = mapping(sg); g = {"type": g["type"], "coordinates": rnd(g["coordinates"])}
        else:
            g = {"type": g["type"], "coordinates": rnd(g["coordinates"])}
        flag = 1 if str(p.get("OverlapNote", "")).startswith("Overlaps dot-tribe") else 0
        r = [p["Index"], p["Name"], {"POLITY": "P", "TRIBAL_AREA": "T", "TRANSIENT": "X", "CITY": "C"}[typ], p["FromYear"], p["ToYear"], color(p),
             (p.get("MemberOf") or "").strip("() "), flag, g]
        rows.append((r, len(json.dumps(r, separators=(",", ":")))))
        if n % 5000 == 0: print(n, "rows read", round(time.time() - t0), "s", flush=True)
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
json.dump({"buckets": idx, "min": lo, "max": hi, "built": time.strftime("%Y-%m-%d")}, open(os.path.join(a.out, "index.json"), "w"))
print(len(idx), "buckets; total", round(sum(b["mb"] for b in idx), 1), "MB; largest", max(b["mb"] for b in idx), "MB; years", lo, "..", hi)
