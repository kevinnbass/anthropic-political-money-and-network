"""Holds every line of this page against its tables.  python3 -IB build/count.py --check   (--web also asks the sources)"""
import html,json,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
P=rows('tables/papers.tsv'); Q=rows('tables/quotations.tsv'); S=rows('sources.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text(); A=R+X
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
MON=['January','February','March','April','May','June','July','August','September','October','November','December']; day=lambda d:f"{MON[int(d[5:7])-1]} {int(d[8:])}, {d[:4]}" if re.fullmatch(r'\d{4}-\d\d-\d\d',d) else bad('day '+d) or d
ad={s['source_id']:s['address'] for s in S}
WANT=[('2023-09-07','S1','2','1','no'),('2023-09-07','S2','1','2','no'),('2023-09-13','S3','1','0','no'),('2023-09-19','S4','2','its own paper','no'),('2023-09-19','S5','2','its own paper','yes'),('2023-10-30','S10','5','0','no')]
if [(p['day'],p['source_id'],p['names_christiano'],p['names_anthropic'],p['says_trustee_of_anthropic']) for p in P]!=WANT: bad('the six papers')
want=[f"| {day(p['day'])} | [{p['paper']}]({ad.get(p['source_id'])}) | {p['says_that_christiano_is']} | {p['says_trustee_of_anthropic']} |" for p in P]; have=[l for l in R.split('\n') if re.match(r'\| [A-Z][a-z]+ \d+, 20\d\d \|',l)]
if want!=have: bad('the table on the page is not the table')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,16)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,26)]: bad('ids of the sources or passages')
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
WHERE=dict(zip([f'Q{i}' for i in range(1,26)],'S1 S1 S2 S2 S2 S2 S3 S3 S3 S4 S4 S5 S5 S5 S5 S7 S7 S6 S8 S9 S10 S11 S12 S10 S3'.split()))
if {q['id']:q['source_id'] for q in Q}!=WHERE: bad('a passage with another source')
PL={q['id']:q['place'] for q in Q}
if (PL.get('Q10'),PL.get('Q11'))!=('page 1','page 7'): bad('the page of a passage')
for q in Q: need(q['words'],A)
words=[q['words'] for q in Q]+['modest']; B=A
for q in sorted(Q,key=lambda q:-len(q['words'])): B=B.replace(q['words'],'@')
B=re.sub(r'"[@:. ]+"','',B)
for x in re.findall(r'"([^"\n]*)"',B):
    if x!='modest': bad('a passage that is in no table: '+x[:80])
for w in ('Within twelve days three papers','one of the five trustees who help to choose the board','London and Sacramento did not write that.','On September 7, 2023 the British government','The report also names the first partners','ARC Evals was then a team of Christiano\'s center','The head of RAND, Jason Matheny, was one of the five trustees, too. The report says it of neither of them.','Anthropic is in both papers','On September 13, 2023 Sen. Scott Wiener','The word Anthropic is not in the release.','On September 19, 2023 Anthropic put out','(page 1)','(page 7)','on May 23, 2023.','on July 17, 2023. Vox changed its page on September 25, so the proof is a text of July 25, 2023','has not been changed since','- **October 30, 2023.**','The word Anthropic is not in the story.','- **December 2023.** Matheny left','- **April 2024.** Christiano left','On April 16, 2024 the American government','- **September 2026.** Christiano joined','We could not open OpenAI\'s own page.','and only Anthropic wrote that Paul Christiano was its trustee\n'): need(w)
for w in ('**We do not know what Christiano told London or Sacramento.**','**It was no secret.** Vox had the five names in July 2023','**Trustees get no shares.**','**Nothing here says that the trust brought the partnerships.**','was not Matheny\'s own, and Matheny was not on the British board','**SB 294 was an outline.**','nothing here says that it wrote the bill','is not from Anthropic itself'): need(w,X)
if re.search(r'(?i)admitted|\bhid\b|\blied\b|caught|bribe|girlfriend|living with|marri|wrote the bill for|sent him',re.sub('nothing here says that it wrote the bill','',A+PIC+(O/'tables/quotations.tsv').read_text())): bad('a word that does not belong here')
if PIC and re.search(r'(?i)secret|conflict',PIC): bad('a word that does not belong under the picture')
for x in re.findall(r'"([^"\n]+)"',PIC):
    if not any(x.rstrip('.') in q['words'] for q in Q): bad('a passage under the picture that is in no table: '+x[:80])
if PIC and (PIC.count('Not a word.'),PIC.count('Yes.'))!=(2,1): bad('the verdicts under the picture')
if PIC and [d in PIC for d in ('London, September 7','Sacramento, September 13','Anthropic, September 19')]!=[True]*3: bad('the days under the picture')
if PIC and 'trustee' not in PIC: bad('the line under the picture does not say what this is about')
if '--web' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor
    nm=lambda t:re.sub(r' ([,.;:)])',r'\1',re.sub(r'\s+',' ',html.unescape(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',t,flags=re.S)))).replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('\xa0',' ')))
    def get(k):
        u=ad[k].replace('https://www.gov.uk/','https://www.gov.uk/api/content/') if k in ('S1','S2') else ad[k]
        t=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace')
        return nm(json.loads(t)['details']['body'] if k in ('S1','S2') else t)
    K=['S1','S2','S3','S5','S9']
    with ThreadPoolExecutor(5) as ex: T=dict(zip(K,ex.map(get,K)))
    for q in Q:
        if q['source_id'] in T and q['words'] not in T[q['source_id']]: bad('not on the page today: '+q['id'])
    for p in P:
        if p['source_id'] in ('S1','S2','S3') and (len(re.findall('Anthropic',T[p['source_id']]))!=int(p['names_anthropic']) or re.search(r'(?i)trustee|benefit trust',T[p['source_id']])): bad('today the paper says something else: '+p['source_id'])
    print('asked London, Sacramento, Anthropic and the American institute')
print('\n'.join('WRONG '+f for f in F) if F else f'{len(P)} papers, {len(Q)} passages, {len(S)} sources'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
