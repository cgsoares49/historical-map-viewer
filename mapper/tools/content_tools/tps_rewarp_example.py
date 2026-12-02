import numpy as np, csv, math, json
from PIL import Image
D=r"C:\My stuff\mapper\digitizer maps\unprojected E Persia 240 bce"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"
rows=[r for r in csv.DictReader(open(D+r"\control_points (6).csv")) if r['referent']!='Zadrakarta']
P=np.array([[float(r['pixel_x']),float(r['pixel_y'])] for r in rows]); L=np.array([[float(r['lon']),float(r['lat'])] for r in rows])
KX=111.32*math.cos(math.radians(33)); KY=110.57
# work in km-ish coords so lon/lat are isotropic for the radial kernel
def k(a): return np.c_[(a[:,0]-62)*KX,(a[:,1]-33)*KY]
def tps_fit(src,dst):                       # src (n,2) -> dst (n,2), kernel r^2 log r
    n=len(src); d=np.linalg.norm(src[:,None]-src[None],axis=2); K=np.where(d>0,d**2*np.log(np.where(d>0,d,1)),0)
    A=np.zeros((n+3,n+3)); A[:n,:n]=K; A[:n,n]=1; A[:n,n+1:]=src; A[n,:n]=1; A[n+1:,:n]=src.T
    b=np.zeros((n+3,2)); b[:n]=dst; return np.linalg.solve(A,b),src
def tps_eval(model,pts):
    w,src=model; d=np.linalg.norm(pts[:,None]-src[None],axis=2); K=np.where(d>0,d**2*np.log(np.where(d>0,d,1)),0)
    n=len(src); return K@w[:n]+w[n]+pts@w[n+1:]
mdl=tps_fit(k(L),P)                          # (lon,lat km) -> source pixel
# controls reproduce?
print("control residual px (should be ~0):",np.abs(tps_eval(mdl,k(L))-P).max().round(3))
W,E,N,S,PPD=50.0,77.0,42.5,22.5,40.0
w=int(round((E-W)*PPD)); h=int(round((N-S)*PPD)); print("output",w,"x",h)
lon=W+(np.arange(w)+0.5)/PPD; lat=N-(np.arange(h)+0.5)/PPD
src=np.array(Image.open(D+r"\E Persia 240nbc.png").convert("RGBA")).astype(float); sh,sw=src.shape[:2]
out=np.zeros((h,w,4),np.uint8)
for y in range(h):
    pts=k(np.c_[lon,np.full(w,lat[y])]); q=tps_eval(mdl,pts); x0=q[:,0]-0.5; y0=q[:,1]-0.5
    ok=(x0>=0)&(x0<=sw-1)&(y0>=0)&(y0<=sh-1)
    if not ok.any(): continue
    xi=np.clip(np.floor(x0[ok]).astype(int),0,sw-2); yi=np.clip(np.floor(y0[ok]).astype(int),0,sh-2); fx=(x0[ok]-xi)[:,None]; fy=(y0[ok]-yi)[:,None]
    v=src[yi,xi]*(1-fx)*(1-fy)+src[yi,xi+1]*fx*(1-fy)+src[yi+1,xi]*(1-fx)*fy+src[yi+1,xi+1]*fx*fy
    out[y,ok]=np.clip(v+0.5,0,255).astype(np.uint8)
name="unprojected E Persia 240nbc_v2"
Image.fromarray(out,"RGBA").save(EXP+"\\"+name+".png")
json.dump({"north":N,"south":S,"west":W,"east":E,"width":w,"height":h,"pxPerDeg":PPD},open(EXP+"\\"+name+".geo.json","w"),indent=2)
print("saved",name)
