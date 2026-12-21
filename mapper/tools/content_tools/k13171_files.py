r"""K13171 (-232.5): Epirote republic. Drafts only (never writes C:\My stuff\mapper).
 125/020: PAR #445/446/447/858 Kingdom of Epirus -> Epirus; #5 Epirus - Corcyra; #774 Ambracia + #406 Amphilochia -> Aetolian League;
          #1123 W Acarnania -> Acarnania; #1056 Phocis -> Aetolian League (whole entry, no carve).
 125/015: #4/#5/#6 Epirus, #8 Epirus - Corcyra.   130/018: #133/#134 Epirus.   Outputs: exports/*_k13171_draft.*"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par, _fmt_pol_range
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XS = -232.5
dec = lambda b: b.decode("latin-1").strip()
def nums(b): return [x for x in re.split(r"[\s,]+", dec(b)) if x]
def blocks(lines):
    idx = [i for i, l in enumerate(lines) if dec(l)]; p = 1; out = {}
    for _ in range(int(dec(lines[idx[0]]))):
        h = idx[p]; bi = int(nums(lines[h])[1]); p += 1
        nd = int(dec(lines[idx[p]])); p += 1; rl = idx[p:p + nd]; p += nd
        pc = int(dec(lines[idx[p]])); p += 1; pts = idx[p:p + pc]; p += pc
        out[bi] = dict(pts=pts)
    assert p == len(idx); return out
def bump(out):
    first = next(i for i, l in enumerate(out) if dec(l)); out[first] = re.sub(rb"\d+", b"%d" % (int(dec(out[first])) + 1), out[first], count=1)
def refs_lines(lines, e):
    last = locate_par(lines)[e]["ranges"][-1][4][2]; idx = [i for i, l in enumerate(lines) if dec(l)]
    pos = idx.index(last) + 1; n = int(float(dec(lines[idx[pos]]))); return idx[pos], idx[pos + 1:pos + 1 + n]
def refs(lines, e): return [tuple(int(x) for x in nums(lines[i])) for i in refs_lines(lines, e)[1]]

def switch(P, e, old, new, col):
    """name change from XS onward: split the range that spans XS"""
    rg = [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[e]["ranges"]]; k = [i for i, r in enumerate(rg) if r[0] < XS <= r[1]]; assert k, (e, rg); k = k[-1]   # later range wins (renderer order); #5 has a stray +739.5 end date on its first range
    a, b, n, c = rg[k]; assert n == old, (e, n, old)
    return par_set_ranges(P, e, rg[:k] + [(a, XS, n, c), (XS, b, new, col)] + rg[k + 1:])

# ------------------------------------------------------------- 125/020
pol_src = M + r"\pols\125\POL020.PRN"; par_src = M + r"\polareas\125\PAR020.ASC"
P = load(par_src)
for e, old in ((445, "Kingdom of Epirus"), (446, "Kingdom of Epirus"), (447, "Kingdom of Epirus"), (858, "Kingdom of Epirus")): P = switch(P, e, old, "Epirus", 0)
P = switch(P, 5, "Kingdom of Epirus - Corcyra", "Epirus - Corcyra", 1)
P = switch(P, 774, "Kingdom of Epirus - Ambracia", "Aetolian League", 0)
P = switch(P, 406, "Kingdom of Epirus - Acarnania", "Aetolian League", 0)
P = switch(P, 1123, "Kingdom of Epirus - Acarnania", "Acarnania", 0)
P = switch(P, 1056, "Phocis", "Aetolian League", 0)      # whole Phocis (#1056) to the Aetolians; no carve
par_out = EXP + r"\PAR020_125_k13171_draft.ASC"; save(par_out, P)

# ------------------------------------------------------------- 125/015, 130/018
other = []
for la, lo, ch in (("125", "015", ((4, "Kingdom of Epirus", "Epirus", 0), (5, "Kingdom of Epirus", "Epirus", 0), (6, "Kingdom of Epirus", "Epirus", 0), (8, "Kingdom of Epirus - Corcyra", "Epirus - Corcyra", 1))),
                   ("130", "018", ((133, "Kingdom of Epirus", "Epirus", 0), (134, "Kingdom of Epirus", "Epirus", 0)))):
    Q = load(M + r"\polareas\%s\PAR%s.ASC" % (la, lo))
    for e, old, new, col in ch: Q = switch(Q, e, old, new, col)
    o = EXP + r"\PAR%s_%s_k13171_draft.ASC" % (lo, la); save(o, Q); other.append((la, lo, o))

# ------------------------------------------------------------- verify
Ao = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(par_src))}; En = X.parse_par_full(X.read_lines(par_out)); An = {e["entryIndex"]: e for e in En}
print("PAR %d -> %d | changed %s" % (len(Ao), len(An), sorted(k for k in Ao if Ao[k] != An[k])))
for e in (1056, 774, 406, 1123, 445, 5): print("  #%d %s" % (e, [(d["from"], d["to"], d["name"], d["colorIndex"]) for d in An[e]["dateRanges"]][-2:]))
for f in [par_out] + [o for _, _, o in other]:
    raw = open(f, "rb").read(); print(os.path.basename(f), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), "ends ctrl-Z", raw.endswith(b"\x1a"))
# unchanged-ring check for every edited entry (names only)
for la, lo, o in other:
    a = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(M + r"\polareas\%s\PAR%s.ASC" % (la, lo)))}; b = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(o))}
    print(la, lo, "changed", sorted(k for k in a if a[k] != b[k]), "refs unchanged", all(a[k]["polyRefs"] == b[k]["polyRefs"] for k in a))
print("125/020 refs unchanged:", all(Ao[k]["polyRefs"] == An[k]["polyRefs"] for k in Ao))
