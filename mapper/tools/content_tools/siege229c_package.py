r"""Corcyra siege continues to the capitulation: 125/015 PAR #329 end -229.5 -> -229.4.  Package paxos229c."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from event_package import package, EXP
sq = X.DATA_DIR + r"\polareas\125\PAR015.ASC"; lines = open(sq, "rb").read().split(b"\r\n"); Ea = X.parse_par_full(X.read_lines(sq))
hit = [i for i, l in enumerate(lines) if l == b"-229.7   ,   -229.5"]; assert len(hit) == 1, hit
lines[hit[0]] = b"-229.7   ,   -229.4"
dq = EXP + r"\PAR015_125_paxos229c_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines))
Eb = X.parse_par_full(X.read_lines(dq)); assert len(Ea) == len(Eb) and [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b] == [329]
package("paxos229c", [(dq, sq, "125/015: PAR 329 Corcyra siege -229.7..-229.4")])
