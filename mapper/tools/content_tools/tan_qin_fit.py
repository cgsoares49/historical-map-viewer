import numpy as np, glob, os, sys
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import least_squares
S={
2:dict(top={100:120,102:302,104:484,106:666,108:848,110:1029,112:1211,114:1394},bot={100:52,102:254,104:454,106:656,108:859,110:1060,112:1263,114:1464},lat={40:187,38:427,36:668,34:908}),
3:dict(top=dict(zip(range(110,124),[27,141,254,367,480,594,707,820,935,1048,1161,1275,1390,1504])),bot=dict(zip(range(111,123),[90,213,336,461,582,706,830,952,1075,1198,1322,1446])),lat={38:92,37:236,36:381,35:524,34:668,33:811,32:954}),
4:dict(top={110:66,112:245,114:424,116:602,118:779,120:956,122:1135,124:1314,126:1492},bot={112:188,114:386,116:584,118:782,120:980,122:1179,124:1377},lat={42:135,40:379,38:621,36:863}),
5:dict(top={100:161,104:361,108:561,112:760,116:959,120:1159,124:1359},bot={100:45,104:286,108:524,112:764,116:1003,120:1242,124:1481},lat={32:122,28:365,24:608,20:853})}
def fwd(p,lon,lat):
    lon0,n,cx,cy,rho0,k=p; rho=rho0-k*(lat-35); th=n*np.radians(lon-lon0); return cx+rho*np.sin(th), cy+rho*np.cos(th)
def inv(p,x,y):
    lon0,n,cx,cy,rho0,k=p; rho=np.hypot(x-cx,y-cy); th=np.arctan2(x-cx,y-cy); return lon0+np.degrees(th/n), 35+(rho0-rho)/k
out={}
for i,s in S.items():
    im=Image.open(r'C:\My stuff\ClaudeTest\mapper\exports\tan_qin\%02d.jpg'%i).convert('RGB'); W,H=im.size
    mer=[(l,x,17) for l,x in s['top'].items()]+[(l,x,H-18) for l,x in s['bot'].items()]
    par=[(l,x,y) for l,y in s['lat'].items() for x in (18,W-19)]
    def res(p):
        lon0,n,cx,cy,rho0,k=p
        r=[(np.arctan2(x-cx,y-cy)-n*np.radians(l-lon0))*np.hypot(x-cx,y-cy) for l,x,y in mer]
        r+=[np.hypot(x-cx,y-cy)-(rho0-k*(l-35)) for l,x,y in par]
        return np.array(r)
    lons=sorted(s['top']); lon0=np.mean(lons)
    pxlon=(s['top'][lons[-1]]-s['top'][lons[0]])/(lons[-1]-lons[0])
    la=sorted(s['lat']); k=abs(s['lat'][la[-1]]-s['lat'][la[0]])/(la[-1]-la[0])
    cy=-10000; rho0=np.interp(35,la,[s['lat'][q] for q in la]) if la[0]<=35<=la[-1] else s['lat'][la[0]]+k*(la[0]-35)
    rho0=rho0-cy; n=pxlon/rho0/np.radians(1)
    r=least_squares(res,[lon0,n,W/2,cy,rho0,k],x_scale=[1,0.05,10,500,500,1],loss='soft_l1',f_scale=3)
    out[i]=r.x; rr=res(r.x); print('sheet',i,'rms px %.1f max %.1f'%(np.sqrt((rr**2).mean()),np.abs(rr).max()),'n=%.3f k=%.1f px/deg'%(r.x[1],r.x[5]))
np.save('C:/My stuff/ClaudeTest/mapper/exports/tan_qin/tan_params.npy',out,allow_pickle=True)
