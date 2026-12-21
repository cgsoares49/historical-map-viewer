r"""Follow-up to aria303 (user ruling 2026-12-21): the N strip above Aria is 'Greco-Bactrian Kingdom' from -237.5 (not Seleucid D&A until -232.5).
Range-only edits on the live canonical PARs: 120/060 #67, 120/065 #66, 125/060 #39, 125/065 #55."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from par_pol_range_edit import load, save, par_set_ranges, locate_par
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
SDA, GB = "Seleucid Kingdom - Drangiana and Areia", "Greco-Bactrian Kingdom"
OUT = []
for la, lo, ents in (("120", "060", [67]), ("120", "065", [66]), ("125", "060", [39]), ("125", "065", [55])):
    P = load(M + r"\polareas\%s\PAR%s.ASC" % (la, lo))
    for e in ents:
        r = [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[e]["ranges"]]
        assert r == [(-237.5, -232.5, SDA, 8), (-232.5, -1.0, GB, 0)], (la, lo, e, r)
        P = par_set_ranges(P, e, [(-237.5, -1.0, GB, 0)])
    o = EXP + r"\PAR%s_%s_aria303fix_draft.ASC" % (lo, la); save(o, P); OUT.append(o)
    raw = open(o, "rb").read(); print(os.path.basename(o), len(raw), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), raw.endswith(b"\x1a"))
