r"""-255.5: the Atintania part (N. Ceka band, Wikipedia map; shape approved as atintania255_draft.png) of 130/018 #256 'Kingdom of Macedonia' becomes Epirus.
Adapted from hann_231.py (+ COAST chain support: #256 uses CST 19 and 6).  Drafts -> worktree exports/*_atin255_draft.* (never writes C:\My stuff\mapper).
    python atintania255.py            dry run (prints plan)       python atintania255.py --write      write drafts"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding='utf-8')
import stage_edits as S, export_polity_polygons as X
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
M = "C:/My stuff/mapper"; EXP = MP + "/exports"; XS = -255.5; PARENT = 256; X.DATA_DIR = M
KX = 111.32 * math.cos(math.radians(40.4)); KY = 110.57; KM2 = KX * KY
R4 = lambda p: (round(p[0], 4), round(p[1], 4))
PARP, POLP, CSTP = M + "/polareas/130/PAR018.ASC", M + "/pols/130/POL018.PRN", M + "/coasts/130/CST018.PRN"
TILE_SET = (('130', '012'), ('130', '018'), ('125', '015'), ('125', '020'))
BBOX = (19.2, 20.4, 40.0, 41.1)

def lines_pts(lines):
    blocks, _ = S.parse_pol(lines); return {b['index']: [S.pt_of(l) for l in lines[b['pts_start']:b['end']]] for b in blocks}
def parent_items(T, en):
    ents, _ = S.parse_par(T.par); e = next(x for x in ents if x['index'] == en); BP, BC = lines_pts(T.pol), lines_pts(T.cst); items = []
    for a, f, k in S.par_refs(T.par, e):
        if f in (0, 1) and a >= 1000: pts = BP[a-1000]; items.append(('chain', a-1000, pts if f == 0 else pts[::-1], f))
        elif f in (0, 1): pts = BC[a]; items.append(('cchain', a, pts if f == 0 else pts[::-1], f))
        else: items.append(('lit', None, [(float(a), float(f))], 0))
    return items
def ring_edges(items):
    V, L = [], []
    for kind, pid, pts, f in items:
        pts = [tuple(p) for p in pts]
        if not V: V.append(pts[0])
        elif V[-1] != pts[0]: V.append(pts[0]); L.append(('imp', None, 0))
        for a in pts[1:]: V.append(a); L.append((kind, pid, 1 if f == 0 else -1) if kind in ('chain', 'cchain') else ('imp', None, 0))
    if V[-1] != V[0]: V.append(V[0]); L.append(('imp', None, 0))
    return V, L
def build_parent(T, en):
    items = parent_items(T, en); V, L = ring_edges(items); return items, V, L, Polygon(V).buffer(0)

# ---------------- the lobe (Atintania) ----------------
def make_lobe(P):
    atin = Polygon(json.load(open(os.path.join(HERE, 'atintania255_draft.json')))['atin'][0]).buffer(0)
    ring = atin.segmentize(0.03).exterior.coords; pts = [tuple(c) for c in ring][:-1]; n = len(pts); cum = [0.0]
    for a, b in zip(pts, pts[1:] + pts[:1]): cum.append(cum[-1] + math.hypot((b[0]-a[0])*KX, (b[1]-a[1])*KY))
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i-1], pts[(i+1) % n]; dx, dy = (b[0]-a[0])*KX, (b[1]-a[1])*KY; d = math.hypot(dx, dy) or 1
        off = 0.45 * (math.sin(2*math.pi*cum[i]/9.0 + 0.4) + 0.5*math.sin(2*math.pi*cum[i]/3.3 + 1.7)) / 1.5        # km, hand-drawn look
        out.append((p[0] - dy/d*off/KX, p[1] + dx/d*off/KY))
    lobe = Polygon(out).buffer(0)
    ext = P.boundary.buffer(0.065).intersection(lobe.buffer(0.065))                                                   # snap to the parent's own edge (coast, #134) where within ~6 km
    return unary_union([lobe, ext]).buffer(0)
def classes(P, LOBE):
    q_ = P.intersection(LOBE); z_ = P.difference(LOBE); parts = {'Epirus': [], 'Macedonia': []}
    for cls, g in (('Epirus', q_), ('Macedonia', z_)):
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon': parts[cls].append(q)
    TH = {'Epirus': 20.0, 'Macedonia': 200.0}                                              # Macedonian leftovers under 200 km2 (coast strip, enclaves) fold into Atintania
    small = {c: [q for q in v if q.area*KM2 <= TH[c]] for c, v in parts.items()}; out = []
    for cls, other in (('Epirus', 'Macedonia'), ('Macedonia', 'Epirus')):
        keep = [q for q in parts[cls] if q.area*KM2 > TH[cls]]; extra = small[other]
        g = unary_union(keep + extra).buffer(1e-7).buffer(-1e-7) if extra else unary_union(keep)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area*KM2 > TH[cls]: out.append((cls, q))
    return out
def snap_ring(q, Vset):
    pts = [tuple(c) for c in q.exterior.coords][:-1]
    VL = list(Vset)
    def snapv(c):
        if c in Vset: return c
        m = min(VL, key=lambda v: (v[0]-c[0])**2 + (v[1]-c[1])**2)                  # buffer noise: snap back to a parent vertex within ~0.2 m
        return m if math.dist(m, c) < 3e-6 else R4(c)
    out = [snapv(c) for c in pts]; out = [c for i, c in enumerate(out) if c != out[i-1]]; st = []
    for v in out:
        if len(st) >= 2 and st[-2] == v: st.pop()
        elif not st or st[-1] != v: st.append(v)
    while len(st) > 2 and st[0] == st[-2]: st = st[1:-1]
    return st
def signed(V): return sum(V[i][0]*V[i+1][1]-V[i+1][0]*V[i][1] for i in range(len(V)-1))/2
def on_boundary(P, pt, tol=1e-4): return P.exterior.distance(Point(pt)) < tol
def split_chain_nodes(T, items, nodes):
    byPol, byCst, rest = {}, {}, []
    for n in nodes:
        for kind, pid, pts, f in items:
            if kind not in ('chain', 'cchain'): continue
            if LineString(pts).distance(Point(n)) < 1e-4:
                if min(math.dist(n, pts[0]), math.dist(n, pts[-1])) < 1e-5: break
                (byPol if kind == 'chain' else byCst).setdefault(pid, []).append(n); break
        else: rest.append(n)
    for pid, ns in byPol.items(): T.pol_split(pid, ns)
    for pid, ns in byCst.items(): T.cst_split(pid, ns)
    return rest
def insert_nodes(V, L, nodes):
    V, L = list(V), list(L)
    for n in nodes:
        for i in range(len(V)-1):
            if L[i][0] == 'imp' and LineString([V[i], V[i+1]]).distance(Point(n)) < 1e-4 and min(math.dist(n, V[i]), math.dist(n, V[i+1])) > 1e-6:
                V.insert(i+1, n); L.insert(i, ('imp', None, 0)); break
    return V, L
def carve_a(T, en, LOBE):
    items, V, L, P = build_parent(T, en); sgn = signed(V); Vs0 = set(V); faces = []
    for cls, q in classes(P, LOBE):
        r = snap_ring(q, Vs0)
        if (signed(r + [r[0]]) > 0) != (sgn > 0): r = r[::-1]
        faces.append((cls, r))
    nodes = sorted({v for cls, r in faces for v in r if v not in Vs0 and on_boundary(P, v)})
    rest = split_chain_nodes(T, items, nodes)
    return {'faces': faces, 'rest': rest, 'en': en}
def carve_b(T, info, newPOL, newlines):
    en = info['en']; items, V, L, P = build_parent(T, en); V, L = insert_nodes(V, L, info['rest']); edge = {}
    for i in range(len(V)-1):
        kind, pid, fw = L[i]; edge[(V[i], V[i+1])] = (kind, pid, fw); edge[(V[i+1], V[i])] = (kind, pid, -fw)
    BP, BC = lines_pts(T.pol), lines_pts(T.cst); out = []; adj = {}
    for cls, r in info['faces']:
        for i in range(len(r)): adj[(r[i], r[(i+1) % len(r)])] = cls
    for cls, r in info['faces']:
        n = len(r); E = [(r[i], r[(i+1) % n]) for i in range(n)]; labs = [edge.get(e) for e in E]
        pair = [None if lb is not None else frozenset({cls, adj.get((e[1], e[0]), '?')}) for e, lb in zip(E, labs)]
        keys = [(lb[0], lb[1], lb[2]) if lb is not None else ('cut', pr) for lb, pr in zip(labs, pair)]
        st = next((i for i in range(n) if keys[i] != keys[i-1] and not (keys[i][0] == 'imp' and keys[i-1][0] == 'imp')), 0)
        E = E[st:] + E[:st]; keys = keys[st:] + keys[:st]; runs = []
        for e, key in zip(E, keys):
            if runs and runs[-1]['key'] == key: runs[-1]['edges'].append(e)
            else: runs.append({'key': key, 'edges': [e]})
        refs = []
        for rn in runs:
            key = rn['key']; vs = [rn['edges'][0][0]] + [e[1] for e in rn['edges']]
            if key[0] == 'cut':
                pts = tuple(vs); rv = tuple(vs[::-1])
                if pts in newPOL: pid, fl = newPOL[pts], 0
                elif rv in newPOL: pid, fl = newPOL[rv], 1
                else:
                    pid = (max(newPOL.values()) if newPOL else max(b['index'] for b in S.parse_pol(T.pol)[0])) + 1; newPOL[pts] = pid; newlines.append((pid, list(pts))); fl = 0
                refs.append((1000+pid, fl))
            elif key[0] == 'chain':
                assert len(rn['edges']) == len(BP[key[1]])-1, ('partial POL chain run', key, len(rn['edges']), len(BP[key[1]])-1)
                refs.append((1000+key[1], 0 if key[2] == 1 else 1))
            elif key[0] == 'cchain':
                assert len(rn['edges']) == len(BC[key[1]])-1, ('partial coast chain run', key, len(rn['edges']), len(BC[key[1]])-1)
                refs.append((key[1], 0 if key[2] == 1 else 1))
            else:
                for a_, b_, c_ in zip(vs, vs[1:], vs[2:]):
                    if abs((b_[0]-a_[0])*(c_[1]-b_[1])-(b_[1]-a_[1])*(c_[0]-b_[0])) > 1e-9:
                        assert abs(b_[0]-round(b_[0])) < 1e-9 and abs(b_[1]-round(b_[1])) < 1e-9, ('non-integer implicit corner', b_)
                        refs.append({'lit': (round(b_[0]), round(b_[1]))})
        out.append((cls, refs, r))
    return out

# ---------------- owners / borders ----------------
def owners_at(year):
    L = []
    for la, lo in TILE_SET:
        T = X.load_tile(la, lo)
        for e in T['par_entries']:
            if e['areaType'] not in (1, 2) or e['dotPoint'] or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], year)
            if not dr or dr['name'] == 'UNKNOWN' or X.is_transient(e['polyRefs'], T['pol_by_index']): continue
            try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            except Exception: continue
            if g is not None and not g.is_empty: L.append((dr['name'], g.buffer(0), (la, lo, e['entryIndex'])))
    return L
def make_owner(OW, P, LOBE):
    FE = unary_union([q for c_, q in classes(P, LOBE) if c_ == 'Epirus'])                      # the ACTUAL Epirus faces (after the fold-in), not the raw lobe
    def before(pt):
        p = Point(pt); hit = [n for n, g, k in OW if g.contains(p)]; return hit[-1] if hit else 'none'
    def after(pt):
        o = before(pt)
        if o == 'Illyrian Kingdom' and P.contains(Point(pt)): return 'Kingdom of Epirus' if FE.contains(Point(pt)) else 'Kingdom of Macedonia'   # #256 is Illyrian Kingdom at -255.6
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
    T = S.Tile(PARP, POLP, CSTP)
    items, V, L, P = build_parent(T, PARENT); LOBE = make_lobe(P); print('parent #%d: %.0f km2, %d refs' % (PARENT, P.area*KM2, len(items)), '| lobe', '%.0f km2' % (LOBE.area*KM2), '| carve %.0f km2' % (P.intersection(LOBE).area*KM2))
    # ranges for the two classes
    t0 = X.load_tile('130', '018'); e134 = next(e for e in t0['par_entries'] if e['entryIndex'] == 134); e256 = next(e for e in t0['par_entries'] if e['entryIndex'] == PARENT)
    rr = lambda r: {'from': r['from'], 'to': r['to'], 'name': r['name'], 'color': int(r.get('color', r.get('col', 0)))}
    last = rr(e256['dateRanges'][-1]); assert last['from'] == XS and last['to'] == -1.0 and last['name'] == 'Kingdom of Macedonia', last
    EP = []
    for r in map(rr, e134['dateRanges']):
        if r['to'] <= XS or r['to'] <= r['from']: continue
        EP.append({'from': max(r['from'], XS), 'to': r['to'], 'name': r['name'], 'color': r['color']})
    print('Epirus ranges:', [(r['from'], r['to'], r['name'], r['color']) for r in EP], '| Macedonia color', last['color'])
    RANGES = {'Epirus': EP, 'Macedonia': [{'from': XS, 'to': -1.0, 'name': 'Kingdom of Macedonia', 'color': last['color']}]}
    before, after = make_owner(owners_at(XS - 0.1), P, LOBE)
    info = carve_a(T, PARENT, LOBE); newPOL = {}; newlines = []
    faces = [(cls, refs) for cls, refs, r in carve_b(T, info, newPOL, newlines)]
    for c_, q_ in classes(P, LOBE): print('   class', c_, '%.1f km2' % (q_.area*KM2), 'centroid', tuple(round(v, 3) for v in q_.centroid.coords[0]))
    print('faces:', [(c, len(r)) for c, r in faces], '| new cut POLs:', [(pid, len(pts)) for pid, pts in newlines])
    add_cut_blocks(T, newlines)
    ents, _ = S.parse_par(T.par); lab = max(e['index'] for e in ents); nr = T._entry(PARENT)['nr']; T.par_trim(PARENT, nr - 1)   # drop the Macedonia range: #256 ends at XS
    new_entries = {}
    for cls, refs in faces:
        lab += 1; T.par_add_entry(lab, 1, RANGES[cls], refs, after=PARENT); new_entries[lab] = cls
    # border POLs that end at XS (internal to Epirus after the carve)
    report = []; newids = {pid for pid, _ in newlines}; blocks, _ = S.parse_pol(T.pol)
    for b in blocks:
        if len(b['ranges']) < 2 or not b['ranges'][0].replace(' ', '').startswith('-9998') or b['index'] in newids: continue
        lastr = [float(v) for v in b['ranges'][-1].split(',')]
        if not (lastr[0] < XS < lastr[1] or (lastr[0] < XS and lastr[1] == -1.0)): continue
        pts = [S.pt_of(l) for l in T.pol[b['pts_start']:b['end']]]
        if not any(BBOX[0] <= q[0] <= BBOX[1] and BBOX[2] <= q[1] <= BBOX[3] for q in pts): continue
        bp, ap = side_pairs(pts, before), side_pairs(pts, after)
        if not bp or not any('Illyrian Kingdom' in x for x in bp) or bp == ap: continue
        ai = side_pairs(pts[1:-1], after) if len(pts) > 3 else ap            # the end segments sit on the cut line: judge the interior
        allsame = all(x[0] == x[1] for x in ai); verdict = 'END' if allsame else ('KEEP' if not any(x[0] == x[1] for x in ai) else 'MIXED')
        report.append((b['index'], len(pts), sorted(set(bp)), sorted(set(ap)), verdict))
        if verdict == 'END' and write: set_pol_end(T, b['index'], XS)
    for r in report: print('border', r)
    print('tile log:', *T.log, sep='\n   '); print('new entries', new_entries)
    if write:
        T.finish()
        open(EXP + '/PAR018_130_atin255_draft.ASC', 'wb').write('\r\n'.join(T.par).encode('latin-1'))
        open(EXP + '/POL018_130_atin255_draft.PRN', 'wb').write('\r\n'.join(T.pol).encode('latin-1'))
        open(EXP + '/CST018_130_atin255_draft.PRN', 'wb').write('\r\n'.join(T.cst).encode('latin-1'))
        print('drafts written')
