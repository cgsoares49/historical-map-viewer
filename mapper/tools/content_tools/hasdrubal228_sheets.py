"""Workbook rows for hasdrubal228 -> exports/hasdrubal228_sheets_plan.json (applied with sheet_write.ps1; blank rows already
inserted: cards 832-833, borders 5201)."""
import json
plan=[]
def row(book,sheet,a,r,vals,anchor="A"):
    for c,v in vals.items():
        plan.append(dict(book=book,sheet=sheet,a=a,row=r,cell=c,old="",new=v,when=dict(col=anchor,value="")))
def cell(book,sheet,a,r,c,old,new,wc,wv):
    plan.append(dict(book=book,sheet=sheet,a=a,row=r,cell=c,old=old,new=new,when=dict(col=wc,value=wv)))
D=46387
# rows that start empty are anchored on column A, so column A is written LAST (sheet_write checks all cells before writing)
def newrow(book,sheet,a,r,vals): row(book,sheet,a,r,dict(list(vals.items())))
AA="animation actions.xlsx"; AI="ancient index.xlsx"; C="cities.xlsx"
newrow(AA,"data","13251",13252,{"B":D,"C":-228.7,"D":"carthage0228_1","E":"(guess) Hasdrubal marches from Castulo against the Oretani to the upper Guadiana","F":-228.5,"G":"125/355","A":13251})
newrow(AA,"data","13252",13253,{"B":D,"C":-228.5,"D":"exp carthage_oretani","E":"(guess) Hasdrubal avenges Hamilcar: the Oretani (upper Guadiana) pass to Carthage","G":"125/355","A":13252})
newrow(AI,"transients","6241",6242,{"B":D,"C":"carthage0228_1","D":-228.7,"E":-228.5,"F":"(guess) Hasdrubal marches from Castulo against the Oretani to the upper Guadiana","G":"125/355","H":40,"I":51,"A":6241})
cell(AI,"borders","1",1,"A","6339",6340,"D","Tile")
newrow(AI,"borders","6340",5201,{"B":D,"C":"POLBND","D":"125/355","E":39,"F":50,"G":-4.3051,"H":38.614,"I":-3.5108,"J":37.7709,"K":-228.5,"O":"exp carthage_oretani","P":"traced from Tartessos_500_BCE.jpg (Oretani limits)","A":6340})
cell(AI,"borders","6270",5195,"L","",-228.5,"A","6270")
cell(AI,"tribal dots","2326",4623,"J","",-228.5,"A","2326")
cell(C,"cities","header",1,"A","1158",1160,"E","1050")
cell(C,"cities","header",1,"E","1050",1052,"A","1158")
for a,r,name,cid,lon,lat,t1,t2,note in ((1159,1054,"Castulo/Cazlona",1051,-3.6235,38.0359,-550.5,1227.5,"Oretani capital from the 6th century BC; depopulated soon after its walls were destroyed in 1227 (Wiki 12/31/26)"),
                                         (1160,1055,"Corduba/Qurtuba/Cordoba",1052,-4.779,37.885,-750.5,9999,"settlements from the 8th century BC; Roman town mid 2nd century BC (Wiki 12/31/26); coords from memory")):
    newrow(C,"cities",str(a),r,{"B":"125/355","C":"125/355","D":name,"E":cid,"F":lon,"G":lat,"K":lon,"L":lat,"N":t1,"O":t2,"P":D,"Q":note,"A":a})
cell(C,"cities","1132",1027,"D","Mastia/Cartagena-Mazarron","Mastia/Carthago Nova/Cartagena-Mazarron","A","1132")
cell(C,"cities","1132",1027,"O","-227",9999,"A","1132")
M="125/355"; k=827
for c,old,new in (("E","1",3),("G","-227",-228.5),("L","",-228.5),("M","",713),("N","","Carthago Nova"),("O","",1024),("P","",1),("Q","",7),("R","",713),("S","",9999),("T","","Cartagena"),("U","",1024),("V","",1),("W","",7)):
    cell(C,"cards",M,k,c,old,new,"H","Mastia")
def card(r,vals):
    v=dict(vals); v["A"]=M; newrow(C,"cards",M,r,v)
card(832,dict(B=16,C=-3.6235,D=38.0359,E=1,F=-550.5,G=1227.5,H="Castulo",I=1051,J=1,K=7))
card(833,dict(B=17,C=-4.779,D=37.885,E=3,F=-750.5,G=713,H="Corduba",I=1052,J=1,K=7,L=713,M=1236,N="Qurtuba",O=1052,P=1,Q=7,R=1236,S=9999,T="Cordoba",U=1052,V=1,W=7))
json.dump(plan,open(r"C:\My stuff\ClaudeTest\mapper\exports\hasdrubal228_sheets_plan.json","w"),indent=1)
print(len(plan),"cells")
