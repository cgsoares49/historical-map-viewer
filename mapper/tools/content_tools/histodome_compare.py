import os,sys,re,numpy as np
sys.path.insert(0,'.')
import export_polity_polygons as X
X.DATA_DIR=r"C:\My stuff\mapper"
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFont,ImageFilter
G=os.path.join(os.environ['TEMP'],'geo'); os.makedirs(G,exist_ok=True)
m=np.load(G+'/model.npy'); n,l0=m[0],m[1]; M=m[2:].reshape(3,2)
def inv(P):
    Xy=(P-M[2])@np.linalg.inv(M[:2])
    r=np.hypot(Xy[:,0],Xy[:,1]); th=np.arctan2(Xy[:,0],-Xy[:,1])
    return np.c_[l0+np.degrees(th/n), np.degrees(np.pi/2-2*np.arctan((r*n)**(1/n)))]
d='C:/My stuff/HISTORY/downloaded maps/03C BC/China/'
A=np.array(Image.open(d+'histodome 238 BC.png').convert('RGB'),int)
B=np.array(Image.open(d+'histodome 236 BC.png').convert('RGB'),int)
green=np.abs(A-[17,134,70]).sum(2)<70
ch=(np.abs(A-B).sum(2)>60)&green
def comps(mask):
    seen=np.zeros_like(mask); out=[]
    for y,x in zip(*np.where(mask)):
        if seen[y,x]: continue
        st=[(y,x)]; seen[y,x]=1; c=[]
        while st:
            a,b=st.pop(); c.append((a,b))
            for p,q in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if mask[p,q] and not seen[p,q]: seen[p,q]=1; st.append((p,q))
        out.append(c)
    return sorted(out,key=len,reverse=True)
def trace(c,grow=5):
    mk=np.zeros(A.shape[:2],np.uint8)
    for a,b in c: mk[a,b]=255
    mk=np.array(Image.fromarray(mk).filter(ImageFilter.MaxFilter(grow)))>0
    ys,xs=np.where(mk); start=(ys[0],xs[0])
    N=[(0,-1),(-1,-1),(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1)]
    cur=start; back=0; path=[start]
    for _ in range(20000):
        for k in range(8):
            j=(back+1+k)%8; p=(cur[0]+N[j][0],cur[1]+N[j][1])
            if mk[p]: back=(j+4)%8; cur=p; break
        if cur==start: break
        path.append(cur)
    return np.array([(x,y) for y,x in path],float)
blobs=[]
cs=[c for c in comps(ch[600:1000,2100:2500]) if len(c)>800]
for c in cs[:2]:
    c=[(a+600,b+2100) for a,b in c]
    ring=inv(trace(c)); g=Polygon(ring).buffer(0).simplify(0.03); blobs.append(g)
tiles=[X.load_tile(la,lo) for la in ('120','125','130') for lo in ('105','110','115')]
def owners(year):
    res={}
    for T in tiles:
        for e in T['par_entries']:
            if e['areaType'] not in (1,2) or e['dotPoint'] or not e['polyRefs']: continue
            dr=X.match_date(e['dateRanges'],year)
            if not dr or X.is_transient(e['polyRefs'],T['pol_by_index']): continue
            try:
                ring,_=X.build_combined_ring(e['polyRefs'],T['cst_by_index'],T['pol_by_index']); g=X.ring_to_polygon(ring,[])
            except Exception: continue
            if g is None: continue
            res.setdefault(dr['name'],[]).append(g.buffer(0))
    return {k:unary_union(v) for k,v in res.items()}
O=owners(-236.7)
km2=lambda g:g.area*111*111*np.cos(np.radians(37))
near=unary_union(blobs).buffer(2)
print('names near:',[k for k,g in O.items() if g.intersects(near)])
for i,g in enumerate(blobs,1):
    c=g.centroid; b=g.bounds
    print('area',i,'centre %.2f,%.2f'%(c.x,c.y),'lon %.2f..%.2f lat %.2f..%.2f'%(b[0],b[2],b[1],b[3]),'km2 %.0f'%km2(g))
    for k,o in sorted(O.items(),key=lambda kv:-kv[1].intersection(g).area):
        f=o.intersection(g).area/g.area
        if f>.02: print('    MAPPER %s %.0f%%'%(k,f*100))
cities={'Handan':(114.49,36.61),'Ye':(114.62,36.30),'Yanyu':(113.57,37.33)}
for c,p in cities.items():
    print(c,'owner',[k for k,o in O.items() if o.contains(Point(p))],' '.join('area%d %.0fkm'%(i+1,g.distance(Point(p))*95) for i,g in enumerate(blobs)))
# plot
W,H=1400,1200; lon0,lon1,lat0,lat1=110,117,34,40
S=(W/(lon1-lon0))
H=int((lat1-lat0)*S/np.cos(np.radians(37)))
xy=lambda p:((p[0]-lon0)*S,(lat1-p[1])*S/np.cos(np.radians(37)))
im=Image.new('RGB',(W,H),'white'); dr=ImageDraw.Draw(im,'RGBA')
f=ImageFont.truetype('arial.ttf',20)
pal=[(200,128,80),(20,140,70),(110,150,200),(140,205,235),(60,80,200),(170,90,160),(180,180,60),(150,150,150)]
def polys(g): return getattr(g,'geoms',[g])
vis=[(k,g) for k,g in O.items() if g.intersects(Polygon([(lon0,lat0),(lon1,lat0),(lon1,lat1),(lon0,lat1)]))]
def col(k):
    if re.search('Zhao',k): return (20,140,70)
    if re.search('Qin',k): return (200,128,80)
    if re.search('Wei',k): return (140,205,235)
    if re.search('Han',k): return (110,150,200)
    return (170,170,170)
for k,g in vis:
    for p in polys(g):
        if p.is_empty or p.geom_type!='Polygon': continue
        dr.polygon([xy(q) for q in p.exterior.coords],fill=col(k)+(120,),outline=(0,0,0,255))
    r=g.intersection(Polygon([(lon0,lat0),(lon1,lat0),(lon1,lat1),(lon0,lat1)]))
    if not r.is_empty:
        q=r.representative_point(); dr.text(xy((q.x,q.y)),k,fill='black',font=f,anchor='mm')
# Histodome Zhao outline
gm=comps(green[100:1100,1900:2900])[0]; hz=inv(trace([(a+100,b+1900) for a,b in gm],7))
dr.line([xy(q) for q in hz]+[xy(hz[0])],fill=(0,90,0,255),width=3)
for i,g in enumerate(blobs,1):
    for p in polys(g):
        dr.polygon([xy(q) for q in p.exterior.coords],fill=(255,0,255,90),outline=(255,0,255,255))
    c=g.centroid; dr.text(xy((c.x,c.y)),str(i),fill='black',font=f,anchor='mm')
for c,p in cities.items():
    x,y=xy(p); dr.ellipse([x-5,y-5,x+5,y+5],fill='red'); dr.text((x+8,y),c,fill=(160,0,0),font=f,anchor='lm')
for lo in range(110,118): dr.text((xy((lo,lat0))[0],H-14),str(lo),fill='gray',font=f)
for la in range(35,41): dr.text((4,xy((lon0,la))[1]),str(la),fill='gray',font=f)
dr.text((10,10),'Fill = MAPPER at -236.7; dark green line = Histodome Zhao 238; magenta = lost by 236',fill='black',font=f)
im.save('exports/qin_zhao236_georef.png')
import json
json.dump([list(map(list,max(polys(g),key=lambda p:p.area).exterior.coords)) for g in blobs],open(G+'/blobs.json','w'))
