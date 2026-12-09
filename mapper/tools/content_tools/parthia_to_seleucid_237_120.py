r"""-237.5, tiles 120/050 + 120/055: independent 'Parthia' (-238.5..-1.0) becomes 'Seleucid Kingdom - Parthia' (offset 7) from -237.5.
Rings unchanged: the Parthia range is split in place (PAR and NIW). Drafts only."""
import par_pol_range_edit as P
import niw_lib as N
X = P.X
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; T = -237.5
OLD = (-238.5, -1.0, "Parthia", 0); NEWN, NEWC = "Seleucid Kingdom - Parthia", 7
for lo in ("050", "055"):
    src = M + "/polareas/120/PAR%s.ASC" % lo; dst = EXP + "/PAR%s_120_seleucidparthia237_draft.ASC" % lo
    L = P.load(src); loc = P.locate_par(L); ch = []
    for e in list(loc):
        rs = [r[:4] for r in P.locate_par(L)[e]["ranges"]]
        if OLD in rs:
            i = rs.index(OLD); assert i == len(rs) - 1
            L = P.par_set_ranges(L, e, rs[:i] + [(-238.5, T, "Parthia", 0), (T, -1.0, NEWN, NEWC)]); ch.append(e)
    P.save(dst, L)
    a, b = P.locate_par(P.load(src)), P.locate_par(L)
    assert [e for e in a if [r[:4] for r in a[e]["ranges"]] != [r[:4] for r in b[e]["ranges"]]] == ch and all(a[e]["refs"] == b[e]["refs"] for e in a if "refs" in a[e])
    A = X.parse_par_full(X.read_lines(src)); B = X.parse_par_full(X.read_lines(dst))
    assert len(A) == len(B) and all(x["polyRefs"] == y["polyRefs"] for x, y in zip(A, B))
    d = open(dst, "rb").read(); print("PAR %s changed %s | bare LF %d | ends ok %s" % (lo, ch, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
    nsrc = M + "/niw/120/NIW%s.ASC" % lo; ndst = EXP + "/NIW%s_120_seleucidparthia237_draft.ASC" % lo
    LN = N.load(nsrc); ln = N.locate_niw(LN); nc = []
    for e in list(ln):
        rs = [r[:4] for r in N.locate_niw(LN)[e]["ranges"]]
        if OLD in rs:
            i = rs.index(OLD); LN = N.set_ranges(LN, e, rs[:i] + [(-238.5, T, "Parthia", 0), (T, -1.0, NEWN, NEWC)] + rs[i + 1:]); nc.append(e)
    if nc:
        N.save(ndst, LN); a, b = N.locate_niw(N.load(nsrc)), N.locate_niw(N.load(ndst))
        assert [e for e in a if [r[:4] for r in a[e]["ranges"]] != [r[:4] for r in b[e]["ranges"]]] == nc and all(a[e]["refs"] == b[e]["refs"] for e in a)
        d = open(ndst, "rb").read(); print("NIW %s changed %d: %s | bare LF %d | ends ok %s" % (lo, len(nc), nc, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
    else: print("NIW %s: none" % lo)
