import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
files = [("PAR020_125_medion231e_draft.ASC", M + r"\polareas\125\PAR020.ASC", "125/020 date ranges only: #1125 -231.6..-231.1; #1142 -231.3..-231.0; #1143 -231.2..-231.0; #1144 -231.4..-231.1"),
         ("PAR015_125_medion231e_draft.ASC", M + r"\polareas\125\PAR015.ASC", "125/015 #326 range -> -231.3..-231.0"),
         ("PAR018_130_medion231e_draft.ASC", M + r"\polareas\130\PAR018.ASC", "130/018 #322 range -> -231.3..-231.0")]
manual = [("actions rows A 13178-13182 (K Medeon cell stays as is)", "animation actions.xlsx > data: row 1 goes on the Medeon K row (sheet row 13179), paste A..J; insert 4 rows below for the other four (A..J only). Checked live: not in the sheet yet.", "actions_rows_medion231e.tsv")]
package("medion231e", files, manual, ["Follow-up to medion231d (already applied by you): only the PAR date ranges change, to match your dates on the transients tab (A 6196-6199, already in your sheet). No transients TSV needed. Battle mark stays -231.0 (CIT unchanged)."])
