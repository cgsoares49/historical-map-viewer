import pickle
exec(open("rome229_plan.py",encoding="utf-8").read().split("import pickle")[0])
R = pickle.load(open(EXP+r"\rome229_legs.pkl","rb"))
a195 = P[("125","015",195)]
print([q for q in a195 if q[0]>16.2])
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1,2,figsize=(14,7))
for a,bx in zip(ax,[(16.0,16.7,37.9,38.45),(19.5,20.5,39.1,39.75)]):
    for g in getattr(LAND,"geoms",[LAND]):
        x,y=zip(*g.exterior.coords); a.fill(x,y,color="#e8e4c8"); a.plot(x,y,color="#888866",lw=.6)
    for ring,c in ((a195,"tab:red"),(R["ION"],"tab:blue")):
        x,y=zip(*(list(ring)+[ring[0]])); a.fill(x,y,color=c,alpha=.55)
    a.set_xlim(*bx[:2]); a.set_ylim(*bx[2:]); a.set_aspect(1.28)
plt.tight_layout(); plt.savefig(EXP+r"\rome229b_look.png",dpi=80)
