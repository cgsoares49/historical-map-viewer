r"""NIW 125/020 lake islands that missed the -232.5 change (PAR #1123 Acarnania, #774 Ambracia):
   entries 1-5 (Acarnania): last range -243.5..-1.0 'Kingdom of Epirus - Acarnania' col 4 -> split at -232.5 -> 'Acarnania' col 0
   entries 7-9 (Ambracia):  last range -260.5..-1.0 'Kingdom of Epirus - Ambracia'  col 3 -> split at -232.5 -> 'Aetolian League' col 0
Draft only -> mapper/exports; never writes canonical."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
raw = open(M + r"\niw\125\NIW020.ASC", "rb").read(); assert raw.endswith(b"\r\n\x1a")
L = raw.split(b"\r\n"); assert L.pop() == b"\x1a"
p = 0; n = int(L[p]); p += 1; entries = []
for k in range(n):
    lab = p; p += 1; nr_i = p; nr = int(L[p]); p += 1; rs = p; p += 3 * nr; nref = int(L[p]); p += 1 + nref; entries.append((lab, nr_i, nr, rs))
assert p == len(L)
FIX = {1: (b"-243.5", b"Kingdom of Epirus - Acarnania", b"4", b"Acarnania", b"0"), 2: None, 3: None, 4: None, 5: None,
       7: (b"-260.5", b"Kingdom of Epirus - Ambracia", b"3", b"Aetolian League", b"0"), 8: None, 9: None}
FIX[2] = FIX[3] = FIX[4] = FIX[5] = FIX[1]; FIX[8] = FIX[9] = FIX[7]
out = list(L)
for k in sorted(FIX, reverse=True):                               # bottom-up
    lab, nr_i, nr, rs = entries[k - 1]; start, oname, ocol, nname, ncol = FIX[k]
    j = next(i for i in range(rs, rs + 3 * nr, 3) if out[i].split(b",")[0].strip() == start and out[i].split(b",")[1].strip() == b"-1.0")
    assert out[j + 1] == oname and out[j + 2] == ocol, (k, out[j:j + 3])
    out[j:j + 3] = [start + b"   ,   -232.5", oname, ocol, b"-232.5   ,   -1.0", nname, ncol]
    out[nr_i] = b"%d" % (nr + 1)
open(EXP + r"\NIW020_125_islands232_draft.ASC", "wb").write(b"\r\n".join(out) + b"\r\n\x1a")
print("ok: entries", sorted(FIX), "split; lines %d -> %d" % (len(L), len(out)))
package("niw020_islands", [("NIW020_125_islands232_draft.ASC", M + r"\niw\125\NIW020.ASC", "125/020 NIW: lake islands missed the -232.5 change. Entries 1-5 (Acarnania, S of Anactorium): split -> Acarnania col 0 (like PAR #1123). Entries 7-9 (Ambracia): split -> Aetolian League col 0 (like PAR #774). Each nranges +1.")], [],
        ["Data fix, no sheet rows. Supersedes package niw020_acarnania (never applied)."])
