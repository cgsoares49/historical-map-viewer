import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = [("PAR060_115_aria303b_draft.ASC", M + r"\polareas\115\PAR060.ASC", "115/060 #53: 'Seleucid Kingdom - Drangiana' from -303.4"),
         ("POL065_120_aria303b_draft.PRN", M + r"\pols\120\POL065.PRN", "120/065 POL28 dark -303.4..-232.5"),
         ("POL060_125_aria303b_draft.PRN", M + r"\pols\125\POL060.PRN", "125/060 POL40 unlit (start=end)"),
         ("POL065_125_aria303b_draft.PRN", M + r"\pols\125\POL065.PRN", "125/065 POL51 unlit (start=end)")]
manual = [("borders sheet: 3 PARENT rows (found by tile + POL#)", "ancient index.xlsx > borders", "borders_sheet_edits_aria303b_120-065_28.tsv, _125-060_40.tsv, _125-065_51.tsv")]
package("aria303b", files, manual, ["Follow-up to aria303: S Drangiana (115/060) renamed; internal Maurya|Maurya and Bactria|Bactria borders un-lit."])
