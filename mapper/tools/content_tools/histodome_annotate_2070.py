# -*- coding: utf-8 -*-
import csv,sys
from PIL import Image,ImageDraw,ImageFont
sys.stdout.reconfigure(encoding='utf-8')
SRC=r'C:\My stuff\HISTORY\downloaded maps\new Histodome pre_Qin China\2070.png'
OUT=r'C:\my stuff\claudetest\mapper\exports\histodome_2070BC_annotated.png'
CSV=r'C:\my stuff\claudetest\mapper\exports\histodome_2070BC_labels.csv'
F=2560/2420
# chars, english, type, note, [boxes in displayed coords], certainty
L=[
('獯鬻','Xunyu','people','northern people; later linked to the Xiongnu',[(1105,495,1185,528)],'sure'),
('畎夷','Quanyi','people','western Yi; later linked to the Quanrong',[(1052,585,1085,620),(1116,585,1146,620)],'sure'),
('羌','Qiang','people','western herding people',[(763,592,794,622)],'sure'),
('氐','Di','people','western people',[(888,843,916,868)],'likely'),
('褒','Bao','clan-state','upper Han River (Hanzhong)',[(1056,830,1080,854)],'sure'),
('有扈氏','Youhu clan','clan-state','fought Yu\'s son Qi at Gan',[(1140,726,1162,748),(1140,758,1162,782),(1140,792,1162,816)],'sure'),
('邰','Tai','clan-state','home of Hou Ji, Zhou ancestor',[(1116,763,1137,784)],'likely'),
('商','Shang','clan-state','predynastic Shang',[(1420,474,1446,500)],'sure'),
('有易氏','Youyi clan','clan-state','north of the lower Yellow River',[(1497,420,1560,442)],'sure'),
('河伯氏','Hebo clan','clan-state','"Lord of the River" clan',[(1511,461,1575,482)],'sure'),
('有鬲氏','Youge clan','clan-state','鬲 is read Ge here',[(1516,513,1580,533)],'sure'),
('有穷氏','Youqiong clan','clan-state','people of the archer Yi',[(1524,532,1588,551)],'sure'),
('寒','Han','clan-state','state of Han Zhuo',[(1686,551,1706,571)],'sure'),
('季则','Jize (Ji Ce)','clan-state','Zuozhuan 季萴: early holder of the Qi area',[(1636,562,1678,586)],'likely'),
('莱夷','Lai Yi','people','Shandong peninsula',[(1734,515,1795,547)],'sure'),
('有施氏','Youshi clan','clan-state','clan of Mo Xi',[(1622,634,1682,656)],'sure'),
('东夷','Dong Yi','people (region)','"Eastern Yi", spread north-south',[(1683,629,1710,662),(1682,729,1710,763)],'sure'),
('徐','Xu','clan-state','Xu people, north of the Huai',[(1666,778,1696,806)],'sure'),
('淮夷','Huai Yi','people','Yi of the Huai River',[(1668,826,1700,858),(1706,803,1740,836)],'sure'),
('观','Guan','clan-state','Xia-era state on the Yellow River',[(1479,635,1498,651)],'likely'),
('昆吾','Kunwu','clan-state','powerful ally of Xia',[(1464,651,1503,674)],'sure'),
('顾','Gu','clan-state','later destroyed by Tang',[(1509,647,1530,668)],'sure'),
('仍','Reng','clan-state','有仍氏, near Jining',[(1566,665,1588,686)],'sure'),
('薛','Xue','clan-state','near Tengzhou',[(1598,688,1620,710)],'sure'),
('缗','Min','clan-state','有缗氏, near Jinxiang',[(1547,678,1567,699)],'likely'),
('费','Bi','clan-state','费 is read Bi as a place name',[(1561,694,1579,712)],'sure'),
('三朡','Sanzong','clan-state','later destroyed by Tang',[(1504,681,1538,701)],'likely'),
('莘','Shen','clan-state','有莘氏',[(1506,699,1529,718)],'sure'),
('葛','Ge','clan-state','Tang\'s first conquest',[(1501,720,1522,742)],'sure'),
('虞','Yu','clan-state','descendants of Shun (not Yu the Great)',[(1532,719,1555,742)],'sure'),
('大彭','Dapeng','clan-state','near Xuzhou',[(1590,727,1634,751)],'sure'),
('邳','Pi','clan-state','near Pizhou',[(1641,728,1662,751)],'likely'),
('夏','Xia','dynasty (polity)','the dynasty itself; darker yellow is its core',[(1290,708,1334,752)],'sure'),
('平阳','Pingyang','city','traditional capital of Yao',[(1281,651,1296,669),(1299,651,1318,669)],'sure'),
('皮氏','Pishi','clan / town','near Hejin',[(1246,672,1278,690)],'likely'),
('董','Dong','clan-state','southern Shanxi',[(1291,678,1311,698)],'sure'),
('安邑','Anyi','city','Xia capital, near Xiaxian',[(1250,699,1269,719),(1270,699,1286,719)],'sure'),
('温','Wen','clan-state','north bank of the Yellow River',[(1376,705,1395,723)],'sure'),
('斟鄩氏','Zhenxun clan','clan-state','near Luoyang (Erlitou area)',[(1366,723,1422,744)],'sure'),
('洛','Luo','clan-state','named for the Luo River',[(1345,731,1364,751)],'sure'),
('阳城','Yangcheng','city','Yu\'s capital, near Dengfeng',[(1382,748,1401,768),(1402,748,1421,768)],'sure'),
('崇','Chong','clan-state','fief of Gun, Yu\'s father',[(1333,757,1353,777)],'sure'),
('吕','Lü','clan-state','near Nanyang',[(1356,838,1378,860)],'sure'),
('英氏','Ying clan','clan-state','Huai region',[(1557,911,1590,932)],'sure'),
('六','Lu','clan-state','六 is read Lu here; Lu\'an',[(1593,897,1612,914)],'sure'),
('南巢氏','Nanchao clan','clan-state','near Lake Chao',[(1620,929,1680,950)],'sure'),
('三苗','Sanmiao','people','middle Yangzi',[(1486,1012,1515,1042),(1558,992,1590,1023)],'sure'),
]
CITY={'平阳':(1298,649),'安邑':(1289,708),'阳城':(1400,749)}
src=Image.open(SRC).convert('RGB'); px=src.load()
def dark(box):
    x0,y0,x1,y1=[int(v*F) for v in box]
    pts=[(x,y) for x in range(x0,x1) for y in range(y0,y1) if sum(px[x,y])<270]
    if not pts: print('NO INK',box); return (x0,y0,x1,y1)
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    return (min(xs),min(ys),max(xs),max(ys))
rows=[]
for i,(ch,en,ty,note,boxes,cert) in enumerate(L,1):
    bb=[dark(b) for b in boxes]
    u=(min(b[0] for b in bb),min(b[1] for b in bb),max(b[2] for b in bb),max(b[3] for b in bb))
    # two-part names spread far apart: anchor on first part
    far=ch in('东夷',)
    c=((bb[0][0]+bb[0][2])//2,(bb[0][1]+bb[0][3])//2) if far else ((u[0]+u[2])//2,(u[1]+u[3])//2)
    city=CITY.get(ch); city=(round(city[0]*F),round(city[1]*F)) if city else None
    rows.append(dict(n=i,ch=ch,en=en,ty=ty,note=note,cert=cert,x=c[0],y=c[1],bb=bb,city=city))

S=2
big=src.resize((2560*S,1600*S),Image.LANCZOS)
PW=1900
canvas=Image.new('RGB',(2560*S+PW,1600*S),'white'); canvas.paste(big,(0,0))
d=ImageDraw.Draw(canvas)
FT=r'C:\Windows\Fonts\msyh.ttc'; FB=r'C:\Windows\Fonts\msyhbd.ttc'
f=ImageFont.truetype(FB,30); fl=ImageFont.truetype(FT,32); fh=ImageFont.truetype(FB,44)
occ=[tuple(v*S for v in b) for r in rows for b in r['bb']]
for r in rows:
    if r['city']:
        x,y=r['city'][0]*S,r['city'][1]*S; occ.append((x-14,y-14,x+14,y+14))
def hit(a,b,m=3): return not(a[2]+m<b[0] or b[2]+m<a[0] or a[3]+m<b[1] or b[3]+m<a[1])
for r in sorted(rows,key=lambda r:(r['ty']!='dynasty (polity)',r['x'])):
    t=f"{r['n']} {r['en'].split(' (')[0]}"+('' if r['cert']=='sure' else '?')
    w=d.textlength(t,font=f)+10; h=38
    b=[v*S for v in r['bb'][0]]
    for bx in r['bb'][1:]:
        if r['ch']!='东夷' and r['ch'] not in('三苗','畎夷','淮夷'):
            b=[min(b[0],bx[0]*S),min(b[1],bx[1]*S),max(b[2],bx[2]*S),max(b[3],bx[3]*S)]
    cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    best=None
    for gap in range(2,600,8):
        for p in [(cx-w/2,b[3]+gap),(cx-w/2,b[1]-h-gap),(b[2]+gap,cy-h/2),(b[0]-w-gap,cy-h/2),
                  (b[2]+gap,b[3]+gap),(b[0]-w-gap,b[3]+gap),(b[2]+gap,b[1]-h-gap),(b[0]-w-gap,b[1]-h-gap)]:
            bx=(p[0],p[1],p[0]+w,p[1]+h)
            if not any(hit(bx,o) for o in occ): best=(bx,gap); break
        if best: break
    bx,gap=best; occ.append(bx)
    if gap>12:
        qx=min(max(cx,bx[0]),bx[2]); qy=min(max(cy,bx[1]),bx[3])
        d.line([(cx,cy),(qx,qy)],fill=(200,0,0),width=2)
    col=(170,0,0) if r['ty']=='city' else (0,60,150) if r['ty'].startswith('people') else (20,20,20)
    d.rectangle(bx,fill='white',outline=col,width=2); d.text((bx[0]+5,bx[1]-2),t,font=f,fill=col)
# header translations
for y,t in [(150,'Music: "Great Tang Unrivaled" - Breaking the Formation'),(640,'2070 BC'),(750,'Year 1 of Yu of Xia'),(860,'Xia dynasty founded'),(970,'Yu makes Yangcheng his capital')]:
    Y=round(y*F)*S
    if y==150: Y=round(172*F)*S
    else: Y=round({640:612,750:716,860:822,970:928}[y]*F)*S
    d.text((60,Y),t,font=fh,fill=(0,90,0))
X=2560*S+30; y=20
d.text((X,y),'Histodome, 2070 BC  ( ? = less certain; x,y = original pixels )',font=fh,fill='black'); y+=80
d.line([(2560*S,0),(2560*S,3200)],fill='black',width=4)
step=(3200-y-20)//len(rows)
for r in rows:
    col=(170,0,0) if r['ty']=='city' else (0,60,150) if r['ty'].startswith('people') else (20,20,20)
    d.text((X,y),str(r['n']),font=fl,fill=col); d.text((X+80,y),r['ch'],font=fl,fill=col)
    d.text((X+250,y),r['en']+('' if r['cert']=='sure' else ' ?'),font=fl,fill=col)
    d.text((X+620,y),r['ty'],font=fl,fill=col); d.text((X+960,y),f"{r['x']}, {r['y']}",font=fl,fill=col)
    d.text((X+1190,y),r['note'],font=ImageFont.truetype(FT,27),fill=col); y+=step
canvas.save(OUT)
with open(CSV,'w',newline='',encoding='utf-8-sig') as fo:
    w=csv.writer(fo); w.writerow(['n','chinese','translation','type','x','y','city_dot_x','city_dot_y','certainty','note'])
    for r in rows:
        w.writerow([r['n'],r['ch'],r['en'],r['ty'],r['x'],r['y'],*(r['city'] or ('','')),r['cert'],r['note']])
for r in rows: print(r['n'],r['ch'],r['en'],r['x'],r['y'],r['city'] or '')
canvas.crop((1100*S,380*S,1950*S,1020*S)).save('check.png')
