r"""-237.5: peace of the War of the Brothers. Every live 'Revolt of Antiochus Hierax[ - X]' territory range (-240.5,-1.0)
is split into (-240.5,-237.5, Revolt...) + (-237.5,-1.0, 'Kingdom of Antiochus Hierax[ - X]'), same colour offset.
Army ranges and zero-length (killed) ranges are untouched. Drafts only (mapper/exports)."""
import os, sys, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import par_pol_range_edit as P
import niw_lib as N
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; T = -237.5
OLD, NEW = "Revolt of Antiochus Hierax", "Kingdom of Antiochus Hierax"

def split(ranges):
    out, hit = [], False
    for a, b, name, col in ranges:
        if name.startswith(OLD) and "Army" not in name and a != b:
            assert (a, b) == (-240.5, -1.0), (a, b, name)
            out += [(a, T, name, col), (T, b, name.replace(OLD, NEW, 1), col)]; hit = True
        else:
            out.append((a, b, name, col))
    return out, hit

def run(src, dst, locate, setter, load, save):
    L = load(src); before = locate(L); changed = []
    for e in list(before):
        new, hit = split([r[:4] for r in locate(L)[e]["ranges"]])
        if hit: L = setter(L, e, new); changed.append(e)
    save(dst, L)
    A, B = locate(load(src)), locate(load(dst))
    assert list(A) == list(B)
    for e in A:
        want = split([r[:4] for r in A[e]["ranges"]])[0]
        assert [r[:4] for r in B[e]["ranges"]] == want, e
    x, y = open(src, "rb").read(), open(dst, "rb").read()
    ops = [o for o in difflib.SequenceMatcher(None, x.split(b"\r\n"), y.split(b"\r\n"), autojunk=False).get_opcodes() if o[0] != "equal"]
    added = sum(o[4] - o[3] for o in ops) - sum(o[2] - o[1] for o in ops)
    assert added == 3 * len(changed), (added, len(changed))
    print("%s: changed %d %s | +%d lines | bare LF %d | ends CRLF+Z %s" % (os.path.basename(dst), len(changed), changed, added,
          y.count(b"\n") - y.count(b"\r\n"), y.endswith(b"\r\n\x1a")))

for band, lo in (("125", "025"), ("125", "030"), ("130", "024")):
    run("%s/polareas/%s/PAR%s.ASC" % (M, band, lo), "%s/PAR%s_%s_hierax237_draft.ASC" % (EXP, lo, band),
        P.locate_par, P.par_set_ranges, P.load, P.save)
for band, lo in (("125", "030"), ("130", "024")):
    run("%s/niw/%s/NIW%s.ASC" % (M, band, lo), "%s/NIW%s_%s_hierax237_draft.ASC" % (EXP, lo, band),
        N.locate_niw, N.set_ranges, N.load, N.save)
