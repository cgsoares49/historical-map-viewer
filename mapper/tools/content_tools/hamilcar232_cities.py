r"""Hamilcar -232.5: Helike (Elche) and Akra Leuke (Alicante) as cities.  cities rows 1045-1046 (entries 1150, 1151; offsets 1042, 1043), cards 125/355 FN 12, 13, CIT355 draft."""
import sys, os, re
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
CITIES = [dict(entry=1150, off=1042, fn=12, name="Helike/Ilici", card="Helike", lon=-0.6953, lat=38.2396, wlon=-0.6953, wlat=38.2392, start=-600.0,
               q="Iberian town at La Alcudia (Ilici; Lady of Elche, 4C); Wiki says Ionian colonists from Achaean Helike founded it as Helike c. -600; "
                 "still unconquered when Hamilcar Barca, besieging Helike while his army and elephants winter at Akra Leuke, is tricked by the king of the Orissi, routed and drowned in a river c. -229 (Diodorus xxv.10-12) (NCAH VIII.2 pp 23-4); "
                 "later Colonia Iulia Illici Augusta; coords = Pleiades 265922 centre of the visible remains at La Alcudia (modern Elche centre is ~4 km NE); guess start & stop (Wiki \"La Alcudia\" 12/19/26)"),
          dict(entry=1151, off=1043, fn=13, name="Akra Leuke/Lucentum", card="Akra Leuke", lon=-0.43833, lat=38.36444, wlon=-0.43833, wlat=38.36444, start=-232.5,
               q="founded by Hamilcar Barca as his base on the E coast of Spain while he reduces the Iberians north of C. Palos (Diodorus xxv.10), mid -230s per Wiki (user places it -232.5); "
                 "usually placed at Alicante, specifically Tossal de Manises (later Roman Lucentum) or the Benacantil hill (NCAH VIII.2 p 23: 'the hill of Alicante'); Sumner 1967 would put it in the Castulo area; CAH VII.24 pp 780, 787 (perhaps an older Massiliote colony, later Lucentum); "
                 "Hamilcar winters his army and elephants here during the siege of Helike (NCAH VIII.2 pp 23-4); coords = Wiki \"Lucentum\" 38 21 52N 0 26 18W, replace with Pleiades; guess stop (Wiki \"History of Alicante\" 12/19/26)")]
tile = "125/355"
rows = ["\t".join(map(str, [c["entry"], tile, tile, c["name"], c["off"], c["lon"], c["lat"], c["wlon"], c["wlat"], "", c["lon"], c["lat"], "", int(c["start"]) if c["start"] == int(c["start"]) else c["start"], "9999", "Wiki 12/19/26", c["q"]])) + "\r\n" for c in CITIES]
open(EXP + r"\cities_rows_hamilcar232.tsv", "w", newline="", encoding="utf-8").write("".join(rows))
cards = ["\t".join(map(str, [tile, c["fn"], c["lon"], c["lat"], 1, c["start"], 9999, c["card"], c["off"], 1, 7])) + "\n" for c in CITIES]
open(EXP + r"\cards_rows_hamilcar232.tsv", "w", newline="", encoding="utf-8").write("".join(cards))
# ---- CIT355 draft: copy canonical bytes, bump header, append entries in the file's own spacing, keep trailing Ctrl-Z
raw = open(r"C:\My stuff\mapper\cities\125\CIT355.TXT", "rb").read(); assert raw.endswith(b"\r\n\x1a") and raw.startswith(b" 11\r\n")
body = raw[:-1]; out = b" 13\r\n" + body[len(b" 11\r\n"):]
for c in CITIES:
    out += (" %d\r\n1\r\n%.1f  ,  9999.0\r\n%s\r\n%d\r\n 1\r\n  7 \r\n1\r\n%s\t%s\r\n" % (c["fn"], c["start"], c["card"], c["off"], ("%.6f" % c["lon"]).rstrip("0").rstrip("."), ("%.6f" % c["lat"]).rstrip("0").rstrip("."))).encode("latin-1")
open(EXP + r"\CIT355_hamilcar232_draft.TXT", "wb").write(out + b"\x1a")
print(open(EXP + r"\CIT355_hamilcar232_draft.TXT", "rb").read()[-330:])
for r in rows: print(r[:200])
for r in cards: print(r.strip())
