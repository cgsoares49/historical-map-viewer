r"""Corcyra -> Illyrian Kingdom at -229.4 (PAR 125/015 #8, 125/020 #5).  Package corcyra229."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from event_package import package, EXP
files = []
for lon, ent in (("015", 8), ("020", 5)):
    sq = X.DATA_DIR + r"\polareas\125\PAR%s.ASC" % lon; lines = open(sq, "rb").read().split(b"\r\n"); Ea = X.parse_par_full(X.read_lines(sq))
    hit = [i for i in range(len(lines) - 1) if lines[i].split() == [b"-232.5", b",", b"-1.0"] and lines[i+1] == b"Epirus - Corcyra"]; assert len(hit) == 1, (lon, hit)
    i = hit[0]; k = max(j for j in range(i) if lines[j].startswith(b"-9999.0")) - 1; n = int(lines[k])
    lines[k] = lines[k].replace(b"%d" % n, b"%d" % (n + 1), 1); col = lines[i+2]
    lines[i:i+3] = [b"-232.5   ,   -229.4", b"Epirus - Corcyra", col, b"-229.4   ,   -1.0", b"Illyrian Kingdom", b"0"]
    dq = EXP + r"\PAR%s_125_corcyra229_draft.ASC" % lon; open(dq, "wb").write(b"\r\n".join(lines))
    Eb = X.parse_par_full(X.read_lines(dq)); diff = [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b]; assert len(Ea) == len(Eb) and diff == [ent], (lon, diff)
    e = [e for e in Eb if e["entryIndex"] == ent][0]
    print(lon, ent, len(e["dateRanges"]), [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if -240 < r["to"] < 0])
    files.append((dq, sq, "125/%s: PAR %d Corcyra -> Illyrian Kingdom from -229.4" % (lon, ent)))
package("corcyra229", files)
