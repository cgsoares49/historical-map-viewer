r"""K13171 (-232): Phoinike/Phoenice/Finiq (new Epirote capital) as a city.  cities row 1047 (entry 1152, offset 1044), card 125/020 FN 120 (INSERT row 548), CIT020 entry 120.
Reads canonical, writes only exports/*phoinike232*.  Names/dates guessed; coords = user (Pleiades)."""
import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
LON, LAT = 20.0588056173, 39.9134394309
ENTRY, OFF, FN, TILE = 1152, 1044, 120, "125/20"
INST = [(-400.0, -167.0, "Phoinike"), (-167.0, 1400.0, "Phoenice"), (1400.0, 9999.0, "Finiq")]
Q = ("Chaonian/Epirote city in the Bistrica valley (mod. Finiq, S Albania); capital of the Epirote federal republic from c. -232, replacing Ambracia, after the fall of the Aeacid dynasty "
     "(NCAH VII_1.12 p 452; CAH VII.23 pp 747-8); garrisoned by Gaulish mercenaries when Teuta's raiding fleet, bound for Elis and Messenia, seizes it in -230 and the Epirote army is routed near it "
     "(CAH VII.26 p 830; NCAH VII_1.12 p 452); Peace of Phoenice ends the First Macedonian War in -205 (Livy 29.12, from memory: verify); "
     "name changes (Phoinike > Phoenice under Rome > Albanian Finiq) and dates guessed; start & stop guessed; coords = user (Pleiades)")
row = "\t".join(map(str, [ENTRY, "125/020", "125/020", "Phoinike/Phoenice/Finiq", OFF, LON, LAT, "", "", "", LON, LAT, "", int(INST[0][0]), "9999", "", Q])) + "\r\n"
open(EXP + r"\cities_rows_phoinike232.tsv", "w", newline="", encoding="utf-8").write(row)
f = ["125/020", FN, LON, LAT, len(INST)]
for a_, b_, nm in INST: f += [a_, b_, nm, OFF, 1, 7]
open(EXP + r"\cards_rows_phoinike232.tsv", "w", newline="", encoding="utf-8").write("\t".join(map(str, f)) + "\r\n")
# CIT020: canonical bytes + header bump + new entry in this file's own spacing (verified against entries 286/324/325: '  start  ,    stop', ' off ', '  1 ', '   7 ', '1', 'lon<TAB>lat')
src = r"C:\My stuff\mapper\cities\125\CIT020.TXT"; raw = open(src, "rb").read()
assert raw.endswith(b"\r\n\x1a") and raw.startswith(b" 119\r\n"), raw[:8]
ent = " %d \r\n %d \r\n" % (FN, len(INST))
for a_, b_, nm in INST: ent += "  %.1f  ,    %.1f\r\n%s\r\n %d \r\n  1 \r\n   7 \r\n" % (a_, b_, nm, OFF)
ent += "1\r\n%s\t%s\r\n" % (("%.10f" % LON).rstrip("0"), ("%.10f" % LAT).rstrip("0"))
out = b" 120" + raw[4:-1] + ent.encode("latin-1") + b"\x1a"
open(EXP + r"\CIT020_phoinike232_draft.TXT", "wb").write(out)
d = open(EXP + r"\CIT020_phoinike232_draft.TXT", "rb").read()
print("CIT020 %d -> %d bytes | header %r | bareLF %d | ends ctrl-Z %s | old bytes intact %s" % (len(raw), len(d), d[:6], d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\x1a"), d[4:len(raw) - 1] == raw[4:-1]))
print(d[len(raw) - 1:].decode("latin-1").replace("\r\n", "|"))
print(row.strip()[:200]); print("\t".join(map(str, f)))
