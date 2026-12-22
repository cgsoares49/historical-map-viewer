import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
files = [("POL020_125_medion231b_draft.PRN", M + r"\pols\125\POL020.PRN", "125/020: POL 1097 vertices replaced (connector re-cut to continue #326 exactly at the lon 20.0 tile crossing); nothing else changes"),
         ("illyria0231_1.txt", M + r"\digin files\illyria0231_1.txt", "digin backup of the re-cut connector (overwrites the first version)")]
package("medion231b", files, [], ["Follow-up to medion231 (already applied). Only the vertices of POL 1097 change; PAR files, CIT and sheet rows are unchanged. The connector now starts on the exact two crossing vertices of #326 (20.0000, 38.7343) and (20.0000, 38.5422), continues #326's heading, then curves east to the same landing; no vertex west of lon 20.0."])
