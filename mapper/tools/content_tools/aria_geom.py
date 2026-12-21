r"""Aria carve: dump ring structure (POL refs, endpoints) of the D&A entries and the Areia/Drangiana border POLs."""
import sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
ENT = {("120","060"): (58, 64, 40, 44), ("120","065"): (62, 66, 39, 44), ("125","055"): (28, None, 19, None), ("125","060"): (34, 39, 21, None), ("125","065"): (None, 55, None, None)}
def name(i, T):
    return ("POL%d" % (i - 1000)) if i >= 1000 else ("CST%d" % i)
def src(i, T): return T["pol_by_index"].get(i - 1000) if i >= 1000 else T["cst_by_index"].get(i)
for (la, lo), (old, new, areia, dran) in ENT.items():
    T = X.load_tile(la, lo); E = {e["entryIndex"]: e for e in T["par_entries"]}
    for lab, idx in (("OLD D&A", old), ("NEW D&A", new), ("Areia(Alex)", areia), ("Drang(Alex)", dran)):
        if not idx: continue
        e = E[idx]; print("== %s/%s #%d %s | %s" % (la, lo, idx, lab, [(d["from"], d["to"], d["name"][:28]) for d in e["dateRanges"]][-2:]))
        for r in e["polyRefs"]:
            s = src(r[0], T); p = s["points"] if s else []
            dr = s["dateRanges"] if s and r[0] >= 1000 else ""
            print("    %-7s dir%d n=%-3d %s -> %s  %s" % (name(r[0], T), r[1], len(p), tuple(round(v, 3) for v in p[0]) if p else None, tuple(round(v, 3) for v in p[-1]) if p else None, dr))
