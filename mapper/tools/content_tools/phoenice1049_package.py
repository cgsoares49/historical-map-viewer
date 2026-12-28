r"""Phoenice (battle) CIT ID 1047 -> 1049 (1047 is Helike's).  Package phoenice1049."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from event_package import package, EXP
src = r"C:\My stuff\mapper\cities\125\CIT020.TXT"; raw = open(src, "rb").read()
old = b"Phoenice (battle)\r\n1047\r\n"; assert raw.count(old) == 1
d = EXP + r"\CIT020_phoenice1049_draft.TXT"; open(d, "wb").write(raw.replace(old, b"Phoenice (battle)\r\n1049\r\n"))
package("phoenice1049", [(d, src, "CIT020: 'Phoenice (battle)' ID 1047 -> 1049")])
