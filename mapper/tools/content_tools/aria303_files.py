r"""Aria -> Maurya (-303.4), -> Greco-Bactria (-232.5).  Drafts only (never writes C:\My stuff\mapper).
Cut = POL 7 (120/060 + 120/065) + new west connector POL 120/060 #35 (POL25 split at vertex (60.3903,32.1397) -> POL25 + POL34).
 120/060: #58 ends -303.4; new #65 Drangiana-W, #66 Aria(old) ; #64 -> Aria core(new) ; new #67 N extension strip. POL25 refs fixed in #56,#58,#63.
 120/065: #62 ends -303.4; new #67 Drangiana-E ; #39 (Alex Areia ring) reused for Aria core-E ; #66 -> N extension wedge.
 125/055 #28, 125/060 #34 (old) -> Maurya; 125/060 #39, 125/065 #55 (new) -> Seleucid until -232.5 then Greco-Bactrian.
 POL ranges: 120/060 POL7 +(-303.4,-1.0), POL8 end -> -232.5 ; 120/065 POL7 +(-303.4,-1.0), POL5/POL6 end -> -232.5."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par, pol_set_ranges, _fmt_pol_range
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
XM, XB = -303.4, -232.5            # Maurya takes Aria (K11824 treaty) ; Aria -> Greco-Bactria (guess -> .5)
SD, SDA, MAU, GB = "Seleucid Kingdom - Drangiana", "Seleucid Kingdom - Drangiana and Areia", "Maurya Empire", "Greco-Bactrian Kingdom"
dec = lambda b: b.decode("latin-1").strip()
def nums(b): return [x for x in re.split(r"[\s,]+", dec(b)) if x]
def count(line, n): return re.sub(rb"\d+", b"%d" % n, line, count=1)
def blocks(lines):
    idx = [i for i, l in enumerate(lines) if dec(l)]; p = 1; out = {}
    for _ in range(int(dec(lines[idx[0]]))):
        h = idx[p]; bi = int(nums(lines[h])[1]); p += 1
        nd = int(dec(lines[idx[p]])); p += 1; rl = idx[p:p + nd]; p += nd
        pc_line = idx[p]; pc = int(dec(lines[pc_line])); p += 1; pts = idx[p:p + pc]; p += pc
        out[bi] = dict(range_lines=rl, nd_line=idx[idx.index(h) + 1], pc_line=pc_line, pts=pts)
    assert p == len(idx); return out
def bump(out):
    first = next(i for i, l in enumerate(out) if dec(l)); out[first] = count(out[first], int(dec(out[first])) + 1)
def split(lines, bi, k, new):
    B = blocks(lines); b = B[bi]; ps = b["pts"]; assert max(B) + 1 == new
    new_pts = [lines[i] for i in ps[k:]]
    block = [(" 1             %d " % new).encode()] + lines[b["nd_line"]:b["range_lines"][-1] + 1] + [count(lines[b["pc_line"]], len(new_pts))] + new_pts
    out = list(lines); out[b["pc_line"]] = count(out[b["pc_line"]], k + 1)
    drop = set(ps[k + 1:]); out = [l for i, l in enumerate(out) if i not in drop]; bump(out); return out + block
def new_pol(lines, new, pts_lines, a, b):
    assert max(blocks(lines)) + 1 == new
    out = list(lines); bump(out)
    return out + [(" 1             %d " % new).encode(), b" 2 ", _fmt_pol_range(-9998.0, -9997.0), _fmt_pol_range(a, b), b" %d " % len(pts_lines)] + pts_lines
def refs_lines(lines, e):
    last = locate_par(lines)[e]["ranges"][-1][4][2]; idx = [i for i, l in enumerate(lines) if dec(l)]
    pos = idx.index(last) + 1; n = int(float(dec(lines[idx[pos]]))); return idx[pos], idx[pos + 1:pos + 1 + n]
def refs(lines, e): return [tuple(int(x) for x in nums(lines[i])) for i in refs_lines(lines, e)[1]]
def set_refs(lines, e, new):
    cl, rl = refs_lines(lines, e)
    return lines[:cl] + [count(lines[cl], len(new))] + lines[cl + 1:rl[0]] + [b"   %d  ,  %d" % r for r in new] + lines[rl[-1] + 1:]
def rg(lines, e): return [(a, b, n, c) for a, b, n, c, _ in locate_par(lines)[e]["ranges"]]
def end_at(P, e, y, old_name):
    r = rg(P, e); a, b, n, c = r[-1]; assert n == old_name and a < y < b, (e, r[-1])
    return par_set_ranges(P, e, r[:-1] + [(a, y, n, c)])
def add_after_ref(P, e, ref, add):
    r = refs(P, e); i = r.index(ref); return set_refs(P, e, r[:i + 1] + [add] + r[i + 1:])

# ------------------------------------------------------------------ POL 120/060
pol60_src = M + r"\pols\120\POL060.PRN"; L = load(pol60_src); B = blocks(L)
assert max(B) == 33
V = (60.3903, 32.1397); k = next(i for i, ln in enumerate(B[25]["pts"]) if tuple(map(float, nums(L[ln]))) == V)
L = split(L, 25, k, 34)                                           # POL25 -> POL25 (..V) + POL34 (V..)
B = blocks(L); vl = L[B[34]["pts"][0]]; p7 = B[7]["pts"][0]; wl = L[p7]
assert tuple(map(float, nums(vl))) == V and tuple(map(float, nums(wl))) == (60.4833, 32.2033), (vl, wl)
L = new_pol(L, 35, [vl, wl], XM, -1.0)                            # connector V -> POL7 west end
L = pol_set_ranges(L, 7, [(-9998.0, -9997.0), (-546.5, -323.4), (XM, -1.0)])
L = pol_set_ranges(L, 8, [(-9998.0, -9997.0), (-900.1, XB)])
pol60_out = EXP + r"\POL060_120_aria303_draft.PRN"; save(pol60_out, L)
# ------------------------------------------------------------------ POL 120/065
pol65_src = M + r"\pols\120\POL065.PRN"; L = load(pol65_src)
L = pol_set_ranges(L, 7, [(-9998.0, -9997.0), (-546.5, -323.4), (XM, -1.0)])
L = pol_set_ranges(L, 5, [(-9998.0, -9997.0), (-900.1, XB)]); L = pol_set_ranges(L, 6, [(-9998.0, -9997.0), (-900.1, XB)])
pol65_out = EXP + r"\POL065_120_aria303_draft.PRN"; save(pol65_out, L)

# ------------------------------------------------------------------ PAR 120/060
P = load(M + r"\polareas\120\PAR060.ASC"); assert max(locate_par(P)) == 64
for e in (56, 58, 63): P = add_after_ref(P, e, (1025, 0), (1034, 0))     # POL25 now in two halves
P = end_at(P, 58, XM, SDA)
P = par_insert_after(P, 58, 65, [(XM, -1.0, SD, 8)], [(1024, 0), (1025, 0), (1035, 0), (1007, 0), (1027, 1)])                                    # Drangiana W
P = par_insert_after(P, 65, 66, [(XM, -237.5, MAU, 0)], [(1034, 0), (1032, 0), (1008, 0), (1007, 1), (1035, 1)])                                 # Aria (old outline)
r64 = rg(P, 64); assert r64 == [(-237.5, -1.0, SDA, 8)], r64
P = par_set_ranges(P, 64, [(-237.5, XB, MAU, 0), (XB, -1.0, GB, 0)])
P = set_refs(P, 64, [(1034, 0), (1033, 0), (1031, 1), (1008, 0), (1007, 1), (1035, 1)])                                                          # Aria core (new outline)
P = par_insert_after(P, 64, 67, [(-237.5, XB, SDA, 8), (XB, -1.0, GB, 0)], [(1008, 1), (65, 35)])                                                # N extension strip
par60_out = EXP + r"\PAR060_120_aria303_draft.ASC"; save(par60_out, P)
# ------------------------------------------------------------------ PAR 120/065
P = load(M + r"\polareas\120\PAR065.ASC"); assert max(locate_par(P)) == 66
P = end_at(P, 62, XM, SDA)
P = par_insert_after(P, 62, 67, [(XM, -1.0, SD, 8)], [(1007, 1), (1027, 1)])                                                                       # Drangiana E
r39 = rg(P, 39); assert r39[-1][1] == -323.4 and r39[-1][2] == "Kingdom of Macedon - Areia", r39[-1]
P = par_set_ranges(P, 39, r39 + [(XM, XB, MAU, 0), (XB, -1.0, GB, 0)])                                                                            # Alex Areia ring reused = Aria core E
assert rg(P, 66) == [(-237.5, -1.0, SDA, 8)]
P = par_set_ranges(P, 66, [(-237.5, XB, SDA, 8), (XB, -1.0, GB, 0)])
P = set_refs(P, 66, [(1029, 0), (1006, 1), (1005, 1), (65, 35)])                                                                                    # N extension wedge
par65_out = EXP + r"\PAR065_120_aria303_draft.ASC"; save(par65_out, P)
# ------------------------------------------------------------------ PAR 125/055, 125/060, 125/065 (range edits only)
def ranges_only(la, lo, plan):
    Q = load(M + r"\polareas\%s\PAR%s.ASC" % (la, lo))
    for e, kind in plan:
        if kind == "old":
            r = rg(Q, e); a, b, n, c = r[-1]; assert (n, b) == (SDA, -237.5), (e, r[-1])
            Q = par_set_ranges(Q, e, r[:-1] + [(a, XM, SDA, 8), (XM, -237.5, MAU, 0)])
        else:
            assert rg(Q, e) == [(-237.5, -1.0, SDA, 8)], rg(Q, e)
            Q = par_set_ranges(Q, e, [(-237.5, XB, SDA, 8), (XB, -1.0, GB, 0)])
    o = EXP + r"\PAR%s_%s_aria303_draft.ASC" % (lo, la); save(o, Q); return o
OUT = [pol60_out, pol65_out, par60_out, par65_out, ranges_only("125", "055", [(28, "old")]), ranges_only("125", "060", [(34, "old"), (39, "new")]), ranges_only("125", "065", [(55, "new")])]
for f in OUT:
    raw = open(f, "rb").read(); print(os.path.basename(f), len(raw), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), "ends ctrl-Z", raw.endswith(b"\x1a"))
