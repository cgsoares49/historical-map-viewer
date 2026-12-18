r"""-233.5: Zhao's SE lobe (Handan/Wucheng area plus the Yi'an patch) goes to Qin per Histodome (new series 234 -> 233).
Tiles 125/110 and 125/115 are carved; drafts -> exports/*_zhao233_draft.*  (never writes C:\My stuff\mapper).  Run with --write."""
import sys, os, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding='utf-8')
import stage_edits as S, export_polity_polygons as X
from par_pol_range_edit import _fmt_pol_range
from zq_se_shapes import shapes
from shapely.geometry import box, Polygon, LineString, MultiLineString, Point
from shapely.ops import unary_union, polygonize, linemerge
M = "C:/My stuff/mapper"; EXP = MP + "/exports"; XS = -233.5; MINLOBE = 40.0
X.DATA_DIR = M
LOBE = shapes()[0].buffer(1e-6).buffer(-1e-6)
R4 = lambda p: (round(p[0], 4), round(p[1], 4))
TILES = {('125', '110'): (460, 390), ('125', '115'): (332, 369, 373, 379, 385)}
def paths(la, lo): return (M + "/polareas/%s/PAR%s.ASC" % (la, lo), M + "/pols/%s/POL%s.PRN" % (la, lo))
def block_pts(T):
    blocks, _ = S.parse_pol(T.pol); return {b['index']: [S.pt_of(l) for l in T.pol[b['pts_start']:b['end']]] for b in blocks}
def parent_items(T, en):
    ents, _ = S.parse_par(T.par); e = next(x for x in ents if x['index'] == en); B = block_pts(T); items = []
    for a, f, k in S.par_refs(T.par, e):
        if f in (0, 1) and a >= 1000: pts = B[a-1000]; items.append(('chain', a-1000, pts if f == 0 else pts[::-1], f))
        elif f in (0, 1): raise SystemExit('coast ref %d not handled' % a)
        else: items.append(('lit', None, [(float(a), float(f))], 0))
    return items
def ring_edges(items):
    """closed boundary of a parent: vertices V and an edge label list L [(kind, id, fwd)] ('imp' = straight implicit edge)"""
    V, L = [], []
    for kind, pid, pts, f in items:
        pts = [tuple(p) for p in pts]
        if not V: V.append(pts[0])
        elif V[-1] != pts[0]: V.append(pts[0]); L.append(('imp', None, 0))
        for a in pts[1:]: V.append(a); L.append((kind, pid, 1 if f == 0 else -1) if kind == 'chain' else ('imp', None, 0))
    if V[-1] != V[0]: V.append(V[0]); L.append(('imp', None, 0))
    return V, L
def build_parent(T, en):
    items = parent_items(T, en); V, L = ring_edges(items); return items, V, L, Polygon(V).buffer(0)
def classes(P):
    """Qin = P & LOBE, Zhao = rest; faces under 20 km2 are folded into the neighbour class (no unfilled gaps)"""
    q_ = P.intersection(LOBE); z_ = P.difference(LOBE); parts = {'Qin': [], 'Zhao': []}
    for cls, g in (('Qin', q_), ('Zhao', z_)):
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon': parts[cls].append(q)
    small = {c: [q for q in v if q.area*9800 <= 20] for c, v in parts.items()}
    out = []
    for cls, other in (('Qin', 'Zhao'), ('Zhao', 'Qin')):
        keep = [q for q in parts[cls] if q.area*9800 > 20]; extra = small[other]
        g = unary_union(keep + extra).buffer(1e-7).buffer(-1e-7) if extra else unary_union(keep)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area*9800 > 20: out.append((cls, q))
    return out
def snap_ring(q, Vset):
    """round the vertices that are not parent vertices to 4 dp"""
    pts = [tuple(c) for c in q.exterior.coords][:-1]
    out = [c if c in Vset else R4(c) for c in pts]
    out = [c for i, c in enumerate(out) if c != out[i-1]]
    st = []                                                    # remove zero-width spikes (a, b, a)
    for v in out:
        if len(st) >= 2 and st[-2] == v: st.pop()
        elif not st or st[-1] != v: st.append(v)
    while len(st) > 2 and st[0] == st[-2]: st = st[:-2] + st[-1:] if False else st[1:-1]
    return st

def signed(V): return sum(V[i][0]*V[i+1][1]-V[i+1][0]*V[i][1] for i in range(len(V)-1))/2
def on_boundary(P, pt, tol=1e-4): return P.exterior.distance(Point(pt)) < tol
def split_chain_nodes(T, items, nodes):
    """insert nodes lying on POL chains (pol_split); returns the nodes that lie on implicit edges instead"""
    byPol, rest = {}, []
    for n in nodes:
        for kind, pid, pts, f in items:
            if kind != 'chain': continue
            if LineString(pts).distance(Point(n)) < 1e-4:
                if min(math.dist(n, pts[0]), math.dist(n, pts[-1])) < 1e-5: break           # already a junction
                byPol.setdefault(pid, []).append(n); break
        else: rest.append(n)
    for pid, ns in byPol.items(): T.pol_split(pid, ns)
    return rest
def insert_nodes(V, L, nodes):
    V, L = list(V), list(L); 
    for n in nodes:
        for i in range(len(V)-1):
            if L[i][0] == 'imp' and LineString([V[i], V[i+1]]).distance(Point(n)) < 1e-4 and min(math.dist(n, V[i]), math.dist(n, V[i+1])) > 1e-6:
                V.insert(i+1, n); L.insert(i, ('imp', None, 0)); break
    return V, L
def carve_a(T, en):
    """phase A: faces of the parent and all the chain splits their nodes need"""
    items, V, L, P = build_parent(T, en); sgn = signed(V); Vs0 = set(V); faces = []
    for cls, q in classes(P):
        r = snap_ring(q, Vs0)
        if (signed(r + [r[0]]) > 0) != (sgn > 0): r = r[::-1]
        faces.append((cls, r))
    nodes = sorted({v for cls, r in faces for v in r if v not in Vs0 and on_boundary(P, v)})
    rest = split_chain_nodes(T, items, nodes)
    return {'faces': faces, 'rest': rest, 'en': en}
def carve_b(T, info, newPOL, newlines):
    en = info['en']; items, V, L, P = build_parent(T, en); V, L = insert_nodes(V, L, info['rest'])
    edge = {}
    for i in range(len(V)-1):
        kind, pid, fw = L[i]; edge[(V[i], V[i+1])] = (kind, pid, fw); edge[(V[i+1], V[i])] = (kind, pid, -fw)
    B = block_pts(T); out = []
    adj = {}
    for cls, r in info['faces']:
        for i in range(len(r)): adj[(r[i], r[(i+1) % len(r)])] = cls
    for cls, r in info['faces']:
        if cls == 'none': continue
        n = len(r); E = [(r[i], r[(i+1) % n]) for i in range(n)]; labs = [edge.get(e) for e in E]
        pair = [None if lb is not None else frozenset({cls, adj.get((e[1], e[0]), '?')}) for e, lb in zip(E, labs)]
        keys = [(lb[0], lb[1], lb[2]) if lb is not None else ('cut', pr) for lb, pr in zip(labs, pair)]
        st = next((i for i in range(n) if keys[i] != keys[i-1] and not (keys[i][0] == 'imp' and keys[i-1][0] == 'imp')), 0)
        E = E[st:] + E[:st]; keys = keys[st:] + keys[:st]
        runs = []
        for e, key in zip(E, keys):
            if runs and runs[-1]['key'] == key: runs[-1]['edges'].append(e)
            else: runs.append({'key': key, 'edges': [e]})
        refs = []
        for rn in runs:
            key = rn['key']; vs = [rn['edges'][0][0]] + [e[1] for e in rn['edges']]
            if key[0] == 'cut':                                                       # a new cut line
                pts = tuple(vs); rv = tuple(vs[::-1])
                if pts in newPOL: pid, fl = newPOL[pts], 0
                elif rv in newPOL: pid, fl = newPOL[rv], 1
                else:
                    pid = (max(newPOL.values()) if newPOL else max(b['index'] for b in S.parse_pol(T.pol)[0])) + 1; newPOL[pts] = pid; newlines.append((pid, list(pts))); fl = 0
                refs.append((1000+pid, fl))
            elif key[0] == 'chain':
                assert len(rn['edges']) == len(B[key[1]])-1, ('partial chain run', key, len(rn['edges']), len(B[key[1]])-1)
                refs.append((1000+key[1], 0 if key[2] == 1 else 1))
            else:
                for a_, b_, c_ in zip(vs, vs[1:], vs[2:]):
                    if abs((b_[0]-a_[0])*(c_[1]-b_[1])-(b_[1]-a_[1])*(c_[0]-b_[0])) > 1e-9:
                        assert abs(b_[0]-round(b_[0])) < 1e-9 and abs(b_[1]-round(b_[1])) < 1e-9, ('non-integer implicit corner', b_)
                        refs.append({'lit': (round(b_[0]), round(b_[1]))})
        out.append((cls, refs, r))
    return out
TILE_SET = (('125', '110'), ('125', '115'))
def owners_before():
    L = []
    for la, lo in TILE_SET:
        T = X.load_tile(la, lo)
        for e in T['par_entries']:
            if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], XS-0.1)
            if not dr or dr['name'] == 'UNKNOWN' or X.is_transient(e['polyRefs'], T['pol_by_index']): continue
            try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            except Exception: continue
            if g is not None and not g.is_empty: L.append((dr['name'], g.buffer(0), (la, lo, e['entryIndex'])))
    return L
def make_owner(OW, parents_P):
    def before(pt):
        p = Point(pt); hit = [n for n, g, k in OW if g.contains(p)]; return hit[-1] if hit else 'none'
    def after(pt):
        o = before(pt)
        if o == 'Zhao' and LOBE.contains(Point(pt)) and any(P.contains(Point(pt)) for P in parents_P.values()): return 'Qin'
        return o
    return before, after
def side_pairs(pts, owner, d=0.015):
    out = []
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if L < 1e-3: continue
        m = ((a[0]+b[0])/2, (a[1]+b[1])/2); nx, ny = -(b[1]-a[1])/L, (b[0]-a[0])/L
        out.append(tuple(sorted((owner((m[0]+nx*d, m[1]+ny*d)), owner((m[0]-nx*d, m[1]-ny*d))))))
    return out
def set_pol_end(T, idx, xs):
    blocks, _ = S.parse_pol(T.pol); b = next(x for x in blocks if x['index'] == idx)
    k = b['nr_line']+1+len(b['ranges'])-1; a_, b_ = [float(v) for v in T.pol[k].split(',')]
    assert a_ < xs < b_ or (a_ < xs and b_ == -1.0), (idx, a_, b_)
    T.pol[k] = ' %.1f  ,    %.1f' % (a_, xs)
def add_cut_blocks(T, newlines):
    blocks, term = S.parse_pol(T.pol); nxt = max(b['index'] for b in blocks) + 1; new = []
    for pid, pts in newlines:
        assert pid == nxt, (pid, nxt); nxt += 1
        new += [' 1             %d ' % pid, ' 2 ', ' -9998.0  ,   -9997.0', ' %.1f  ,    -1.0' % XS, ' %d ' % len(pts)] + ['%.4f , %.4f' % p for p in pts]
    T.pol[term:term] = new
if __name__ == '__main__':
    write = '--write' in sys.argv
    parentsP = {}
    TL = {k: S.Tile(*paths(*k)) for k in TILES}
    parentsP = {}
    for k, T in TL.items():
        for en in TILES[k]:
            parentsP[(k[0], k[1], en)] = build_parent(T, en)[3]
    # parents barely touched by the lobe stay whole Zhao (no slivers): cut them out of LOBE, drop them from the carve list
    for key, P in list(parentsP.items()):
        fr = P.intersection(LOBE).area / P.area
        if fr < 0.08 and key[2] != 460:        # 460 carries the west half of the Yi'an patch (across the 115 tile edge)
            LOBE = LOBE.difference(P.buffer(0.003)); TILES[key[:2]] = tuple(e for e in TILES[key[:2]] if e != key[2]); print('leave whole', key, 'frac %.3f' % fr)
    LOBE = unary_union([q for q in getattr(LOBE, 'geoms', [LOBE]) if q.area*9800 > 150])
    before, after = make_owner(owners_before(), parentsP)
    new_entries = {}; cutinfo = {}
    for (la, lo), ens in TILES.items():
        T = TL[(la, lo)]; infos = [carve_a(T, en) for en in ens]; newPOL = {}; newlines = []; faces = []
        for info in infos:
            for cls, refs, r in carve_b(T, info, newPOL, newlines): faces.append((info['en'], cls, refs))
        add_cut_blocks(T, newlines); cutinfo[(la, lo)] = newlines
        ents, _ = S.parse_par(T.par); lab = max(e['index'] for e in ents)
        for en in ens:
            nr = T._entry(en)['nr']; T.par_trim(en, nr, last_to=XS)
            for en2, cls, refs in faces:
                if en2 != en: continue
                lab += 1; T.par_add_entry(lab, 1, [{'from': XS, 'to': -1.0, 'name': cls, 'color': 0}], refs, after=en); new_entries[(la, lo, lab)] = (en, cls)
    # ---- border POLs: which end at XS
    report = []
    for k, T in TL.items():
        blocks, _ = S.parse_pol(T.pol); newids = {pid for pid, _ in cutinfo.get(k, [])}
        for b in blocks:
            if len(b['ranges']) < 2 or not b['ranges'][0].replace(' ', '').startswith('-9998'): continue
            lastr = [float(v) for v in b['ranges'][-1].split(',')]
            if not (lastr[0] < XS < lastr[1] or (lastr[0] < XS and lastr[1] == -1.0)) or b['index'] in newids: continue
            pts = [S.pt_of(l) for l in T.pol[b['pts_start']:b['end']]]
            if not any(114.3 <= q[0] <= 116.9 and 35.8 <= q[1] <= 38.7 for q in pts): continue
            bp, ap = side_pairs(pts, before), side_pairs(pts, after)
            if not bp or not any('Zhao' in x for x in bp): continue
            if bp == ap: continue
            allsame = all(x[0] == x[1] for x in ap); allnone = all(x == ('none', 'none') for x in ap)
            verdict = 'END' if allsame else ('KEEP' if not any(x[0] == x[1] for x in ap) else 'MIXED')
            report.append((k, b['index'], len(pts), sorted(set(bp)), sorted(set(ap)), verdict))
            if verdict == 'END' and write: set_pol_end(T, b['index'], XS)
    for r in report: print('border', r)
    for k, T in TL.items(): print(k, 'tile log:', *T.log, sep='\n   ')
    print('new entries', new_entries)
    if write:
        names = {('125', '110'): 'PAR110_125', ('125', '115'): 'PAR115_125'}
        for k, T in TL.items():
            T.finish(); tag = names[k]; pol = tag.replace('PAR', 'POL')
            open(EXP + '/%s_zhao233_draft.ASC' % tag, 'wb').write('\r\n'.join(T.par).encode('latin-1'))
            open(EXP + '/%s_zhao233_draft.PRN' % pol, 'wb').write('\r\n'.join(T.pol).encode('latin-1'))
        print('drafts written')
