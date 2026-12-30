def lake_rings():
    out, cur = [], []
    for l in open(r"C:\My stuff\mapper\inwaters\125\IWA025.PRN", encoding="latin-1").read().split("\n"):
        t = l.replace(",", " ").split()
        try: assert len(t) == 2; p = (float(t[0]), float(t[1])); assert 20 < p[0] < 40 and 30 < p[1] < 45
        except Exception:
            if len(cur) > 3: out.append(cur)
            cur = []; continue
        cur.append(p)
    return out
