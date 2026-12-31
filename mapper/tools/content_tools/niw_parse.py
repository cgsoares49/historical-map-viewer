def niw(p):
    L=[l.strip() for l in open(p,encoding='latin-1').read().replace('\x1a','').splitlines() if l.strip()]
    i=1; out=[]
    for _ in range(int(L[0])):
        lab=int(L[i]); nr=int(L[i+1]); i+=2; rg=[]
        for r in range(nr):
            a,b=[float(x) for x in L[i].split(',')]; rg.append((a,b,L[i+1],int(L[i+2]))); i+=3
        n=int(float(L[i])); i+=1; refs=[tuple(int(x) for x in L[i+k].split(',')) for k in range(n)]; i+=n
        out.append({'entryIndex':lab,'dateRanges':[{'from':a,'to':b,'name':c,'colorIndex':d} for a,b,c,d in rg],'polyRefs':refs})
    return out
