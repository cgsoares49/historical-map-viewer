exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from par_pol_range_edit import locate_par, locate_pol
M = r"C:\My stuff\mapper"
L = [l.encode("latin-1") for l in X.read_lines(M + r"\polareas\125\PAR020.ASC")]; LP = locate_par(L); E = X.parse_par_full(X.read_lines(M + r"\polareas\125\PAR020.ASC"))
B = [l.encode("latin-1") for l in X.read_lines(M + r"\pols\125\POL020.PRN")]; Q = locate_pol(B)
for i in (563, 911, 157):
    print("---", i, LP[i].keys() if isinstance(LP[i], dict) else LP[i])
    s = next(k for k, l in enumerate(L) if l.strip() == b"%d" % i and L[k+1].strip().isdigit())
    print([x.decode("latin-1") for x in L[s:s+4]], "...", [x.decode("latin-1") for x in L[s+len(L[s:]) if False else s+4:s+10]])
    j = s + 1
    while not (L[j].strip().isdigit() and int(L[j]) == i + 1 and L[j+1].strip().isdigit()): j += 1
    print(" tail:", [x.decode("latin-1") for x in L[j-8:j]])
print([x.decode("latin-1") for x in B[Q[846]["header"]-2:Q[846]["nd_line"]+8]]); print("last POL", max(Q), B[0])
seen=set()
for i in (157,288,911,80,78):
    e = next(x for x in E if x["entryIndex"]==i)
    print(i, e["polyRefs"], [(r["from"],r["to"],r["name"],r["colorIndex"]) for r in e["dateRanges"] if r["from"]<0 and (r["to"]==-1 or r["to"]>-270)])
    for r,f in e["polyRefs"]:
        n=r-1000
        if r>1000 and n not in seen:
            seen.add(n); print("    POL",n, [(x,y) for x,y,_ in Q[n]["ranges"] if y>-262 or y==-1 or x==-9998], "used", [o["entryIndex"] for o in E if any(rr==r for rr,_ in o["polyRefs"])])
t2 = [e["entryIndex"] for e in E if e["areaType"] == 2]
print("type2 entries", len(t2), t2[-6:])
for e in E:
    if e["entryIndex"] in (563,): print(e["polyRefs"])
for r, f in next(e for e in E if e["entryIndex"] == 563)["polyRefs"]:
    if r > 1000: print("POL", r-1000, [a for a in Q[r-1000]["ranges"]][:3])
