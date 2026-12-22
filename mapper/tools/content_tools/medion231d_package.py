import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
files = [("POL020_125_medion231d_draft.PRN", M + r"\pols\125\POL020.PRN", "125/020: POL 1097 vertices re-cut (offshore connector pinned to #326's lon-20.0 crossing); +POL 1098 (Illyrian landing march, 8 pts); +POL 1099 (YOUR siege, aetolia0231_1, 33 pts); header 1097 -> 1099"),
         ("PAR020_125_medion231d_draft.ASC", M + r"\polareas\125\PAR020.ASC", "125/020: #1125 range -231.4..-231.2 -> -231.6..-230.9; #1142 -> -231.3..-231.1; NEW #1143 (march, -231.1..-230.9, naval col 12) and #1144 (siege, -231.4..-230.9, Aetolian army col 4) at the PHYSICAL END; header 1142 -> 1144"),
         ("PAR015_125_medion231d_draft.ASC", M + r"\polareas\125\PAR015.ASC", "125/015: #326 range -231.3..-231.2 -> -231.3..-231.1"),
         ("PAR018_130_medion231d_draft.ASC", M + r"\polareas\130\PAR018.ASC", "130/018: #322 range -231.3..-231.2 -> -231.3..-231.1"),
         ("CIT020_medion231d_draft.TXT", M + r"\cities\125\CIT020.TXT", "125/020 CIT: entry 121 'Medion (battle)' -231.2..-211.2 -> -231.0..-211.0 (that is the only changed line)"),
         ("illyria0231_1.txt", M + r"\digin files\illyria0231_1.txt", "digin backup: offshore connector (overwrites the first version)"),
         ("illyria0231_2.txt", M + r"\digin files\illyria0231_2.txt", "digin backup: Illyrian landing march (new)")]
manual = [("transients sheet: 4 NEW rows (A 6196-6199)", "ancient index.xlsx > transients: append after A 6195 (sheet row 6196)", "transients_rows_medion231d.tsv"),
          ("actions rows A 13178-13182 (K Medeon cell stays as is)", "animation actions.xlsx > data: row 1 goes on the Medeon K row (sheet row 13179), paste A..J; insert 4 rows below for the other four (A..J only)", "actions_rows_medion231d.tsv"),
          ("cities row 'Medion (battle)' (entry 1153, offset 1045)", "cities.xlsx > cities: next free row 1048, paste A..Q (A1 -> 1153, E1 -> 1045)", "cities_row_medion231d.tsv"),
          ("card row for 125/020 FN 121", "cities.xlsx > cards: INSERT a row at 549 (between 125/020's last card and the 125/025 block), paste A..K", "cards_row_medion231d.tsv")]
notes = ["Builds on the APPLIED first package (medion231). NOT applied by me: the sheets and cities.xlsx were checked live and do not have any Medeon rows yet, so the TSVs are the final rows (no replacements).",
         "Timeline: Aetolian army body #1125 -231.6..-230.9 (stays up with the siege); siege (your drawing) -231.4..-230.9; fleet #322/#326/#1142 -231.3..-231.1; landing march #1143 -231.1..-230.9; battle mark -231.0.",
         "Verified on a temp mirror: only intended lines change; junction vertices == #326's; siege valid, 1.3 km clear of the Medion dot; active-shape probes -231.65 none, -231.5 army, -231.35 army+siege, -231.2 +fleet(3), -231.05/-230.95 army+siege+march, -230.85 none.",
         "Illyrian landing march is a placeholder shape drawn as 'Naval expedition' (col 12) until you redo it."]
package("medion231d", files, manual, notes)
