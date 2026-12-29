import sys, json
sys.path.insert(0, "."); from par_pol_range_edit import X, locate_pol
out = []
for band, lon, nums in (("130", "018", [297, 386, 388, 389, 390, 391, 392, 395]), ("125", "020", [775, 780, 783, 911, 912])):
    L = X.read_lines(r"C:\My stuff\mapper\pols\%s\POL%s.PRN" % (band, lon)); P = X.parse_cst_pol_full(L); LP = locate_pol([l.encode("latin-1") for l in L])
    for n in nums:
        q = P[n]["points"]
        out.append(dict(tile=band + "/" + lon, n=n, cnt=len(q), a=[round(c, 5) for c in q[0]], b=[round(c, 5) for c in q[-1]], lit=[[a, b] for a, b, _ in LP[n]["ranges"] if a != -9998.0]))
for o in out: print(o["tile"], o["n"], o["cnt"], o["lit"])
json.dump(out, open(r"C:\My stuff\ClaudeTest\mapper\exports\borders_dard_thess_vals.json", "w"))
