import sys, os, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
M=r"C:\My stuff\mapper"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"
ring=pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"tectosages_rings.pkl"),"rb"))["ring"]
open(EXP+r"\galatians0238_1.txt","w",newline="").write("%d\n"%len(ring)+"".join("%.4f , %.4f\n"%q for q in ring))
src=M+r"\pols\125\POL030.PRN"; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a")
body=raw[:-1].split(b"\r\n")[:-1]; cnt=int(body[0]); body[0]=body[0].replace(str(cnt).encode(),str(cnt+1).encode())
new=[b" 1             %d "%(cnt+1),b" 1 ",b" -9999.0  ,   -9998.0",b"%d"%len(ring)]+[("%.4f , %.4f"%q).encode() for q in ring]
open(EXP+r"\POL030_galatians0238_1_draft.PRN","wb").write(b"\r\n".join(body+new)+b"\r\n\x1a")
src2=M+r"\polareas\125\PAR030.ASC"; raw=open(src2,"rb").read(); assert raw.endswith(b"\r\n\x1a")
E=X.parse_par_full(X.read_lines(src2)); pc=len(E); assert max(e["entryIndex"] for e in E)==pc
b2=raw[:-1].split(b"\r\n")[:-1]; assert b2[0].strip()==str(pc).encode(); b2[0]=b2[0].replace(str(pc).encode(),str(pc+1).encode())
ent=[" %d "%(pc+1),"   1"," 1 ","-238.9   ,   -238.8","Galatians - Army of the Tectosages","6"," 1 ","   %d  ,  0"%(1000+cnt+1)]
open(EXP+r"\PAR030_galatians0238_1_draft.ASC","wb").write(b"\r\n".join(b2+[l.encode() for l in ent])+b"\r\n\x1a")
print("POL 125/30 #%d, PAR 125/30 #%d"%(cnt+1,pc+1))
A=X.parse_cst_pol_full(X.read_lines(src)); B=X.parse_cst_pol_full(X.read_lines(EXP+r"\POL030_galatians0238_1_draft.PRN"))
print("POL",len(A),"->",len(B),"old unchanged",all(A[k]==B[k] for k in A),"new",[(k,B[k]["dateRanges"],len(B[k]["points"])) for k in B if k not in A])
Ea=X.parse_par_full(X.read_lines(src2)); Eb=X.parse_par_full(X.read_lines(EXP+r"\PAR030_galatians0238_1_draft.ASC"))
print("PAR",len(Ea),"->",len(Eb),"old unchanged",Ea==Eb[:len(Ea)],[(e["entryIndex"],e["polyRefs"],[(r["from"],r["to"],r["name"],r["colorIndex"]) for r in e["dateRanges"]]) for e in Eb[len(Ea):]])
for f in (r"\POL030_galatians0238_1_draft.PRN",r"\PAR030_galatians0238_1_draft.ASC"):
    d=open(EXP+f,"rb").read(); print(f,"bareLF",d.count(b"\n")-d.count(b"\r\n"),"last",d[-1])
open(EXP+r"\transients_rows_galatians0238_1.tsv","w",newline="").write("6135\t12/1/2026\tgalatians0238_1\t-238.9\t-238.8\texp of Tectosages army from Ancyra to Pessinus\t125/30\t%d\t%d\r\n"%(cnt+1,pc+1))
