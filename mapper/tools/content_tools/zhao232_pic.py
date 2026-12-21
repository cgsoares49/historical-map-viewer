import sys, os, pickle, numpy as np
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from PIL import Image, ImageDraw, ImageFont
from shapely.ops import unary_union
X.DATA_DIR = r"C:\My stuff\mapper"
B = pickle.load(open(os.path.join(os.environ["CLAUDE_JOB_DIR"], "tmp", "zhao232_blobs.pkl"), "rb"))
T = X.load_tile("125", "110"); P = {"Qin": [], "Zhao": [], "other": []}
for e in T["par_entries"]:
    if e["areaType"] != 1 or e.get("dotPoint") or not e["polyRefs"]: continue
    d = X.match_date(e["dateRanges"], -232.4)
    if not d or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0]).buffer(0)
    except Exception: continue
    r = d["name"].split(" - ")[0]; P[r if r in P else "other"].append(g)
cols = {"Qin": (200, 150, 110), "Zhao": (60, 170, 90), "other": (225, 225, 215)}
def render(box_, fn, S=140):
    lo0, la0, lo1, la1 = box_; k = np.cos(np.radians((la0+la1)/2)); W = int((lo1-lo0)*S); H = int((la1-la0)*S/k)
    im = Image.new("RGB", (W, H), (200, 220, 240)); d = ImageDraw.Draw(im, "RGBA"); xy = lambda p: ((p[0]-lo0)*S, (la1-p[1])*S/k)
    def draw(g, fill, out=None, w=1):
        for q in (g.geoms if hasattr(g, "geoms") else [g]):
            if q.geom_type != "Polygon": continue
            d.polygon([xy(p) for p in q.exterior.coords], fill=fill, outline=out)
    for r in ("other", "Qin", "Zhao"):
        for g in P[r]: draw(g, cols[r] + (255,), (90, 90, 90, 255))
    for nme, c in (("W", (255, 0, 0, 120)), ("S", (255, 0, 255, 160))):
        if B.get(nme) is not None: draw(B[nme], c, (150, 0, 0, 255))
    im.save(fn); print(fn, im.size)
render((111.8, 37.2, 114.8, 38.8), r"C:\My stuff\ClaudeTest\mapper\exports\zhao232_W_state.png")
render((113.6, 35.5, 115.4, 36.8), r"C:\My stuff\ClaudeTest\mapper\exports\zhao232_S_state.png", 300)
