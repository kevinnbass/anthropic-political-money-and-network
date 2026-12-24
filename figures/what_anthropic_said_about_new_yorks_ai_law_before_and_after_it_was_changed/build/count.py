"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import csv,datetime as dt,hashlib,html,io,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
DA=rows('tables/the_days.tsv'); TT=rows('tables/the_two_texts.tsv'); LB=rows('tables/lobbied_2025.tsv')
if [q['id'] for q in Q]!='CLARK1 CLARK2 CLARK3 CLARK4 CLARK5 CLARK7 BORES2 BORES4 BAN E1 E2 PBR1 ST1 GR2 OSSE BORES1 MEMO1 MEMO2 GR1'.split() or [s['source_id'] for s in S]!='CLARK BORES S6953B S8828 LOBBY25 ESSAY1 ESSAY2 PBR STATEMENT TRANSCRIPT SB53 CAIS ASM ASM96 ROUTE50 MEMO CASE'.split(): bad('ids of the sources or quotations')
nq=lambda t:t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')
for q in Q:
    if q['id'] in ('CLARK3','CLARK4','CLARK5'): continue
    if nq(q['words'].rstrip('.')) not in nq(R): bad(q['id']+' does not stand on the page')
for w in ("It also appears multi-million dollar fines could be imposed for minor, technical violations","Definition of 'safety incident' is extremely broad/unclear","the turnaround time is v short (72 hours!)","it's not clear you'd get an opportunity to correct it before enforcement kicks in"):
    if nq(R).count(w)!=1 or not any(w in nq(q['words']) for q in Q if q['id'][:5]=='CLARK'): bad('a part of the thread: '+w[:60])
for x in TT:
    if x['passed_in_june_2025'].rstrip('.') not in R or x['the_law_since_march_2026'].split(',')[0] not in R: bad('the two texts: '+x['what_clark_wrote_on_june_13_2025'])
if [x['went_clarks_way'] for x in TT]!=['yes','yes','no','no','yes']: bad('the two texts: how many')
need('So three of the five went the way Clark had asked for, and two didn\'t.')
who=lambda p:{n.strip() for x in LB if x['period_of_2025']==p for n in x['lobbyists_on_the_report'].split(';')}; whom=lambda p:{x['whom'] for x in LB if x['period_of_2025']==p}; GOV='Executive Chamber/Office of the Governor'
if ['Clark, Jack' in who(p) for p in ('May/June','July/Aug','Sep/Oct','Nov/Dec')]!=[False,True,True,False] or ['Amodei, Dario' in who(p) for p in ('May/June','July/Aug','Sep/Oct','Nov/Dec')]!=[False,False,False,True] or [GOV in whom(p) for p in ('May/June','July/Aug','Sep/Oct','Nov/Dec')]!=[False,False,True,True]: bad('lobbied: who or whom')
if {x['report'] for x in LB}!={'736966','748842','778251','757424','775362'}: bad('lobbied: the reports')
if [d['day'] for d in DA]!=sorted(d['day'] for d in DA if d['day']!='2026')[:10]+['2026','2026-10-05'] and len(DA)!=14: bad('the days: their order')
ds={d['day'] for d in DA}
if not {'2025-06-12','2025-06-13 19:55 UTC','2025-06-13 22:49 UTC','2025-12-19','2026-03-27','2026-10-05'}<=ds: bad('the days: one is missing')
for w in ('| June 12, 2025 | both houses pass the bill |','| **June 13, 2025** | **Jack Clark, a co-founder of Anthropic: "We @anthropicai haven\u2019t taken a position on this bill."** | [X, 3:55 PM in New York](','answers three hours later | [X, 6:49 PM](','| December 19, 2025 | the governor signs, chapter 699. A new text has been agreed on by then |','| March 27, 2026 | the new text becomes law, chapter 96. It\'s in force from January 1, 2027 |','**Anthropic\'s witness, under oath before New York\'s City Council: "we support New York\u2019s RAISE Act"**','| up to $10 million, then up to $30 million | up to $1 million, then up to $3 million |','| 72 hours | 72 hours |','**It does not show that anybody said something false under oath.','Claude, which is made by Anthropic, read the papers and wrote this page.','**"Not taken a position" isn\'t "against".**','**Clark said it in public and with a name,**','**Anthropic backed the model for the new text.**','three weeks before it was signed','**"Strengthen" can have a meaning.**','**Others pushed, too, and harder.**','**Later Anthropic asked for more than New York has.**','**The bill\'s author quoted Anthropic for it.**','| June 12, 2025 | the bill\'s own memo, revised on the day of the vote, quotes Anthropic twice','**The accusation isn\'t new.** On November 18, 2026 the Center for AI Safety wrote that Anthropic "has lobbied to weaken" the RAISE Act'): need(w)
for w in ('**That somebody lied, or said something false under oath.**','**That Anthropic was against the bill in June 2025.**','**That Anthropic got the law changed.**','**What was said in the talks.**','**That Anthropic said nothing in favor of the bill between June and December 2025.**','**The posts on X themselves.**'): need(w,LI)
if not dt.timedelta(hours=2,minutes=50)<=dt.datetime(2025,6,13,22,49)-dt.datetime(2025,6,13,19,55)<=dt.timedelta(hours=3): bad('three hours')
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s\u200b-]+','',nq(t).replace('\u00a0',' ')).lower()
if '--papers' in sys.argv:
    got={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}
    for i,s in A.items():
        p=got.get(s['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); continue
        Z[i]=p
    def text(i):
        if i not in Z: return ''
        b=Z[i].read_bytes()
        if b[:4]==b'%PDF': return ' '.join(subprocess.run(['pdftotext',*k,str(Z[i]),'-'],capture_output=True,text=True).stdout for k in ([],['-layout']))
        if b[:1]==b'{': j=json.loads(b); return ' '.join(x['text'] for x in j['thread']+j['replies'] if x['author']['screen_name']==j['status']['author']['screen_name'])
        return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',b.decode('utf-8','replace')))))
    X={i:text(i) for i in A}; N={i:norm(re.sub(r'\n\s*\d+\s*\n',' ',X[i]).replace('COMMITTEE OF THE WHOLE','')) for i in A}; n=0
    for q in Q:
        if norm(q['words']) in N[q['source_id']]: n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    if norm('the window for proactive risk prevention is closing fast') not in N['CASE'] or norm('REVISED 6/12/25') not in N['MEMO']: bad('the memo or the article of 2024')
    if norm('shall not deploy a frontier model') in N['S8828']: bad('the ban stands in the new text')
    for i,a in (('S6953B',('ten million dollars','thirty million dollars','seventy-two hours')),('S8828',('one million dollars for a first violation','three million dollars','seventy-two hours')),('ASM',('06/12/2025 PASSED SENATE','06/12/2025 passed assembly','12/19/2025 SIGNED CHAP.699')),('ASM96',('03/27/2026','CHAP.96'))):
        for w in a:
            if norm(w) not in re.sub(r'(?<=[a-z])\d{1,2}(?=[a-z])','',N[i]) and norm(w) not in N[i]: bad(i+' has not: '+w)
    for i,t0 in (('CLARK','2025-06-13 19:55'),('BORES','2025-06-13 22:49')):
        if i in Z and dt.datetime.fromtimestamp(json.loads(Z[i].read_bytes())['status']['created_timestamp'],dt.timezone.utc).strftime('%Y-%m-%d %H:%M')!=t0: bad('the time of the thread '+i)
    if 'LOBBY25' in Z:
        w3=lambda r:r['party_name'] or r['person_lobbied'] or r['government_body']; k=set()
        for r in csv.DictReader(io.StringIO(Z['LOBBY25'].read_text(encoding='utf-8'))):
            if r['focus_identifying_number'] in ('A6453','S6953'): k.add((r['reporting_period'],r['form_submission_id'],r['filing_type'],w3(r),r['focus_identifying_number']))
        m={(x['period_of_2025'],x['report'],x['kind_of_report'],x['whom'],x['bill']) for x in LB}
        if k!=m: bad(f'lobbied: not the lines of the register, {len(k-m)} more there, {len(m-k)} more here')
print('\n'.join(F) if F else f'{len(Q)} quotations, {len(LB)} lines of lobbying, {len(S)} sources'); print('count: '+('FAIL' if F else 'PASS')); sys.exit(1 if F else 0)
