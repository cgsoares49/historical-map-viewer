import sys,os,pickle,math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
M=r"C:\My stuff\mapper"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"; TMP=os.environ["TMPD"]
R=pickle.load(open(TMP+"/comb_rings.pkl","rb")); ER,WR=R["ER"],R["WR"]
def digin(name,ring): open(EXP+"\\"+name+".txt","w",newline="").write("%d\n"%len(ring)+"".join("%.4f , %.4f\n"%q for q in ring))
digin("carthage0238_1a",ER); digin("carthage0238_1b",WR)
def pol_draft(tile,dst,ring):
    src=M+r"\pols\125\POL%s.PRN"%tile; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a")
    body=raw[:-1].split(b"\r\n")[:-1]; cnt=int(body[0]); body[0]=body[0].replace(str(cnt).encode(),str(cnt+1).encode())
    new=[b" 1             %d "%(cnt+1),b" 1 ",b" -9999.0  ,   -9998.0",b"%d"%len(ring)]+[("%.4f , %.4f"%q).encode() for q in ring]
    open(dst,"wb").write(b"\r\n".join(body+new)+b"\r\n\x1a"); return cnt+1
def par_draft(tile,dst,a,b,name,col,pol):
    src=M+r"\polareas\125\PAR%s.ASC"%tile; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a")
    E=X.parse_par_full(X.read_lines(src)); cnt=len(E); assert max(e["entryIndex"] for e in E)==cnt
    body=raw[:-1].split(b"\r\n")[:-1]; assert body[0].strip()==str(cnt).encode(); body[0]=body[0].replace(str(cnt).encode(),str(cnt+1).encode())
    new=[" %d "%(cnt+1),"   1"," 1 ","%.1f   ,   %.1f"%(a,b),name,"%d"%col," 1 ","   %d  ,  0"%(1000+pol)]
    open(dst,"wb").write(b"\r\n".join(body+[l.encode() for l in new])+b"\r\n\x1a"); return cnt+1
p10=pol_draft("010",EXP+r"\POL010_125_carthage238_1_draft.PRN",ER); p05=pol_draft("005",EXP+r"\POL005_125_carthage238_1_draft.PRN",WR)
N="Carthage - Army of Hamilcar Barca and Hanno"
a10=par_draft("010",EXP+r"\PAR010_125_carthage238_1_draft.ASC",-238.8,-238.6,N,65,p10); a05=par_draft("005",EXP+r"\PAR005_125_carthage238_1_draft.ASC",-238.8,-238.6,N,65,p05)
print("POL 125/10 #%d  125/5 #%d | PAR 125/10 #%d  125/5 #%d"%(p10,p05,a10,a05))
open(EXP+r"\transients_rows_carthage238_1.tsv","w",newline="").write("6126\t11/27/2026\tcarthage0238_1a&b\t-238.8	-238.6	exp of combined army to Bagradas battle site\t125/10\t%d\t%d\t125/5\t%d\t%d\r\n"%(p10,a10,p05,a05))
# verification
for tile,pd,rd,new in (("010",EXP+r"\POL010_125_carthage238_1_draft.PRN",EXP+r"\PAR010_125_carthage238_1_draft.ASC",p10),("005",EXP+r"\POL005_125_carthage238_1_draft.PRN",EXP+r"\PAR005_125_carthage238_1_draft.ASC",p05)):
    A=X.parse_cst_pol_full(X.read_lines(M+r"\pols\125\POL%s.PRN"%tile)); B=X.parse_cst_pol_full(X.read_lines(pd)); d=open(pd,"rb").read()
    print("POL",tile,len(A),"->",len(B),"old unchanged",all(A[k]==B[k] for k in A),"new",B[new]["dateRanges"],len(B[new]["points"]),"CRLF",d.count(b"\r\n"),"bareLF",d.count(b"\n")-d.count(b"\r\n"),"last",d[-1])
    pp=M+r"\polareas\125\PAR%s.ASC"%tile; Ea=X.parse_par_full(X.read_lines(pp)); Eb=X.parse_par_full(X.read_lines(rd)); d2=open(rd,"rb").read()
    e=Eb[-1]; print("PAR",tile,len(Ea),"->",len(Eb),"old unchanged",Ea==Eb[:len(Ea)],"new #%d"%e["entryIndex"],e["polyRefs"],[(r["from"],r["to"],r["name"],r["colorIndex"]) for r in e["dateRanges"]],"CRLF",d2.count(b"\r\n"),"bareLF",d2.count(b"\n")-d2.count(b"\r\n"),"last",d2[-1])
# preview
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); from iwa_lib import parse_iwa
fig,ax=plt.subplots(figsize=(11,6)); ax.set_aspect(1/math.cos(math.radians(36.8)))
for t in ("005","010"):
    for g in parse_iwa(M+r"\inwaters\125\IWA%s.PRN"%t):
        p=g[0]["pts"]
        if len(p)>2 and 9.3<max(q[0] for q in p) and min(q[0] for q in p)<10.5 and 36.3<max(q[1] for q in p) and min(q[1] for q in p)<37.2: ax.fill(*zip(*p),color="#9cc8e8")
for t,k in (("010",1),("005",15)):
    C=X.parse_cst_pol_full(X.read_lines(M+r"\coasts\125\CST%s.PRN"%t))[k]["points"]; ax.plot(*zip(*C),color="k",lw=.8)
P188=X.parse_cst_pol_full(X.read_lines(M+r"\pols\125\POL010.PRN"))[333]["points"]; ax.fill(*zip(*P188),color="#d9a0a0",alpha=.8,label="Bagradas mouth mass (POL 333)")
ax.fill(*zip(*ER),color="#c0392b",alpha=.55,label="army east piece (POL 125/10 #%d)"%p10); ax.fill(*zip(*WR),color="#e67e22",alpha=.55,label="army west piece (POL 125/5 #%d)"%p05)
ax.axvline(10.0,color="gray",ls="--",lw=.8); ax.plot([10,10],[37.0228,37.1007],"b-",lw=2)
ax.plot(9.6,36.65,"k*",ms=12); ax.annotate("Medjez el Bab",(9.6,36.65),(9.62,36.58)); ax.annotate("Tunis",(10.156,36.836),(10.2,36.9))
ax.set_xlim(9.35,10.45); ax.set_ylim(36.45,37.25); ax.legend(loc="lower right",fontsize=8); ax.set_title("carthage0238_1 combined army: Bagradas mouth -> Medjez el Bab (-238.8..-238.6)")
fig.savefig(EXP+r"\carthage0238_1_preview.png",dpi=110,bbox_inches="tight")
