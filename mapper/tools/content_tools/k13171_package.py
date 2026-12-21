r"""Event package for K13171 (-232 Epirote republic / Aetolian gains / Phoinike).  Re-run after adding files."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = []   # CIT020 applied by the user with edits (2 name instances); not re-copied
files += [("POL020_125_k13171_draft.PRN", M + r"\pols\125\POL020.PRN", "125/020 POL 145 (NE border Acarnania | Amphilochia) drawn from -232.5 (adds range -232.5..-1.0; old tombstone kept)"),
          ("PAR020_125_k13171_draft.ASC", M + r"\polareas\125\PAR020.ASC", "125/020 Epirus/Acarnania/Ambracia/Amphilochia renames; #1056 Phocis -> Aetolian League (whole entry); header unchanged 1141"),
          ("PAR015_125_k13171_draft.ASC", M + r"\polareas\125\PAR015.ASC", "125/015 #4/#5/#6 Epirus, #8 Epirus - Corcyra from -232.5"),
          ("PAR018_130_k13171_draft.ASC", M + r"\polareas\130\PAR018.ASC", "130/018 #133/#134 Epirus from -232.5")]
manual = [("borders sheet: POL 145 date window", "ancient index.xlsx > borders: find the POL 145 row (125/020) and add -232.5 as its date (end -1.0 / blank); no new row, no new column-A number", "(no file: edit the date cell in place)"),
          ("actions row (A 13170)", "animation actions.xlsx > data: append at the bottom (verify next A number)", "actions_rows_k13171.tsv"),
          ("cities row (entry 1152, offset 1044)", "cities.xlsx > cities sheet, next free row 1047 (also bump A1 to 1152 and E1 to 1044)", "cities_rows_phoinike232.tsv"),
          ("card (FN 120, 3 name instances)", "cities.xlsx > cards sheet: INSERT a new row at 548 (the 125/025 block starts directly under the 125/020 block)", "cards_rows_phoinike232.tsv"),
          ("references for the K13171 cell", "animation actions.xlsx > data, the K cell starting '(-232) c. Aetolians extend territory' (append the refs, green)", "k_refs_k13171.txt")]
notes = ["Name chain, dates (-400 / -167 / 1400) and dot size (1) are my guesses; edit freely before pasting.", "Cities row column P (Wiki date) left blank; H,I (Wiki lon/lat) left blank."]
package("k13171", files, manual, notes)
print(open(os.path.join(r"C:\My stuff\ClaudeTest\mapper\exports", "k13171_manifest.txt"), encoding="utf-8").read())
