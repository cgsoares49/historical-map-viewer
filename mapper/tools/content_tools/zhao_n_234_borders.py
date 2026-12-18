import sys, os, openpyxl, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
EXP = MP + '/exports'; XS = -234.5; TODAY = '12/18/2026'; A0 = 6272
POLS = {'125/110': X.parse_cst_pol_full(X.read_lines(EXP + '/POL110_125_zhao234_draft.PRN')), '130/108': X.parse_cst_pol_full(X.read_lines(EXP + '/POL108_130_zhao234_draft.PRN')),
        '130/102': X.parse_cst_pol_full(X.read_lines(EXP + '/POL102_130_zhao234_draft.PRN'))}
rows = list(openpyxl.load_workbook(os.environ['TEMP'] + '/ai.xlsx', read_only=True, data_only=True)['borders'].iter_rows(values_only=True))
frows = list(openpyxl.load_workbook(os.environ['TEMP'] + '/ai.xlsx', read_only=True, data_only=False)['borders'].iter_rows(values_only=True))
assert rows[0][0] == 6271, rows[0][0]
g5 = lambda v: ('%.5f' % v).rstrip('0').rstrip('.')
def geo(t, p):
    pts = POLS[t][p]['points']; return [len(pts), g5(pts[0][0]), g5(pts[0][1]), g5(pts[-1][0]), g5(pts[-1][1])]
def win(t, p):
    w = [(a, b) for a, b in POLS[t][p]['dateRanges'] if a > -9000]; assert len(w) <= 2, (t, p, w); out = []
    for a, b in w: out += [g5(a), '' if b == -1.0 else g5(b)]
    return (out + ['', '', '', ''])[:4]
def newrow(A, t, p, desc, notes): return [str(A), TODAY, 'POLBND', t, str(p)] + [str(x) for x in geo(t, p)] + win(t, p) + [desc, notes]
new = [newrow(6272, '125/110', 663, 'exp qin_zhao 9', 'split from #554'), newrow(6273, '125/110', 664, '(NE ordos NW 110)', 'split from #27'),
       newrow(6274, '125/110', 665, 'exp qin_zhao 12', 'Claude estimate per Histodome'), newrow(6275, '125/110', 666, 'exp qin W 2', 'Claude estimate per Histodome'),
       newrow(6276, '130/108', 30, 'exp qin N 1', 'Claude estimate per Histodome'), newrow(6277, '130/108', 31, 'exp qin N 2', 'Claude estimate per Histodome'),
       newrow(6278, '130/108', 32, 'exp qin_zhao 13', 'Claude estimate per Histodome'), newrow(6279, '130/108', 33, 'exp zhao N 3', 'Claude estimate per Histodome')]
def cell(v):
    if v is None: return ''
    if isinstance(v, datetime.datetime): return v.strftime('%Y-%m-%d')
    if isinstance(v, float): return g5(v)
    return str(v)
NOTE = {('125/110', 27): "#27 => 27, 664", ('125/110', 554): "#554 => 554, 663"}
parents = []
for t, p in (('125/110', 27), ('125/110', 554), ('130/108', 15), ('130/108', 23), ('130/108', 27), ('130/108', 28), ('130/108', 29), ('130/102', 4), ('130/102', 5)):
    i = [k for k, x in enumerate(rows) if x[3] == t and x[2] == 'POLBND' and x[4] == p][0]; r = list(rows[i]); fr = frows[i]
    assert not any(isinstance(x, str) and str(x).startswith('=') for x in fr), ('formula', t, p)
    r += [None] * (40 - len(r)); g = geo(t, p); r[5] = g[0]; r[6], r[7], r[8], r[9] = [float(x) for x in g[1:]]
    w = win(t, p)
    for k in range(4): r[10 + k] = float(w[k]) if w[k] != '' else None
    if (t, p) in NOTE:
        j = 18
        while r[j] is not None: j += 1
        r[j] = "split 12/18/26 for Qin's gains from Zhao: " + NOTE[(t, p)]; print('%s #%d note in column index %d' % (t, p, j))
    parents.append([cell(x) for x in r]); print('sheet row of %s #%d: %d (A %s) -> ranges %s' % (t, p, i + 1, cell(r[0]), w))
open(EXP + '/borders_sheet_edits_zhao234_new.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in new) + '\r\n').encode())
open(EXP + '/borders_sheet_edits_zhao234_parents.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in parents) + '\r\n').encode())
for x in new: print('\t'.join(x))

# ---- digin backups of the new border lines (never written to canonical; user copies to 'digin files')
DIG = {('125/110', 665): 'exp qin_zhao 12', ('125/110', 666): 'exp qin W 2', ('130/108', 30): 'exp qin N 1', ('130/108', 31): 'exp qin N 2', ('130/108', 32): 'exp qin_zhao 13', ('130/108', 33): 'exp zhao N 3'}
for (t, p), nm in DIG.items():
    pts = POLS[t][p]['points']
    open(EXP + '/%s.txt' % nm, 'w', newline='\n').write('%d\n' % len(pts) + ''.join('%.4f , %.4f\n' % (a, b) for a, b in pts))
    print('digin', nm, len(pts))
K = ("(-234) Qin attacks Zhao and takes Yanmen and Yunzhong, so Zhao's northern block is no longer Zhao: Qin gains a band along about 40-41N from about 110.3E to 113.5E, "
     "Zhao keeps only a strip along its eastern edge, and the rest of the old northern block and the western tail are left without an owner (Histodome 234 BC, 13th year of King Zheng of Qin, "
     "legend: 'Qin attacks Zhao and takes Yanmen and Yunzhong'). Histodome's older series put this line in 233 BC together with Qin's capture of Pingyang and Wucheng (and Yi'an); its newer series moves it to 234. "
     "Neither series colours Zhao north of the band, so that land is left unowned. Borders freehand per Histodome (Claude estimate).")
open(EXP + '/k_cell_zhao_234.txt', 'w', encoding='utf-8', newline='').write(K)
row = ['13158', TODAY, '-234.5', '', "Qin makes gains from Zhao; Zhao's northern block (Yanmen, Yunzhong) loses its owner", '', '125/110', '130/108', '130/102', '125/105', K]
open(EXP + '/actions_row_zhao234.tsv', 'wb').write(('\t'.join(row) + '\r\n').encode('utf-8'))
print('action row written; K length', len(K))
