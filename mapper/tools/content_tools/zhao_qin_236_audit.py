import sys,os,shutil,re,difflib
HERE=os.path.dirname(os.path.abspath(__file__)); MP=os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0,MP)
import export_polity_polygons as X
from shapely.ops import unary_union
from shapely.geometry import Point
ST=os.path.join(os.environ.get('TEMP','.'),'zq_stage')
shutil.rmtree(ST,ignore_errors=True)
for d in ('polareas/125','pols/125','coasts/125'): os.makedirs(f'{ST}/{d}')
shutil.copy(MP+'/exports/PAR110_125_zhao236_draft.ASC',ST+'/polareas/125/PAR110.ASC'); shutil.copy(MP+'/exports/POL110_125_zhao236_draft.PRN',ST+'/pols/125/POL110.PRN')
def polys(dd,year):
    X.DATA_DIR=dd; T=X.load_tile('125','110'); out={}
    for e in T['par_entries']:
        if e['areaType'] not in (1,2) or e['dotPoint'] or not e['polyRefs']: continue
        dr=X.match_date(e['dateRanges'],year)
        if not dr or X.is_transient(e['polyRefs'],T['pol_by_index']) or dr['name']=='UNKNOWN': continue
        ring,_=X.build_combined_ring(e['polyRefs'],T['cst_by_index'],T['pol_by_index']); g=X.ring_to_polygon(ring,[0])
        if g is None: continue
        out[e['entryIndex']]=(dr['name'],g.buffer(0),g.is_valid)
    return out
km=lambda g:g.area*111*111*0.7986
for y in (-236.7,-236.4):
    a=polys('C:/My stuff/mapper',y); b=polys(ST,y)
    ua=unary_union([g for _,g,_ in a.values()]); ub=unary_union([g for _,g,_ in b.values()])
    print(y,'union before %.0f after %.0f km2; sym diff %.2f km2'%(km(ua),km(ub),km(ua.symmetric_difference(ub))))
    for nm in ('Zhao','Qin'):
        fa=sum(km(g) for n,g,_ in a.values() if n==nm); fb=sum(km(g) for n,g,_ in b.values() if n==nm); print('   ',nm,'%.0f -> %.0f (%+.0f)'%(fa,fb,fb-fa))
    ov=0
    ks=list(b)
    for i in range(len(ks)):
        for j in range(i+1,len(ks)):
            ov+=km(b[ks[i]][1].intersection(b[ks[j]][1])) if b[ks[i]][1].intersects(b[ks[j]][1]) else 0
    ova=0; ks=list(a)
    for i in range(len(ks)):
        for j in range(i+1,len(ks)):
            ova+=km(a[ks[i]][1].intersection(a[ks[j]][1])) if a[ks[i]][1].intersects(a[ks[j]][1]) else 0
    print('    overlaps km2 before %.2f after %.2f; invalid after: %s'%(ova,ov,[k for k,v in b.items() if not v[2]]))
    if y==-236.4:
        for k,v in b.items():
            if k>=456: print('    new entry',k,v[0],'%.0f km2'%km(v[1]),'valid',v[2],'polygons',len(getattr(v[1],'geoms',[1])))
        for c,p in {'Ye':(114.62,36.30),'Yanyu':(113.57,37.33),'Handan':(114.49,36.61)}.items():
            print('    ',c,[v[0] for v in b.values() if v[1].contains(Point(p))])
# line-level diffs
for nm,old,new in (('PAR',MP+'/../../../../My stuff/mapper/polareas/125/PAR110.ASC',MP+'/exports/PAR110_125_zhao236_draft.ASC'),('POL','C:/My stuff/mapper/pols/125/POL110.PRN',MP+'/exports/POL110_125_zhao236_draft.PRN')):
    old='C:/My stuff/mapper/polareas/125/PAR110.ASC' if nm=='PAR' else old
    a=open(old,'rb').read(); b=open(new,'rb').read()
    print(nm,'CRLF-only:',a.count(b'\n')==a.count(b'\r\n') and b.count(b'\n')==b.count(b'\r\n'),'ends ^Z:',b.endswith(b'\x1a'),'bytes',len(a),'->',len(b))
    d=list(difflib.unified_diff(a.decode('latin-1').split('\r\n'),b.decode('latin-1').split('\r\n'),n=0,lineterm=''))
    print('   changed hunks',sum(1 for l in d if l.startswith('@@')),'lines +%d -%d'%(sum(1 for l in d if l.startswith('+') and not l.startswith('+++')),sum(1 for l in d if l.startswith('-') and not l.startswith('---'))))
