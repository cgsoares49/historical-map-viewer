r"""-231 Medeon follow-up (b): connector POL 1097 re-cut to continue #326 exactly at the tile crossing (lon 20.0).  Replaces ONLY the vertices of POL 1097 in the APPLIED canonical POL020 (+ digin file).  Drafts only."""
import sys, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from par_pol_range_edit import load, save
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
ring = pickle.load(open(EXP + r"\medion231_ring.pkl", "rb"))
L = load(M + r"\pols\125\POL020.PRN")
i = [k for k, l in enumerate(L) if l.strip() == b"1097" or l.split() == [b"1", b"1097"]]; assert len(i) == 2 and i[0] == 0, i; i = i[1]
assert L[i + 1].strip() == b"1" and L[i + 2].split()[0] == b"-9999.0", L[i:i + 4]
n = int(L[i + 3].strip()); assert i + 4 + n == len(L), (i, n, len(L))           # POL 1097 is the last block
new = L[:i + 3] + [(" %d " % len(ring)).encode()] + [("%.4f , %.4f" % p).encode() for p in ring]
save(EXP + r"\POL020_125_medion231b_draft.PRN", new)
open(EXP + r"\illyria0231_1.txt", "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % p for p in ring))
print("POL 1097: %d -> %d vertices; file lines %d -> %d" % (n, len(ring), len(L), len(new)))
