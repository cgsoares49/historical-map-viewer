r"""Event package for K13171 (-232 Epirote republic / Aetolian gains / Phoinike).  Re-run after adding files."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = [("CIT020_phoinike232_draft.TXT", M + r"\cities\125\CIT020.TXT", "city file: Phoinike/Phoenice/Finiq entry 120 (header 119 -> 120)")]
files += [("POL020_125_k13171_draft.PRN", M + r"\pols\125\POL020.PRN", "125/020 POL 1097 = new Phocis cut border (V1 22.77376,38.68508 -> V2 22.8168,38.4682), -232.5..-1.0; header 1096 -> 1097"),
          ("PAR020_125_k13171_draft.ASC", M + r"\polareas\125\PAR020.ASC", "125/020 Epirus/Acarnania/Ambracia/Amphilochia renames + Phocis carve (new #1142 Phocis, #1143 Aetolian League); header 1141 -> 1143"),
          ("PAR015_125_k13171_draft.ASC", M + r"\polareas\125\PAR015.ASC", "125/015 #4/#5/#6 Epirus, #8 Epirus - Corcyra from -232.5"),
          ("PAR018_130_k13171_draft.ASC", M + r"\polareas\130\PAR018.ASC", "130/018 #133/#134 Epirus from -232.5")]
manual = [("actions row (A 13170)", "animation actions.xlsx > data: append at the bottom (verify next A number)", "actions_rows_k13171.tsv"),
          ("cities row (entry 1152, offset 1044)", "cities.xlsx > cities sheet, next free row 1047 (also bump A1 to 1152 and E1 to 1044)", "cities_rows_phoinike232.tsv"),
          ("card (FN 120, 3 name instances)", "cities.xlsx > cards sheet: INSERT a new row at 548 (the 125/025 block starts directly under the 125/020 block)", "cards_rows_phoinike232.tsv"),
          ("references for the K13171 cell", "animation actions.xlsx > data, the K cell starting '(-232) c. Aetolians extend territory' (append the refs, green)", "k_refs_k13171.txt")]
notes = ["Name chain, dates (-400 / -167 / 1400) and dot size (1) are my guesses; edit freely before pasting.", "Cities row column P (Wiki date) left blank; H,I (Wiki lon/lat) left blank."]
package("k13171", files, manual, notes)
print(open(os.path.join(r"C:\My stuff\ClaudeTest\mapper\exports", "k13171_manifest.txt"), encoding="utf-8").read())
