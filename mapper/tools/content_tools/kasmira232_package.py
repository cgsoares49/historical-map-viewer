import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = [("PAR070_120_kasmira232_draft.ASC", M + r"\polareas\120\PAR070.ASC", "120/070 #109 Maurya -232.5, then Kasmira"),
         ("PAR075_120_kasmira232_draft.ASC", M + r"\polareas\120\PAR075.ASC", "120/075 #52 same"),
         ("PAR070_125_kasmira232_draft.ASC", M + r"\polareas\125\PAR070.ASC", "125/070 #42 same"),
         ("POL070_120_kasmira232_draft.PRN", M + r"\pols\120\POL070.PRN", "120/070 POL86, POL91 lit again from -232.5 (POL91 dead zero-length window dropped)"),
         ("POL075_120_kasmira232_draft.PRN", M + r"\pols\120\POL075.PRN", "120/075 POL54 lit again from -232.5"),
         ("POL070_125_kasmira232_draft.PRN", M + r"\pols\125\POL070.PRN", "125/070 POL53 lit again from -232.5")]
manual = [("borders sheet parent rows, by tile (paste each line over its row)", "ancient index.xlsx > borders: 120/070 lines -> rows 1458 and 1463 (not adjacent); 120/075 -> row 1509; 125/070 -> row 4068", "borders_sheet_edits_kasmira232_120-070.tsv, _120-075.tsv, _125-070.tsv"),
          ("actions row A 13172 (new, K13173)", "animation actions.xlsx > data: the row of the K cell '(-232) Kasmira ind of Maurya Emp (Linn Atlas)'", "actions_rows_kasmira232.tsv")]
package("kasmira232", files, manual, ["K13173: Kasmira (the Maurya-held core, ~21,158 km2) independent from -232.5 (Linn Atlas; date a guess). The rest of old Kasmira is UNKNOWN placeholders, untouched."])
