"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parents[1]; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,T,S=(rows(n) for n in ('tables/quotations.tsv','tables/the_days.tsv','sources.tsv')); R,X=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+X; adr={s['source_id']:s['address'] for s in S}; H={s['source_id']:s['sha256_of_the_saved_file'] for s in S}
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,6)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,12)]: bad('ids of the sources or quotations')
if [q['source_id'] for q in Q]!='S1 S1 S1 S1 S1 S2 S2 S2 S3 S3 S1'.split(): bad('a quotation with another source')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
for q in Q: need(q['words'])
M='January February March April May June July August September October November December'.split(); d=lambda x:f'{M[int(x[5:7])-1]} {int(x[8:])}'
for r in T: need(f"| {d(r['day'])} | {r['what']} | [{r['source_id']}]({adr.get(r['source_id'])}) |")
if [r['day'] for r in T]!='2026-02-12 2026-02-27 2026-03-04 2026-03-05 2026-03-09 2026-06-30 2026-07-21'.split(): bad('the days')
if (date(2026,2,27)-date(2026,2,12)).days!=15 or (date(2026,3,9)-date(2026,2,27)).days!=10 or (date(2026,3,5)-date(2026,2,27)).days!=6 or date(2026,2,27).weekday()!=4: bad('the distances between the days')
for w in ('**Both can be true, and nothing here says that the declaration is false.**','15 days before the memo','Ten days later the company told a court under penalty of perjury','The two court papers were read by Claude, which is made by Anthropic',"and the memo doesn't mention it.",'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','signed under penalty of perjury','the memo is on pages 205 to 208','The words in square brackets are those of The Information','That is the whole sentence. It begins on page 207 of the file and ends on page 208.',"yes, \"against their agenda\"",'no word that they are against its agenda','over $20 million for Public First Action |','apologized for the tone a day after the leak'): need(w)
for w in ('Nothing here says that anybody lied to the staff or to the court.',"**\"Twitter morons\" doesn't mean everybody on Twitter.**",'Claude hasn\'t seen the message itself.','Amodei confirmed that there was such a post',"The reasons are Amodei's.",'is meant for the four pages of the memo in the record','its money cannot be used to influence elections','above all the dispute over surveillance and weapons'): need(w,X)
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
if hashlib.sha256((O/'pages/dkt_6_2_declaration_of_sarah_heck_march_9_2026.pdf').read_bytes()).hexdigest()!=H['S2']: bad('the copy of the declaration')
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in adr.values(): bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
pool=[q['words'] for q in Q]+[Q[0]['words']+' '+Q[10]['words'],'Twitter morons','morons','some',"Doesn't mention it",'within a few hours']; body='\n'.join(l for l in A.split('\n') if not l.startswith('!['))
for x in re.findall(r'"([^"\n]+)"',body)+[l[2:] for l in body.split('\n') if l.startswith('> ') and not l.startswith('> **')]:
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); file={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; flat=lambda t:t.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('\u200b','').replace('\u00ad',''); norm=lambda t:re.sub(r'\s+','',re.sub(r'\n\s*\d{1,2}(?=\s)','\n',flat(t))).lower(); pages={}
    def words(p):
        b=p.read_bytes()
        if b[:4]==b'%PDF': return [norm(x) for x in subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout.split('\f')]
        return [norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',b.decode('utf-8','replace')))))]
    def look(name,s,w,where=None,no=False):
        p=file.get(H[s])
        if not p: bad(name+' no copy of its paper'); return
        if p not in pages: pages[p]=words(p)
        t=pages[p] if where is None else pages[p][where[0]-1:where[1]]
        if (norm(w) in ''.join(t))==no: bad(f"{name} is {'in' if no else 'not in'} {p.name}")
        else: print(name,'not in' if no else 'found in',p.name,where or '')
    for q in Q:
        m=re.search(r'page (\d+)',q['place']); look(q['id'],q['source_id'],q['words'],(int(m[1]),int(m[1])+(1 if q['id'] in ('Q8',) else 0)) if m else None)
    for w in ('Public First','20 million','super PAC'): look(w,'S1',w,(205,208),True)
    look('control','S1','donated to Trump',(205,208)); look('Friday','S1','to employees Friday',(205,205)); look('within a few hours','S3','within a few hours'); look('six days ago','S3','written six days ago'); look('$20 million','S4','$20 million'); look('$20 million','S5','$20 million'); look('its money cannot be used','S5','cannot be used to influence the election'); look('against their agenda','S2','against their agenda',None,True); look('filed','S1','Filed 06/30/26',(205,205)); look('perjury','S2','under penalty of perjury')
print(f'{len(Q)} quotations, {len(T)} days, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
