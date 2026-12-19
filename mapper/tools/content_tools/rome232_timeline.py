import sys, os, shutil, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; ST = os.environ['TEMP'] + '/rome232_stage'; shutil.rmtree(ST, ignore_errors=True); M = 'C:/My stuff/mapper'
for la, lo, tag in (('125', '005', 'PAR005_125'), ('130', '006', 'PAR006_130'), ('130', '012', 'PAR012_130')):
    for d in ('polareas', 'pols', 'coasts'): os.makedirs('%s/%s/%s' % (ST, d, la), exist_ok=True)
    shutil.copy('%s/%s_rome232_draft.ASC' % (EXP, tag), '%s/polareas/%s/PAR%s.ASC' % (ST, la, lo)); shutil.copy('%s/%s_rome232_draft.PRN' % (EXP, tag.replace('PAR', 'POL')), '%s/pols/%s/POL%s.PRN' % (ST, la, lo))
    for f in os.listdir('%s/coasts/%s' % (M, la)):
        if f.upper().startswith('CST%s' % lo): shutil.copy('%s/coasts/%s/%s' % (M, la, f), '%s/coasts/%s/' % (ST, la))
import export_polity_polygons as X
LAND = pickle.load(open(EXP + r'\rome232_land.pkl', 'rb'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
X.DATA_DIR = ST; TL = {k: X.load_tile(*k) for k in (('125', '005'), ('130', '006'), ('130', '012'))}
fig, axs = plt.subplots(2, 3, figsize=(18, 11)); axs = axs.ravel()
times = [(-232.7, 'out (-232.8..-232.5) + army interior'), (-232.4, 'march + fleet to Olbia (-232.5..-232.3)'), (-232.25, 'Olbia > Aleria (-232.3..-232.2)'), (-232.15, 'home (-232.2..-232.1)'), (-233.5, 'control -233.5: old Sardinia rerun only'), (-232.05, 'control after -232.1: nothing')]
for ax, (t, ttl) in zip(axs, times):
    for g in getattr(LAND, 'geoms', [LAND]):
        xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color='#e8e4c8'); ax.plot(xs, ys, color='#888866', lw=.4)
    n = 0
    for k, T in TL.items():
        for e in T['par_entries']:
            if e['areaType'] != 1 or not e['polyRefs'] or not X.is_transient(e['polyRefs'], T['pol_by_index']): continue
            dr = X.match_date(e['dateRanges'], t)
            if not dr or 'Roman' not in dr['name']: continue
            ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            if g is None: continue
            xs, ys = zip(*g.exterior.coords); col = 'tab:red' if 'army' in dr['name'] else 'tab:blue'; ax.fill(xs, ys, color=col, alpha=.6); n += 1
            ax.annotate('%s/%s#%d' % (k[0], k[1], e['entryIndex']), (sum(xs)/len(xs), sum(ys)/len(ys)), fontsize=7)
    ax.set_xlim(8.2, 12.6); ax.set_ylim(38.9, 42.5); ax.set_aspect(1/math.cos(math.radians(41))); ax.set_title('%s: %d shapes' % (ttl, n), fontsize=9); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(EXP + r'\rome232_timeline.png', dpi=70)
