# -236 rerun of Liguria branch A: add one date range to PAR 130/012 #430 and 130/006 #115, #116.
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from par_pol_range_edit import load, save, locate_par, par_set_ranges
NEW = (-236.7, -236.5, 'Roman Republic - Consular army', 15)
for tile, entries, out in (('012', [430], 'PAR012_130_rome236_draft.ASC'), ('006', [115, 116], 'PAR006_130_rome236_draft.ASC')):
    lines = load(r"C:\My stuff\mapper\polareas\130\PAR%s.ASC" % tile)
    for e in entries:
        old = [r[:4] for r in locate_par(lines)[e]['ranges']]
        assert not any(r[0] < NEW[1] and NEW[0] < r[1] for r in old), (e, old)
        print(tile, e, old)
        lines = par_set_ranges(lines, e, sorted(old + [NEW]))
    save(r"C:\My stuff\ClaudeTest\mapper\exports" + "\\" + out, lines)
desc = 'rerun exp of consular army from Rome thru W Etruria thru Pisa into the Apennines against the Ligurians (route 1 of 3)'
f = 'rome0238_2 & 3'
open('exports/transients_rows_rome0236.tsv', 'w', newline='').write('\t'.join(map(str, [6149, '', f, -236.7, -236.5, desc, '130/12', 362, 430, '130/6', 83, 115, '130/6', 84, 116])) + '\r\n')
open('exports/actions_rows_rome0236.tsv', 'w', newline='').write('\t'.join(map(str, [13111, '', -236.7, f, desc, -236.5, '130/12', '130/6'])) + '\r\n')
