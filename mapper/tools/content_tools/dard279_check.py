import pickle
exec(open("dard279_neighbors.py", encoding="utf-8").read())
north, south, strip = pickle.load(open("dard279.pkl", "rb"))
G = {i: g for key, i, at, g, rs in NB}
R = G[247].difference(unary_union([south, strip]))
print("R pieces", [(round(p.area,4), [round(v,2) for v in p.bounds], len(p.interiors)) for p in getattr(R,"geoms",[R])])
L = X.read_lines(M + r"\pols\130\POL018.PRN")
from par_pol_range_edit import locate_pol
P = X.parse_cst_pol_full(L); LP = locate_pol([l.encode("latin-1") for l in L])
for n in (139,102,123,322,63,262,261,296,297,196,363,361,359,336,194,195):
    q = P[n]["points"]; print(n, len(q), "from (%.2f,%.2f) to (%.2f,%.2f)" % (*q[0], *q[-1]), [(a,b) for a,b,_ in LP[n]["ranges"] if b == -1 or b > -280 or a < -9000])
