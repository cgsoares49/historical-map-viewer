import sys,os,pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
M=r"C:\My stuff\mapper"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"; TMP=os.environ["TMPD"]
ring=pickle.load(open(TMP+"/macedon_naval.pkl","rb"))["ring"]
open(EXP+r"\macedon0238_1.txt","w",newline="").write("%d\n"%len(ring)+"".join("%.4f , %.4f\n"%q for q in ring))
src=M+r"\pols\125\POL020.PRN"; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a")
body=raw[:-1].split(b"\r\n")[:-1]; cnt=int(body[0]); body[0]=body[0].replace(str(cnt).encode(),str(cnt+1).encode())
new=[b" 1             %d "%(cnt+1),b" 1 ",b" -9999.0  ,   -9998.0",b"%d"%len(ring)]+[("%.4f , %.4f"%q).encode() for q in ring]
open(EXP+r"\POL020_125_macedon238_1_draft.PRN","wb").write(b"\r\n".join(body+new)+b"\r\n\x1a"); pol=cnt+1
src=M+r"\polareas\125\PAR020.ASC"; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a")
E_=X.parse_par_full(X.read_lines(src)); pc=len(E_); assert max(e["entryIndex"] for e in E_)==pc
body=raw[:-1].split(b"\r\n")[:-1]; assert body[0].strip()==str(pc).encode(); body[0]=body[0].replace(str(pc).encode(),str(pc+1).encode())
new=[" %d "%(pc+1),"   1"," 1 ","-238.6   ,   -238.5","Kingdom of Macedonia - Naval expedition","17"," 1 ","   %d  ,  0"%(1000+pol)]
open(EXP+r"\PAR020_125_macedon238_1_draft.ASC","wb").write(b"\r\n".join(body+[l.encode() for l in new])+b"\r\n\x1a"); par=pc+1
print("POL 125/20 #%d  PAR 125/20 #%d"%(pol,par))
open(EXP+r"\transients_rows_macedon238_1.tsv","w",newline="").write("6130\t11/29/2026\tmacedon0238_1\t-238.6\t-238.5\tnaval exp of Macedon (mercenaries) from Piraeus to (guess) Nauplia to reinforce Argos\t125/20\t%d\t%d\r\n"%(pol,par))
A=X.parse_cst_pol_full(X.read_lines(M+r"\pols\125\POL020.PRN")); B=X.parse_cst_pol_full(X.read_lines(EXP+r"\POL020_125_macedon238_1_draft.PRN")); d=open(EXP+r"\POL020_125_macedon238_1_draft.PRN","rb").read()
print("POL",len(A),"->",len(B),"old unchanged",all(A[k]==B[k] for k in A),"new",B[pol]["dateRanges"],len(B[pol]["points"]),"CRLF",d.count(b"\r\n"),"bareLF",d.count(b"\n")-d.count(b"\r\n"),"last",d[-1])
Ea=X.parse_par_full(X.read_lines(src)); Eb=X.parse_par_full(X.read_lines(EXP+r"\PAR020_125_macedon238_1_draft.ASC")); d=open(EXP+r"\PAR020_125_macedon238_1_draft.ASC","rb").read(); e=Eb[-1]
print("PAR",len(Ea),"->",len(Eb),"old unchanged",Ea==Eb[:len(Ea)],"new #%d"%e["entryIndex"],e["polyRefs"],[(r["from"],r["to"],r["name"],r["colorIndex"]) for r in e["dateRanges"]],"CRLF",d.count(b"\r\n"),"bareLF",d.count(b"\n")-d.count(b"\r\n"),"last",d[-1])
