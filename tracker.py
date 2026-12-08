# tracker.py - rebuilds Research_Tracker.xlsx from Genealogy/_data and the person folders (folders.py), keeping what you typed
# in the yellow columns (Tree Actions done, Uploaded to Memories?) and the Story (Y/N) column.
# Story: Y if data_*.json has a "story" section, else its "story_status" (e.g. "N", "N – awaiting answer"), else the old value.  Usage: python3 tracker.py
import json,glob,os,re,datetime,time
_f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'timezone.txt')   # your time zone (the shell may run in UTC)
os.environ['TZ']=(open(_f).read().strip() if os.path.exists(_f) else '') or 'UTC'; time.tzset()
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=G+'/Research_Tracker.xlsx'
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import folders, helpers
fl=lambda c: c['link'] if isinstance(c,dict) else (c if isinstance(c,str) else ''.join(s['link'] if isinstance(s,dict) else s[0] for s in c))
keep={}
if os.path.exists(OUT):
    old=openpyxl.load_workbook(OUT)['Tracker']
    for r in old.iter_rows(min_row=2,values_only=True):
        if r[0] and r[2]:
            k0,k2=r[0],str(r[2])
            if k0.endswith(' abt') and not k2.startswith('abt'): k0,k2=k0[:-4],'abt '+k2   # older rows split 'abt' wrongly
            keep[(k0,k2)]=(r[7],r[9],r[12] if len(r)>12 else None)
import zipfile
def _has_alert(p):   # logs built since 7 Dec 2026 end with the automatic Alert Note action
    try: return helpers.ALERT_MARK in zipfile.ZipFile(p).read('word/document.xml').decode('utf8')
    except Exception: return False
rows=[]
for f in sorted(glob.glob(G+'/_data/data_*.json')):
    b=os.path.basename(f)[5:-5]; d=json.load(open(f))
    docx=f'Ancestor_Research_Log_{b}.docx'
    rel=folders.find(b,G)
    if rel: inline=folders.in_my_line(rel); path=f'{G}/{rel}/{docx}'
    else:   # older flat layout, not organized yet
        inline=os.path.exists(f'{G}/{docx}'); rel='' if inline else folders.OLD_NIL
        path=f'{G}/{docx}' if inline else f'{G}/{folders.OLD_NIL}/{docx}'
    if not os.path.exists(path): continue
    date=datetime.datetime.fromtimestamp(os.path.getmtime(path)).date()
    idr=[fl(r[1]) for r in d['ident'] if 'ID' in fl(r[0])]
    m2=re.search(r'[A-Z0-9]{4}-[A-Z0-9]{3,4}',idr[0]) if idr else None; pid=m2.group() if m2 else ''
    m=re.match(r'(.*?) ((?:abt )?\d{4})$',b); name,yr=m.group(1),m.group(2)
    still=''   # the "STILL TO SEARCH:" note itself, not a search row that says "(see Still to search)"
    nt=[fl(n) for n in d['notes']]
    t=next((x for x in nt if re.match(r'\s*still (to search|open)\b',x,re.I)),None) or next((x for x in nt if re.search(r'still to search\s*:',x,re.I)),'')   # older logs say "STILL OPEN:"
    m=re.search(r'still (to search|open)',t,re.I)
    if m: still=t[m.end():m.end()+400].lstrip(' :.-–').strip()
    done,mem,sty=keep.get((name,yr),(None,None,None))
    story='Y' if d.get('story') else (d.get('story_status') or sty)
    rows.append([name,pid,yr,'Yes' if inline else 'No',date,'Current' if d.get('layout','current')=='current' else 'Old – rebuild',len(d['actions'])+(1 if _has_alert(path) else 0),done,None,mem,still,f'https://www.familysearch.org/tree/person/details/{pid}' if pid else '',story,rel or '(main folder)'])
wb=Workbook(); ws=wb.active; ws.title='Tracker'
ws.append(['Person (log name)','FamilySearch PID','Birth year','In my line?','Log date','Log layout','Tree Actions in log','Tree Actions done','Tree Actions open','Uploaded to Memories?','Still to search','FamilySearch profile','Story (Y/N)','Folder'])
F=Font(name='Arial',size=10); LF=Font(name='Arial',size=10,color='0563C1',underline='single')
for i,r in enumerate(rows, start=2):
    ws.append(r); ws.cell(i,9).value=f'=IF(G{i}="","",G{i}-N(H{i}))'; ws.cell(i,5).number_format='d mmm yyyy'
    for c in ws[i]: c.font=F; c.alignment=Alignment(vertical='top',wrap_text=c.column==11)
    if r[11]: ws.cell(i,12).hyperlink=r[11]; ws.cell(i,12).font=LF
    if r[13].startswith(folders.LOGS): ws.cell(i,14).value=r[13][len(folders.LOGS)+1:]; ws.cell(i,14).hyperlink=r[13].replace(' ','%20')+'/'; ws.cell(i,14).font=LF   # link relative to the tracker
for c in ws[1]: c.fill=PatternFill('solid',fgColor='1F4E78'); c.font=Font(name='Arial',size=10,bold=True,color='FFFFFF'); c.alignment=Alignment(wrap_text=True,vertical='center')
for i in range(2,len(rows)+2):
    for col in (8,10): ws.cell(i,col).fill=PatternFill('solid',fgColor='FFF2CC')
for col,w in zip('ABCDEFGHIJKLMN',[38,12,9,9,12,14,10,10,10,12,60,48,14,60]): ws.column_dimensions[col].width=w
ws.freeze_panes='B2'; last=len(rows)+1; ws.auto_filter.ref=f'A1:N{last}'
dv=DataValidation(type='list',formula1='"Yes,No"',allow_blank=True); ws.add_data_validation(dv); dv.add(f'J2:J{last}')
dv2=DataValidation(type='list',formula1='"Y,N,N – awaiting answer"',allow_blank=True); ws.add_data_validation(dv2); dv2.add(f'M2:M{last}')
n=last+2
ws.cell(n,1,'Totals'); ws.cell(n,7,f'=SUM(G2:G{last})'); ws.cell(n,8,f'=SUM(H2:H{last})'); ws.cell(n,9,f'=SUM(I2:I{last})')
ws.cell(n+1,1,'Logs uploaded to Memories'); ws.cell(n+1,10,f'=COUNTIF(J2:J{last},"Yes")')
for c in list(ws[n])+list(ws[n+1]): c.font=Font(name='Arial',size=10,bold=c.column==1)
lg=wb.create_sheet('How to use')
for t in ['How to use this tracker','','Yellow cells are yours to fill in:',"  • Tree Actions done – how many of the log's Tree Actions you have finished in FamilySearch.","  • Uploaded to Memories? – Yes once the PDF is attached to the person's Memories.",'','Everything else is filled in by Claude from the logs (the _data folder) and refreshed each time a log is made or replaced; your yellow entries are kept.','Tree Actions open is a formula: Tree Actions in log minus Tree Actions done.','Log layout "Old – rebuild" marks logs made with an older layout.','In my line? = No for logs kept in Family Research Logs/XXNot in my line.',"Folder: the person's folder inside Family Research Logs (click to open it); older copies are in its Superseded subfolder.","Still to search is copied from each log's Research Notes.",'Story (Y/N): Y once the Ancestor Story is written, N if declined, "N – awaiting answer" if Claude asked and is waiting; blank = not asked yet.','',f'Last rebuilt {datetime.datetime.now():%d %b %Y} from {len(rows)} research logs.']:
    lg.append([t])
for r in lg.iter_rows():
    for c in r: c.font=Font(name='Arial',size=12 if c.row==1 else 10,bold=c.row==1)
lg.column_dimensions['A'].width=110
wb.calculation.fullCalcOnLoad=True
wb.save(OUT); print(len(rows),'rows')
