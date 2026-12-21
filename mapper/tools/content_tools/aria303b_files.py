r"""aria303b (user ruling 2026-12-21): fix 115/060 #53 name from -303.4; un-light internal borders:
 120/065 POL28 dark -303.4..-232.5 (Maurya|Maurya); 125/060 POL40 and 125/065 POL51 never lit (Bactria|Bactria; zero-length window = killed)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from par_pol_range_edit import load, save, par_set_ranges, pol_set_ranges, locate_par
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
SDA, SD = "Seleucid Kingdom - Drangiana and Areia", "Seleucid Kingdom - Drangiana"
P = load(M + r"\polareas\115\PAR060.ASC")
r = [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[53]["ranges"]]; assert r[-1] == (-305.5, -1.0, SDA, 8), r[-1]
P = par_set_ranges(P, 53, r[:-1] + [(-305.5, -303.4, SDA, 8), (-303.4, -1.0, SD, 8)]); save(EXP + r"\PAR060_115_aria303b_draft.ASC", P)
for la, lo, pol, rngs in (("120", "065", 28, [(-9998.0, -9997.0), (-900.1, -303.4), (-232.5, -1.0)]), ("125", "060", 40, [(-9998.0, -9997.0), (-237.5, -237.5)]), ("125", "065", 51, [(-9998.0, -9997.0), (-237.5, -237.5)])):
    L = load(M + r"\pols\%s\POL%s.PRN" % (la, lo)); L = pol_set_ranges(L, pol, rngs); save(EXP + r"\POL%s_%s_aria303b_draft.PRN" % (lo, la), L)
for f in sorted(x for x in os.listdir(EXP) if "aria303b_draft" in x):
    raw = open(EXP + "\\" + f, "rb").read(); print(f, len(raw), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), raw.endswith(b"\x1a"))
