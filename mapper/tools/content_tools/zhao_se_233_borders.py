import sys, os, openpyxl, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
EXP = MP + '/exports'; TODAY = '12/18/2026'; A0 = 6280
OLD = {'125/115': X.parse_cst_pol_full(X.read_lines(r'C:\My stuff\mapper\pols\125\POL115.PRN')), '125/110': X.parse_cst_pol_full(X.read_lines(r'C:\My stuff\mapper\pols\125\POL110.PRN'))}
POLS = {'125/115': X.parse_cst_pol_full(X.read_lines(EXP + '/POL115_125_zhao233_draft.PRN')), '125/110': X.parse_cst_pol_full(X.read_lines(EXP + '/POL110_125_zhao233_draft.PRN'))}
rows = list(openpyxl.load_workbook(os.environ['TEMP'] + '/ai2.xlsx', read_only=True, data_only=True)['borders'].iter_rows(values_only=True))
frows = list(openpyxl.load_workbook(os.environ['TEMP'] + '/ai2.xlsx', read_only=True, data_only=False)['borders'].iter_rows(values_only=True))
assert rows[0][0] == A0 - 1, rows[0][0]
g5 = lambda v: ('%.5f' % v).rstrip('0').rstrip('.')
def geo(t, p): pts = POLS[t][p]['points']; return [len(pts), g5(pts[0][0]), g5(pts[0][1]), g5(pts[-1][0]), g5(pts[-1][1])]
def win(t, p):
    w = [(a, b) for a, b in POLS[t][p]['dateRanges'] if a > -9000]; assert len(w) <= 2, (t, p, w); out = []
    for a, b in w: out += [g5(a), '' if b == -1.0 else g5(b)]
    return (out + ['', '', '', ''])[:4]
def newrow(A, t, p, desc, notes): return [str(A), TODAY, 'POLBND', t, str(p)] + [str(x) for x in geo(t, p)] + win(t, p) + [desc, notes]
def cell(v):
    if v is None: return ''
    if isinstance(v, datetime.datetime): return v.strftime('%Y-%m-%d')
    if isinstance(v, float): return g5(v)
    return str(v)
SPLITS = {('125/115', 527): 388, ('125/115', 528): 436, ('125/115', 529): 436, ('125/115', 530): 369, ('125/115', 531): 481, ('125/115', 532): 479, ('125/115', 533): 444, ('125/115', 534): 444, ('125/115', 535): 438}
CUTS = [(t, p) for t in ('125/115', '125/110') for p in sorted(POLS[t]) if p not in OLD[t] and (t, p) not in SPLITS]
DIG = {c: 'exp qin_zhao %d' % (14 + i) for i, c in enumerate(CUTS)}
def sheetrow(t, p):
    i = [k for k, x in enumerate(rows) if x[3] == t and x[2] == 'POLBND' and x[4] == p]; assert len(i) == 1, (t, p, i); return i[0]
new = []; A = A0
for t, p in sorted(SPLITS):
    src = SPLITS[(t, p)]; r0 = rows[sheetrow(t, src)]
    new.append(newrow(A, t, p, cell(r0[14]), 'split from #%d' % src)); A += 1
for t, p in CUTS: new.append(newrow(A, t, p, DIG[(t, p)], 'Claude estimate per Histodome')); A += 1
parents = []; seen = {}
for (t, p), src in SPLITS.items(): seen.setdefault((t, src), []).append(p)
ENDS = [('125/115', x) for x in (276, 324, 328, 367, 437, 460, 493)]
for t, p in sorted(set(list(seen) + ENDS)):
    i = sheetrow(t, p); r = list(rows[i]); assert not any(isinstance(x, str) and x.startswith('=') for x in frows[i]), ('formula', t, p)
    r += [None] * (40 - len(r)); g = geo(t, p); r[5] = g[0]; r[6], r[7], r[8], r[9] = [float(x) for x in g[1:]]
    w = win(t, p)
    for k in range(4): r[10 + k] = float(w[k]) if w[k] != '' else None
    if (t, p) in seen:
        j = 18
        while r[j] is not None: j += 1
        r[j] = "split 12/18/26 for Qin's gains from Zhao: #%d => %d, %s" % (p, p, ', '.join(str(x) for x in sorted(seen[(t, p)]))); print('%s #%d note col %d' % (t, p, j))
    parents.append([cell(x) for x in r]); print('sheet row %d of %s #%d (A %s) ranges %s' % (i + 1, t, p, cell(r[0]), w))
open(EXP + '/borders_sheet_edits_zhao233_new.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in new) + '\r\n').encode())
open(EXP + '/borders_sheet_edits_zhao233_parents.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in parents) + '\r\n').encode())
for x in new: print('\t'.join(x))
for (t, p), nm in DIG.items():
    pts = POLS[t][p]['points']; open(EXP + '/%s.txt' % nm, 'w', newline='\n').write('%d\n' % len(pts) + ''.join('%.4f , %.4f\n' % (a, b) for a, b in pts)); print('digin', nm, t, p, len(pts))
K = ("(-233) Qin takes Pingyang and Wucheng from Zhao (Histodome 233 BC, 14th year of King Zheng of Qin, legend 秦取平阳、武城, 'Qin takes Pingyang and Wucheng', following 秦国桓龁攻赵, 'Qin's Huan Yi attacks Zhao'). "
     "Zhao's southeastern lobe around Handan and Wucheng, about 36.0-37.7N and 114.7-116.5E, goes to Qin, together with a small patch near Yi'an (about 38.0-38.5N, 114.85-115.5E) that the new series shows lost "
     "(the older Histodome series names 平阳、武城、宜安, Pingyang, Wucheng and Yi'an, in the same legend, but shows only a sliver of the southeast change, 233 BC). Borders freehand per Histodome (Claude estimate).")
open(EXP + '/k_cell_zhao_233.txt', 'w', encoding='utf-8', newline='').write(K)
row = ['13159', TODAY, '-233.5', '', "Qin makes gains from Zhao (Pingyang, Wucheng and the Yi'an patch)", '', '125/115', '125/110', '', '', K]
open(EXP + '/actions_row_zhao233.tsv', 'wb').write(('\t'.join(row) + '\r\n').encode('utf-8')); print('action row; K', len(K))
