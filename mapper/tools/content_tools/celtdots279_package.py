"""End the Celt tribal dots inside the Scordisci area at -279.2.  Package celtdots279."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sq = M + r"\polareas\130\PAR018.ASC"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); DOTS = [49, 50, 51, 54]
for d in DOTS:
    cur = [r[:4] for r in locate_par(lines)[d]["ranges"]]; a, b, nm, col = cur[-1]; assert b == -1.0 and a < -279.2 and nm == "Celts", (d, cur[-1])
    lines = par_set_ranges(lines, d, cur[:-1] + [(a, -279.2, nm, col)])
dq = EXP + r"\PAR018_130_celtdots279_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); changed = [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b]
assert len(Ea) == len(Eb) and changed == DOTS, changed
for e in Eb:
    if e["entryIndex"] in DOTS: print(e["entryIndex"], [(r["from"], r["to"], r["name"]) for r in e["dateRanges"][-2:]])
package("celtdots279", [(dq, sq, "130/018: PAR %s end -279.2" % DOTS)])
old = "Kingdom of Dardania shown N of Paeonia (start date a guess, matched to the Scordisci; extent after Wiki late 3rd century map); Celtic and Dardani tribal dots there end"
json.dump([dict(book="animation actions.xlsx", sheet="data", a=13227, row=13228, cell="E", old=old, new=old + ", as do the Celtic dots inside the Scordisci area", when=dict(col="A", value="13227"))], open(EXP + r"\sheets_celtdots279.json", "w"), indent=1)
