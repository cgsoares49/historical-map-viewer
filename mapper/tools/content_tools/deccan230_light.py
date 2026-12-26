r"""Deccan -230.5 border lights: Sattyaputas' east border on; old southern Maurya border off. Drafts only."""
import sys, os, csv, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
sys.stdout.reconfigure(encoding="utf-8")
import export_polity_polygons as X
from par_pol_range_edit import pol_set_ranges
from event_package import package
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
SC = r"C:\Users\csoar\AppData\Local\Temp\claude\s\817721272675\scratchpad"
XS = -230.5
# (tile, pol): (expected current windows, new windows)
CH = {("075", 10): ([(-325.5, -325.5)], [(-325.5, -325.5), (XS, -1.0)]),
      ("075", 11): ([(-300.5, -1.0)], [(-300.5, XS)]),
      ("080", 3):  ([(-300.5, 1.0)],  [(-300.5, XS)])}
files = []
for lo in ("075", "080"):
    path = M + r"\pols\100\POL%s.PRN" % lo
    data = open(path, "rb").read(); L = data.split(b"\r\n")
    old = X.parse_cst_pol_full(X.read_lines(path))
    for (t, p), (was, new) in CH.items():
        if t != lo: continue
        assert [x for x in old[p]["dateRanges"] if x[0] > -9000] == was, (t, p, old[p]["dateRanges"])
        L = pol_set_ranges(L, p, [(-9998.0, -9997.0)] + new)
    out = EXP + r"\POL%s_100_deccanlight_draft.PRN" % lo; open(out, "wb").write(b"\r\n".join(L))
    now = X.parse_cst_pol_full(X.read_lines(out))
    assert now.keys() == old.keys() and all(now[k]["points"] == old[k]["points"] for k in old)
    changed = [k for k in old if now[k]["dateRanges"] != old[k]["dateRanges"]]
    assert changed == sorted(p for t, p in CH if t == lo), changed
    print(lo, {k: [x for x in now[k]["dateRanges"] if x[0] > -9000] for k in changed}, "| ends Ctrl-Z:", data.endswith(b"\x1a"), open(out, "rb").read().endswith(b"\x1a"))
    files.append((out, path, "100/%s: %s" % (lo, "; ".join("#%d %s" % (p, "lit from -230.5" if p == 10 else "off from -230.5") for t, p in CH if t == lo))))
rows = [r[1:] for r in csv.reader(open(SC + r"\ancient_index.xlsx__borders.tsv", encoding="utf-8-sig"), delimiter="\t", quoting=csv.QUOTE_NONE) if len(r) > 6]
manual = []
for a, tile, n in (("4971", "100/075", "10"), ("4972", "100/075", "11"), ("4974", "100/080", "3")):
    r = next(x for x in rows if x[0] == a); assert r[3:5] == [tile, n], r[:6]
    r = list(r)
    if r[1].isdigit(): r[1] = (datetime.date(1899, 12, 30) + datetime.timedelta(int(r[1]))).strftime("%m/%d/%Y")
    if n == "10": assert r[11:14] == ["", "", ""], r[:16]; r[12] = str(XS)
    else: assert r[11] == "", r[:16]; r[11] = str(XS)
    while r and r[-1] == "": r.pop()
    name = "borders_sheet_edit_deccanlight_A%s.tsv" % a
    open(EXP + "\\" + name, "w", encoding="utf-8", newline="").write("\t".join(r) + "\r\n")
    print(a, r[10:16])
    manual.append(("borders row A %s (%s #%s)" % (a, tile, n), "ancient index.xlsx > borders: paste from column A over A %s" % a, name))
package("deccanlight", files, manual, [])
