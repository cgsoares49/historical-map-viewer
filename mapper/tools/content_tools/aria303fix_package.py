import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package
M = r"C:\My stuff\mapper"
files = [("PAR%s_%s_aria303fix_draft.ASC" % (lo, la), M + r"\polareas\%s\PAR%s.ASC" % (la, lo), "%s/%s: N strip entry = Greco-Bactrian Kingdom from -237.5 (range only)" % (la, lo)) for la, lo in (("120", "060"), ("120", "065"), ("125", "060"), ("125", "065"))]
package("aria303fix", files, [], ["Follow-up to aria303 (already applied): the strip N of Aria goes to Greco-Bactria at -237.5. Entries: 120/060 #67, 120/065 #66, 125/060 #39, 125/065 #55. Geometry unchanged."])
