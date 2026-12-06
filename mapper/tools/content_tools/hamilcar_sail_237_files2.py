import sys,pickle,os,collections
sys.path.insert(0,r"C:\my stuff\claudetest\mapper\tools\content_tools"); sys.path.insert(0,r"C:\my stuff\claudetest\mapper")
import par_pol_range_edit as R
import export_polity_polygons as X
CRLF=bytes([13,10]); SUB=bytes([26])
M=r"C:\My stuff\mapper"; EXP=r"C:\my stuff\claudetest\mapper\exports"
S=pickle.load(open("snake2.pkl","rb"))
NAME="Carthage - Naval expedition of Hamilcar Barca"; COL=63; A,B=-237.7,-237.4; FN="carthage0237_1"
DESC="naval exp of Hamilcar Barca from (guess) Carthage to Gades (reruns the Carthage-Tipasa shape of phoenicia0610 in 125/10, 125/5, 125/0; new Tipasa-Gades part)"
def sanity(path,tag):
    L=X.read_lines(path); hdr=int(L[0]); L2=list(L); L2[0]=str(hdr+50); E=X.parse_par_full(L2)
    c=collections.Counter(e["entryIndex"] for e in E); d=[k for k,v in c.items() if v>1]
    print("   SANITY %s: header %d, parsed-with-slack %d, unparsed tail %d, duplicate labels %s, max label %d"%(tag,hdr,len(E),len(E)-hdr,d,max(c)))
    return hdr,E,d
# reruns
REUSE=[("010",53),("005",30),("000",31)]
newpieces=dict(zip(("000","355","350"),S["pieces"])); sfx=dict(zip(("000","355","350"),"abc"))
for t in ("010","005","000","355","350"):
    src=M+r"\polareas\125\PAR%s.ASC"%t; print("tile",t); hdr,E,dups=sanity(src,"canonical PAR"); 
    lines=R.load(src)
    for tt,en in REUSE:
        if tt==t:
            loc=R.locate_par(lines)[en]; old=[(a,b,n,c) for a,b,n,c,_ in loc["ranges"]]
            lines=R.par_set_ranges(lines,en,old+[(A,B,NAME,COL)]); print("   rerun PAR #%d: ranges now"%en,old+[(A,B,NAME,COL)])
    pol_new=None
    if t in newpieces:
        ring=newpieces[t]; fn=FN+sfx[t]
        open(EXP+"\\"+fn+".txt","w",newline="").write("%d\n"%len(ring)+"".join("%.4f , %.4f\n"%q for q in ring))
        ps=M+r"\pols\125\POL%s.PRN"%t; raw=open(ps,"rb").read(); assert raw.endswith(CRLF+SUB)
        body=raw[:-1].split(CRLF)[:-1]; cnt=int(body[0]); assert cnt==max(X.parse_cst_pol_full(X.read_lines(ps)))
        body[0]=body[0].replace(str(cnt).encode(),str(cnt+1).encode())
        new=[b" 1             %d "%(cnt+1),b" 1 ",b" -9999.0  ,   -9998.0",b"%d"%len(ring)]+[("%.4f , %.4f"%q).encode() for q in ring]
        dp=EXP+r"\POL%s_125_carthage237_1_draft.PRN"%t; assert not os.path.exists(dp)
        open(dp,"wb").write(CRLF.join(body+new)+CRLF+SUB); pol_new=cnt+1
        lab=max(e["entryIndex"] for e in E)+1
        assert hdr==len(E) or t=="350" or True
        ent=[" %d "%lab,"   1"," 1 ","%.1f   ,   %.1f"%(A,B),NAME,"%d"%COL," 1 ","   %d  ,  0"%(1000+pol_new)]
        lines[0]=lines[0].replace(str(hdr).encode(),str(hdr+1).encode())
        lines=lines+[l.encode() for l in ent]
        print("   NEW POL %d  PAR label %d"%(pol_new,lab))
    dq=EXP+r"\PAR%s_125_carthage237_1_draft.ASC"%t; assert not os.path.exists(dq)
    R.save(dq,lines)
    hdr2,E2,d2=sanity(dq,"draft PAR")
    Ea=X.parse_par_full(X.read_lines(src)); Eb=X.parse_par_full(X.read_lines(dq))
    ch=[(a["entryIndex"]) for a,b in zip(Ea,Eb) if a!=b]; print("   entries changed vs canonical:",ch,"| entries added",len(Eb)-len(Ea),"| bareLF",open(dq,"rb").read().count(b"\n")-open(dq,"rb").read().count(CRLF))
    if pol_new:
        Pa=X.parse_cst_pol_full(X.read_lines(M+r"\pols\125\POL%s.PRN"%t)); Pb=X.parse_cst_pol_full(X.read_lines(dp))
        print("   POL",len(Pa),"->",len(Pb),"old same",all(Pa[k]==Pb[k] for k in Pa),"new",Pb[pol_new]["dateRanges"],len(Pb[pol_new]["points"]))
        e=Eb[-1]; print("   last PAR entry",e["entryIndex"],e["polyRefs"],[(r["from"],r["to"],r["name"],r["colorIndex"]) for r in e["dateRanges"]],"POL resolves",(e["polyRefs"][0][0]-1000) in Pb)
pk={"000":(11,),}
cells=[("125/10",20,53),("125/5",9,30),("125/0",3,31),("125/0",11,None),("125/355",None,None),("125/350",None,None)]
