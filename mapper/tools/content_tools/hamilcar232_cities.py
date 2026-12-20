r"""Hamilcar -232.5: Helike (Elche) and Akra Leuke (Alicante) as cities.  cities rows 1045-1046 (entries 1150, 1151; offsets 1042, 1043), cards 125/355 FN 12, 13, CIT355 draft."""
import sys, os, re
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
CITIES = [dict(entry=1150, off=1042, fn=12, name="Helike/Ilici/Ilsh/Elche", lon=-0.6953, lat=38.2396, wlon=-0.6953, wlat=38.2392,
               inst=[(-600.0, -30.0, "Helike"), (-30.0, 713.0, "Ilici"), (713.0, 1265.0, "Ilsh"), (1265.0, 9999.0, "Elche")],
               q="Iberian town at La Alcudia (Ilici; Lady of Elche, 4C); Wiki says Ionian colonists from Achaean Helike founded it as Helike c. -600; "
                 "still unconquered when Hamilcar Barca, besieging Helike while his army and elephants winter at Akra Leuke, is tricked by the king of the Orissi, routed and drowned in a river c. -229 (Diodorus xxv.10-12) (NCAH VIII.2 pp 23-4); "
                 "Roman colony Colonia Iulia Illici Augusta; Visigothic bishop's see; keeps its place under the Treaty of Theodemir with the Muslim conquest 713 and is Ilsh/Elx under Muslim rule; "
                 "Muslims expelled in the Mudejar revolt and conquest of 1265 (sources differ on who took it), ceded to the Kingdom of Valencia 1305; Lady of Elche found at La Alcudia 1897; palm grove UNESCO 2000; "
                 "present city (Elx/Elche) lies ~3 km N of La Alcudia; name changes and dates guessed; stop = present; "
                 "coords = Pleiades 265922 centre of the visible remains at La Alcudia (Wiki \"Elche\" and \"La Alcudia\" 12/19/26)"),
          dict(entry=1151, off=1043, fn=13, name="Akra Leuke/Lucentum/Laqant/Alicante", lon=-0.4388, lat=38.36461817, wlon=-0.43833, wlat=38.36444,
               inst=[(-232.5, -30.0, "Akra Leuke"), (-30.0, 713.0, "Lucentum"), (713.0, 1247.0, "Laqant"), (1247.0, 9999.0, "Alicante")],
               q="founded by Hamilcar Barca as his base on the E coast of Spain while he reduces the Iberians north of C. Palos (Diodorus xxv.10), mid -230s per Wiki (user places it -232.5); "
                 "usually placed at Alicante, specifically Tossal de Manises (later Roman Lucentum) or the Benacantil hill (NCAH VIII.2 p 23: 'the hill of Alicante'); Sumner 1967 would put it in the Castulo area; CAH VII.24 pp 780, 787 (perhaps an older Massiliote colony, later Lucentum); "
                 "Hamilcar winters his army and elephants here during the siege of Helike (NCAH VIII.2 pp 23-4); Roman Lucentum at Tossal de Manises (Albufereta); in late antiquity or the Islamic period the settlement and its name shift across the Serra Grossa to the present centre below Benacantil as Medina Laqant, named in the Pact of Theodemir 713; "
                 "Arab conquest early 8C; taken by Castile (Alfonso X) 1247, later recovered by Aragon; Laqant becomes Valencian Alacant / Castilian Alicante; province capital 1833; last Republican port of the Civil War 1939; "
                 "name changes and dates guessed; stop = present; coords = user-selected (Pleiades); Wiki \"Lucentum\" 38 21 52N 0 26 18W; the present centre is ~3 km SW (Wiki \"History of Alicante\" 12/19/26)")]
tile = "125/355"
rows = ["\t".join(map(str, [c["entry"], tile, tile, c["name"], c["off"], c["lon"], c["lat"], c["wlon"], c["wlat"], "", c["lon"], c["lat"], "", c["inst"][0][0] if c["inst"][0][0] != int(c["inst"][0][0]) else int(c["inst"][0][0]), "9999", "Wiki 12/19/26", c["q"]])) + "\r\n" for c in CITIES]
open(EXP + r"\cities_rows_hamilcar232.tsv", "w", newline="", encoding="utf-8").write("".join(rows))
cards = []
for c in CITIES:
    f = [tile, c["fn"], c["lon"], c["lat"], len(c["inst"])]
    for a_, b_, nm in c["inst"]: f += [a_, b_, nm, c["off"], 1, 7]
    cards.append("\t".join(map(str, f)) + "\n")
open(EXP + r"\cards_rows_hamilcar232.tsv", "w", newline="", encoding="utf-8").write("".join(cards))
raw = open(r"C:\My stuff\mapper\cities\125\CIT355.TXT", "rb").read(); assert raw.endswith(b"\r\n\x1a") and raw.startswith(b" 13\r\n")   # user already pasted the first draft (entries 12, 13)
body = raw[:raw.index(b"\r\n 12\r\n") + 2]; out = b" 13\r\n" + body[len(b" 13\r\n"):]
for c in CITIES:
    ent = " %d\r\n%d\r\n" % (c["fn"], len(c["inst"]))
    for a_, b_, nm in c["inst"]: ent += "%.1f  ,  %.1f\r\n%s\r\n%d\r\n 1\r\n  7 \r\n" % (a_, b_, nm, c["off"])
    ent += "1\r\n%s\t%s\r\n" % (("%.6f" % c["lon"]).rstrip("0").rstrip("."), ("%.6f" % c["lat"]).rstrip("0").rstrip("."))
    out += ent.encode("latin-1")
open(EXP + r"\CIT355_hamilcar232_draft.TXT", "wb").write(out + b"\x1a")
print(open(EXP + r"\CIT355_hamilcar232_draft.TXT", "rb").read()[-330:])
for r in rows: print(r[:200])
for r in cards: print(r.strip())
