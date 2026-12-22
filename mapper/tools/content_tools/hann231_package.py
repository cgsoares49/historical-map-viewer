import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\.claude\worktrees\overnight-script\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
files = [("PAR110_120_hann231_draft.ASC", M + r"\polareas\120\PAR110.ASC", "120/110: Hann #491 carved at -231.3: NEW #569 Qin (S/SW piece) and #570 Hann (remainder) right after #491; #491 range ends -231.3; refs rewritten for the two POL splits; header 568 -> 570"),
         ("POL110_120_hann231_draft.PRN", M + r"\pols\120\POL110.PRN", "120/110: POL 535 -> 535 + 791 (791 window ends -231.3); POL 570 -> 570 + 792; NEW POL 793 (cut line, 52 pts, window -231.3..-1.0); POL 671 and 673 windows end -231.3 (now internal to Qin); header 790 -> 793"),
         ("NIW110_120_hann231_draft.ASC", M + r"\niw\120\NIW110.ASC", "120/110 NIW: lake island entry 34 (water body 341, near 113.1E 33.7N) Hann -301.5..-1.0 splits at -231.3 -> Qin col 0 (nranges 17 -> 18)"),
         ("exp qin_hann 9.txt", M + r"\digin files\exp qin_hann 9.txt", "digin backup (NEW): the Hann/Qin cut line, 52 pts, = POL 793")]
manual = [("actions rows (K13184 Zhao note, K13185 Hann action A 13184)", "animation actions.xlsx > data: paste at sheet row 13184, columns A..K (2 rows; row 1 is only the new K text of the Zhao cell, row 2 is the Hann action; A-J of the first row are blank)", "actions_rows_hann231.tsv"),
          ("borders sheet: 3 NEW rows (A 6302-6304)", "ancient index.xlsx > borders: insert 3 rows AFTER sheet row 2368 (last 120/110 row, #790), paste A..P", "borders_sheet_edits_hann231_new.tsv"),
          ("borders sheet: 4 PARENT rows rewritten", "ancient index.xlsx > borders: paste each over its live sheet row: #535 = row 2129, #570 = row 2160, #671 = row 2249, #673 = row 2251 (file order)", "borders_sheet_edits_hann231_parents.tsv"),
          ("K cell texts (reference copy)", "same text as in the actions TSV; K13184 Zhao note + K13185 Hann", "k_cells_qin_231.txt")]
notes = ["Split notation for your borders page: #535 => 535, 791 / 112.8771 34.4851 / 4 > 2 & 4 ;  #570 => 570, 792 / 114.0879 33.9077 / 14 > 12 & 4 ;  new cut = POL 793 (52 pts, = 'exp qin_hann 9').",
         "Result: Qin +6,618 km2, Hann 14,049 -> 7,431 km2 from -231.3 (Yangzhai stays Hann, about 10 km clear of the cut). Hann's N/NW/E borders are untouched. Audit on a staged mirror: nothing changes before -231.3; after it Hann -6,031 = Qin +6,031 (same unit), union of all polygons identical (0 gap, 0 new overlap); ringcheck 120/110 = 0 discontinuities.",
         "Zhao K13184 is a note only (the retreat is the -232 incursion ending -231.5). Hann cession date -231.3 is an estimate.",
         "Walk of touched entries: PAR refs rewritten for POL 535 split in 17 entries and POL 570 split in 16 entries (all ring-checked)."]
package("hann231", files, manual, notes)
