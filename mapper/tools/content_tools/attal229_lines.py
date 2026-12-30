exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from par_pol_range_edit import locate_pol
for k in [("125","025"),("125","030"),("130","024")]:
    T = TL.get(k) or X.load_tile(*k)
    body = open(r"C:\My stuff\mapper\pols\%s\POL%s.PRN" % k,"rb").read().rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); L = locate_pol(body)
    def side(i):
        e = T["par_entries"][i]
        rs = [r for r in e["dateRanges"] if r["from"] <= -229.8 and (r["to"] == -1 or r["to"] > -229.8)]
        return rs[0]["name"] if rs else ""
    users = {}
    for i, e in enumerate(T["par_entries"]):
        if e["dotPoint"] or e["areaType"] != 1 or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        n = side(i)
        if not n or "UNKNOWN" in n: continue
        for ref, fl in e["polyRefs"]:
            if ref >= 1000: users.setdefault(ref-1000, []).append((e["entryIndex"], n.replace("Kingdom of Antiochus Hierax","H").replace("Hellespontine Phrygia","HP").replace("Greater Phrygia","GP")))
    print("=====", k)
    for p, us in sorted(users.items()):
        ns = [n for _, n in us]
        if any("HP" in n or "Lydia" in n for n in ns):
            print(p, us, [(a,b) for a,b,_ in L[p]["ranges"]][-3:], len(T["pol_by_index"][p]["points"]))
