r"""Audit the Atintania -255.5 carve drafts: stage a mirror (draft 130/018 + canonical neighbours) and compare owners before/after XS."""
import sys, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from shapely.ops import unary_union
ST = os.path.join(os.environ.get('CLAUDE_JOB_DIR', os.environ.get('TEMP', '.')), 'tmp', 'atin_stage'); shutil.rmtree(ST, ignore_errors=True)
TL = (('130', '012'), ('130', '018'), ('125', '015'), ('125', '020'), ('130', '024'), ('125', '025'))
M = 'C:/My stuff/mapper'
for la, lo in TL:
    for d in ('polareas', 'pols', 'coasts', 'niw'): os.makedirs('%s/%s/%s' % (ST, d, la), exist_ok=True)
    draft = (la, lo) == ('130', '018')
    pa = MP + '/exports/PAR018_130_atin255_draft.ASC' if draft else M + '/polareas/%s/PAR%s.ASC' % (la, lo)
    po = MP + '/exports/POL018_130_atin255_draft.PRN' if draft else M + '/pols/%s/POL%s.PRN' % (la, lo)
    shutil.copy(pa, '%s/polareas/%s/PAR%s.ASC' % (ST, la, lo)); shutil.copy(po, '%s/pols/%s/POL%s.PRN' % (ST, la, lo))
    for f in os.listdir(M + '/coasts/%s' % la):
        if f.upper().startswith('CST%s' % lo):
            src = MP + '/exports/CST018_130_atin255_draft.PRN' if draft and f.upper() == 'CST018.PRN' else M + '/coasts/%s/%s' % (la, f)
            shutil.copy(src, '%s/coasts/%s/%s' % (ST, la, f))
def polys(dd, year):
    X.DATA_DIR = dd; out = []
    for la, lo in TL:
        T = X.load_tile(la, lo)
        for e in T['par_entries']:
            if e['areaType'] not in (1, 2) or e['dotPoint'] or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], year)
            if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']) or dr['name'] == 'UNKNOWN': continue
            try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            except Exception as ex: print('ring fail', la, lo, e['entryIndex'], ex); continue
            if g is None: continue
            out.append((dr['name'], g.buffer(0), g.is_valid, (la, lo, e['entryIndex'])))
    return out
km = lambda g: g.area * 9300
res = {}
NM = ('Illyrian Kingdom', 'Kingdom of Macedonia', 'Kingdom of Epirus', 'Epirus')
for y in (-255.7, -255.4, -240.0, -230.0):
    for nm, dd in (('canon', M), ('draft', ST)): res[(y, nm)] = polys(dd, y)
    for nm in ('canon', 'draft'):
        L = res[(y, nm)]; inv = [k for n, g, v, k in L if not v]
        print(y, nm, 'entries', len(L), 'invalid', inv, '| ' + ', '.join('%s %.0f' % (n, km(unary_union([g for m, g, v, k in L if m == n]))) for n in NM if any(m == n for m, g, v, k in L)))
    L = res[(y, 'draft')]; C = res[(y, 'canon')]
    ov = lambda L: sorted(round(L[i][1].intersection(L[j][1]).area * 9300) for i in range(len(L)) for j in range(i + 1, len(L)) if L[i][1].intersects(L[j][1]) and L[i][1].intersection(L[j][1]).area * 9300 > 5)
    print('   overlaps >5 km2 canon', len(ov(C)), 'draft', len(ov(L)), '| draft list tail', ov(L)[-4:])
    uc = unary_union([g for n, g, v, k in C]); ud = unary_union([g for n, g, v, k in L])
    print('   union canon %.0f draft %.0f | canon-draft %.1f km2, draft-canon %.1f km2' % (km(uc), km(ud), km(uc.difference(ud)), km(ud.difference(uc))))
y = -255.4
def pairs(L): return {(L[i][3], L[j][3]): (L[i][0], L[j][0], round(L[i][1].intersection(L[j][1]).area * 9300)) for i in range(len(L)) for j in range(i + 1, len(L)) if L[i][1].intersects(L[j][1]) and L[i][1].intersection(L[j][1]).area * 9300 > 5}
pc, pd = pairs(res[(y, 'canon')]), pairs(res[(y, 'draft')])
print('NEW or CHANGED overlaps:'); [print('  ', k, pd[k], 'canon', pc.get(k)) for k in pd if k not in pc or pc[k][2] != pd[k][2]]
print('GONE overlaps:'); [print('  ', k, pc[k]) for k in pc if k not in pd]
