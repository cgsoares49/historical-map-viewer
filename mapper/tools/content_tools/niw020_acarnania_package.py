import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
package("niw020_acarnania", [("NIW020_125_acarnania232_draft.ASC", M + r"\niw\125\NIW020.ASC", "125/020 NIW entries 1-5 (Acarnania lake islands S of Anactorium): last range split at -232.5, Kingdom of Epirus - Acarnania (col 4) -> Acarnania (col 0), matching PAR #1123; each nranges 26 -> 27")], [],
        ["Data fix, no sheet rows. NOT changed (reported to user): NIW entries 7-9 (Ambracia islands) still read 'Kingdom of Epirus - Ambracia' after -232.5 while mainland PAR #774 turns Aetolian League at -232.5."])
