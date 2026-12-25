"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import datetime as dt,hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
LA,OA,Q=(rows('tables/'+n+'.tsv') for n in('launches','openai','quotations')); S=rows('sources.tsv'); AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-','\xa0':' '}); loose=lambda t:re.sub(r'[^a-z0-9%]+','',t.translate(fix).lower())
D=dt.date; day=lambda s:D.fromisoformat(s); MO='January February March April May June July August September October November December'.split(); say=lambda d:f'{MO[d.month-1]} {d.day}, {d.year}'
ESSAY=D(2026,9,12); H=dt.timedelta(99); one=dt.timedelta(1)
AFTER=(ESSAY+one,ESSAY+one+H); BEFORE=(ESSAY-H,ESSAY); YEAR=(D(2025,9,13),D(2025,9,13)+H); START=D(2024,5,10)
NUM='zero one two three four five six seven eight nine ten eleven twelve'.split()
def render():
    A=[(day(r['day']),r['model']) for r in LA]; inside=lambda R,s:[m for d,m in R if s[0]<=d<=s[1]]; names=lambda L:sum(1+m.count(' and ') for m in L); short=lambda m:re.sub(r'Claude ','',m)
    q={z['id']:z['words'] for z in Q}; G=[(day(r['day']),r['model'],r['source_id']) for r in OA]; st=[]; d=START
    by=[]
    while d+H<=AFTER[1]: st.append((d,len(inside(A,(d,d+H))))); by.append((d,names(inside(A,(d,d+H))))); d+=one
    N={'AFTER':inside(A,AFTER),'BEFORE':inside(A,BEFORE),'YEAR':inside(A,YEAR)}; W={'STRETCHES':str(len(st)),'MOST':NUM[max(n for _,n in st)],'MOST_BEFORE':NUM[max(n for d,n in st if d+H<=ESSAY)],'MOST_BYNAME':NUM[max(n for d,n in by if d+H<=ESSAY)]}
    if max(n for _,n in st)!=len(N['AFTER']): bad('a hundred days with more launches than the hundred after the essay')
    if W['MOST']==W['MOST_BEFORE']: bad('six models in a hundred days before the essay')
    if AFTER[1]!=D(2026,12,21) or BEFORE[0]!=D(2026,6,5) or YEAR[1]!=D(2025,12,21): bad('the three stretches')
    W['OAFTER:word']=NUM[len([1 for d,_,_ in G if AFTER[0]<=d<=AFTER[1]])]; W['OBEFORE:word']=NUM[len([1 for d,_,_ in G if BEFORE[0]<=d<=BEFORE[1]])]
    if len([1 for d,_,_ in G if BEFORE[0]<=d<=AFTER[1]])!=len(G): bad('a day of OpenAI outside the two stretches')
    W['OPENAI']='\n'.join(f'| {say(d)} | [{m}]({AD[s]}) |' for d,m,s in G)
    def mark(m):
        k=m[1]
        if k in W: return W[k]
        if k in AD: return AD[k]
        if k in q: return q[k]
        a,_,b=k.partition(':')
        return str(len(N[a])) if not b else str(names(N[a])) if b=='byname' else ', '.join(f'{short(m)} ({say(d)[:-6]})' for d,m in A if (N[a] and {'AFTER':AFTER,'BEFORE':BEFORE,'YEAR':YEAR}[a][0]<=d<={'AFTER':AFTER,'BEFORE':BEFORE,'YEAR':YEAR}[a][1]))
    return re.sub(r'<<([^<>]+)>>',mark,(O/'build/page.txt').read_text(encoding='utf-8')).split('=====LIMITS=====\n')
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(len(S))] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(len(Q))] or (len(S),len(Q),len(LA),len(OA))!=(19,27,24,12): bad('ids or number of the lines')
    if [r['day'] for r in LA]!=sorted(r['day'] for r in LA) or [r['day'] for r in OA]!=sorted(r['day'] for r in OA) or len({r['model'] for r in LA+OA})!=len(LA+OA) or any(r['source_id']!='S1' for r in LA): bad('the order or a model twice')
    for r in LA:
        n=re.findall(r'(?:Opus|Sonnet|Haiku|Fable|Mythos)(?: Preview| \d(?:\.\d)?)',r['model'])
        if not n or ('We' in r['words_in_the_release_notes'] and n[0] not in r['words_in_the_release_notes']): bad('the words for '+r['model'])
    for z in S:
        if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
    T,LI=render()
    if '--write' in sys.argv: (O/'README.md').write_text(T,encoding='utf-8'); (O/'LIMITS.md').write_text(LI,encoding='utf-8')
    pic=lambda t:re.sub(r'(?s)\n## Draw the card again\n.*\Z','',re.sub(r'(?m)\A(.*\n\n)(?:PICTURE_LINE_HERE|!\[[^\]]*\]\(CARD\.png\))\n',r'\1\n',t))
    a,b=pic((O/'README.md').read_text(encoding='utf-8')).split('\n'),pic(T).split('\n')
    if a!=b: bad('the page is not what the tables give, line '+str(next((i+1 for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))+1)))
    if (O/'LIMITS.md').read_text(encoding='utf-8')!=LI: bad('LIMITS.md is not what the text gives')
    for z in S:
        if '('+z['address']+')' not in T: bad('source without a link: '+z['source_id'])
    for z in Q:
        if '"'+z['words']+'"' not in T+LI: bad(z['id']+' does not stand on the page')
except (KeyError,ValueError,IndexError,TypeError,OSError) as x: bad('a cell: '+repr(x)[:90])
if '--papers' in sys.argv and F: print('the papers were not read, the page itself is wrong')
elif '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
        def text(p):
            t=re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace')); return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t))).translate(fix)
        X={i:text(p) for i,p in G.items()}; N={i:loose(t) for i,t in X.items()}; k=0
        for z in Q:
            if loose(z['words']) in N[z['source_id']]: k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        t=X['S1']; P=[(m.start(),m[0]) for m in re.finditer('(?:'+'|'.join(MO)+r') \d{1,2}, 20\d\d',t)]+[(len(t),'')]; part={}
        for (a,d),(b,_) in zip(P,P[1:]): part.setdefault(d,'') ; part[d]+=' '+t[a+len(d):b]
        if P[-2][1]!=say(START): bad('the first day of the release notes')
        fam=r'(?:Opus|Sonnet|Haiku|Fable|Mythos)'; found=set()
        for d,s in part.items():
            for m in re.finditer(r"We've launched Claude ("+fam+r" \d(?:\.\d)?)(?= ?[(,.]| and| for)",s): found.add((d,m[1]))
        for r in LA:
            s=part.get(say(day(r['day'])),''); n=re.findall(fam+r'(?: Preview| \d(?:\.\d)?)',r['model'])
            if loose(r['words_in_the_release_notes']) in loose(s) and all(loose('Claude '+x) in loose(s) for x in n): k+=1; found.discard((say(day(r['day'])),n[0]))
            else: bad(f"{r['model']}: not under {say(day(r['day']))} in the release notes")
        if found: bad('launches in the release notes that the table lacks: '+str(sorted(found))[:200])
        for r in OA:
            s=X[r['source_id']]; d=say(day(r['day'])); ds=dt.date.fromisoformat(r['day']).strftime('%d %B %Y').lstrip('0')
            if loose(r['model'].split()[0]) in loose(s) and r['model'].split()[-1] in s and (d in s or ds in s or dt.date.fromisoformat(r['day']).strftime('%b %d, %Y') in s): k+=1
            else: bad(r['model']+': not with its day in the copy of '+r['source_id'])
        if 'September 2026' not in X['S2'] or 'Published Dec 18, 2026' not in X['S8'] or 'Sam McCandlish' not in X['S8']: bad('the days or names of the papers')
        print(k,'entries found in the copies')
for f in F: print('BAD',f)
print(len(LA),'launches of Anthropic,',len(OA),'of OpenAI,',len(Q),'quotations,',len(S),'sources'); print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
