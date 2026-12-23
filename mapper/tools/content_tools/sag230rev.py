"""sag230rev: user dropped Rhode. Revert 130/CIT000 (entry 4 + header) to its pre-sag230 bytes; Saguntum-only cities TSV."""
import os, sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\.claude\worktrees\overnight-script\mapper\tools\content_tools")
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
cur = open(r"C:\My stuff\mapper\cities\130\CIT000.TXT", "rb").read()
i = cur.index(b"\r\n  4 \r\n   2 \r\n") + 2            # start of entry 4
orig = b" 3 " + cur[cur.index(b"\r\n"):i] + b"\x1a"
assert len(orig) == 568 and orig.startswith(b" 3 \r\n  1 \r\n   3 \r\n  -600.5  ,    -49.0") and orig.endswith(b"3.47313\t43.30583\r\n\x1a"), len(orig)
out = os.path.join(EXP, "CIT000_130_sag230rev_draft.TXT"); assert not os.path.exists(out)
open(out, "wb").write(orig)
# Saguntum-only TSV (the Rhode row and card file are removed)
p = os.path.join(EXP, "cities_rows_sag230.tsv"); rows = open(p, encoding="utf-8", newline="").read().split("\r\n")
open(p, "w", encoding="utf-8", newline="").write(rows[0] + "\r\n")
os.remove(os.path.join(EXP, "cards_row_sag230_130_000.tsv"))
from event_package import package
M = r"C:\My stuff\mapper"
package("sag230rev", [("CIT000_130_sag230rev_draft.TXT", M + r"\cities\130\CIT000.TXT", "130/000: REVERT Rhode (entry 4 removed, header 4 -> 3): back to the pre-sag230 file, 568 bytes")],
        [("cities.xlsx > cities: 1 NEW row (Saguntum only)", "cities.xlsx > cities: paste at the first free row (sheet row 1049), columns A..Q; then set A1 = 1154 and E1 = 1046 (NOT 1155/1047)", "cities_rows_sag230.tsv"),
         ("cities.xlsx > cards: Saguntum card", "cities.xlsx > cards: INSERT a row at sheet row 827 (directly above the first 130/000 card, after 125/355 FN 13 Akra Leuke); paste A..K", "cards_row_sag230_125_355.tsv")],
        ["Rhode skipped (about 15 km from Emporion). Saguntum stays: CIT355 entry 14 is already applied and correct. No Rhode card, no Rhode cities row."])
print("reverted draft", len(orig))
