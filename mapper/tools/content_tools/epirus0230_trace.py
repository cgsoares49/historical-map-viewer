# Traces the approved green Epirote blob (epirus0230_1) out of teuta230_epirus_blob_draft.png -> digin file.
# Axes: frame cols 82..468 = lon 19.8..20.4 ; rows 20..482 = lat 40.25..39.7 (840 px/deg lat). Run from exports/.
import matplotlib.image as mi, numpy as np, sys
im=(mi.imread('teuta230_epirus_blob_draft.png')[:,:,:3]*255).round().astype(int)
fill=(abs(im-np.array([168,133,112])).sum(2)<20)
green=(im[:,:,1]-im[:,:,0]>60)&(im[:,:,1]>120)&(im[:,:,2]<140)
m=fill|green; m[:,:280]=False; m[:250]=False; m[360:]=False
H,W=m.shape
def comps(mask):
    lab=np.zeros(mask.shape,int); n=0
    for y,x in zip(*np.where(mask)):
        if lab[y,x]: continue
        n+=1; st=[(y,x)]; lab[y,x]=n
        while st:
            a,b=st.pop()
            for da,db in((1,0),(-1,0),(0,1),(0,-1)):
                p,q=a+da,b+db
                if 0<=p<H and 0<=q<W and mask[p,q] and not lab[p,q]: lab[p,q]=n; st.append((p,q))
    return lab,n
seal=m.copy()
for dy in(-1,0,1):
    for dx in(-1,0,1): seal|=np.roll(np.roll(m,dy,0),dx,1)
out=~seal; lab2,n2=comps(out)
m=(lab2!=lab2[0,0])&~(seal&~m&False)   # everything not connected to the corner = blob incl. holes
m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)  # undo the 1px sealing ring
print("mask px",m.sum(),"scale",((468-82)/0.6)*840)
# boundary pixel-corner trace (crack following) on the filled mask
mp=np.pad(m,1)
edges={}
for y in range(1,mp.shape[0]-1):
    for x in range(1,mp.shape[1]-1):
        if not mp[y,x]: continue
        if not mp[y-1,x]: edges[(x,y)]=(x+1,y)
        if not mp[y,x+1]: edges[(x+1,y)]=(x+1,y+1)
        if not mp[y+1,x]: edges[(x+1,y+1)]=(x,y+1)
        if not mp[y,x-1]: edges[(x,y+1)]=(x,y)
s=next(iter(edges)); ring=[s]; p=edges[s]
while p!=s: ring.append(p); p=edges[p]
ring=np.array(ring,float)-1  # pixel-corner coords
def dp(pts,eps):
    if len(pts)<3: return pts
    a,b=pts[0],pts[-1]; d=b-a; L=np.hypot(*d)
    dist=np.abs(d[0]*(pts[:,1]-a[1])-d[1]*(pts[:,0]-a[0]))/L if L else np.hypot(*(pts-a).T)
    i=int(np.argmax(dist))
    if dist[i]>eps: return np.vstack([dp(pts[:i+1],eps)[:-1],dp(pts[i:],eps)])
    return np.vstack([a,b])
# resample by arc length, smooth (kills pixel staircase), thin to ~40 pts
d=np.hypot(*np.diff(np.vstack([ring,ring[:1]]),axis=0).T); t=np.concatenate([[0],np.cumsum(d)]); N=160
u=np.linspace(0,t[-1],N,endpoint=False); R=np.vstack([ring,ring[:1]])
sm=np.c_[np.interp(u,t,R[:,0]),np.interp(u,t,R[:,1])]
for _ in range(3): sm=(np.roll(sm,2,0)+np.roll(sm,1,0)+sm+np.roll(sm,-1,0)+np.roll(sm,-2,0))/5
simp=sm[::4]
lon=19.8+(simp[:,0]-82)/((468-82)/0.6); lat=40.25-(simp[:,1]-20)/840
def area(lo,la):
    cx=(lo-lo.mean())*111.32*0.766; cy=(la-la.mean())*111.32
    return abs(0.5*np.sum(cx*np.roll(cy,-1)-np.roll(cx,-1)*cy))
k=(43.0/area(lon,lat))**0.5          # PNG title says 43 km2: rescale about centroid
lon=lon.mean()+(lon-lon.mean())*k; lat=lat.mean()+(lat-lat.mean())*k
if len(sys.argv)>1:
    open(sys.argv[1],'w',newline='').write(f"{len(lon)}\n"+"".join(f"{a:.4f} , {b:.4f}\n" for a,b in zip(lon,lat)))
print(len(lon),'pts; area km2',round(area(lon,lat),1))
