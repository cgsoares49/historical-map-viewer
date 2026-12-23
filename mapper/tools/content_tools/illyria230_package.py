import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = [("POL018_130_illy230_draft.PRN", M + r"\pols\130\POL018.PRN", "130/018: NEW POL 375 (army N piece, 70 pts, transient window)"),
         ("PAR018_130_illy230_draft.ASC", M + r"\polareas\130\PAR018.ASC", "130/018: range -230.7..-230.5 added to PAR #322 (Elis/Messenia raid rerun); NEW #325 'Illyrian Kingdom - Army of Scerdilaidas' (offset 14) -230.6..-230.4, at physical end"),
         ("POL015_125_illy230_draft.PRN", M + r"\pols\125\POL015.PRN", "125/015: NEW POL 292 (fleet middle piece 2b)"),
         ("PAR015_125_illy230_draft.ASC", M + r"\polareas\125\PAR015.ASC", "125/015: range -230.7..-230.5 added to PAR #326 (raid rerun); NEW #327 'Illyrian Kingdom - Naval expedition' (offset 12) -230.6..-230.4"),
         ("POL020_125_illy230_draft.PRN", M + r"\pols\125\POL020.PRN", "125/020: NEW POL 1100 blob, 1101 fleet SE piece, 1102 fleet Phoenice tip, 1103 army head piece"),
         ("PAR020_125_illy230_draft.ASC", M + r"\polareas\125\PAR020.ASC", "125/020: range -230.7..-230.5 added to PAR #1141 (raid rerun); NEW #1145 'Epirus - Epirote army' (offset 2) -230.7..-230.5, #1146/#1147 fleet -230.6..-230.4, #1148 army -230.6..-230.4 (last = drawn on top of the blob)")]
for n, d in (("epirus0230_1", "Epirote blob (40 pts)"), ("illyria0230_1a", "army N piece 130/018"), ("illyria0230_1b", "army head piece 125/020"),
             ("illyria0230_2a", "fleet SE piece 125/020"), ("illyria0230_2b", "fleet middle piece 125/015"), ("illyria0230_2c", "fleet Phoenice tip 125/020")):
    files.append((n + ".txt", M + r"\digin files\%s.txt" % n, "digin backup: " + d))
manual = [("transients sheet: 4 NEW rows (#6200-6203)", "ancient index.xlsx > transients: paste after the last row (#6199)", "transients_rows_illy230.tsv"),
          ("actions sheet: 2 rows rewritten (army, fleet: new file names + tile cells)", "animation actions.xlsx > data: paste over sheet rows 13187-13188 (A 13186/13187); keep your date cells", "actions_rows_illy230_fix.tsv"),
          ("admins sheet: 2 NEW rows (by hand)", "ancient secondaries.xlsx > admins: 'Illyrian Kingdom - Army of Scerdilaidas' offset 14 (start -230.6); 'Epirus - Epirote army' offset 2 (start -230.7)", "")]
package("illy230", files, manual, ["Shapes recovered from the approved PNGs (blob, fleet) or newly approved (army). Names/offsets: army 14 and Epirote army 2 are NEW (add to admins). Fleet is 3 pieces (a SE and c tip in 125/020, b in 125/015).",
    "Not included yet: Phoenice battle mark (-230.5), Atintania -> Illyrian Kingdom (-230.4), Rhizon->Issa fleet, Issa siege."])
