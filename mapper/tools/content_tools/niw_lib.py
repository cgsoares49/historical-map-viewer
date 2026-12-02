import re, sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
def load(path):
    raw=open(path,"rb").read(); assert raw.endswith(b"\r\n\x1a"); lines=raw.split(b"\r\n"); assert lines.pop()==b"\x1a"; return lines
def save(path,lines): open(path,"wb").write(b"\r\n".join(lines)+b"\r\n\x1a")
def _nb(lines): return [i for i,l in enumerate(lines) if l.decode("latin-1").strip()]
def locate_niw(lines):
    idx=_nb(lines); L=[lines[i].decode("latin-1").strip() for i in idx]; p=0; n=int(L[p]); p+=1; out={}
    for _ in range(n):
        entry=int(L[p]); p+=1; nr_line=idx[p]; nr=int(L[p]); p+=1; ranges=[]
        for _ in range(nr):
            a,b=X.parse_date_range(L[p]); l1=idx[p]; p+=1; name=L[p]; l2=idx[p]; p+=1; col=int(L[p]); l3=idx[p]; p+=1
            ranges.append((a,b,name,col,(l1,l2,l3)))
        nrefs=int(L[p]); p+=1; refs=[]
        for _ in range(nrefs):
            t=[x for x in re.split(r"[\s,]+",L[p]) if x]; refs.append((int(t[0]),int(t[1]))); p+=1
        out[entry]=dict(nr_line=nr_line,ranges=ranges,refs=refs,end=idx[p-1])
    assert p==len(L),("parse did not consume file",p,len(L))
    return out
def set_ranges(lines,entry,new_ranges):
    """Replace the range block of NIW entry; unchanged ranges keep their original lines; count line rewritten like the file's own (' N ')."""
    loc=locate_niw(lines)[entry]; old=loc["ranges"]; keep={(r[0],r[1],r[2],r[3]):r[4] for r in old}; block=[]
    for a,b,name,col in new_ranges:
        k=(float(a),float(b),name,int(col))
        if k in keep: l1,l2,l3=keep[k]; block+=[lines[l1],lines[l2],lines[l3]]
        else:
            ref=next((lines[r[4][2]] for r in old if r[3]==int(col)),b"%d"%col)    # reuse an existing colour line of the same index
            block+=[("%.1f   ,   %.1f"%(a,b)).encode(),name.encode("latin-1"),ref]
    last=old[-1][4][2]
    ol=lines[loc["nr_line"]]; import re as _re
    cnt=_re.sub(rb"\d+",b"%d"%len(new_ranges),ol,count=1)     # keep the original count-line spacing
    return lines[:loc["nr_line"]]+[cnt]+block+lines[last+1:]
