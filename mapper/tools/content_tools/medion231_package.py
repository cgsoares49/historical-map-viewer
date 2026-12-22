import sys, os
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
files = [("POL020_125_medion231_draft.PRN", M + r"\pols\125\POL020.PRN", "125/020: +POL 1097 (new Illyrian fleet connector, 46 pts, at the physical end); header 1096 -> 1097"),
         ("PAR020_125_medion231_draft.ASC", M + r"\polareas\125\PAR020.ASC", "125/020: +range -231.4..-231.2 on #1125 (Aetolian army, colour 4); NEW entry #1142 at the PHYSICAL END (range -231.3..-231.2, colour 12, ref 2097); header 1141 -> 1142"),
         ("PAR015_125_medion231_draft.ASC", M + r"\polareas\125\PAR015.ASC", "125/015: +range -231.3..-231.2 on #326 (Illyrian fleet, colour 12); header unchanged"),
         ("PAR018_130_medion231_draft.ASC", M + r"\polareas\130\PAR018.ASC", "130/018: +range -231.3..-231.2 on #322 (Illyrian fleet, colour 12); header unchanged"),
         ("CIT020_medion231_draft.TXT", M + r"\cities\125\CIT020.TXT", "125/020 CIT: header 120 -> 121; entry 121 'Medion (battle)' (-231.2..-211.2, symbol -1, battle template)"),
         ("illyria0231_1.txt", M + r"\digin files\illyria0231_1.txt", "digin backup of the new connector shape")]
manual = [("transients sheet: 2 NEW rows (A 6196-6197)", "ancient index.xlsx > transients: append after A 6195 (sheet row 6196)", "transients_rows_medion231.tsv"),
          ("actions rows A 13178-13180 (K Medeon cell stays as is)", "animation actions.xlsx > data: row 1 goes on the Medeon K row (sheet row 13179), paste A..J; insert 2 rows below for the other two (A..J only)", "actions_rows_medion231.tsv"),
          ("cities row 'Medion (battle)' (entry 1153, offset 1045)", "cities.xlsx > cities: next free row 1048, paste A..Q (A1 -> 1153, E1 -> 1045)", "cities_row_medion231.tsv"),
          ("card row for 125/020 FN 121", "cities.xlsx > cards: INSERT a row at 549 (between 125/020's last card and the 125/025 block), paste A..K", "cards_row_medion231.tsv")]
notes = ["K13179 Medeon relief (autumn 231): Aetolian army rerun of the -239 Stratos>Medion march (tight window -231.4..-231.2); Illyrian fleet rerun of the -232 Rhizon>Ionian route (#322, #326 only; the Elis/Messenia leg #1141 is NOT rerun) plus ONE new connector (125/020 POL 1097, 109 km, 5.3 km wide like the others) that turns E south of Lefkada and runs up the channel to a landing 26 km W of Medion. Connector start overlaps the tail of #326 (allowed). The Illyrian army is not drawn separately; the lembi carry it.",
         "Battle mark 'Medion (battle)' at the Medion city point (21.1250, 38.7825), -231.2..-211.2, symbol -1; date = October 231 per CAH VII.23 p 748 (autumn).",
         "Verified on a temp mirror: diffs only the intended lines (PAR020 +13/-2, POL020 +51/-1, PAR015 and PAR018 +4/-1 each); CRLF + Ctrl-Z intact; POL 1097 == ring; at -231.35 only the army is active; at -231.25 the army + 3 fleet pieces; nothing at -231.15 or -231.5 from this event. Dardanians (K13177) not depicted; Aratus' 8th generalship is a note."]
package("medion231", files, manual, notes)
