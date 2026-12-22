r"""-231 Medeon relief (K13179): Aetolian army rerun, Illyrian fleet rerun + one NEW connector shape, 'Medion (battle)' symbol.  Drafts only -> mapper/exports; never writes canonical.
 125/020: POL 1097 (new connector, physical end), PAR #1142 (new, physical end), #1125 + range (Aetolian army, colour 4)
 125/015: #326 + range ; 130/018: #322 + range (Illyrian naval, colour 12 from their own -232 range)
 CIT020: entry 121 'Medion (battle)' (battle template = CIT025 Aphrodisium)."""
import sys, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from par_pol_range_edit import load, save, locate_par, par_set_ranges, _fmt_pol_range
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
ARMY = (-231.4, -231.2, "Aetolian League - Army"); FLEET = (-231.3, -231.2, "Illyrian Kingdom - Naval expedition")
ring = pickle.load(open(EXP + r"\medion231_ring.pkl", "rb"))
# ---- POL020: append POL 1097 at the end
L = load(M + r"\pols\125\POL020.PRN"); first = next(i for i, l in enumerate(L) if l.strip())
assert L[first].strip() == b"1096", L[first]; L[first] = L[first].replace(b"1096", b"1097")
L += [(" 1             1097 ").encode(), b" 1 ", _fmt_pol_range(-9999.0, -9998.0), (" %d " % len(ring)).encode()] + [("%.4f , %.4f" % p).encode() for p in ring]
save(EXP + r"\POL020_125_medion231_draft.PRN", L)
open(EXP + r"\illyria0231_1.txt", "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % p for p in ring))
# ---- PAR020: rerun #1125, append #1142 at the physical end
P = load(M + r"\polareas\125\PAR020.ASC"); loc = locate_par(P); assert max(loc) == 1141
def rerun(P, e, new):
    loc = locate_par(P); old = [r[:4] for r in loc[e]["ranges"]]; s, en, name = new
    assert not any(r[0] < en and s < r[1] for r in old), (e, old)
    col = max([r for r in old if r[2] == name], key=lambda r: r[0])[3]
    print("  #%d + (%.1f,%.1f,%s,%s)" % (e, s, en, name, col))
    return par_set_ranges(P, e, sorted(old + [(s, en, name, col)]))
P = rerun(P, 1125, ARMY)
# build #1142 from the exact lines of #1141 (same formatting), changing label, range, ref
tail = [i for i, l in enumerate(P) if l.strip() == b"1141"][-1]; blk = list(P[tail: tail + 8]); print("  template block:", blk)
col = blk[5]; assert blk[4].startswith(b"Illyrian Kingdom - Naval expedition") and col.strip() == b"12"
new = [b" 1142 ", blk[1], blk[2], ("%.1f   ,   %.1f" % (FLEET[0], FLEET[1])).encode(), blk[4], blk[5], blk[6], b"   2097  ,  0"]
P = P + new
fh = next(i for i, l in enumerate(P) if l.strip()); assert P[fh].strip() == b"1141"; P[fh] = P[fh].replace(b"1141", b"1142")
save(EXP + r"\PAR020_125_medion231_draft.ASC", P)
# ---- reruns of the two northern fleet pieces
for la, tile, e, out in (("125", "015", 326, "PAR015_125_medion231_draft.ASC"), ("130", "018", 322, "PAR018_130_medion231_draft.ASC")):
    Q = load(r"%s\polareas\%s\PAR%s.ASC" % (M, la, tile)); print("%s/%s" % (la, tile)); Q = rerun(Q, e, FLEET); save(EXP + "\\" + out, Q)
# ---- CIT020: battle entry 121 (battle template, CIT025 style)
raw = open(M + r"\cities\125\CIT020.TXT", "rb").read(); assert raw.startswith(b" 120\r\n") and raw.endswith(b"\r\n\x1a")
ent = (b" 121\r\n 1\r\n  -231.2  ,    -211.2\r\nMedion (battle)\r\n1045\r\n -1 \r\n   7 \r\n1\r\n21.1250\t38.7825\r\n")
open(EXP + r"\CIT020_medion231_draft.TXT", "wb").write(b" 121\r\n" + raw[len(b" 120\r\n"):-1] + ent + b"\x1a")
# ---- sheet rows
D = "12/22/2026"; T0, A0 = 6196, 13178
F = "illyria0232_1a&b&c & illyria0231_1"
trows = [(T0, D, "aetolia0239_1", ARMY[0], ARMY[1], "rerun exp of Aetolian League army from Thermon through Stratos to besiege Medeon in W Acarnania after the ultimatum to join the League", ["125/20", 1077, 1125]),
         (T0 + 1, D, F, FLEET[0], FLEET[1], "naval exp of Illyrian lembi (Agron; 100 lembi, 5000 men) from Rhizon down the Ionian coast (rerun of the -232 route), then E past Lefkada to land near Medeon and relieve it (new connector, guess route)", ["130/18", 372, 322, "125/15", 291, 326, "125/20", 1097, 1142])]
open(EXP + r"\transients_rows_medion231.tsv", "w", newline="").write("".join("\t".join(map(str, r[:6] + tuple(r[6]))) + "\r\n" for r in trows))
arows = [(A0, D, ARMY[0], "aetolia0239_1", "rerun exp of Aetolian League army from Thermon through Stratos to besiege Medeon after its ultimatum to the Acarnanians", ARMY[1], ["125/20"]),
         (A0 + 1, D, FLEET[0], F, "naval exp of Illyrian lembi (Agron) from Rhizon down the Ionian coast, E past Lefkada, landing near Medeon (rerun + new connector)", FLEET[1], ["130/18", "125/15", "125/20"]),
         (A0 + 2, D, -231.2, "", "battle of Medeon: Illyrians rout the Aetolians (Medion battle mark)", -211.2, ["125/20"])]
open(EXP + r"\actions_rows_medion231.tsv", "w", newline="").write("".join("\t".join(map(str, r[:6] + tuple(r[6]))) + "\r\n" for r in arows))
Q = ("Battle of Medeon: Aetolians give the Acarnanians an ultimatum to join their League, invade Acarnania and besiege Medeon; Demetrius II, tied down by a Dardanian invasion of his northern frontier, hires Agron, king of the Ardiaei, whose fleet (100 lembi, 5000 men, per the K cell) lands and routs the Aetolians who thought Medeon was theirs for the taking, autumn 231; soon afterwards Agron dies and Teuta succeeds him (CAH VII.23 p 747-748) (NCAH VII_1.12 p 452); exact site of the fight unknown, point = Medion; stop = start + 20 yrs")
open(EXP + r"\cities_row_medion231.tsv", "w", newline="").write("\t".join(map(str, [1153, "125/020", "125/020", "Medion (battle)", 1045, 21.125, 38.7825, "", "", "", 21.125, 38.7825, "", -231.2, "-211.2", "Wiki 12/22/26", Q])) + "\r\n")
open(EXP + r"\cards_row_medion231.tsv", "w", newline="").write("\t".join(map(str, ["125/020", 121, 21.125, 38.7825, 1, -231.2, -211.2, "Medion (battle)", 1045, -1, 7])) + "\r\n")
print("done")
