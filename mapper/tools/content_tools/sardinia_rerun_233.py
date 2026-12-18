# -233 (third) rerun of the -235 Sardinia expedition (consul M'. Pomponius Matho): add date ranges to existing entries.
#   fleet  -233.7..-233.3: PAR 130/012 #863, 130/006 #126, 125/005 #32   (fleet stays until the army leaves)
#   army   -233.6..-233.4: PAR 125/005 #76
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from par_pol_range_edit import load, save, locate_par, par_set_ranges
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
FLEET = (-233.7, -233.3, 'Roman Republic - Consular naval expedition', 56)
ARMY = (-233.6, -233.4, 'Roman Republic - Consular army', 15)
for la, tile, edits, out in (('130', '012', [(863, FLEET)], 'PAR012_130_sardinia233_draft.ASC'),
                             ('130', '006', [(126, FLEET)], 'PAR006_130_sardinia233_draft.ASC'),
                             ('125', '005', [(32, FLEET), (76, ARMY)], 'PAR005_125_sardinia233_draft.ASC')):
    lines = load(r"C:\My stuff\mapper\polareas\%s\PAR%s.ASC" % (la, tile))
    for e, new in edits:
        old = [r[:4] for r in locate_par(lines)[e]['ranges']]
        assert not any(r[0] < new[1] and new[0] < r[1] for r in old), (e, old)
        lines = par_set_ranges(lines, e, sorted(old + [new]))
    save(EXP + "\\" + out, lines)
fd = "rerun naval exp of consul (M'. Pomponius Matho) from (guess) Ostia to Caralis"
ad = 'rerun exp of consular army from Caralis into the native interior of Sardinia (guess)'
ff, af = 'revolt0238_1a&b & rome0235_2 & carthage0537', 'rome0235_3'
D = '12/18/2026'
open(EXP + r'\transients_rows_sardinia233.tsv', 'w', newline='').write(
    '\t'.join(map(str, [6171, D, ff, FLEET[0], FLEET[1], fd, '130/12', 865, 863, '130/6', 93, 126, '125/5', 11, 32])) + '\r\n' +
    '\t'.join(map(str, [6172, D, af, ARMY[0], ARMY[1], ad, '125/5', 52, 76])) + '\r\n')
open(EXP + r'\actions_rows_sardinia233.tsv', 'w', newline='').write(
    '\t'.join(map(str, [13145, D, FLEET[0], ff, fd, FLEET[1], '130/12', '130/6', '125/5'])) + '\r\n' +
    '\t'.join(map(str, [13146, D, ARMY[0], af, ad, ARMY[1], '125/5'])) + '\r\n')
