import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par
import niw_lib
M="C:/My stuff/mapper"; EXP="C:/My stuff/ClaudeTest/mapper/exports"; XS=-238.5
def last_ranges(lines,e): return [(a,b,n,c) for a,b,n,c,_ in locate_par(lines)[e]["ranges"]]
def to_qin(lines,e):          # wholly-north entry: last Wei range -> Wei until XS, Qin after
    rs=last_ranges(lines,e); a,b,n,c=rs[-1]; assert (b,n,c)==(-1.0,"Wei",0),(e,rs[-1])
    return par_set_ranges(lines,e,rs[:-1]+[(a,XS,"Wei",0),(XS,-1.0,"Qin",0)])
def end_parent(lines,e):
    rs=last_ranges(lines,e); a,b,n,c=rs[-1]; assert (b,n,c)==(-1.0,"Wei",0),(e,rs[-1])
    return par_set_ranges(lines,e,rs[:-1]+[(a,XS,"Wei",0)])
def next_label(lines): return max(locate_par(lines))+1
out={}
# ---- 125/110
L=load(M+"/polareas/125/PAR110.ASC")
L=to_qin(L,392); L=end_parent(L,387)
a=next_label(L); L=par_insert_after(L,387,a,[(XS,-1.0,"Wei",0)],[(1557,0),(1656,0),(1051,0),(1272,0)])      # S piece (stays Wei)
b=next_label(L); L=par_insert_after(L,387,b,[(XS,-1.0,"Qin",0)],[(1655,0),(1656,1)])                        # N triangle -> Qin
save(EXP+"/PAR110_125_wei238_draft.ASC",L); out["110"]=(a,b)
# ---- 125/115
L=load(M+"/polareas/125/PAR115.ASC")
for e in (377,387,390): L=to_qin(L,e)
L=end_parent(L,331)
a=next_label(L); L=par_insert_after(L,331,a,[(XS,-1.0,"Wei",0)],[(1344,0),(1163,1),(1164,0),(115,35),(1526,1),(1345,1)])   # S piece
b=next_label(L); L=par_insert_after(L,331,b,[(XS,-1.0,"Qin",0)],[(1227,1),(1226,1),(1385,0),(1430,1),(1434,0),(1521,1),(1520,1),(1403,1),(1402,0),(1473,0),(1309,1),(1310,0),(1345,0),(1526,0)])  # N piece -> Qin
save(EXP+"/PAR115_125_wei238_draft.ASC",L); out["115"]=(a,b)
# ---- NIW 125/115: islands 3,5,6 (north) Wei -> Qin
N=niw_lib.load(M+"/niw/125/NIW115.ASC"); loc=niw_lib.locate_niw(N)
for e in (3,5,6):
    rs=[r[:4] for r in loc[e]["ranges"]]; i=[k for k,r in enumerate(rs) if r[2]=="Wei" and r[1]==-1.0][0]; a_=rs[i][0]
    N=niw_lib.set_ranges(N,e,rs[:i]+[(a_,XS,"Wei",0),(XS,-1.0,"Qin",0)]+rs[i+1:]); loc=niw_lib.locate_niw(N)
niw_lib.save(EXP+"/NIW115_125_wei238_draft.ASC",N)
print("new PAR labels:",out)
