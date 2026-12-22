import sys, os
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
files = [("PAR005_125_rome231_draft.ASC", M + r"\polareas\125\PAR005.ASC", "125/005: +ranges -231.7..-231.3 on #32 (fleet), -231.6..-231.4 on #76 (army); header unchanged"),
         ("PAR006_130_rome231_draft.ASC", M + r"\polareas\130\PAR006.ASC", "130/006: +ranges on #126, #118, #109 (fleets -231.7..-231.3) and #124 (army -231.6..-231.4)"),
         ("PAR012_130_rome231_draft.ASC", M + r"\polareas\130\PAR012.ASC", "130/012: +range -231.7..-231.3 on #863 (Ostia leg, shared by both fleets)")]
manual = [("transients sheet: 4 NEW rows (A 6192-6195)", "ancient index.xlsx > transients: append after A 6191", "transients_rows_rome231.tsv"),
          ("actions rows A 13174-13177 (K13175 consuls cell stays as is)", "animation actions.xlsx > data: row 1 goes on the K13175 row (sheet row 13175), paste A..J; insert 3 rows below for the other three (A..J only)", "actions_rows_rome231.tsv")]
notes = ["Both consuls as reruns of existing shapes, no new POL/PAR/digin: Matho -> Sardinia = the -233 rerun (fleet Ostia>Caralis, army into the interior); Maso -> Corsica = the -236 rerun (fleet Ostia via Olbia to Aleria, army Aleria into the interior).",
         "Dates are guesses in the established pattern (fleet -231.7..-231.3, army -231.6..-231.4); colors taken from each entry's own earlier ranges. #863 (Ostia leg) gets ONE range serving both fleets.",
         "Verified: files differ from canonical only by the added ranges; at -231.5 exactly these 7 shapes are active, none before -231.7 or after -231.3. Triumph (5 March, Alban Mount) and Fons temple not depicted."]
package("rome231", files, manual, notes)
