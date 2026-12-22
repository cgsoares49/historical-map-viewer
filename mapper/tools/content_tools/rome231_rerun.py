# -231 consuls (K13175): two reruns by adding date ranges to EXISTING entries (no new shapes, no POL change).
#   Matho -> Sardinia: copy of the -233 rerun   fleet -231.7..-231.3 : PAR 130/012 #863, 130/006 #126, 125/005 #32
#                                               army  -231.6..-231.4 : PAR 125/005 #76
#   Maso  -> Corsica : copy of the -236 rerun   fleet -231.7..-231.3 : PAR 130/012 #863 (shared Ostia leg, ONE range), 130/006 #118, #109
#                                               army  -231.6..-231.4 : PAR 130/006 #124 (Aleria into the interior)
# Colour index is taken from each entry's own latest range of the same name (never guessed).
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from par_pol_range_edit import load, save, locate_par, par_set_ranges
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
CANON = r"C:\My stuff\mapper\polareas"
FLEET = (-231.7, -231.3, 'Roman Republic - Consular naval expedition')
ARMY = (-231.6, -231.4, 'Roman Republic - Consular army')
PLAN = (('130', '012', [(863, FLEET)], 'PAR012_130_rome231_draft.ASC'),
        ('130', '006', [(126, FLEET), (118, FLEET), (109, FLEET), (124, ARMY)], 'PAR006_130_rome231_draft.ASC'),
        ('125', '005', [(32, FLEET), (76, ARMY)], 'PAR005_125_rome231_draft.ASC'))
for la, tile, edits, out in PLAN:
    lines = load(r"%s\%s\PAR%s.ASC" % (CANON, la, tile))
    P = locate_par(lines)
    for e, (s, en, name) in edits:
        old = [r[:4] for r in P[e]['ranges']]
        assert not any(r[0] < en and s < r[1] for r in old), (la, tile, e, old)
        same = [r for r in old if r[2] == name]
        assert same, ('no earlier range of this name to take the colour from', la, tile, e)
        col = max(same, key=lambda r: r[0])[3]
        lines = par_set_ranges(lines, e, sorted(old + [(s, en, name, col)]))
        P = locate_par(lines)
        print('%s/%s #%d + (%.1f,%.1f,%s,%s)' % (la, tile, e, s, en, name, col))
    save(EXP + "\\" + out, lines)

D = '12/22/2026'
T0, A0 = 6192, 13174                          # live counters 2026-12-22: transients next A 6192, actions next A 13174
SF = 'revolt0238_1a&b & rome0235_2 & carthage0537'   # Ostia>Caralis fleet pieces (same digin names as the -233 rerun)
CF = 'revolt0238_1a&b & rome0259_3'                  # Ostia>Aleria fleet pieces (same as the -236 reruns)
rows = [  # (digin, start, end, description, [(tile, POL, PAR), ...])
    (SF, FLEET[0], FLEET[1], "rerun naval exp of consul (M'. Pomponius Matho) from (guess) Ostia to Caralis", [('130/12', 865, 863), ('130/6', 93, 126), ('125/5', 11, 32)]),
    ('rome0235_3', ARMY[0], ARMY[1], 'rerun exp of consular army (Matho) from Caralis into the native interior of Sardinia (guess)', [('125/5', 52, 76)]),
    (CF, FLEET[0], FLEET[1], 'rerun naval exp of consul (C. Papirius Maso) from (guess) Ostia via Olbia to Aleria', [('130/6', 85, 118), ('130/12', 865, 863), ('130/6', 74, 109)]),
    ('rome0236_1', ARMY[0], ARMY[1], 'rerun exp of consular army (Maso) from Aleria into the native interior of Corsica (guess toward Corte)', [('130/6', 91, 124)]),
]
with open(EXP + r'\transients_rows_rome231.tsv', 'w', newline='') as f:
    for i, (dg, s, en, ds, tl) in enumerate(rows):
        cells = [T0 + i, D, dg, s, en, ds] + [x for t in tl for x in t]
        f.write('\t'.join(map(str, cells)) + '\r\n')
with open(EXP + r'\actions_rows_rome231.tsv', 'w', newline='') as f:
    for i, (dg, s, en, ds, tl) in enumerate(rows):
        tiles = sorted({t[0] for t in tl}, key=lambda x: tuple(map(int, x.split('/'))), reverse=False)
        tiles = [t for t in dict.fromkeys(t[0] for t in tl)]             # keep first-use order, one per tile
        cells = [A0 + i, D, s, dg, ds, en] + tiles
        f.write('\t'.join(map(str, cells)) + '\r\n')
print('transients A %d-%d, actions A %d-%d' % (T0, T0 + 3, A0, A0 + 3))
