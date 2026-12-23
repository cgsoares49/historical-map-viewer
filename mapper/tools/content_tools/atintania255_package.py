import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\.claude\worktrees\overnight-script\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
files = [("PAR018_130_atin255_draft.ASC", M + r"\polareas\130\PAR018.ASC", "130/018: #256 Kingdom of Macedonia range ends -255.5 (its Illyrian Kingdom history untouched); NEW #323 Epirus (Atintania, 1,464 km2; 'Kingdom of Epirus' -255.5..-232.5, 'Epirus' -232.5..-1.0, color 0 as #134) and NEW #324 Kingdom of Macedonia remainder (3,026 km2, -255.5..-1.0), both right after #256 in the main body; refs rewritten for the POL 156 and CST 6 splits (#109, #134, #158, #256 / #8, #21, #158, #256)"),
         ("POL018_130_atin255_draft.PRN", M + r"\pols\130\POL018.PRN", "130/018: POL 156 -> 156 (21 pts, window now ends -255.5: it becomes internal to Epirus) + NEW POL 373 (3 pts, keeps the old window: still Epirus/Macedonia border); NEW POL 374 (cut line, 61 pts, window -255.5..-1.0)"),
         ("CST018_130_atin255_draft.PRN", M + r"\coasts\130\CST018.PRN", "130/018 COAST file: CST 6 split at 5 points into CST 6 + NEW 39-43 (geometry identical, bookkeeping only so the carve edge can start/stop on the coast); header 38 -> 43"),
         ("exp epirus_macedon 1.txt", M + r"\digin files\exp epirus_macedon 1.txt", "digin backup (NEW): the Atintania cut line, 61 pts, = POL 374")]
manual = [("borders sheet: 2 NEW rows (A 6305-6306)", "ancient index.xlsx > borders: insert 2 rows AFTER sheet row 5662 (last 130/018 row, #371), paste A..P", "borders_sheet_edits_atin255_new.tsv"),
          ("borders sheet: 1 PARENT row rewritten", "ancient index.xlsx > borders: paste over live sheet row 5587 (#156)", "borders_sheet_edits_atin255_parents.tsv")]
notes = ["Split notation for your borders page: #156 => 156, 373 / 19.9603 40.415 / 22 > 21 & 3 ;  new cut = POL 374 (61 pts, = 'exp epirus_macedon 1').",
         "Shape: the approved cleaned Ceka band (atintania255_draft.png) between Orikos, Byllis and Tepelene, snapped to #256's coast boundary and to the Epirus line; Macedonian leftovers under 200 km2 folded into the Epirus piece, so Atintania here is 1,464 km2 (draft showed ~1,005 km2 plus the folded-in coast strip and enclaves).",
         "Audit on a staged mirror (-255.7, -255.4, -240, -230): nothing changes before -255.5; union of all polities identical (no gaps); after it Macedonia -1,452 km2 = Epirus +1,452 km2; no new overlaps (the old #256/Apollonia overlap, 484 km2, is now shared by #324 430 and #323 54).",
         "Date -255.5 is the baseline guess for when #256 became Macedonian; Atintania itself goes to the Illyrian Kingdom at about -230.4 (next step).",
         "The coast file is touched only by a geometry-neutral split. If you would rather not touch it I can redraw the Epirus face to follow CST 6 whole."]
package("atin255", files, manual, notes)
