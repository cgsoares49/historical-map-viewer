import os,sys
sys.path.insert(0,'.'); sys.path.insert(0,'tools/content_tools')
src=open('tools/content_tools/histodome_compare.py').read()
exec(src.split("# plot")[0].replace('print(','(lambda *a,**k:None)('))
Z=O['Zhao']; Q=O['Qin']
line1=[(113.55,37.66),(113.68,37.50),(113.74,37.15),(113.55,36.88),(113.40,36.68)]
line2=[(113.65,36.55),(114.10,36.50),(114.55,36.42),(114.98,36.34)]
P1=Polygon(line1+[(112.4,36.6),(112.4,37.66)]); P2=Polygon(line2+[(114.98,35.7),(113.65,35.7)])
loss=[Z.intersection(P1),Z.intersection(P2)]
for i,g in enumerate(loss,1):
    ps=[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and km2(p)>5]
    print('cut',i,'km2',[round(km2(p)) for p in ps])
L=unary_union(loss)
for c,p in cities.items(): print(c,'-> Qin' if L.contains(Point(p)) else 'stays', round(min(Point(p).distance(__import__('shapely').LineString(l)) for l in (line1,line2))*100),'km from line')
lon0,lon1,lat0,lat1=112.4,115.4,35.7,38.1
S=1400/(lon1-lon0); k=np.cos(np.radians(37)); W,H=1400,int((lat1-lat0)*S/k)
xy=lambda p:((p[0]-lon0)*S,(lat1-p[1])*S/k)
im=Image.new('RGB',(W,H),(225,225,225)); dr=ImageDraw.Draw(im,'RGBA')
f=ImageFont.truetype('arial.ttf',24); fs=ImageFont.truetype('arial.ttf',18)
def fill(g,c,o=(0,0,0,255),w=1):
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        pts=[xy(q) for q in p.exterior.coords]; dr.polygon(pts,fill=c); dr.line(pts,fill=o,width=w)
fill(Q,(210,175,150,255)); fill(Z,(122,180,146,255),w=2); fill(L,(255,210,0,170))
for ln in (line1,line2):
    dr.line([xy(q) for q in ln],fill=(210,0,0,255),width=4)
    for q in ln:
        x,y=xy(q)
        if lat0<q[1]<lat1:
            dr.ellipse([x-5,y-5,x+5,y+5],fill=(210,0,0)); dr.text((x+9,y-12),'%.2f, %.2f'%q,fill=(130,0,0),font=fs,anchor='lm')
for c,p in cities.items():
    x,y=xy(p); dr.ellipse([x-7,y-7,x+7,y+7],fill='black'); dr.text((x+11,y+8),c,fill='black',font=f,anchor='lm')
for t,p in (('Zhao',(114.4,37.5)),('Qin',(112.8,36.3))): dr.text(xy(p),t,fill='black',font=f,anchor='mm')
dr.text((10,20),'Red = proposed cut; yellow = Zhao to Qin at -236.5; fills = your map at -236.7',fill='black',font=f)
im.save('exports/qin_zhao236_cut.png')
