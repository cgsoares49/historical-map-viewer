r"""Cleanup of the -234.5 Zhao N joint in 130/108 (canonical -> drafts, never writes C:\My stuff\mapper):
 1. Qin coast POL30 overshoots the Qin|Zhao|none junction (113.2906,40.8653) and POL31 doubles back -> truncate POL30 at the junction, kill POL31, drop its ref from Qin #35.
 2. Zhao N cap POL33 ended at (114, 41.0258); 130/114's Zhao north edge (POL52) starts at (114, 41.7931) -> taper the cap so it ends there."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding='utf-8')
import stage_edits as S
M = "C:/My stuff/mapper"; EXP = MP + "/exports"
T = S.Tile(M + "/polareas/130/PAR108.ASC", M + "/pols/130/POL108.PRN")
J = (113.2906, 40.8653); E0 = (114.0, 41.0258); E1 = (114.0, 41.7931)
blocks, _ = S.parse_pol(T.pol); B = {b['index']: b for b in blocks}
def pts(i): b = B[i]; return [S.pt_of(l) for l in T.pol[b['pts_start']:b['end']]]
p30, p31, p33 = pts(30), pts(31), pts(33)
assert p30[-2] == (113.3523, 40.9285) and p30[-1] == (113.3543, 40.9289) and p31 == [(113.3543, 40.9289), J] and p33[0] == J and p33[-1] == E0
new30 = p30[:-2] + [J]
dy = E1[1] - E0[1]; new33 = [J] + [(x, round(y + dy*(x - J[0])/(E1[0] - J[0]), 4)) for x, y in p33[1:-1]] + [E1]
def put(T, i, newpts, kill=False):
    blocks, _ = S.parse_pol(T.pol); b = next(x for x in blocks if x['index'] == i)
    T.pol[b['pts_start']-1] = ' %d ' % len(newpts); T.pol[b['pts_start']:b['end']] = ['%.4f , %.4f' % p for p in newpts]
    if kill:
        blocks, _ = S.parse_pol(T.pol); b = next(x for x in blocks if x['index'] == i); k = b['nr_line']+1+len(b['ranges'])-1
        a_, b_ = [float(v) for v in T.pol[k].split(',')]; assert (a_, b_) == (-234.5, -1.0); T.pol[k] = ' -234.5  ,    -234.5'
put(T, 33, new33); put(T, 30, new30); put(T, 31, p31, kill=True)
ents, _ = S.parse_par(T.par); e = next(x for x in ents if x['index'] == 35); old = [(a, f) for a, f, k in S.par_refs(T.par, e)]
assert old == [(1030, 0), (1031, 0), (1032, 0), (1015, 1)], old
T.par_set_refs(35, [(1030, 0), (1032, 0), (1015, 1)])
T.finish()
open(EXP + '/PAR108_130_zhao234fix_draft.ASC', 'wb').write('\r\n'.join(T.par).encode('latin-1')); open(EXP + '/POL108_130_zhao234fix_draft.PRN', 'wb').write('\r\n'.join(T.pol).encode('latin-1'))
for nm, pp in (('exp qin N 1', new30), ('exp zhao N 3', new33)): open(EXP + '/%s.txt' % nm, 'w', newline='\n').write('%d\n' % len(pp) + ''.join('%.4f , %.4f\n' % p for p in pp))
print('log', *T.log, sep='\n  '); print('new33', new33)
