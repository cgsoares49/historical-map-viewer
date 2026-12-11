import sys,os,numpy as np
sys.path.insert(0,'.')
from PIL import Image
from export_polity_polygons import read_lines,parse_cst_pol_full
G=os.path.join(os.environ['TEMP'],'geo'); os.makedirs(G,exist_ok=True)
IMG=r'C:/My stuff/HISTORY/downloaded maps/03C BC/China/histodome 238 BC.png'
cp=[('Chengshan',3069,687,122.70,37.40),('Liaodong tip',2922,540,121.15,38.75),('Liaodong bay head',2927,300,121.7,40.9),
('Yangtze/Nanhui',3114,1514,121.9,30.9),('Korea SW',3452,979,126.4,34.6),('Jeju',3478,1100,126.55,33.38),('Taiwan N',3152,2060,121.55,25.28),
('Taihu',2933,1386,120.15,31.2),('Hongze',2756,1177,118.6,33.3),('Qinghai Lake',1098,767,100.2,36.9),('Gyaring',820,947,97.27,34.93),('Ngoring',874,950,97.7,34.9)]
P=np.array([c[1:3] for c in cp],float); L=np.array([c[3:5] for c in cp],float)
def conic(L,n,lon0,k):  # k: 0=Lambert-like, 1=Albers-like radial law
    lon=np.radians(L[:,0]-lon0); lat=np.radians(L[:,1])
    if k==0: r=np.tan(np.pi/4-lat/2)**n/n
    else:
        C=1.2
        r=np.sqrt(np.maximum(C-2*n*np.sin(lat),1e-9))/n
    return np.c_[r*np.sin(n*lon), -r*np.cos(n*lon)]
def affine(X,Y):
    A=np.c_[X,np.ones(len(X))]; M=np.linalg.lstsq(A,Y,rcond=None)[0]; return M
def feats(kind,L,prm):
    if kind=='affine': return L.copy()
    if kind=='poly2':
        x=(L[:,0]-110)/10;y=(L[:,1]-33)/10; return np.c_[x,y,x*x,x*y,y*y]
    if kind=='lcc': return conic(L,prm[0],prm[1],0)
def fit(kind,P,L):
    if kind!='lcc':
        M=affine(feats(kind,L,None),P); return (kind,None,M)
    best=None
    for n in np.linspace(0.15,0.95,41):
        for lon0 in np.linspace(85,135,101):
            X=conic(L,n,lon0,0); M=affine(X,P); e=((np.c_[X,np.ones(len(X))]@M-P)**2).sum()
            if best is None or e<best[0]: best=(e,(n,lon0),M)
    return ('lcc',best[1],best[2])
def proj(m,L):
    k,prm,M=m; X=feats(k,L,prm); return np.c_[X,np.ones(len(X))]@M
for kind in ('affine','lcc','poly2'):
    m=fit(kind,P,L); r=np.sqrt(((proj(m,L)-P)**2).sum(1))
    loo=[]
    for i in range(len(cp)):
        s=np.arange(len(cp))!=i; mm=fit(kind,P[s],L[s]); loo.append(np.hypot(*(proj(mm,L[i:i+1])-P[i:i+1])[0]))
    print(kind,m[1],'rms',round(float(np.sqrt((r**2).mean())),1),'loo med',round(float(np.median(loo)),1))
    print('  ',' '.join(f'{c[0]}:{r[i]:.0f}/{loo[i]:.0f}' for i,c in enumerate(cp)))
