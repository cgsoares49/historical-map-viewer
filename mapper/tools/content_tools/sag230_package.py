import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\.claude\worktrees\overnight-script\mapper\tools\content_tools")
from event_package import package
M = r"C:\My stuff\mapper"
files = [("CIT355_125_sag230_draft.TXT", M + r"\cities\125\CIT355.TXT", "125/355: NEW city entry 14 Saguntum (-550.5..9999, offset 1046); header 13 -> 14"),
         ("CIT000_130_sag230_draft.TXT", M + r"\cities\130\CIT000.TXT", "130/000: NEW city entry 4 Rhode -475.5..-44 then Roses -44..9999 (offset 1047); header 3 -> 4")]
manual = [("cities.xlsx > cities: 2 NEW rows", "cities.xlsx > cities: paste at the first two free rows (sheet rows 1049 and 1050), columns A..Q; then set A1 = 1155 and E1 = 1047", "cities_rows_sag230.tsv"),
          ("cities.xlsx > cards: Saguntum card", "cities.xlsx > cards: INSERT a row at sheet row 827 (directly above the first 130/000 card, after 125/355 FN 13 Akra Leuke); paste A..K", "cards_row_sag230_125_355.tsv"),
          ("cities.xlsx > cards: Rhode card", "cities.xlsx > cards: INSERT a row after the 130/000 block (after Agatha FN 3; it is sheet row 830 before the Saguntum insert, 831 after it); paste A..Q", "cards_row_sag230_130_000.tsv")]
notes = ["Saguntum = one name for the whole span (the map shows Saguntum at -230); Arse is only a variant in the cities-sheet name column. Rhode switches to Roses at -44 (guess, copied from the Emporion/Emporiae change); 'Rhoda' appears only in the name column.",
         "Starts -550.5 (Saguntum, Edetani settlement 6C) and -475.5 (Rhode) are guesses; stops are present (9999)."]
package("sag230", files, manual, notes)
