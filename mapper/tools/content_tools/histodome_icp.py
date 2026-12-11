import os
src=open('tools/content_tools/histodome_fit.py').read()
exec(src.split('for kind in')[0])
img=np.array(Image.open(IMG).convert('RGB'),int)
R,Gr,B=img[...,0],img[...,1],img[...,2]
W=(B-R>55)&(Gr>120)&(Gr<228)&(B>170)
E_=W&~(np.roll(W,1,0)&np.roll(W,-1,0)&np.roll(W,1,1)&np.roll(W,-1,1))
E_[:200]=False; E_[1920:]=False; E_[:,:2650]=False; E_[:,3790:]=False; E_[1850:,3200:]=False
ys,xs=np.where(E_); Q=np.c_[xs,ys].astype(float)
rng=np.random.default_rng(0); Q=Q[rng.choice(len(Q),min(2500,len(Q)),replace=False)]
C=[]
for la in ('110','115','120','125','130','135'):
    for lo in range(95,140,5):
        f=f'C:/My stuff/mapper/coasts/{la}/CST{lo:03d}.PRN'
        if not os.path.exists(f): continue
        for p in parse_cst_pol_full(read_lines(f)).values():
            pts=p['points']
            for a,b in zip(pts,pts[1:]):
                a=np.array(a,float);b=np.array(b,float)
                if any(abs(a[j]-b[j])<1e-6 and abs(a[j]/5-round(a[j]/5))<1e-6 for j in (0,1)): continue
                n=int(np.hypot(*(b-a))/0.03)+1
                for t in range(n): C.append(a+(b-a)*t/n)
C=np.array(C); print('image coast',len(Q),'real coast',len(C))
Pm,Lm=P[[i for i,c in enumerate(cp) if c[0]!='Yangtze/Nanhui']],L[[i for i,c in enumerate(cp) if c[0]!='Yangtze/Nanhui']]
m=fit('lcc',Pm,Lm); n0,l0=m[1]; M=m[2]
inland=[i for i,c in enumerate(cp) if c[0] in('Qinghai Lake','Gyaring','Ngoring','Hongze','Taihu')]
for it,trim in enumerate([60,45,35,28,22,18,15,12,12,12,10,10,10,10]):
    CP=proj(('lcc',(n0,l0),M),C)
    CPs=CP[(CP[:,0]>2550)&(CP[:,0]<3850)&(CP[:,1]>100)&(CP[:,1]<2000)]; Cs=C[(CP[:,0]>2550)&(CP[:,0]<3850)&(CP[:,1]>100)&(CP[:,1]<2000)]
    idx=np.empty(len(Q),int); d=np.empty(len(Q))
    for s in range(0,len(Q),250):
        D=((Q[s:s+250,None,:]-CPs[None,:,:])**2).sum(2); idx[s:s+250]=D.argmin(1); d[s:s+250]=np.sqrt(D.min(1))
    k=d<trim
    # coast matches plus inland control points (weighted) to hold the west
    LL=np.vstack([Cs[idx[k]]]+[L[inland]]*40); PP=np.vstack([Q[k]]+[P[inland]]*40)
    best=None
    step=0.02 if it<6 else 0.005
    for n in n0+np.arange(-4,5)*step:
        for lon0 in l0+np.arange(-4,5)*step*100:
            X=conic(LL,n,lon0,0); MM=affine(X,PP); e=(np.minimum(((np.c_[X,np.ones(len(X))]@MM-PP)**2).sum(1),400)).sum()
            if best is None or e<best[0]: best=(e,n,lon0,MM)
    _,n0,l0,M=best
    if it%3==0 or it==13: print(it,'n',round(n0,3),'lon0',round(l0,1),'matched',int(k.sum()),'median px',round(float(np.median(d[k])),1))
m=('lcc',(n0,l0),M)
r=np.hypot(*(proj(m,L)-P).T)
print('control residuals',' '.join(f'{c[0]}:{r[i]:.0f}' for i,c in enumerate(cp)))
np.save(os.path.join(G,'model.npy'),np.array([n0,l0,*M.ravel()]))
over=img.copy(); CP=proj(m,C)
for x,y in CP.astype(int):
    if 0<=x<3838 and 0<=y<2158: over[y:y+2,x:x+2]=(255,0,255)
Image.fromarray(over.astype(np.uint8)).resize((1920,1080)).save(os.path.join(G,'overlay_coast.png'))
