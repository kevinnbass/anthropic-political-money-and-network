"""Holds this page against its tables and papers.
python3 -IB build/count.py --check            everything on the page, from this folder alone
python3 -IB build/count.py --papers FOLDER    looks for every quotation in your own copies of the papers, known by their SHA-256"""
import hashlib,html,re,shutil,subprocess,sys
from datetime import date,timedelta
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pr=lambda t:hashlib.sha256(t.encode()).hexdigest()[:10]
sq=lambda t:re.sub(r'[^0-9a-z]','',t.lower().replace('\ufb01','fi').replace('\ufb02','fl'))
def page(p): return html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>',' ',p.read_text(errors='replace'))))
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells')
    return [dict(zip(L[0],r+['']*len(L[0]))) for r in L[1:]]
S=rows('sources.tsv'); A={s['source_id']:s['address'] for s in S}; H={s['source_id']:s['sha256_of_the_saved_file'] for s in S}
Q=rows('tables/quotations.tsv'); W={z['id']:z['words'] for z in Q}; QQ={z['id']:z for z in Q}
WT=rows('tables/the_wait_in_days.tsv'); RU=rows('tables/three_rules.tsv'); DY=rows('tables/days.tsv')
MN='January February March April May June July August September October November December'.split()
def words(d): return f'{MN[d.month-1]} {d.day}, {d.year}'
def day(s): return date(*map(int,s.split('-')))
def numbers():
    e=[words(day(z['counted_from'])+timedelta(int(z['days']))) for z in WT]
    return dict(d14=e[0],d60=e[1],d90=e[2],rules='\n'.join(f"| {z['rule']} | {z['page']} | {z['what_became_of_it']} |" for z in RU),
        days='\n'.join(f"| {z['day_in_words']} | {z['what']} ([source]({QQ.get(z['quotation'],{}).get('address')})) |" for z in DY))
def fill(t):
    n=numbers(); t=re.sub(r'\{#(\w+)\}',lambda m:n[m[1]],t); t=re.sub(r'\{(Q\d+)\}',lambda m:W.get(m[1],'?'),t); return re.sub(r'\]\((S\d+)\)',lambda m:f']({A.get(m[1])})',t)
# --- the checks ---
if len(sys.argv)>2 and sys.argv[1]=='--papers':
    mine={sha(p):p for p in Path(sys.argv[2]).rglob('*') if p.is_file()}; n=0; no=[]; miss=[]; T={}
    if not shutil.which('pdftotext'): print('pdftotext is missing'); print('FAIL'); sys.exit(1)
    for z in Q:
        p=mine.get(z['sha256_of_the_saved_file'])
        if not p: no.append(z['id']); continue
        m=re.match(r'page (\d+)',z['where']); k=(p,m[1] if m else '')
        if k not in T: T[k]=sq(subprocess.run(['pdftotext','-f',m[1],'-l',m[1],str(p),'-'],capture_output=True,text=True).stdout if m else page(p))
        if sq(z['words']) in T[k]: n+=1
        else: miss.append(z['id'])
    print(f'{n} of {len(Q)} quotations found, those of the policy on their page. No copy of the paper: {", ".join(no) or "none"}. NOT FOUND: {", ".join(miss) or "none"}'); print('FAIL' if miss or not n else 'PASS'); sys.exit(bool(miss) or not n)
R=(O/'README.md').read_text().split('\n## Draw the card again\n')[0]; X=(O/'LIMITS.md').read_text()
if (O/'SHA256SUMS').exists():
    SUM=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); have={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    if set(SUM)!=have: bad('SHA256SUMS and the files: '+', '.join(sorted(set(SUM)^have)))
    for f in have&set(SUM):
        if sha(O/f)!=SUM[f]: bad('SHA256SUMS: '+f)
for p in O.rglob('*'):
    if p.is_file() and p.suffix not in ('.png','.pdf') and re.search('/(home|mnt|tmp)/',p.read_text(errors='ignore')): bad('a path of a computer in '+p.relative_to(O).as_posix())
if [s['source_id'] for s in S]!=['S1','S2','S3','S4'] or [pr('\t'.join((s['what'],s['address'],s['day_read'],s['sha256_of_the_saved_file']))) for s in S]!='c211b6ee1c 46084f78ba e543524802 d39c5b6c2a'.split(): bad('a source')
if [z['id'] for z in Q]!=[f'Q{i}' for i in range(1,len(Q)+1)] or len(Q)!=len('9995da716f 75b87291f8 75d4264f6f c4a3b8f182 5599edcb0c 4eb2a32f54 1bd3c160ed 1df17db28f 86613753c7 e0753f7b67 fbe456fd9d 4770e81b47 c60a531e3d 20cd6823fd e498c95e7f be03d51b9c 0cd30a9a60 bab9c97f41 8a055cf7aa 511e47db26 9b688e17c6 a6e04028e3 3820f72f34 f73c301ab6 3502ff65b7 2565dda514 565371cd0f 90a795013e 3ca0a7690c b7bf034004 82b3d5d597 ce2ef96caf 6e8a2b4c7c a5553deae8 6464c5aea3 bffd99d6e6'.split()): bad('the ids of the quotations')
for z,p,m in zip(Q,'9995da716f 75b87291f8 75d4264f6f c4a3b8f182 5599edcb0c 4eb2a32f54 1bd3c160ed 1df17db28f 86613753c7 e0753f7b67 fbe456fd9d 4770e81b47 c60a531e3d 20cd6823fd e498c95e7f be03d51b9c 0cd30a9a60 bab9c97f41 8a055cf7aa 511e47db26 9b688e17c6 a6e04028e3 3820f72f34 f73c301ab6 3502ff65b7 2565dda514 565371cd0f 90a795013e 3ca0a7690c b7bf034004 82b3d5d597 ce2ef96caf 6e8a2b4c7c a5553deae8 6464c5aea3 bffd99d6e6'.split(),'a43b06ee97 a43b06ee97 a43b06ee97 37a1c4ec33 c817465f6e 62119d4e2d 62119d4e2d c28c877470 12b5402ca9 65917cbadf c28c877470 b17f3ddbe0 12b5402ca9 12b5402ca9 0775925e62 0775925e62 5a2402ff26 b87773d831 5a2402ff26 5a2402ff26 5bee105304 5bee105304 5bee105304 b17f3ddbe0 b17f3ddbe0 f90db64387 f90db64387 f90db64387 f90db64387 9fca8a123a 9fca8a123a acb9f508c3 8b806b1246 8b806b1246 9fca8a123a 0775925e62'.split()):
    if pr(z['words'])!=p: bad('changed words: '+z['id'])
    if pr('\t'.join((z['source_id'],z['day'],z['who'],z['where'])))!=m: bad('source, day, name or place of '+z['id'])
    if (z['address'],z['sha256_of_the_saved_file'])!=(A.get(z['source_id']),H.get(z['source_id'])): bad('address or sha256 of '+z['id'])
# the days, counted again, and held against the words of the papers
if [z['days'] for z in WT]!=['14','60','90'] or {z['counted_from'] for z in WT}!={'2026-12-03'}: bad('the numbers of days')
for z in WT:
    if day(z['counted_from'])+timedelta(int(z['days']))!=day(z['first_day_after_the_wait']): bad('the end of a wait: '+z['what'])
al=' '.join(W.values())
for x in ('60–90 days','60 to 90 days','the 14 days from December 3','12AM PT on Dec 3 to 12AM PT on Dec 17','December 16, 2026, the final day'):
    if x not in al: bad('no quotation has: '+x)
if [pr('\t'.join(z.values())) for z in RU+DY]!='ad1b83cceb 24cfc2fe07 a0f41fdc3e 651ccc5bda a751e6460b 39c0530afb 62993eb738 545cf0aeaf'.split(): bad('a cell of three_rules.tsv or days.tsv')
if [z['day'] for z in DY]!=sorted(z['day'] for z in DY) or any(words(day(z['day']))!=z['day_in_words'] or z['quotation'] not in W for z in DY) or any(k not in W for z in RU for k in z['quotations'].split()): bad('the days or a quotation behind a row')
g=R.split('\n')
if len(g[0])>232: bad('the first line is too long')
if g[2]!='PICTURE_LINE_HERE' and not re.fullmatch(r'!\[[^\]]+\]\(CARD\.png\)',g[2]): bad('the picture line')
g[2]='PICTURE_LINE_HERE'
for n,got,w in (('README',g,fill((O/'build/README.template').read_text()).split('\n')),('LIMITS',X.split('\n'),fill((O/'build/LIMITS.template').read_text()).split('\n'))):
    while got and not got[-1]: got=got[:-1]
    while w and not w[-1]: w=w[:-1]
    if len(got)!=len(w): bad(f'{n}: {len(got)} lines and not {len(w)}')
    for i,(x,y) in enumerate(zip(got,w),1):
        if x!=y: bad(f'{n} line {i}: {x[:160]}')
whole=list(W.values())+[s['what'] for s in S]+['This rule']
for t in (R,X):
    for l in t.split('\n'):
        if l.startswith('> '):
            if l[2:] not in whole: bad('a passage that is in no table: '+l[:80])
        else:
            for w in whole:
                if '"' in w: l=l.replace(w,'')
            for x in re.findall(r'"([^"]+)"',l):
                if not any(x.rstrip('.,') in w for w in whole): bad('a passage that is in no table: '+x[:80])
    for m in re.findall(r'\]\(([^)]+)\)',t):
        if m.startswith('https:'):
            if m not in A.values(): bad('an address that is in no table: '+m)
        elif m!='CARD.png' and not (O/m).exists(): bad('a link to nothing: '+m)
print('\n'.join('WRONG '+f for f in F) if F else f'{len(WT)} waits counted, {len(RU)} rules, {len(DY)} days, {len(Q)} quotations, {len(S)} sources'); print('FAIL' if F else 'PASS'); sys.exit(bool(F))
