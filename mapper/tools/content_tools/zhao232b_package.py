import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = [("POL110_125_zhao232b_draft.PRN", M + r"\pols\125\POL110.PRN", "125/110 POL 667/668 replaced by SMOOTHED outlines (26 and 30 pts); no other change"),
         ("PAR110_125_zhao232b_draft.ASC", M + r"\polareas\125\PAR110.ASC", "125/110: PAR #462/#463 moved to the PHYSICAL END of the file (they were mid-file, so later Qin entries painted over them in legacy viewers); no other change"),
         ("zhao0232_1.txt", M + r"\digin files\zhao0232_1.txt", "digin backup W wedge (smoothed)"),
         ("zhao0232_2.txt", M + r"\digin files\zhao0232_2.txt", "digin backup S piece (smoothed)")]
package("zhao232b", files, [], ["Follow-up to zhao232 (already applied). Verified by emulating the legacy painter (file order, last active entry wins): #462/#463 win inside -232.5..-231.5 at all probe points; outside the window Qin shows. Areas 2,309 and 352 km2 after smoothing. Sheet rows (A 6190/6191, A 13173) unchanged."])
