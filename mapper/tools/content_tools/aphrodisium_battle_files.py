import sys, os
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
M=r"C:\My stuff\mapper"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"
LON,LAT,START,STOP,NAME,OFF,FN="27.2689","39.1065","-238.5","-218.5","Aphrodisium (battle)",1041,66
q=("Battle of Aphrodisium: Hierax, allied with the Galatians (Tolistoagii and Tectosages), marches on Pergamum; Attalus defeats them at the temple of Aphrodite before the city walls and takes the royal title as king of Pergamum with the name Soter; "
   "exact site of the temple unknown, point chosen by the user at the junction of the two allied army heads; date uncertain (Wiki 241-235, Allen 238-235), after the Caicus River battle (NCAH VII_1.11 p 429) (CAH VII.22 p 721) (Wiki \"Battle of Aphrodisium\" 11/19/26)")
cities=["1149","125/025","125/025",NAME,str(OFF),LON,LAT,"","","",LON,LAT,"",START,STOP,"Wiki 12/1/26",q]
open(EXP+r"\cities_row_aphrodisium238.tsv","w",newline="",encoding="utf-8").write("\t".join(cities)+"\r\n")
card=["125/025",str(FN),LON,LAT,"1",START,STOP,NAME,str(OFF),"-1","7"]
open(EXP+r"\cards_row_aphrodisium238.tsv","w",newline="",encoding="utf-8").write("\t".join(card)+"\r\n")
src=M+r"\cities\125\CIT025.TXT"; raw=open(src,"rb").read(); assert raw.endswith(b"\r\n\x1a") and raw.startswith(b" 65\r\n")
body=raw[:-1]; new=(" %s\r\n 1\r\n  %s  ,    %s\r\n%s\r\n%d\r\n -1 \r\n   7 \r\n1\r\n%s\t%s\r\n"%(FN,START,STOP,NAME,OFF,LON,LAT)).encode()
out=b" 66\r\n"+body[len(b" 65\r\n"):]+new+b"\x1a"
open(EXP+r"\CIT025_aphrodisium_draft.TXT","wb").write(out)
A=X.parse_cit_full(X.read_lines(src)); B=X.parse_cit_full(X.read_lines(EXP+r"\CIT025_aphrodisium_draft.TXT"))
print("CIT025 entries",len(A),"->",len(B),"old unchanged",A==B[:len(A)],"new",B[-1])
d=out; print("bareLF",d.count(b"\n")-d.count(b"\r\n"),"last byte",d[-1],"| diff bytes only header+tail:",out[5:len(raw)-1]==raw[5:-1])
