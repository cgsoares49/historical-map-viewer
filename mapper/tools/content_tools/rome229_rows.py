import json
E = r"C:\My stuff\ClaudeTest\mapper\exports"; plan = []
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data"); AD = ("ancient secondaries.xlsx", "admins")
def row(book, sheet, a, r, cells):
    for c, v in [("A", str(a))] + cells: plan.append(dict(book=book, sheet=sheet, a=a, row=r, cell=c, old="", new=v, when=dict(col=c, value="")))
d1 = "rerun (naval exp) of consul Cn. Fulvius Centumalus with 200 ships from Ostia down the coast and round the toe of Italy (route a guess)"
d2 = "naval exp of consul Fulvius across the Ionian Sea to Corcyra (route a guess)"
d3 = "naval exp of consul L. Postumius Albinus with 20,000 foot and 2,000 horse from Brundisium to Apollonia"
d4 = "rerun (naval exp) of consul Fulvius from Corcyra to off Apollonia"
d5 = "Demetrius of Pharos hands Corcyra to the Romans; it becomes a free Greek city under Roman friendship"
S = lambda *c: list(zip("GHIJKLMNO", c))
row(*T, 6214, 6215, [("B", "12/28/2026"), ("C", "rome0282_3"), ("D", "-229.4"), ("E", "-229.3"), ("F", d1)] + S("130/12", "439", "510", "125/15", "195", "222"))
row(*T, 6215, 6216, [("B", "12/28/2026"), ("C", "rome0229_1a&b&c"), ("D", "-229.4"), ("E", "-229.3"), ("F", d2)] + S("125/15", "296", "331", "125/20", "1107", "1152", "125/15", "297", "332"))
row(*T, 6216, 6217, [("B", "12/28/2026"), ("C", "rome0229_2"), ("D", "-229.3"), ("E", "-229.2"), ("F", d3)] + S("130/18", "379", "330"))
row(*T, 6217, 6218, [("B", "12/28/2026"), ("C", "corcyra0313"), ("D", "-229.3"), ("E", "-229.2"), ("F", d4)] + S("125/15", "48", "333", "130/18", "306", "329"))
for a, c, f, e, to, tiles in ((13209, "-229.4", "rome0282_3 + rome0229_1a&b&c", d1.replace("rerun (naval exp) of", "naval exp of").replace(" (route a guess)", "") + " and across the Ionian Sea to Corcyra (route a guess)", "-229.3", ["130/12", "125/15", "125/20"]),
        (13210, "-229.3", "", d5, "", ["125/15", "125/20"]), (13211, "-229.3", "rome0229_2", d3, "-229.2", ["130/18"]), (13212, "-229.3", "corcyra0313", d4, "-229.2", ["125/15", "130/18"])):
    row(*A, a, a + 1, [("B", "12/28/2026"), ("C", c)] + ([("D", f)] if f else []) + [("E", e)] + ([("F", to)] if to else []) + list(zip("GHI", tiles)))
w = dict(col="A", value="Greeks")
for col, old, new in (("B", "@PH", "Greek City State - Corcyra"), ("C", "", "3"), ("E", "", "-229.3")):
    plan.append(dict(book=AD[0], sheet=AD[1], a="admin-gcs", row=2942, cell=col, old=old, new=new, when=w))
for book, sheet, a, r, cell in ((*T, 6213, 6214, "E"), (*A, 13208, 13209, "F")):
    plan.append(dict(book=book, sheet=sheet, a=a, row=r, cell=cell, old="-229.3", new="-229.2", when=dict(col="A", value=str(a))))
json.dump(plan, open(E + r"\sheets_rome229.json", "w"), indent=1)
