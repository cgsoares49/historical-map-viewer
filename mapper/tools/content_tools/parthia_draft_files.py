import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, locate_par
M=r"C:\My stuff\mapper"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"
ring=pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"arsaces_rings.pkl"),"rb"))["ring"]
# digin
open(EXP+r"\parthia0238_1.txt","w",newline="").write("%d\n"%len(ring)+"".join("%.4f , %.4f\n"%q for q in ring))
# POL 125/055: append one transient block
src=M+r"\pols\125\POL055.PRN"; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a")
body=raw[:-1].split(b"\r\n")[:-1]; cnt=int(body[0]); body[0]=body[0].replace(str(cnt).encode(),str(cnt+1).encode())
new=[b" 1             %d "%(cnt+1),b" 1 ",b" -9999.0  ,   -9998.0",b"%d"%len(ring)]+[("%.4f , %.4f"%q).encode() for q in ring]
open(EXP+r"\POL055_125_parthia238_draft.PRN","wb").write(b"\r\n".join(body+new)+b"\r\n\x1a"); polno=cnt+1
# PAR: revolt -> Parthia at -238.5 in the nine entries; plus the army entry in 125/055
X_SPLIT=-238.5
NINE={("120","050"):[93,96],("120","055"):[42],("120","060"):[56],("125","050"):[47,49],("125","055"):[27],("125","060"):[33]}
for (lat,lo),ents in NINE.items():
    p=M+r"\polareas\%s\PAR%s.ASC"%(lat,lo); lines=load(p); loc=locate_par(lines)
    for e in ents:
        rs=[(a,b,n,c) for a,b,n,c,_ in loc[e]["ranges"]]; assert rs[-1]==(-245.5,-1.0,"Revolt",0),(lat,lo,e,rs[-1])
        lines=par_set_ranges(lines,e,rs[:-1]+[(-245.5,X_SPLIT,"Revolt",0),(X_SPLIT,-1.0,"Parthia",0)])
        loc=locate_par(lines)
    if (lat,lo)==("125","055"):
        E=X.parse_par_full(X.read_lines(p)); pc=len(E); assert max(e["entryIndex"] for e in E)==pc
        first=[i for i,l in enumerate(lines) if l.strip()][0]; assert lines[first].strip()==str(pc).encode()
        lines[first]=lines[first].replace(str(pc).encode(),str(pc+1).encode())
        # drop trailing blank lines? keep file as is; append entry
        lines+= [b" %d "%(pc+1),b"   1",b" 1 ",b"-238.6   ,   -238.4",b"Parthia - Army",b"2",b" 1 ",b"   %d  ,  0"%(1000+polno)]
        parno=pc+1
    save(EXP+r"\PAR%s_%s_parthia238_draft.ASC"%(lo,lat),lines)
print("POL 125/055 #%d, PAR 125/055 #%d"%(polno,parno))
# verification
print("\n== verification")
A=X.parse_cst_pol_full(X.read_lines(src)); B=X.parse_cst_pol_full(X.read_lines(EXP+r"\POL055_125_parthia238_draft.PRN"))
print("POL055: %d -> %d | old unchanged %s | new %s"%(len(A),len(B),all(A[k]==B[k] for k in A),[(k,B[k]["dateRanges"],len(B[k]["points"])) for k in B if k not in A]))
for (lat,lo),ents in NINE.items():
    p=M+r"\polareas\%s\PAR%s.ASC"%(lat,lo); d=EXP+r"\PAR%s_%s_parthia238_draft.ASC"%(lo,lat)
    Ea=X.parse_par_full(X.read_lines(p)); Eb=X.parse_par_full(X.read_lines(d)); raw2=open(d,"rb").read()
    changed=[(a["entryIndex"]) for a,b in zip(Ea,Eb) if a!=b]
    print("%s/%s: entries %d -> %d | changed %s (expected %s) | bareLF %d last byte %d"%(lat,lo,len(Ea),len(Eb),changed,ents,raw2.count(b"\n")-raw2.count(b"\r\n"),raw2[-1]))
    for e in Eb:
        if e["entryIndex"] in ents: print("    #%d last ranges %s"%(e["entryIndex"],[(r["from"],r["to"],r["name"],r["colorIndex"]) for r in e["dateRanges"][-3:]]))
    if (lat,lo)==("125","055"):
        n=Eb[-1]; print("    new #%d refs %s %s transient %s"%(n["entryIndex"],n["polyRefs"],[(r["from"],r["to"],r["name"],r["colorIndex"]) for r in n["dateRanges"]],B[polno]["dateRanges"]==[(-9999.0,-9998.0)]))
rowt="6140\t12/2/2026\tparthia0238_1\t-238.6\t-238.4\texp of Parni (Arsaces) army from the steppe N of the Kopet Dag (guess) to Asaak in Astauene (guess)\t125/55\t%d\t%d\r\n"%(polno,parno)
open(EXP+r"\transients_rows_parthia0238_1.tsv","w",newline="").write(rowt)
act=("13092\t\t-238.6\tparthia0238_1\texp of Parni (Arsaces) army from the steppe N of the Kopet Dag (guess) to Asaak in Astauene (guess)\t-238.4\t125/55\t\t\t\r\n"
     "13093\t\t-238.5\t\tend of Revolt in E Persia (Seleucid Parthia area); all revolt-held territory passes to Parthia (for now; to be partitioned in -237)\t\t120/50\t120/55\t120/60\t125/50 125/55 125/60\r\n")
open(EXP+r"\actions_rows_parthia238_proposed.tsv","w",newline="").write(act)
