r"""-231 Medeon follow-up (e): the user changed the dates on the transients tab (A 6196-6199) AFTER applying medion231d. Make the PAR ranges match, on the APPLIED canonical:
   125/020 #1125 (-231.6,-230.9)->(-231.6,-231.1)   #1142 (-231.3,-231.1)->(-231.3,-231.0)   #1143 (-231.1,-230.9)->(-231.2,-231.0)   #1144 (-231.4,-230.9)->(-231.4,-231.1)
   125/015 #326 and 130/018 #322 (-231.3,-231.1)->(-231.3,-231.0)
Drafts only -> mapper/exports."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from par_pol_range_edit import load, save, locate_par, par_set_ranges
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
NAV = "Illyrian Kingdom - Naval expedition"; ARMY = "Aetolian League - Army"
def swap_range(P, e, old, new, name):
    rng = [r[:4] for r in locate_par(P)[e]["ranges"]]; hit = [r for r in rng if abs(r[0] - old[0]) < 1e-9 and abs(r[1] - old[1]) < 1e-9 and r[2] == name]; assert len(hit) == 1, (e, rng)
    rest = [r for r in rng if r is not hit[0]]; assert not any(r[0] < new[1] and new[0] < r[1] for r in rest), (e, rest, new)
    print("  #%d: (%.1f,%.1f) -> (%.1f,%.1f) col %s" % (e, old[0], old[1], new[0], new[1], hit[0][3]))
    return par_set_ranges(P, e, sorted(rest + [(new[0], new[1], name, hit[0][3])]))
P = load(M + r"\polareas\125\PAR020.ASC"); assert max(locate_par(P)) == 1144; print("125/020")
for e, o, n, nm in ((1125, (-231.6, -230.9), (-231.6, -231.1), ARMY), (1142, (-231.3, -231.1), (-231.3, -231.0), NAV), (1143, (-231.1, -230.9), (-231.2, -231.0), NAV), (1144, (-231.4, -230.9), (-231.4, -231.1), ARMY)): P = swap_range(P, e, o, n, nm)
save(EXP + r"\PAR020_125_medion231e_draft.ASC", P)
for la, tile, e, out in (("125", "015", 326, "PAR015_125_medion231e_draft.ASC"), ("130", "018", 322, "PAR018_130_medion231e_draft.ASC")):
    Q = load(r"%s\polareas\%s\PAR%s.ASC" % (M, la, tile)); print("%s/%s" % (la, tile)); save(EXP + "\\" + out, swap_range(Q, e, (-231.3, -231.1), (-231.3, -231.0), NAV))
# actions rows with the new dates (the Medeon actions rows are not in the sheet yet)
D = "12/22/2026"; A0 = 13178; F = "illyria0232_1a&b&c & illyria0231_1"
ar = [(A0, D, -231.6, "aetolia0239_1", "rerun exp of Aetolian League army from Thermon through Stratos toward Medeon after its ultimatum to the Acarnanians", -231.1, ["125/20"]),
      (A0 + 1, D, -231.4, "aetolia0231_1", "Aetolian army besieges Medeon", -231.1, ["125/20"]),
      (A0 + 2, D, -231.3, F, "naval exp of Illyrian lembi (Agron) from Rhizon down the Ionian coast, offshore past Leukos and Taphos, to the Acarnanian coast opposite Medeon (rerun + new connector)", -231.0, ["130/18", "125/15", "125/20"]),
      (A0 + 3, D, -231.2, "illyria0231_2", "Illyrians land and march inland to Medeon", -231.0, ["125/20"]),
      (A0 + 4, D, -231.0, "", "battle of Medeon: Illyrians rout the Aetolians (Medion battle mark)", -211.0, ["125/20"])]
open(EXP + r"\actions_rows_medion231e.tsv", "w", newline="").write("".join("\t".join(map(str, r[:6] + tuple(r[6]))) + "\r\n" for r in ar)); print("done")
