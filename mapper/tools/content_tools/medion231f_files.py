r"""-231 Medeon (f): draw order. Legacy viewers paint PAR entries in PHYSICAL file order, so the Illyrians (victors) must come AFTER the Aetolians.
Move the block of siege #1144 to just before #1142 (order becomes #1125 ... #1144, #1142, #1143).  Labels (entry numbers) are unchanged.  Draft only."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from par_pol_range_edit import load, save, locate_par
from event_package import package
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
P = load(M + r"\polareas\125\PAR020.ASC"); loc = locate_par(P); assert max(loc) == 1144
def at(num): return [k for k, l in enumerate(P) if l.strip() == str(num).encode() and P[k + 4].strip().startswith((b"Illyrian Kingdom", b"Aetolian League")) and P[k + 2].strip() == b"1"][-1]
a, b, c = at(1142), at(1143), at(1144); assert c == b + 8 == a + 16 and a > 22000, (a, b, c)
blk = P[c:c + 8]; assert blk[4] == b"Aetolian League - Army" and c + 8 == len(P) or P[c + 8:] == [], (P[c + 8:][:2])
Q = P[:a] + blk + P[a:c] + P[c + 8:]; assert sorted(Q) == sorted(P) and len(Q) == len(P)
save(EXP + r"\PAR020_125_medion231f_draft.ASC", Q)
L2 = locate_par(Q); order = sorted((v["start"], k) for k, v in L2.items() if k in (1125, 1128, 1141, 1142, 1143, 1144)); print("new physical order:", [k for _, k in order])
package("medion231f", [("PAR020_125_medion231f_draft.ASC", M + r"\polareas\125\PAR020.ASC", "125/020: draw order only. Siege block #1144 moved ahead of #1142/#1143 so the Illyrians (victors) paint last. Same lines, same header, labels unchanged.")], [],
        ["Draw order only (legacy viewers paint in physical file order). Resulting order near Medion: #1125 (Aetolian army, earlier in the file), #1144 (siege), #1142 (fleet), #1143 (march)."])
