import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = [("POL110_125_zhao232_draft.PRN", M + r"\pols\125\POL110.PRN", "125/110: new transient POLs 667 (W wedge) and 668 (S bump), range -9999.0..-9998.0; header 666 -> 668"),
         ("PAR110_125_zhao232_draft.ASC", M + r"\polareas\125\PAR110.ASC", "125/110: new PAR 462, 463 'Zhao - Army' (color 1) -232.5..-231.5 appended at END; header 461 -> 463"),
         ("zhao0232_1.txt", M + r"\digin files\zhao0232_1.txt", "digin backup: W wedge (27 pts)"),
         ("zhao0232_2.txt", M + r"\digin files\zhao0232_2.txt", "digin backup: S bump (12 pts)")]
manual = [("transients sheet: 2 NEW rows (A 6190, 6191)", "ancient index.xlsx > transients: append after A 6189", "transients_rows_zhao232.tsv"),
          ("actions row A 13173 (the K cell '(-232) Zhao makes incursion into Qin (to -231) (Histodome)')", "animation actions.xlsx > data: the row of that K cell (sheet row 13174); paste A..G over A..G of that row (dates already there)", "actions_rows_zhao232.tsv")]
notes = ["Two 'Zhao - Army' (color 1) one-year transients, -232.5..-231.5 (your dates on the K row). W wedge 2,240 km2 = Histodome new frame 233->232 clipped to MAPPER's Qin, attached to Zhao's border; S piece 370 km2 = old-edition frame, bridged to Zhao's S tip (the new edition shows no S bump). Histodome georeferencing is ~10-20 km off inland, so outlines are approximate.",
         "Verified: both inside Qin (outside-Qin < 0.02 km2), no Zhao overlap, active only -232.5..-231.5, POL range exactly -9999.0..-9998.0."]
package("zhao232", files, manual, notes)
