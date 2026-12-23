"""sag230b: rebuild 125/CIT355 entry 14 to match the user's edited card (4 names). Draft -> MAIN exports."""
import os, sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\.claude\worktrees\overnight-script\mapper\tools\content_tools")
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
inst = [(-550.5, -212.0, "Arse"), (-212.0, 713.0, "Saguntum"), (713.0, 1238.0, "Morbitar"), (1238.0, 9999.0, "Sagunto")]   # = user's card row 827
cur = open(r"C:\My stuff\mapper\cities\125\CIT355.TXT", "rb").read()
k = cur.index(b"\r\n 14\r\n") + 2
assert cur[k:].startswith(b" 14\r\n1\r\n-550.5  ,  9999.0\r\nSaguntum\r\n") and cur.endswith(b"\x1a")
L = [" 14", str(len(inst))]
for a, b, nm in inst: L += ["%.1f  ,  %.1f" % (a, b), nm, "1046", " 1", "  7 "]
L += ["1", "-0.2772475\t39.678125"]
out = cur[:k] + ("\r\n".join(L) + "\r\n").encode("latin1") + b"\x1a"
p = os.path.join(EXP, "CIT355_125_sag230b_draft.TXT"); assert not os.path.exists(p); open(p, "wb").write(out)
from event_package import package
package("sag230b", [("CIT355_125_sag230b_draft.TXT", r"C:\My stuff\mapper\cities\125\CIT355.TXT", "125/355: entry 14 rebuilt with 4 names per your card: Arse -550.5..-212, Saguntum -212..713, Morbitar 713..1238, Sagunto 1238..9999 (offset 1046)")], [],
        ["Matches cards row 827 exactly. Only entry 14 changes; header stays 14."])
import difflib
for l in difflib.unified_diff(cur.decode("latin1").split("\r\n"), out.decode("latin1").split("\r\n"), lineterm="", n=0): print(repr(l))
