import json
E = r"C:\My stuff\ClaudeTest\mapper\exports"
fd = "naval exp of Illyrian lembi (Teuta) from Rhizon south past Epidamnus to off Corcyra (guess route)"
sd = "Illyrians besiege Corcyra (siege shape; dates a guess; Corcyra capitulates after the battle off Paxos)"
plan = []
def row(book, sheet, a, r, cells):
    for c, v in [("A", str(a))] + cells:
        plan.append(dict(book=book, sheet=sheet, a=a, row=r, cell=c, old="", new=v, when=dict(col=c, value="")))
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data")
row(*T, 6208, 6209, [("B", "12/28/2026"), ("C", "illyria0229_1a&b"), ("D", "-229.7"), ("E", "-229.6"), ("F", fd), ("G", "130/18"), ("H", "377"), ("I", "327"), ("J", "125/15"), ("K", "293"), ("L", "328")])
row(*T, 6209, 6210, [("B", "12/28/2026"), ("C", "illyria0229_2"), ("D", "-229.7"), ("E", "-229.5"), ("F", sd), ("G", "125/15"), ("H", "294"), ("I", "329")])
row(*A, 13201, 13202, [("B", "12/28/2026"), ("C", "-229.7"), ("D", "illyria0229_1a&b"), ("E", fd), ("F", "-229.6"), ("G", "130/18"), ("H", "125/15")])
row(*A, 13202, 13203, [("B", "12/28/2026"), ("C", "-229.7"), ("D", "illyria0229_2"), ("E", sd), ("F", "-229.5"), ("G", "125/15")])
json.dump(plan, open(E + r"\sheets_corcyra229.json", "w"), indent=1)
