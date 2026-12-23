# Recovers the approved v3 Pylos->Phoenice fleet leg (illyria0230_2) from teuta230_raid_leg_draft.png:
# skeleton of the blue band -> centerline -> shapely buffer snake (round ends). Run from exports/.
# Calibration: lon gridlines x=157+88*(lon-18.5) ; lat gridlines y=667-113.6*(lat-37)
import matplotlib.image as mi, numpy as np, sys
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
from shapely.geometry import LineString
from shapely.ops import transform
im=(mi.imread('teuta230_raid_leg_draft.png')[:,:,:3]*255).round().astype(int)
bl=(im[:,:,2]-im[:,:,0]>40)
bl=ndi.binary_closing(bl,iterations=3); bl=ndi.binary_fill_holes(bl)
lab,n=ndi.label(bl); bl=lab==(1+int(np.argmax(ndi.sum(bl,lab,range(1,n+1)))))
sk=skeletonize(bl)
ys,xs=np.where(sk); pts={(y,x) for y,x in zip(ys,xs)}
def nb(p): return [(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if (a or b) and (p[0]+a,p[1]+b) in pts]
ends=[p for p in pts if len(nb(p))==1]
# longest path between endpoints (skeleton may have tiny spurs): BFS from each end
def bfs(s):
    prev={s:None}; q=[s]
    for p in q:
        for r in nb(p):
            if r not in prev: prev[r]=p; q.append(r)
    return prev,q[-1]
_,far=bfs(ends[0]); prev,far2=bfs(far)
path=[]; p=far2
while p is not None: path.append(p); p=prev[p]
path=np.array(path[::-1],float)   # (y,x)
if path[0,0]<path[-1,0]: path=path[::-1]  # start at Pylos (bottom, larger y)
c=np.c_[path[:,1],path[:,0]]
lon=18.5+(c[:,0]-157)/88.0; lat=37+(667-c[:,1])/113.6
# smooth centerline
for _ in range(6):
    lon[1:-1]=(lon[:-2]+lon[1:-1]*2+lon[2:])/4; lat[1:-1]=(lat[:-2]+lat[1:-1]*2+lat[2:])/4
k=111.32; cl=np.cos(np.radians(39.5))
X=(lon)*k*cl; Y=lat*k
area_km2=bl.sum()/88.0/113.6*k*k*cl; length=LineString(np.c_[X,Y]).length
w=area_km2/length
print('mask area km2',round(area_km2),'centerline km',round(length),'mean width km',round(w,2),'start',lon[0],lat[0],'end',lon[-1],lat[-1])
np.save('fleet0230_centerline.npy',np.c_[lon,lat])

# --- snake polygon from centerline ---
R=4.3   # km radius (band ~8.6 km, as drawn in v3)
poly=LineString(np.c_[X,Y]).buffer(R,resolution=12).simplify(0.25)
ring=np.array(poly.exterior.coords)[:-1]
rl=ring[:,0]/(k*cl); rb=ring[:,1]/k
print('snake pts',len(ring),'area',round(poly.area))
# IoU vs traced mask (raster)
from matplotlib.path import Path
H,W=bl.shape; yy,xx=np.mgrid[0:H,0:W]
px=(rl-18.5)*88+157; py=667-(rb-37)*113.6
inside=Path(np.c_[px,py]).contains_points(np.c_[xx.ravel(),yy.ravel()]).reshape(H,W)
print('IoU vs approved band',round((inside&bl).sum()/(inside|bl).sum(),3))
if len(sys.argv)>1:
    open(sys.argv[1],'w',newline='').write(f"{len(rl)}\n"+"".join(f"{a:.4f} , {b:.4f}\n" for a,b in zip(rl,rb)))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f,ax=plt.subplots(figsize=(6.5,7.4)); ax.imshow(im.astype(np.uint8),alpha=0.9)
    ax.plot(px,py,'k-',lw=0.8); ax.set_xlim(150,470); ax.set_ylim(700,320); ax.axis('off'); f.savefig('fleet0230_overlay_check.png',dpi=110)
