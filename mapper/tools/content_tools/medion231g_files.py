r"""-231 Medeon (g): battle mark 'Medion (battle)' starts at -231.1 (user), stop = start + 20 yrs = -211.1.
CIT020 entry 121 range line; cities row, card row, and the full actions rows (battle row dates) regenerated.  Drafts only."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
raw = open(M + r"\cities\125\CIT020.TXT", "rb").read(); old = b" 121\r\n 1\r\n  -231.0  ,    -211.0\r\nMedion (battle)\r\n"; assert raw.count(old) == 1
open(EXP + r"\CIT020_medion231g_draft.TXT", "wb").write(raw.replace(old, b" 121\r\n 1\r\n  -231.1  ,    -211.1\r\nMedion (battle)\r\n"))
D = "12/22/2026"; A0 = 13178; F = "illyria0232_1a&b&c & illyria0231_1"
ar = [(A0, D, -231.6, "aetolia0239_1", "rerun exp of Aetolian League army from Thermon through Stratos toward Medeon after its ultimatum to the Acarnanians", -231.1, ["125/20"]),
      (A0 + 1, D, -231.4, "aetolia0231_1", "Aetolian army besieges Medeon", -231.1, ["125/20"]),
      (A0 + 2, D, -231.3, F, "naval exp of Illyrian lembi (Agron) from Rhizon down the Ionian coast, offshore past Leukos and Taphos, to the Acarnanian coast opposite Medeon (rerun + new connector)", -231.0, ["130/18", "125/15", "125/20"]),
      (A0 + 3, D, -231.2, "illyria0231_2", "Illyrians land and march inland to Medeon", -231.0, ["125/20"]),
      (A0 + 4, D, -231.1, "", "battle of Medeon: Illyrians rout the Aetolians (Medion battle mark)", -211.1, ["125/20"])]
open(EXP + r"\actions_rows_medion231g.tsv", "w", newline="").write("".join("\t".join(map(str, r[:6] + tuple(r[6]))) + "\r\n" for r in ar))
Q = ("Battle of Medeon: Aetolians give the Acarnanians an ultimatum to join their League, invade Acarnania and besiege Medeon; Demetrius II, tied down by a Dardanian invasion of his northern frontier, hires Agron, king of the Ardiaei, whose fleet (100 lembi, 5000 men, per the K cell) lands and routs the Aetolians who thought Medeon was theirs for the taking, autumn 231 (dated -231.1 here so the whole campaign fits); soon afterwards Agron dies and Teuta succeeds him (CAH VII.23 p 747-748) (NCAH VII_1.12 p 452); exact site of the fight unknown, point = Medion; stop = start + 20 yrs")
open(EXP + r"\cities_row_medion231g.tsv", "w", newline="").write("\t".join(map(str, [1153, "125/020", "125/020", "Medion (battle)", 1045, 21.125, 38.7825, "", "", "", 21.125, 38.7825, "", -231.1, "-211.1", "Wiki 12/22/26", Q])) + "\r\n")
open(EXP + r"\cards_row_medion231g.tsv", "w", newline="").write("\t".join(map(str, ["125/020", 121, 21.125, 38.7825, 1, -231.1, -211.1, "Medion (battle)", 1045, -1, 7])) + "\r\n")
package("medion231g", [("CIT020_medion231g_draft.TXT", M + r"\cities\125\CIT020.TXT", "125/020 CIT: entry 121 'Medion (battle)' -231.0..-211.0 -> -231.1..-211.1 (the only changed line)")],
        [("actions rows A 13178-13182 (K Medeon cell stays as is) -- REPLACES actions_rows_medion231e.tsv", "animation actions.xlsx > data: row 1 on the Medeon K row (sheet row 13179), paste A..J; insert 4 rows below for the other four (A..J only). Same as the e file except the battle row (-231.1 / -211.1). Checked live: not in the sheet yet.", "actions_rows_medion231g.tsv"),
         ("cities row 'Medion (battle)' (entry 1153, offset 1045), dates -231.1 / -211.1", "cities.xlsx > cities: next free row 1048, paste A..Q (A1 -> 1153, E1 -> 1045). Checked: not in cities.xlsx yet.", "cities_row_medion231g.tsv"),
         ("card row for 125/020 FN 121, dates -231.1 / -211.1", "cities.xlsx > cards: INSERT a row at 549 (between 125/020's last card and the 125/025 block), paste A..K", "cards_row_medion231g.tsv")],
        ["Supersedes the battle date in the d/e files and the cities/cards TSVs of medion231d (never pasted). Battle mark now starts as the Aetolian army/siege end (-231.1) while the fleet and march are still up."])
