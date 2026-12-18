# -233 (third) rerun of the -235 Liguria branch C army (Fabius; no ownership change): add one date range to PAR 130/012 #430 and 130/006 #115, #125.
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from par_pol_range_edit import load, save, locate_par, par_set_ranges
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
NEW = (-233.6, -233.4, 'Roman Republic - Consular army', 15)
for tile, entries, out in (('012', [430], 'PAR012_130_rome233_draft.ASC'), ('006', [115, 125], 'PAR006_130_rome233_draft.ASC')):
    lines = load(r"C:\My stuff\mapper\polareas\130\PAR%s.ASC" % tile)
    for e in entries:
        old = [r[:4] for r in locate_par(lines)[e]['ranges']]
        assert not any(r[0] < NEW[1] and NEW[0] < r[1] for r in old), (e, old)
        lines = par_set_ranges(lines, e, sorted(old + [NEW]))
    save(EXP + "\\" + out, lines)
desc = 'rerun exp of consular army from Rome thru W Etruria thru Pisa and (guess) Genua into the western Ligurian hills (route 3 of 3)'
f = 'rome0238_2 & rome0235_1'
open(EXP + r'\transients_rows_rome0233.tsv', 'w', newline='').write('\t'.join(map(str, [6170, '12/18/2026', f, NEW[0], NEW[1], desc, '130/12', 362, 430, '130/6', 83, 115, '130/6', 92, 125])) + '\r\n')
open(EXP + r'\actions_rows_rome0233.tsv', 'w', newline='').write('\t'.join(map(str, [13144, '12/18/2026', NEW[0], f, desc, NEW[1], '130/12', '130/6'])) + '\r\n')
