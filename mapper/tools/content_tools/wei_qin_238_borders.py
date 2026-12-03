import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, pol_set_ranges, locate_pol
M="C:/My stuff/mapper"; EXP="C:/My stuff/ClaudeTest/mapper/exports"; XS=-238.5
JOBS={"110":[564,565,566],"115":[405,430,435,445,491]}
for lo,pols in JOBS.items():
    src=M+"/pols/125/POL%s.PRN"%lo; L=load(src)
    for n in pols:
        rs=[(a,b) for a,b,_ in locate_pol(L)[n]["ranges"]]; a,b=rs[-1]; assert b==-1.0 and a<XS,(lo,n,rs)
        L=pol_set_ranges(L,n,rs[:-1]+[(a,XS)])
    dst=EXP+"/POL%s_125_wei238_borders_draft.PRN"%lo; save(dst,L)
    A=X.parse_cst_pol_full(X.read_lines(src)); B=X.parse_cst_pol_full(X.read_lines(dst)); raw=open(dst,"rb").read()
    diff=[k for k in A if A[k]!=B[k]]
    print("POL 125/%s: blocks %d -> %d | changed %s (expected %s) | geometry unchanged %s | bareLF %d last %d"%(lo,len(A),len(B),diff,pols,all(A[k]["points"]==B[k]["points"] for k in A),raw.count(b"\n")-raw.count(b"\r\n"),raw[-1]))
    for k in pols: print("   POL %d: %s -> %s"%(k,A[k]["dateRanges"][1:],B[k]["dateRanges"][1:]))
