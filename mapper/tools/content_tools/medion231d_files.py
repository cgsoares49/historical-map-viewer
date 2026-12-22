r"""-231 Medeon FINAL (d), built on the APPLIED canonical (first package medion231 is in):
  POL020: POL 1097 vertices replaced (offshore connector pinned to #326's crossing), +POL 1098 (Illyrian landing march), +POL 1099 (user's siege = digin aetolia0231_1)
  PAR020: #1125 range -231.4..-231.2 -> -231.6..-230.9 ; #1142 range -> -231.3..-231.1 ; +#1143 march -231.1..-230.9 ; +#1144 siege -231.4..-230.9  (new ones at the PHYSICAL END)
  PAR015 #326, PAR018 #322: range -231.3..-231.2 -> -231.3..-231.1
  CIT020: entry 121 'Medion (battle)' -231.2..-211.2 -> -231.0..-211.0
Drafts only -> mapper/exports; never writes canonical."""
import sys, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from par_pol_range_edit import load, save, locate_par, par_set_ranges, _fmt_pol_range
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
R = pickle.load(open(EXP + r"\medion231c_rings.pkl", "rb")); conn, march = R["conn"], R["march"]
sl = [l for l in open(M + r"\digin files\aetolia0231_1.txt", "rb").read().decode("latin-1").replace("\r", "").split("\n") if l.strip() and l.strip() != "\x1a"]
ns = int(sl[0]); siege = [tuple(float(v) for v in l.split(",")) for l in sl[1:1 + ns]]; assert len(siege) == ns == 33
NAV = "Illyrian Kingdom - Naval expedition"; ARMY = "Aetolian League - Army"
# ---------------- POL020
L = load(M + r"\pols\125\POL020.PRN"); first = next(i for i, l in enumerate(L) if l.strip()); assert L[first].strip() == b"1097"
i = [k for k, l in enumerate(L) if l.strip() == b"1097" or l.split() == [b"1", b"1097"]]; assert len(i) == 2 and i[0] == 0; i = i[1]
n = int(L[i + 3].strip()); assert i + 4 + n == len(L) and L[i + 2].split()[0] == b"-9999.0"
L = L[:i + 3] + [(" %d " % len(conn)).encode()] + [("%.4f , %.4f" % p).encode() for p in conn]            # 1097 re-cut
def block(num, ring): return [(" 1             %d " % num).encode(), b" 1 ", _fmt_pol_range(-9999.0, -9998.0), (" %d " % len(ring)).encode()] + [("%.4f , %.4f" % p).encode() for p in ring]
L += block(1098, march) + block(1099, siege); L[first] = L[first].replace(b"1097", b"1099")
save(EXP + r"\POL020_125_medion231d_draft.PRN", L)
open(EXP + r"\illyria0231_1.txt", "w", newline="").write("%d\r\n" % len(conn) + "".join("%.4f , %.4f\r\n" % p for p in conn))
open(EXP + r"\illyria0231_2.txt", "w", newline="").write("%d\r\n" % len(march) + "".join("%.4f , %.4f\r\n" % p for p in march))
# ---------------- PAR helpers
def swap_range(P, e, old, new, name):
    rng = [r[:4] for r in locate_par(P)[e]["ranges"]]; hit = [r for r in rng if abs(r[0] - old[0]) < 1e-9 and abs(r[1] - old[1]) < 1e-9 and r[2] == name]; assert len(hit) == 1, (e, rng)
    rest = [r for r in rng if r is not hit[0]]; assert not any(r[0] < new[1] and new[0] < r[1] for r in rest), (e, rest, new)
    print("  #%d: (%.1f,%.1f) -> (%.1f,%.1f) col %s" % (e, old[0], old[1], new[0], new[1], hit[0][3]))
    return par_set_ranges(P, e, sorted(rest + [(new[0], new[1], name, hit[0][3])]))
P = load(M + r"\polareas\125\PAR020.ASC"); assert max(locate_par(P)) == 1142
print("125/020")
P = swap_range(P, 1125, (-231.4, -231.2), (-231.6, -230.9), ARMY); P = swap_range(P, 1142, (-231.3, -231.2), (-231.3, -231.1), NAV)
tail = [k for k, l in enumerate(P) if l.strip() == b"1142"][-1]; tpl = list(P[tail: tail + 8]); assert tpl[4] == NAV.encode() and tpl[5].strip() == b"12"
def entry(num, a, b, name, col, ref): return [(" %d " % num).encode(), tpl[1], tpl[2], ("%.1f   ,   %.1f" % (a, b)).encode(), name.encode(), col, tpl[6], b"   %d  ,  0" % ref]
P = P + entry(1143, -231.1, -230.9, NAV, tpl[5], 2098) + entry(1144, -231.4, -230.9, ARMY, b"4", 2099)
fh = next(k for k, l in enumerate(P) if l.strip()); assert P[fh].strip() == b"1142"; P[fh] = P[fh].replace(b"1142", b"1144")
# colour of the Aetolian army: take it from #1125's own range rather than assuming
P_ = locate_par(P); c1125 = [r[3] for r in P_[1125]["ranges"] if r[2] == ARMY][0]; assert c1125 == 4, c1125
save(EXP + r"\PAR020_125_medion231d_draft.ASC", P)
for la, tile, e, out in (("125", "015", 326, "PAR015_125_medion231d_draft.ASC"), ("130", "018", 322, "PAR018_130_medion231d_draft.ASC")):
    Q = load(r"%s\polareas\%s\PAR%s.ASC" % (M, la, tile)); print("%s/%s" % (la, tile)); save(EXP + "\\" + out, swap_range(Q, e, (-231.3, -231.2), (-231.3, -231.1), NAV))
# ---------------- CIT020
raw = open(M + r"\cities\125\CIT020.TXT", "rb").read(); old = b" 121\r\n 1\r\n  -231.2  ,    -211.2\r\nMedion (battle)\r\n"; assert raw.count(old) == 1
open(EXP + r"\CIT020_medion231d_draft.TXT", "wb").write(raw.replace(old, b" 121\r\n 1\r\n  -231.0  ,    -211.0\r\nMedion (battle)\r\n"))
# ---------------- sheet rows (none of the Medeon rows are in the sheets yet)
D = "12/22/2026"; T0, A0 = 6196, 13178; F = "illyria0232_1a&b&c & illyria0231_1"
tr = [(T0, D, "aetolia0239_1", -231.6, -230.9, "rerun exp of Aetolian League army from Thermon through Stratos into W Acarnania toward Medeon, which it besieges after the ultimatum to join the League", ["125/20", 1077, 1125]),
      (T0 + 1, D, "aetolia0231_1", -231.4, -230.9, "Aetolian army invests Medeon (siege line, drawn by user)", ["125/20", 1099, 1144]),
      (T0 + 2, D, F, -231.3, -231.1, "naval exp of Illyrian lembi (Agron; 100 lembi, 5000 men) from Rhizon down the Ionian coast (rerun of the -232 route), offshore past Leukos and Taphos to the Acarnanian coast opposite Medeon (new connector, guess route)", ["130/18", 372, 322, "125/15", 291, 326, "125/20", 1097, 1142]),
      (T0 + 3, D, "illyria0231_2", -231.1, -230.9, "Illyrians land and march inland to relieve Medeon (guess route; drawn as a naval expedition for now)", ["125/20", 1098, 1143])]
open(EXP + r"\transients_rows_medion231d.tsv", "w", newline="").write("".join("\t".join(map(str, r[:6] + tuple(r[6]))) + "\r\n" for r in tr))
ar = [(A0, D, -231.6, "aetolia0239_1", "rerun exp of Aetolian League army from Thermon through Stratos toward Medeon after its ultimatum to the Acarnanians", -230.9, ["125/20"]),
      (A0 + 1, D, -231.4, "aetolia0231_1", "Aetolian army besieges Medeon", -230.9, ["125/20"]),
      (A0 + 2, D, -231.3, F, "naval exp of Illyrian lembi (Agron) from Rhizon down the Ionian coast, offshore past Leukos and Taphos, to the Acarnanian coast opposite Medeon (rerun + new connector)", -231.1, ["130/18", "125/15", "125/20"]),
      (A0 + 3, D, -231.1, "illyria0231_2", "Illyrians land and march inland to Medeon", -230.9, ["125/20"]),
      (A0 + 4, D, -231.0, "", "battle of Medeon: Illyrians rout the Aetolians (Medion battle mark)", -211.0, ["125/20"])]
open(EXP + r"\actions_rows_medion231d.tsv", "w", newline="").write("".join("\t".join(map(str, r[:6] + tuple(r[6]))) + "\r\n" for r in ar))
Q = ("Battle of Medeon: Aetolians give the Acarnanians an ultimatum to join their League, invade Acarnania and besiege Medeon; Demetrius II, tied down by a Dardanian invasion of his northern frontier, hires Agron, king of the Ardiaei, whose fleet (100 lembi, 5000 men, per the K cell) lands and routs the Aetolians who thought Medeon was theirs for the taking, autumn 231 (dated -231.0 here so the whole campaign fits); soon afterwards Agron dies and Teuta succeeds him (CAH VII.23 p 747-748) (NCAH VII_1.12 p 452); exact site of the fight unknown, point = Medion; stop = start + 20 yrs")
open(EXP + r"\cities_row_medion231d.tsv", "w", newline="").write("\t".join(map(str, [1153, "125/020", "125/020", "Medion (battle)", 1045, 21.125, 38.7825, "", "", "", 21.125, 38.7825, "", -231.0, "-211.0", "Wiki 12/22/26", Q])) + "\r\n")
open(EXP + r"\cards_row_medion231d.tsv", "w", newline="").write("\t".join(map(str, ["125/020", 121, 21.125, 38.7825, 1, -231.0, -211.0, "Medion (battle)", 1045, -1, 7])) + "\r\n")
print("done")
