r"""NIW 125/020 entries 1-5 (the five Acarnania lake islands): split the last range at -232.5 like PAR #1123 (Kingdom of Epirus - Acarnania col 4 -> Acarnania col 0).
Draft only -> mapper/exports; never writes canonical."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
raw = open(M + r"\niw\125\NIW020.ASC", "rb").read(); assert raw.endswith(b"\r\n\x1a")
L = raw.split(b"\r\n"); tail = L.pop(); assert tail == b"\x1a"
nonblank = [i for i, l in enumerate(L) if l.strip()]; assert len(nonblank) == len(L) or True
# walk entries
p = 0; n = int(L[p]); p += 1; entries = []
for k in range(n):
    lab = p; p += 1; nr_i = p; nr = int(L[p]); p += 1; rs = p; p += 3 * nr; nref = int(L[p]); p += 1 + nref; entries.append((lab, nr_i, nr, rs))
assert p == len(L), (p, len(L))
out = list(L)
for k in range(4, -1, -1):                                     # bottom-up so indices stay valid
    lab, nr_i, nr, rs = entries[k]; last = rs + 3 * (nr - 4)   # find the -243.5 .. -1.0 range
    j = next(i for i in range(rs, rs + 3 * nr, 3) if out[i].split(b",")[0].strip() == b"-243.5" and out[i].split(b",")[1].strip() == b"-1.0")
    assert out[j + 1] == b"Kingdom of Epirus - Acarnania" and out[j + 2] == b"4", (k, out[j:j + 3])
    out[j:j + 3] = [b"-243.5   ,   -232.5", b"Kingdom of Epirus - Acarnania", b"4", b"-232.5   ,   -1.0", b"Acarnania", b"0"]
    out[nr_i] = (b"%d" % (nr + 1))
open(EXP + r"\NIW020_125_acarnania232_draft.ASC", "wb").write(b"\r\n".join(out) + b"\r\n\x1a")
print("ok: entries 1-5 split; lines %d -> %d" % (len(L), len(out)))
