import sys,os,re
HERE=os.path.dirname(os.path.abspath(__file__)); MP=os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0,MP)
import numpy as np, export_polity_polygons as X
from PIL import Image,ImageDraw,ImageFont
ST=os.path.join(os.environ['TEMP'],'zq_stage'); X.DATA_DIR=ST
T=X.load_tile('125','110')
lon0,lon1,lat0,lat1=112.4,115.2,35.9,38.0; S=1400/(lon1-lon0); k=np.cos(np.radians(37)); W,H=1400,int((lat1-lat0)*S/k)
xy=lambda p:((p[0]-lon0)*S,(lat1-p[1])*S/k)
col={'Zhao':(122,180,146),'Qin':(210,175,150)}
f=ImageFont.truetype('arial.ttf',22); fs=ImageFont.truetype('arial.ttf',16)
for year,name in ((-236.7,'before'),(-236.4,'after')):
    im=Image.new('RGB',(W,H),(225,225,225)); d=ImageDraw.Draw(im,'RGBA')
    for e in T['par_entries']:
        if e['areaType'] not in (1,2) or e['dotPoint'] or not e['polyRefs']: continue
        dr=X.match_date(e['dateRanges'],year)
        if not dr or dr['name'] not in col or X.is_transient(e['polyRefs'],T['pol_by_index']): continue
        ring,_=X.build_combined_ring(e['polyRefs'],T['cst_by_index'],T['pol_by_index']); g=X.ring_to_polygon(ring,[0])
        for p in getattr(g,'geoms',[g]):
            d.polygon([xy(q) for q in p.exterior.coords],fill=col[dr['name']]+(255,))
    for i,b in T['pol_by_index'].items():
        if any(a<=year<=c for a,c in b['dateRanges'] if a>-9000) and b['polyType']==1:
            pts=[xy(q) for q in b['points']]
            if any(0<=x<=W and 0<=y<=H for x,y in pts): d.line(pts,fill=(0,0,0,255),width=3)
    for c,p in {'Ye':(114.62,36.30),'Yanyu':(113.57,37.33),'Handan':(114.49,36.61)}.items():
        x,y=xy(p); d.ellipse([x-6,y-6,x+6,y+6],fill='black'); d.text((x+10,y),c,fill='black',font=f,anchor='lm')
    d.text((10,10),'%s: year %.1f (black = borders drawn)'%(name,year),fill='black',font=f)
    im.save(MP+'/exports/qin_zhao236_%s.png'%name)
