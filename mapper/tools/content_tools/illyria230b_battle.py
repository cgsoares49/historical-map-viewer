r"""-230 Battle of Phoenice symbol: CIT020 entry 122 'Phoenice (battle)' + cities/cards TSVs + package illy230b. Reads canonical, writes only exports."""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_package import package, EXP
M = r"C:\My stuff\mapper"
LON, LAT, S, E, NAME, ENTRY, OFF, FN = 20.1955, 39.9117, -230.5, -210.5, "Phoenice (battle)", 1155, 1047, 122   # LON/LAT = centroid of epirus0230_1 blob
raw = open(M + r"\cities\125\CIT020.TXT", "rb").read(); assert raw.startswith(b" 121\r\n") and raw.endswith(b"\r\n\x1a")
ent = (b" %d\r\n 1\r\n  %.1f  ,    %.1f\r\n%s\r\n%d\r\n -1 \r\n   7 \r\n1\r\n%.4f\t%.4f\r\n" % (FN, S, E, NAME.encode(), OFF, LON, LAT))
out = b" 122" + raw[4:-1] + ent + b"\x1a"
open(EXP + r"\CIT020_illy230b_draft.TXT", "wb").write(out)
d = open(EXP + r"\CIT020_illy230b_draft.TXT", "rb").read()
print("CIT020 %d -> %d bytes | old body unchanged %s | bareLF %d | ctrl-Z end %s" % (len(raw), len(d), d[4:len(raw) - 1] == raw[4:-1], d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\x1a")))
dig = ("Battle of Phoenice: Teuta's Illyrian lembi take Phoenice (the chief city of Epirus) with the help of Gaulish mercenaries, and Scerdilaidas' 5,000 men arrive overland through the pass of Antigoneia (Jerme); "
       "the Epirote army sent to relieve it is routed, late 231/early 230 (date guessed -230.5; Polybius 2.5-6) (NCAH VII_1.12 pp 452-3) (CAH VII.26 p 830); exact site unknown, point = centre of the Epirote mass drawn east of Phoenice; stop = start + 20 yrs")
open(EXP + r"\cities_row_illy230b.tsv", "w", newline="", encoding="utf-8").write("\t".join([str(ENTRY), "125/020", "125/020", NAME, str(OFF), "%g" % LON, "%g" % LAT, "", "", "", "%g" % LON, "%g" % LAT, "", "%.1f" % S, "%.1f" % E, "Wiki 12/23/26", dig]) + "\r\n")
open(EXP + r"\cards_row_illy230b.tsv", "w", newline="", encoding="utf-8").write("\t".join(["125/020", str(FN), "%g" % LON, "%g" % LAT, "1", "%.1f" % S, "%.1f" % E, NAME, str(OFF), "-1", "7"]) + "\r\n")
package("illy230b", [("CIT020_illy230b_draft.TXT", M + r"\cities\125\CIT020.TXT", "125/020 CIT: header 121 -> 122; NEW entry 122 'Phoenice (battle)' -230.5..-210.5 (-1 battle code, offset 1047) at 20.1955, 39.9117")],
        [("cities row 'Phoenice (battle)' (entry 1155, offset 1047), dates -230.5 / -210.5", "cities.xlsx > cities: next free row 1050, paste A..Q (then A1 -> 1155, E1 -> 1047)", "cities_row_illy230b.tsv"),
         ("card row for 125/020 FN 122", "cities.xlsx > cards: INSERT a row at 550 (between Phoinike/Medion rows and the 125/025 block), paste A..K", "cards_row_illy230b.tsv")],
        ["Battle point = centroid of the approved Epirote blob (epirus0230_1), where the army head covers it; the actions row 'battle of Phoenice' (-230.5 / -210.5, 125/20) is already in your sheet.",
         "Name follows 'Medion (battle)' / 'Ancyra (battle)' so it does not clash with the 'Phoinike/Phoenice' city label."])
