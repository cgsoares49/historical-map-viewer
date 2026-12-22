r"""Hann -231.3 (Qin gains from Hann, Nanyang cession): final drafts into the MAIN exports folder.
Reads the carve drafts (worktree exports, from hann_231.py --write), writes NIW110 draft, digin file, borders-sheet TSVs, actions TSV, K texts.  Never writes C:\My stuff\mapper."""
import sys, os, shutil, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
WT = MP + '/exports'; OUT = r'C:\My stuff\ClaudeTest\mapper\exports'; M = r'C:\My stuff\mapper'; TODAY = '12/22/2026'; XS = -231.3; A0 = 6302
for f in ('PAR110_120_hann231_draft.ASC', 'POL110_120_hann231_draft.PRN'): shutil.copy(WT + '/' + f, OUT + '/' + f)
# ---- NIW110: island entry 34 (Hann -301.5..-1.0) splits at XS -> Qin
raw = open(M + r'\niw\120\NIW110.ASC', 'rb').read(); assert raw.endswith(b'\r\n\x1a'); L = raw[:-1].decode('latin-1').split('\r\n')
assert L[1267].strip() == '34' and L[1268].strip() == '17' and L[1311].replace(' ', '') == '-301.5,-1.0' and L[1312] == 'Hann' and L[1313].strip() == '0', (L[1267:1269], L[1311:1314])
L[1268] = '18'; L[1311:1314] = ['-301.5   ,   %.1f' % XS, 'Hann', '0', '%.1f   ,   -1.0' % XS, 'Qin', '0']
open(OUT + r'\NIW110_120_hann231_draft.ASC', 'wb').write('\r\n'.join(L).encode('latin-1') + b'\x1a')
# ---- borders sheet (live dump)
rows = [l.rstrip('\n').split('\t') for l in open(os.environ['CLAUDE_JOB_DIR'] + r'\tmp\borders_dump.tsv', encoding='utf-8')]
assert rows[0][0] == '6301' and rows[0][3] == 'Tile'
g5 = lambda v: ('%.5f' % float(v)).rstrip('0').rstrip('.')
OLD = X.parse_cst_pol_full(X.read_lines(M + r'\pols\120\POL110.PRN')); POLS = X.parse_cst_pol_full(X.read_lines(OUT + r'\POL110_120_hann231_draft.PRN'))
T = '120/110'
def geo(p): pts = POLS[p]['points']; return [len(pts), g5(pts[0][0]), g5(pts[0][1]), g5(pts[-1][0]), g5(pts[-1][1])]
def win(p):
    w = [(a, b) for a, b in POLS[p]['dateRanges'] if a > -9000]; assert len(w) <= 2; out = []
    for a, b in w: out += [g5(a), '' if b == -1.0 else g5(b)]
    return (out + ['', '', '', ''])[:4]
def sheetrow(p):
    i = [k for k, x in enumerate(rows) if x[3] == T and x[2] == 'POLBND' and x[4].replace('.0', '') == str(p)]; assert len(i) == 1, (p, i); return i[0]
def newrow(A, p, desc, notes): return [str(A), TODAY, 'POLBND', T, str(p)] + [str(x) for x in geo(p)] + win(p) + [desc, notes]
SPLITS = {791: 535, 792: 570}; CUT = 793; assert sorted(set(POLS) - set(OLD)) == [791, 792, 793]
new = []; A = A0
for p in sorted(SPLITS): new.append(newrow(A, p, rows[sheetrow(SPLITS[p])][14], 'split from #%d' % SPLITS[p])); A += 1
new.append(newrow(A, CUT, 'exp qin_hann 9', 'Claude estimate per Histodome')); A += 1
def cell(x):
    x = '' if x is None else str(x)
    try: v = float(x); return g5(v)
    except ValueError: return x
parents = []; seen = {}
for p, s in SPLITS.items(): seen.setdefault(s, []).append(p)
for p in sorted(set(list(seen) + [671, 673])):
    i = sheetrow(p); r = rows[i][:] + [''] * (40 - len(rows[i])); g = geo(p); w = win(p)
    r[5] = str(g[0]); r[6], r[7], r[8], r[9] = g[1:]; r[10], r[11], r[12], r[13] = w
    try: r[1] = (datetime.datetime(1899, 12, 30) + datetime.timedelta(days=float(r[1]))).strftime('%Y-%m-%d')
    except ValueError: pass
    if p in seen:
        j = 18
        while r[j] != '': j += 1
        r[j] = "split 12/22/26 for Qin's gains from Hann: #%d => %d, %s" % (p, p, ', '.join(str(x) for x in sorted(seen[p]))); print('#%d note col %d' % (p, j + 1))
    print('live sheet row %d: #%d (A %s) verts %s window %s' % (i + 1, p, r[0], g[0], w))
    parents.append([x if k in (1, 2, 3, 14, 15) or k >= 16 else cell(x) for k, x in enumerate(r)])
open(OUT + r'\borders_sheet_edits_hann231_new.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in new) + '\r\n').encode())
open(OUT + r'\borders_sheet_edits_hann231_parents.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in parents) + '\r\n').encode())
pts = POLS[CUT]['points']; open(OUT + r'\exp qin_hann 9.txt', 'w', newline='\n').write('%d\n' % len(pts) + ''.join('%.4f , %.4f\n' % (a, b) for a, b in pts))
# ---- K cells + actions rows (live sheet rows 13184 = Zhao K, 13185 = Hann K; A = sheet row - 1)
KZ = ("(-231) Zhao's incursion pulls back (Histodome 232 and 231 BC). The 232 BC legend reads 番吾之战, 'Battle of Fanwu', 赵国李牧击败秦军, 'Zhao's Li Mu defeats the Qin army', and 赵攻燕，取上谷, 'Zhao attacks Yan and takes Shanggu'; "
      "in the 231 BC frame the Zhao-Qin border is back on its earlier line near Taiyuan. Depicted by the -232 Zhao army transients, which end -231.5; no further change.")
KH = ("(-231) Qin makes gains from Hann (Histodome 231 BC, 16th year of King Zheng of Qin, legend 韩献南阳地, 'Hann cedes the land of Nanyang'). "
      "Hann's south and southwest, about 6,600 km2 below Yangzhai, goes to Qin as the newer Histodome series shows; Hann keeps its northern core around Xinzheng. "
      "Borders freehand per Histodome (Claude estimate); the date -231.3 is an estimate (autumn).")
open(OUT + r'\k_cells_qin_231.txt', 'w', encoding='utf-8', newline='').write('K13184 (Zhao):\n' + KZ + '\n\nK13185 (Hann):\n' + KH + '\n')
act = [[''] * 10 + [KZ], ['13184', TODAY, '%.1f' % XS, '', "Qin makes gains from Hann (Nanyang cession)", '', T, '', '', '', KH]]
open(OUT + r'\actions_rows_hann231.tsv', 'wb').write(('\r\n'.join('\t'.join(x) for x in act) + '\r\n').encode('utf-8'))
print('new rows:'); [print('\t'.join(x)) for x in new]; print('digin points', len(pts))
