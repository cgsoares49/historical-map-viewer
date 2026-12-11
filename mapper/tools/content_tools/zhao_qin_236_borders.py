import sys,os,re,openpyxl,datetime
HERE=os.path.dirname(os.path.abspath(__file__)); MP=os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0,MP)
import export_polity_polygons as X
POL=X.parse_cst_pol_full(X.read_lines(MP+'/exports/POL110_125_zhao236_draft.PRN'))
wb=openpyxl.load_workbook(os.environ['TEMP']+'/ai.xlsx',read_only=True,data_only=True)['borders']
rows=list(wb.iter_rows(values_only=True))
by={r[4]:r for r in rows if r[3]=='125/110' and r[2]=='POLBND'}
def f(v): return '' if v is None else ('%g'%v if isinstance(v,float) else str(v))
def d(v): return v.strftime('%#m/%#d/%Y') if isinstance(v,datetime.datetime) else f(v)
def g5(v): return ('%.5f'%v).rstrip('0').rstrip('.')
def geo(p):
    pts=POL[p]['points']; return [len(pts),g5(pts[0][0]),g5(pts[0][1]),g5(pts[-1][0]),g5(pts[-1][1])]
def win(p):
    w=[(a,b) for a,b in POL[p]['dateRanges'] if a>-9000]
    out=[]
    for a,b in w: out+=[g5(a),'' if b==-1.0 else g5(b)]
    return (out+['','','',''])[:4]
def row(A,date,pol,desc,notes): return [str(A),date,'POLBND','125/110',str(pol)]+[str(x) for x in geo(pol)]+win(pol)+[desc,notes]
TODAY='12/11/2026'
new=[row(6260,TODAY,657,'(exp qin_zhao)','split from #552'),
     row(6261,TODAY,658,'exp qin_zhao 8','split from #551'),
     row(6262,TODAY,659,'exp qin_zhao 8','split from #551'),
     row(6263,TODAY,660,'exp zhao_wei','split from #525'),
     row(6264,TODAY,661,'qin takes Yanyu district from zhao (-236.5)','freehand per Histodome'),
     row(6265,TODAY,662,'qin takes Ye district from zhao (-236.5)','freehand per Histodome')]
parents=[]
for p in (525,542,551,552,553,555,563):
    r=by[p]; rr=[f(r[0]),d(r[1]),'POLBND','125/110',str(p)]+[str(x) for x in geo(p)]+win(p)+[f(r[14]),f(r[15])]
    parents.append(rr); print('sheet row of #%d: %d'%(p,[i for i,x in enumerate(rows,1) if x is r][0]),'(A %s)'%f(r[0]))
open(MP+'/exports/borders_sheet_edits_zhao236_new.tsv','wb').write(('\r\n'.join('\t'.join(x) for x in new)+'\r\n').encode())
open(MP+'/exports/borders_sheet_edits_zhao236_parents.tsv','wb').write(('\r\n'.join('\t'.join(x) for x in parents)+'\r\n').encode())
for x in new+parents: print('\t'.join(x))
