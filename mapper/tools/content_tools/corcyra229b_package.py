r"""Corcyra keeps its identity: 'Illyrian Kingdom' 0 -> 'Illyrian Kingdom - Corcyra' 13 from -229.4.  Package corcyra229b."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from event_package import package, EXP
files = []
for lon, ent in (("015", 8), ("020", 5)):
    sq = X.DATA_DIR + r"\polareas\125\PAR%s.ASC" % lon; raw = open(sq, "rb").read(); Ea = X.parse_par_full(X.read_lines(sq))
    old = b"-229.4   ,   -1.0\r\nIllyrian Kingdom\r\n0\r\n"; assert raw.count(old) == 1, lon
    dq = EXP + r"\PAR%s_125_corcyra229b_draft.ASC" % lon; open(dq, "wb").write(raw.replace(old, b"-229.4   ,   -1.0\r\nIllyrian Kingdom - Corcyra\r\n13\r\n"))
    Eb = X.parse_par_full(X.read_lines(dq)); assert len(Ea) == len(Eb) and [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b] == [ent]
    files.append((dq, sq, "125/%s: PAR %d -> 'Illyrian Kingdom - Corcyra' (13)" % (lon, ent)))
package("corcyra229b", files)
