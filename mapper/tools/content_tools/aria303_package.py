r"""Event package for Aria -> Maurya (-303.4) -> Greco-Bactria (-232.5).  Re-run after adding files."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = [("POL060_120_aria303_draft.PRN", M + r"\pols\120\POL060.PRN", "120/060 POL25 split at (60.3903,32.1397) -> POL25 + POL34; new connector POL35 (V -> POL7 west end); POL7 relit -303.4..-1.0; POL8 end -237.5 -> -232.5; header 33 -> 35"),
         ("POL065_120_aria303_draft.PRN", M + r"\pols\120\POL065.PRN", "120/065 POL7 relit -303.4..-1.0; POL5, POL6 end -237.5 -> -232.5 (no new POL)"),
         ("PAR060_120_aria303_draft.ASC", M + r"\polareas\120\PAR060.ASC", "120/060: #58 ends -303.4; new #65 Drangiana, #66 Aria(Maurya); #64 -> Aria core; new #67 N extension strip; POL34 added to #56/#58/#63; header 64 -> 67"),
         ("PAR065_120_aria303_draft.ASC", M + r"\polareas\120\PAR065.ASC", "120/065: #62 ends -303.4; new #67 Drangiana; #39 (Alex Areia ring) reused for Aria core; #66 -> N extension wedge; header 66 -> 67"),
         ("PAR055_125_aria303_draft.ASC", M + r"\polareas\125\PAR055.ASC", "125/055 #28 Maurya from -303.4 (ends -237.5)"),
         ("PAR060_125_aria303_draft.ASC", M + r"\polareas\125\PAR060.ASC", "125/060 #34 Maurya from -303.4; #39 Seleucid until -232.5 then Greco-Bactrian"),
         ("PAR065_125_aria303_draft.ASC", M + r"\polareas\125\PAR065.ASC", "125/065 #55 Seleucid until -232.5 then Greco-Bactrian")]
manual = [("-303.4 action: add two tiles", "animation actions.xlsx > data: the existing -303.4 treaty action (the row with tiles 115/55 115/60 115/65 120/60 120/65 120/70): add 125/55 and 125/60 to its tile list", "(no file: edit the tile cells in place)"),
          ("actions row (A 13171) for -232.5", "animation actions.xlsx > data: the Asoka/Euthydemus K cell row (sheet row 13172): fill A..J from the row", "actions_rows_aria303.tsv"),
          ("borders sheet: 2 NEW rows (A 6300 POL34, A 6301 POL35)", "ancient index.xlsx > borders: append after A 6299", "borders_sheet_edits_aria303_new.tsv"),
          ("borders sheet: 6 PARENT rows, paste each over A..(note) of its row (find by tile + POL#)", "ancient index.xlsx > borders sheet rows 1347 (120/060 #7), 1348 (#8), 1354 (#25), 1363 (120/065 #5), 1364 (#6), 1365 (#7)", "borders_sheet_edits_aria303_parent120-060_7.tsv, _8, _25, borders_sheet_edits_aria303_parent120-065_5, _6, _7 (.tsv)")]
notes = ["Aria piece = Maurya Empire (color 0) -303.4..-232.5, then Greco-Bactrian Kingdom (color 0): date -232.5 is a guess; Drangiana = 'Seleucid Kingdom - Drangiana' (color 8).",
         "N extension (taken by the Seleucids at -237.5) keeps 'Seleucid Kingdom - Drangiana and Areia' until -232.5, then Greco-Bactrian with the Aria core.",
         "Verified before packaging: children tile the old polygons exactly at 10 test years (symdiff 0, overlap 0); no neighbouring entry's polygon changed; all ring gaps are straight tile-edge closures."]
package("aria303", files, manual, notes)
print(open(os.path.join(r"C:\My stuff\ClaudeTest\mapper\exports", "aria303_manifest.txt"), encoding="utf-8").read())
