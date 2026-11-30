import sys,os,pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
M=r"C:\My stuff\mapper"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"; TMP=os.environ["TMPD"]
S=pickle.load(open(TMP+"/pir_snakes.pkl","rb"))
specs=[("A","aetolia0238_1",-238.5,-238.4,"naval exp of Aetolian pirates from (Aulis) to Rhamnous in Attica"),("B","aetolia0238_2",-238.4,-238.3,"ext naval exp of Aetolian pirates from Rhamnous to (guess) Cydonia in Crete, prisoners to be sold")]
for k,fn,a,b,d in specs:
    ring=S[k]["ring"]; open(EXP+"\\"+fn+".txt","w",newline="").write("%d\n"%len(ring)+"".join("%.4f , %.4f\n"%q for q in ring))
src=M+r"\pols\125\POL020.PRN"; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a")
body=raw[:-1].split(b"\r\n")[:-1]; cnt=int(body[0]); body[0]=body[0].replace(str(cnt).encode(),str(cnt+2).encode()); new=[]; pols={}
for i,(k,fn,a,b,d) in enumerate(specs,1):
    ring=S[k]["ring"]; pols[k]=cnt+i
    new+=[b" 1             %d "%(cnt+i),b" 1 ",b" -9999.0  ,   -9998.0",b"%d"%len(ring)]+[("%.4f , %.4f"%q).encode() for q in ring]
open(EXP+r"\POL020_125_aetolia238_pirates_draft.PRN","wb").write(b"\r\n".join(body+new)+b"\r\n\x1a")
src=M+r"\polareas\125\PAR020.ASC"; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a")
E_=X.parse_par_full(X.read_lines(src)); pc=len(E_); assert max(e["entryIndex"] for e in E_)==pc
body=raw[:-1].split(b"\r\n")[:-1]; assert body[0].strip()==str(pc).encode(); body[0]=body[0].replace(str(pc).encode(),str(pc+2).encode()); new=[]; pars={}
for i,(k,fn,a,b,d) in enumerate(specs,1):
    pars[k]=pc+i
    new+=[" %d "%(pc+i),"   1"," 1 ","%.1f   ,   %.1f"%(a,b),"Aetolian League - Naval expedition","4"," 1 ","   %d  ,  0"%(1000+pols[k])]
open(EXP+r"\PAR020_125_aetolia238_pirates_draft.ASC","wb").write(b"\r\n".join(body+[l.encode() for l in new])+b"\r\n\x1a")
print("POL 125/20",pols,"PAR 125/20",pars)
with open(EXP+r"\transients_rows_aetolia238_pirates.tsv","w",newline="") as f:
    for j,(k,fn,a,b,d) in enumerate(specs):
        f.write("%d\t11/29/2026\t%s\t%s\t%s\t%s\t125/20\t%d\t%d\r\n"%(6131+j,fn,a,b,d,pols[k],pars[k]))
A=X.parse_cst_pol_full(X.read_lines(src.replace("polareas","pols").replace("PAR020.ASC","POL020.PRN"))); B=X.parse_cst_pol_full(X.read_lines(EXP+r"\POL020_125_aetolia238_pirates_draft.PRN")); d=open(EXP+r"\POL020_125_aetolia238_pirates_draft.PRN","rb").read()
print("POL",len(A),"->",len(B),"old unchanged",all(A[k]==B[k] for k in A),[(n,B[n]["dateRanges"],len(B[n]["points"])) for n in pols.values()],"CRLF",d.count(b"\r\n"),"bareLF",d.count(b"\n")-d.count(b"\r\n"),"last",d[-1])
Eb=X.parse_par_full(X.read_lines(EXP+r"\PAR020_125_aetolia238_pirates_draft.ASC")); d=open(EXP+r"\PAR020_125_aetolia238_pirates_draft.ASC","rb").read()
print("PAR",len(E_),"->",len(Eb),"old unchanged",E_==Eb[:len(E_)],[(e["entryIndex"],e["polyRefs"],[(r["from"],r["to"],r["name"],r["colorIndex"]) for r in e["dateRanges"]]) for e in Eb[-2:]],"CRLF",d.count(b"\r\n"),"bareLF",d.count(b"\n")-d.count(b"\r\n"),"last",d[-1])
