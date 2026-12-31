"""Holds every line of this page against its tables.  python3 -IB build/count.py --check   (--web also asks Anthropic's pages)"""
import html,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
D=rows('tables/the_days.tsv'); Q=rows('tables/quotations.tsv'); S=rows('sources.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text(); A=R+X
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
q={x['id']:x['words'] for x in Q}; ad={s['source_id']:s['address'] for s in S}
M=['January','February','March','April','May','June','July','August','September','October','November','December']; day=lambda d:f'{M[int(d[5:7])-1]} {int(d[8:])}, {d[:4]}'
DAYS=[('2024-08-29','Washington','S2'),('2024-09-29','Sacramento','S6'),('2024-11-20','San Francisco','S1'),('2025-02-05','Washington','S3'),('2025-05-05','Anthropic','S4'),('2025-06-17','Sacramento','S7'),('2025-07-16','Sacramento','S8'),('2025-09-08','Anthropic','S10'),('2025-09-29','Sacramento','S9'),('2026-01-21','Anthropic','S11'),('2026-08-04','Anthropic','S12')]
if [(d['day'],d['where'],d['source_id']) for d in D]!=DAYS: bad('the days')
W=['the institute under Kelly signs with Anthropic and OpenAI','the governor calls the working group, Cuéllar is one of three leaders','Amodei sits between Cuéllar and Kelly on a panel','Kelly leaves the institute','Kelly leads a team at Anthropic','the report comes out','the Assembly writes that the bill implements the report','Anthropic comes out for the bill','the governor signs the bill','Cuéllar becomes a trustee','Cuéllar becomes Chief Global Affairs Officer']
if [d['what'] for d in D]!=W: bad('what happened on the days')
T=re.findall(r'^\| (\w+ \d+, \d{4}) \| ([^|]+) \| \[([^\]]+)\]\((.*)\) \|$',R,re.M)
if T!=[(day(d['day']),d['where'],d['what'],ad.get(d['source_id'])) for d in D]: bad('the table of days')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,18)] or [x['id'] for x in Q]!=[f'Q{i}' for i in range(1,23)]: bad('ids of the sources or passages')
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
if [x['source_id'] for x in Q]!='S1 S2 S2 S3 S4 S5 S6 S7 S7 S8 S8 S9 S10 S11 S11 S12 S13 S14 S15 S2 S16 S17'.split(): bad('a passage with another source')
if [x['page_of_the_file'] for x in Q]!='- - - - - - - 1 4 2 18 - - - - - - - - - - -'.split() or q.get('Q10') and [x['place'] for x in Q][9:11]!=['page 2','page 18']: bad('the page of a passage')
for k,w in q.items(): need(w if k=='Q3' else '"'+w,A)
B=A
for w in sorted(q.values(),key=lambda w:-len(w)): B=B.replace(w,'@')
B=re.sub(r'"@[.]?"','',B)
for x in re.findall(r'"([^"\n]*)"',B): bad('a passage that is in no table: '+x[:80])
for w in ("# Two people who were helping the government with AI safety sat beside Anthropic's chief in November 2024. Both went to work for Anthropic, and one of them had co-led",'On November 20, 2024 Dario Amodei, the head of Anthropic','who ran the U.S. AI Safety Institute','who was one of the three leaders of','Kelly was at Anthropic by May 2025.','which Anthropic supported.','In January 2026 Cuéllar became a trustee of Anthropic, and in August its first','In London three people who had set up the British office','(https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/who_built_britains_ai_safety_office)','so more people sat on that panel','belongs to the Associated Press and is not shown here','On August 29, 2024 [it signed agreements]','When Kelly left in February 2025','On September 25, 2026 [Devex wrote]','On December 2, 2025 [Fortune printed a piece]','The release names "Elizabeth Kelly, director','of June 17, 2025 names three co-leads','says on page 2: "','On page 18 it says that "','says in section 1 (c): "','came out for it on September 8, 2025: "','In January 2026 Cuéllar became [a trustee','On August 4, 2026 [Anthropic wrote]','says today: "Tino','wrote on the day of the hiring','wrote in September 2026','Other stories may have the panel'): need(w)
for w in ('**All of it is allowed.**','**Nothing here says why the two went to Anthropic,**','**Cuéllar did not write the law.** Three people led the report, 20 more names','Sen. Wiener wrote the bill','**Kelly left when the government changed.**','not with regulators','**Anthropic was not alone.**','among them George Osborne, once the British finance minister','**Kelly\'s job in December 2026 isn\'t on record here.** The latest page is of September 25, 2026.','comes from a summary**','**Claude, an AI model made by Anthropic, read the papers for this page,** the law in the data file of the California Legislature.'): need(w,X)
for x in re.findall(r'"([^"\n]+)"',PIC):
    if not any(x.rstrip('.,') in w for w in q.values()): bad('a passage under the picture that is in no table: '+x[:80])
if not PIC or not all(w in PIC for w in ('First the government, then Anthropic: two people who were helping the government with AI safety','left as director of the U.S. AI Safety Institute','right as head of beneficial deployments at Anthropic in Fortune','left among the co-leads on page 1 of','right as the new Chief Global Affairs Officer','the law that came out of the report','](CARD.png)')): bad('the line under the picture')
for d in re.findall('(?:'+'|'.join(M)+r') \d+, \d{4}',PIC):
    if d not in {day(x['day']) for x in D}|{'December 2, 2025'}: bad('a day under the picture: '+d)
if '--web' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor
    nm=lambda t:re.sub(r' ([,.;:)])',r'\1',re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',t,flags=re.S))).replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('\xa0',' ').replace('\u200b','')))
    get=lambda k:nm(urllib.request.urlopen(urllib.request.Request(ad[k],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace'))
    K=['S10','S11','S12','S13']
    with ThreadPoolExecutor(4) as ex: G=dict(zip(K,ex.map(get,K)))
    for x in Q:
        if x['source_id'] in G and x['words'] not in G[x['source_id']]: bad('not on the page today: '+x['id'])
    print("asked Anthropic's four pages, Cuéllar is on the page of its leadership today" if not F else "asked Anthropic's four pages")
print('\n'.join('WRONG '+f for f in F) if F else f'{len(D)} days, {len(Q)} passages, {len(S)} sources'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
