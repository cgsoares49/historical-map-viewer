import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from niw_lib import *
M="C:/My stuff/mapper/niw"; EXP="C:/My stuff/ClaudeTest/mapper/exports"
X_SPLIT=-238.5
for lat,lo in (("120","050"),("120","055"),("125","050"),("125","055")):
    src="%s/%s/NIW%s.ASC"%(M,lat,lo); L=load(src); loc=locate_niw(L); changed=[]
    for e in sorted(loc):
        rs=[r[:4] for r in loc[e]["ranges"]]
        if (-245.5,-1.0,"Revolt",0) in rs:
            i=rs.index((-245.5,-1.0,"Revolt",0)); new=rs[:i]+[(-245.5,X_SPLIT,"Revolt",0),(X_SPLIT,-1.0,"Parthia",0)]+rs[i+1:]
            L=set_ranges(L,e,new); loc=locate_niw(L); changed.append(e)
    dst="%s/NIW%s_%s_parthia238_draft.ASC"%(EXP,lo,lat); save(dst,L)
    A=locate_niw(load(src)); B=locate_niw(load(dst)); raw=open(dst,"rb").read()
    diff=[e for e in A if [r[:4] for r in A[e]["ranges"]]!=[r[:4] for r in B[e]["ranges"]] or A[e]["refs"]!=B[e]["refs"]]
    print("%s/%s: entries %d->%d | changed %d (%s) | only intended: %s | refs unchanged %s | bareLF %d last %d"%(lat,lo,len(A),len(B),len(diff),changed==diff,set(diff)==set(changed),all(A[e]["refs"]==B[e]["refs"] for e in A),raw.count(b"\n")-raw.count(b"\r\n"),raw[-1]))
    e=changed[0]; print("   e.g. entry",e,[r[:4] for r in B[e]["ranges"][-5:]])
