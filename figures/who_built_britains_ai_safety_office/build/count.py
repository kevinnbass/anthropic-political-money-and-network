"""Holds this page against its tables.  python3 -IB build/count.py --check   (--web also loads the pages of the British government and Parliament again)"""
import hashlib,html,json,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); P=rows('tables/people.tsv'); R=(O/'README.md').read_text(); X=(O/'LIMITS.md').read_text(); A=R+X; ids={s['source_id']:s for s in S}
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,27)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,39)]: bad('ids of the sources or passages')
WHERE='S1 S1 S2 S3 S3 S3 S4 S4 S5 S6 S6 S6 S7 S8 S9 S10 S11 S12 S13 S14 S15 S15 S16 S17 S18 S18 S18 S19 S20 S21 S22 S23 S24 S25 S3 S3 S3 S18'.split()
if [q['source_id'] for q in Q]!=WHERE: bad('a passage with another source')
SHORT={'Q3','Q9','Q24'}
for q in Q:
    if q['id'] not in SHORT and q['words'] not in R: bad('passage is not on the page: '+q['id'])
for s in S:
    if '('+s['address']+')' not in R: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
want=[f"| {p['who']} | {p['in_the_british_government']}, {p['when']} | {p['at_anthropic']} | {p['since_or_until']} |" for p in P]; have=[l for l in R.split('\n') if l.startswith('| ') and not l.startswith(('| Who','| ---'))]
if want!=have: bad('the table on the page is not people.tsv')
C='one_of_the_three_who_set_it_up_and_went_to_anthropic'; three=[p['who'] for p in P if p.get(C)=='yes']
if three!=['Rishi Sunak','Matt Clifford','Nitarshan Rajkumar'] or len(P)!=6 or not all(p.get(C)=='yes' or str(p.get(C)).startswith('no, ') for p in P): bad('the three')
for p in P:
    for i in p['source_ids'].split(', '):
        if i not in ids: bad('source of '+p['who'])
FACT={'Rishi Sunak':('to July 2024','October 2025'),'Matt Clifford':('from September 2023','September 2026'),'Nitarshan Rajkumar':('to August 2024','by February 2026'),'Liam Booth-Smith':('to May 2024','May 2025'),'Ian Hogarth':('from June 2023, still','2023'),'Paul Christiano':('from September 2023','to April 2024')}
if {p['who']:(p['when'],p['since_or_until']) for p in P}!=FACT: bad('a year in the table')
for w in ("# Three of the people who set up Britain's AI safety office went to work for Anthropic. One of them was the prime minister\n",'are Rishi Sunak, Matt Clifford and Nitarshan Rajkumar.','from October 9, 2025, registered October 29, 2025','has since May 28, 2025','on September 19, 2023, and his is one of them','from November 3, 2023 on','until May 2024. The','On December 15, 2026'): need(w)
for w in ("We found no job of Hogarth's at Anthropic.",'Nothing here says that the trust brought the partnerships.','Three of six.','trustees get no shares','is not on the government\'s page','is not known. The government had announced','of February 16, 2026','to September 26, 2026','had seven members. For five of them'): need(w,X)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); pool=[q['words'] for q in Q]
for x in re.findall(r'(?<!\w)"([^"\n]+)"',body):
    if not any(x.strip('.') in w for w in pool): bad('a passage that is in no table: '+x[:80])
for l in body.split('\n'):
    if l.startswith('> ') and l[2:] not in pool: bad('a passage that is in no table: '+l[:80])
days={'October 26, 2023','September 7, 2023','November 3, 2023','October 9, 2025','October 29, 2025','February 16, 2026','May 28, 2025','October 13, 2026','September 19, 2023','December 17, 2025','December 15, 2026','September 26, 2026'}
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',A):
    if x not in days: bad('date '+x)
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
pic=[l for l in R.split('\n') if l.startswith('![')]
if len(pic)!=1 or not pic[0].endswith('](CARD.png)') or pic[0]!='![Six people of the British government of 2023 and a line from each to Anthropic. Three set up the AI safety office and then went to work for Anthropic: Rishi Sunak, prime minister, job in 2025; Matt Clifford, vice chair of its board of experts, job in 2026; Nitarshan Rajkumar, co-founder of the office, job by 2026. Also there in 2023: Liam Booth-Smith, the prime minister\'s chief of staff, job in 2025; Ian Hogarth, head of the office, had stock and had to sell it; Paul Christiano, on its board of experts, trustee until 2024. Below it, cut from the letter of the government\'s own committee to Rishi Sunak: "introduced initiatives and policies that could be seen as beneficial to a company such as Anthropic, directly or indirectly".](CARD.png)': bad('the picture line')
need('**What this page does not show** stands in [LIMITS.md](LIMITS.md).'); need('Its lines about Christiano do not name Anthropic, and nothing in the report says that Christiano was a trustee.'); need('The report says that of neither of them.'); need("ARC Evals was then a team of Christiano's own center.")
if 'It does not name Anthropic' in A or 'never worked for' in A: bad('a sentence that is too wide')
if re.search(r'(?i)\bbrib|bought him|bought them|secretly|admitted|in the pocket|\bcaptured\b|revolving',A): bad('a word that does not belong here')
if '--web' in sys.argv:
    def norm(t):
        t=html.unescape(re.sub(r'<[^>]+>',' ',t))
        for a,b in (('\u2019',"'"),('\u2018',"'"),('\u201c','"'),('\u201d','"'),('\xa0',' ')): t=t.replace(a,b)
        return re.sub(r' ([,.;:)])',r'\1',re.sub(r'\s+',' ',t))
    def leaves(x): return x if isinstance(x,str) else ' '.join(leaves(v) for v in (x.values() if isinstance(x,dict) else x if isinstance(x,list) else ()))
    for i in ('S1','S2','S3','S4','S5','S6','S7','S8','S9','S24','S25'):
        u=ids[i]['address'].replace('https://www.gov.uk/','https://www.gov.uk/api/content/')
        try: t=norm(leaves(json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Accept':'application/json'}),timeout=50).read())))
        except Exception as e: bad(f'{i} could not be loaded: {e}'); continue
        for q in Q:
            if q['source_id']==i:
                ok=norm(q['words']) in t; print(q['id'],i,'is there today' if ok else 'IS NOT THERE TODAY'); ok or bad(q['id']+' is not on its page today')
for m in F: print(m)
print(len(P),'people,',len(Q),'passages,',len(S),'sources'); print('count:','FAIL' if F else 'PASS'); sys.exit(bool(F))
