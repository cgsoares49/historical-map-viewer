import json
E = r"C:\My stuff\ClaudeTest\mapper\exports"
plan = []
def row(book, sheet, a, r, cells):
    for c, v in [("A", str(a))] + cells:
        plan.append(dict(book=book, sheet=sheet, a=a, row=r, cell=c, old="", new=v, when=dict(col=c, value="")))
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data")
ach = "naval exp of the Achaean fleet (with Achaeans and Aetolians aboard) from Patrae past Leucas and west of Paxos to relieve Corcyra (guess route)"
aca = "naval exp of seven Acarnanian ships from Anactorium to join the Illyrians off Paxos (guess route)"
ill = "naval exp of Illyrian lembi (Teuta) from off Corcyra, joined by the Acarnanians, to meet the Achaean fleet off Paxos (guess route)"
bat = "battle off Paxos: the Illyrians, reinforced by the Acarnanians, defeat the Achaean fleet (Paxos battle mark)"
row(*T, 6210, 6211, [("B", "12/28/2026"), ("C", "achaea0229_1"), ("D", "-229.6"), ("E", "-229.4"), ("F", ach), ("G", "125/20"), ("H", "1104"), ("I", "1149")])
row(*T, 6211, 6212, [("B", "12/28/2026"), ("C", "acarnania0229_1"), ("D", "-229.5"), ("E", "-229.3"), ("F", aca), ("G", "125/20"), ("H", "1105"), ("I", "1150")])
row(*T, 6212, 6213, [("B", "12/28/2026"), ("C", "illyria0229_3a&b"), ("D", "-229.5"), ("E", "-229.3"), ("F", ill), ("G", "125/15"), ("H", "295"), ("I", "330"), ("J", "125/20"), ("K", "1106"), ("L", "1151")])
for a, r, s, d, desc, f, tiles in ((13203, 13204, "-229.6", "achaea0229_1", ach, "-229.4", ["125/20"]), (13204, 13205, "-229.5", "acarnania0229_1", aca, "-229.3", ["125/20"]),
        (13205, 13206, "-229.5", "illyria0229_3a&b", ill, "-229.3", ["125/15", "125/20"]), (13206, 13207, "-229.5", "", bat, "-209.5", ["125/20"])):
    row(*A, a, r, [("B", "12/28/2026"), ("C", s)] + ([("D", d)] if d else []) + [("E", desc), ("F", f)] + list(zip("GH", tiles)))
q = "Battle of Paxos: Illyrians reinforced by seven Acarnanian ships defeat ten Achaean ships carrying Achaeans and Aetolians, taking four and sinking one with Margos of Keryneia; Corcyra then capitulates (CAH VII.26 p 833; Wiki \"Battle of Paxos\" 12/28/26); point guessed off the N end of Paxos; stop = start + 20 yrs"
def cells(book, sheet, a, r, items, anchor):
    for c, v in items: plan.append(dict(book=book, sheet=sheet, a=a, row=r, cell=c, old="", new=v, when=dict(col=anchor, value="")))
cells("cities.xlsx", "cities", 1156, 1051, [("A", "1156"), ("B", '=CONCATENATE(5*ROUNDDOWN( (90+G1051)/5,0),"/",5*ROUNDDOWN((360+F1051)/5,0))'), ("C", "125/020"), ("D", "Paxos (battle)"), ("E", "1048"), ("F", "=K1051"), ("G", "=L1051"), ("K", "20.112"), ("L", "39.272"), ("N", "-229.5"), ("O", "-209.5"), ("P", "12/28/26"), ("Q", q)], "D")
cells("cities.xlsx", "cards", "card123", 550, [("A", "125/020"), ("B", "123"), ("C", "20.112"), ("D", "39.272"), ("E", "1"), ("F", "-229.5"), ("G", "-209.5"), ("H", "Paxos (battle)"), ("I", "1048"), ("J", "-1"), ("K", "7")], "H")
for a, r, items in (("admin-ach", 41, [("E", "-229.6"), ("C", "23")]), ("admin-aca", 2, [("A", "Acarnania"), ("B", "Acarnania - Naval expedition"), ("C", "1"), ("E", "-229.5")])):
    cells("ancient secondaries.xlsx", "admins", a, r, items, "F")
plan.append(dict(book="ancient secondaries.xlsx", sheet="admins", a="admin-ach", row=41 + 1, cell="B", old="Achaea - placeholder", new="Achaean League - Naval expedition", when=dict(col="A", value="Achaea")))
json.dump(plan, open(E + r"\sheets_paxos229.json", "w"), indent=1)
