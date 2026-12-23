r"""Atintania -255.5 carve: final drafts into the MAIN exports folder (borders-sheet TSVs, digin file).  Reads the drafts from atintania255.py --write.  Never writes C:\My stuff\mapper."""
import sys, os, shutil, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
WT = MP + '/exports'; OUT = r'C:\My stuff\ClaudeTest\mapper\exports'; M = r'C:\My stuff\mapper'; TODAY = '12/23/2026'; XS = -255.5; A0 = 6305
for f in ('PAR018_130_atin255_draft.ASC', 'POL018_130_atin255_draft.PRN', 'CST018_130_atin255_draft.PRN'): shutil.copy(WT + '/' + f, OUT + '/' + f)
rows = [l.rstrip('\n').split('\t') for l in open(os.environ['CLAUDE_JOB_DIR'] + r'\tmp\borders_dump_atin.tsv', encoding='utf-8')]
assert rows[0][0] == '6304' and rows[0][3] == 'Tile'
g5 = lambda v: ('%.5f' % float(v)).rstrip('0').rstrip('.')
OLD = X.parse_cst_pol_full(X.read_lines(r'C:\My stuff\ClaudeTest\mapper\exports\backup_atin255_20261223_122506\C__My_stuff_mapper_pols_130_POL018.PRN')); POLS = X.parse_cst_pol_full(X.read_lines(OUT + r'\POL018_130_atin255_draft.PRN'))  # OLD = pre-apply backup; POLS = X.parse_cst_pol_full(X.read_lines(OUT + r'\POL018_130_atin255_draft.PRN'))
T = '130/018'; SPLIT = {373: 156}; CUT = 374
assert sorted(set(POLS) - set(OLD)) == [373, 374], sorted(set(POLS) - set(OLD))
def geo(p): pts = POLS[p]['points']; return [len(pts), g5(pts[0][0]), g5(pts[0][1]), g5(pts[-1][0]), g5(pts[-1][1])]
def win(p):
    w = [(a, b) for a, b in POLS[p]['dateRanges'] if a > -9000]; assert len(w) <= 2, (p, w); out = []
    for a, b in w: out += [g5(a), '' if b == -1.0 else g5(b)]
    return (out + ['', '', '', ''])[:4]
def sheetrow(p):
    i = [k for k, x in enumerate(rows) if x[3] == T and x[2] == 'POLBND' and x[4].replace('.0', '') == str(p)]; assert len(i) == 1, (p, i); return i[0]
def newrow(A, p, desc, notes): return [str(A), TODAY, 'POLBND', T, str(p)] + [str(x) for x in geo(p)] + win(p) + [desc, notes]
new = []; A = A0
for p, s in SPLIT.items(): new.append(newrow(A, p, rows[sheetrow(s)][14], 'split from #%d' % s)); A += 1
new.append(newrow(A, CUT, 'exp epirus_macedon 1', 'Claude estimate per Wikipedia Atintanians map (Ceka)')); A += 1
def cell(x):
    x = '' if x is None else str(x)
    try: return g5(float(x))
    except ValueError: return x
def bounds(p): return POLS[p]['points']
parents = []
for p in (156,):
    i = sheetrow(p); r = rows[i][:] + [''] * (40 - len(rows[i])); g = geo(p); w = win(p)
    r[5] = str(g[0]); r[6], r[7], r[8], r[9] = g[1:]; r[10], r[11], r[12], r[13] = w
    try: r[1] = (datetime.datetime(1899, 12, 30) + datetime.timedelta(days=float(r[1]))).strftime('%Y-%m-%d')
    except ValueError: pass
    j = 18
    while r[j] != '': j += 1
    sp = POLS[373]['points'][0]; no = len(OLD[p]['points'])
    r[j] = "split 12/23/26 for Atintania carve (-255.5): #%d => %d, 373 / %s %s / %d > %d & %d" % (p, p, g5(sp[0]), g5(sp[1]), no, g[0], geo(373)[0]); print('#%d note col %d' % (p, j + 1))
    print('live sheet row %d: #%d (A %s) verts %s window %s' % (i + 1, p, r[0], g[0], w))
    parents.append([x if k in (1, 2, 3, 14, 15) or k >= 16 else cell(x) for k, x in enumerate(r)])
open(OUT + r'\borders_sheet_edits_atin255_new.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in new) + '\r\n').encode())
open(OUT + r'\borders_sheet_edits_atin255_parents.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in parents) + '\r\n').encode())
pts = POLS[CUT]['points']; open(OUT + r'\exp epirus_macedon 1.txt', 'w', newline='\n').write('%d\n' % len(pts) + ''.join('%.4f , %.4f\n' % (a, b) for a, b in pts))
print('new rows:'); [print('\t'.join(x)) for x in new]; print('parent row:'); [print('\t'.join(x)) for x in parents]; print('digin points', len(pts))
last = max(i for i, r in enumerate(rows) if len(r) > 3 and r[3] == T); print('insert new rows after sheet row', last + 1)
