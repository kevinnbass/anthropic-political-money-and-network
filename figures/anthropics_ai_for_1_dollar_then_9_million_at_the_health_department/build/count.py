"""Adds up this page's tables again and holds the page against them.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,json,re,subprocess,sys
from datetime import date
from decimal import Decimal as N
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,G,C,B=(rows('tables/'+n+'.tsv') for n in ('quotations','the_days','the_contracts','the_agencies')); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); X=R+LI; ad=lambda i:A[i]['address'] if i in A else '?'
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
def table(start,want):
    L=R.split('\n'); i=next((k for k,l in enumerate(L) if l.startswith(start)),-9)
    if L[i+2:i+3+len(want)]!=want+['']: bad('the table '+start)
M='x January February March April May June July August September October November December'.split(); day=lambda d:f'{M[int(d[5:7])]} {int(d[8:])}, {d[:4]}'; us=lambda v:f'${v:,.2f}'; HH='Department of Health and Human Services'
SELL={'ANTHROPIC, PBC':'Anthropic','CARAHSOFT TECHNOLOGY CORP':'Carahsoft','THUNDERCAT TECHNOLOGY, LLC':'ThunderCat'}
try:
    if any(not re.fullmatch(r'202\d-\d\d-\d\d',g['day']) for g in G) or [g['day'] for g in G]!=sorted(g['day'] for g in G) or len(G)!=10: bad('the days')
    table('| Day | What |',[f"| [{day(g['day'])}]({ad(g['source_id'])}) | {g['what']} |" for g in G]); sums={}
    for c in C:
        s=sums.setdefault(c['agency'],[0,N(0),N(0),0]); s[0]+=1; s[1]+=N(c['dollars_so_far']); s[2]+=N(c['dollars_with_all_options']); s[3]=max(s[3],int(c['offers']))
        if not any(w in c['words'].upper() for w in ('ANTHROPIC','CLAUDE')): bad('words of '+c['contract'])
        if not date.fromisoformat(c['from'])<=date.fromisoformat(c['to']) or c['address']!=ad(c['source_id']) or c['contract'] not in A.get(c['source_id'],{}).get('what',''): bad('contract '+c['contract'])
    own=[(b['agency'],int(b['contracts']),N(b['dollars_so_far']),N(b['dollars_with_all_options']),int(b['offers_at_most'])) for b in B]; calc=sorted(((a,*v) for a,v in sums.items()),key=lambda r:-r[2])
    if own!=calc or len(own)!=11 or len(C)!=16 or own[0][0]!=HH: bad('the agencies')
    h=calc[0]; t=sum(r[2] for r in calc[1:]); o=sum(r[3] for r in calc[1:]); H3=[c for c in C if c['agency']==HH]
    if h[1:]!=(3,N(9000000),N(9000000),1) or any((c['signed'],c['from'],c['to'],c['competition'],c['procedure'],c['seller'])!=('2026-10-27','2026-10-26','2027-04-25','NOT COMPETED','ONLY ONE SOURCE','ANTHROPIC, PBC') for c in H3): bad('the three contracts')
    need(f'The ten others together have put in {us(t)} so far.'); need(f"is {h[2]/t:.2f} times as much"); need(f'With all options the ten come to {us(o)}'); need('$9,000,000',R,R.count('$9,000,000')); need('may grow to $9,450,000 over five years')
    table('| Agency | Contracts |',[f'| {a} | {n} | {us(x)} | {us(y)} | {z} |' for a,n,x,y,z in own]); table('| Contract | Agency |',[f"| [{c['contract']}]({c['address']}) | {c['agency']} | {SELL.get(c['seller'],'?')} | {c['signed']} | {c['from']} | {c['to']} | {us(N(c['dollars_so_far']))} | {c['offers']} |" for c in C])
    if sorted(r[4] for r in calc[1:])!=[1]*7+[2,2,3] or {r[0]:r[4] for r in calc if r[4]>1}!={'Department of Labor':2,'Department of Energy':3,'National Endowment for the Arts':2}: bad('the offers')
    y={c['agency'] for c in C if (date.fromisoformat(c['to'])-date.fromisoformat(c['from'])).days in (364,365)}
    if len(y)!=7 or HH in y: bad('seven for a year')
    f=[(c['signed'],N(c['dollars_so_far'])) for c in sorted(C,key=lambda c:c['signed']) if c['agency']=='Federal Communications Commission']
    if f!=[('2026-02-23',N(0)),('2026-05-05',N(1)),('2026-07-08',N(1)),('2026-11-13',N(121000))]: bad('the FCC')
    if (date(2026,11,10)-date(2026,10,27)).days!=14: bad('fourteen days')
except (KeyError,ValueError,ArithmeticError,IndexError) as e: bad('a cell: '+repr(e)[:80])
if [(q['id'],q['source_id']) for q in Q]!=[(f'Q{i+1}',x) for i,x in enumerate('S1 S3 S3 S5 S5 S3 S15 S6 S12 S8 S16 S16'.split())] or [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,18)]+[f'C{i:02d}' for i in range(1,17)]: bad('ids of the quotations or sources')
for q in Q:
    if q['words'] not in R: bad(q['id']+' does not stand on the page')
for w in ('# Every agency could have Anthropic\'s AI for $1 in August 2025. In October 2026 the Health Department signed for $9,000,000, for six months and without a competition\n','"NOT COMPETED", "ONLY ONE SOURCE" and one offer','**It does not show that a rule was broken or that the price is too high.**','Claude, which is made by Anthropic, read the contracts and wrote this page.','It was written to every bidder and not to Anthropic in particular.','So in July being inside was a reason for the best price.','sixteen contracts of eleven agencies','Three agencies had more than one offer: Labor two, one office of Energy three and the Arts endowment two.','Seven had one offer, as the Health Department did: GSA, Social Security, Commerce, the Commodity Futures Trading Commission, the FCC, the Smithsonian and State.','Who made the other offers isn\'t public.','is for $121,000.00','Fourteen days after October 27 was November 10.','the paper wasn\'t found on SAM.gov','has only ten of them there in all','**A competition is planned.**','**It wanted a fixed price itself.**','**How many people use it isn\'t known.**','for 47 cents','with a value of $200,000,000','## In March the department named the others','were still there for the staff','has the same fourteen days','"FOLLOW-ON CONTRACT"','offered ChatGPT to every agency','for purchases of up to $350,000','it may only be a wrong number','had [the $9 million]','were told before, that isn\'t on record here.','Seven of the ten signed for a year: GSA, Labor, Social Security, Commerce, the Commodity Futures Trading Commission, the FCC and the Arts endowment.'): need(w)
for w in ('**That a rule was broken.**','**That $9,000,000 is too much.**','has no earlier contract for it','**Every contract for Claude.**','not what has been paid out','has the number and not the names','It went to all bidders of a pilot.','It may be somewhere else.','**That a judge made the department buy it.**','decided for Anthropic on two claims, against this department, too, and for the department on two others','**That it has to do with anybody\'s money for politics.**'): need(w,LI)
for s in S:
    if '('+s['address']+')' not in X: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',X):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2010','-').replace('\u00a0',' ')).lower()
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}
    def plain(i):
        p=have.get(A[i]['sha256_of_the_saved_file']) if i in A else None
        if not p: bad('no copy of '+i); return ''
        if p.suffix=='.pdf': return subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout
        x=p.read_text(encoding='utf-8',errors='replace')
        return x if p.suffix=='.json' or i[0]=='C' else html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',x)))
    Z={i:plain(i) for i in A}; n=0
    for q in Q:
        if norm(q['words']) in norm(Z.get(q['source_id'],'')): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers'); m=0
    for c in C:
        try: d=json.loads(Z.get(c['source_id'],'')); l=d['latest_transaction_contract_data']; pp=d['period_of_performance']
        except (ValueError,KeyError): bad('the answer for '+c['contract']); continue
        g=(d['piid'],d['awarding_agency']['toptier_agency']['name'],d['recipient']['recipient_name'],d['date_signed'],pp['start_date'],pp['end_date'],N(str(d['total_obligation'])),N(str(d['base_and_all_options'])),str(l['number_of_offers_received']),l['extent_competed_description'])
        e=(c['contract'],c['agency'],c['seller'],c['signed'],c['from'],c['to'],N(c['dollars_so_far']),N(c['dollars_with_all_options']),c['offers'],c['competition'])
        if g!=e: bad('contract '+c['contract']+' differs from its answer: '+str([(a,b) for a,b in zip(g,e) if a!=b])[:160])
        else: m+=1
    print(m,'of',len(C),'contracts as in the government\'s answers')
    for i,w in (('S1','Access for $1 Per Agency'),('S2','all divisions, programs, and employees have access'),('S3','July 9, 2026'),('S4','Oct. 31'),('S5','Intent to Sole Source to Anthropic'),('S5','Oct 19, 2026'),('S5','Oct 21, 2026 03:00 pm'),('S6','40% discount'),('S7','$0.47 per agency'),('S8','circular'),('S8','muddle through'),('S9','$1 ChatGPT Enterprise offering'),('S10','three contracts totaling $9 million'),('S11','will no longer offer it to staff'),('S12','within 14 days after the award of the contract'),('S13','access to Claude has been restored'),('S14','with a value of $200,000,000'),('S15','NumberOfOffersReceived'),('S16','GSA, OPM, NRC, DHS, and Energy'),('S16','respect to HHS, Commerce, VA, SEC, NASA'),('S17','within 14 days after contract award'),('S11','Google Gemini'),('S14','prototype, other transaction agreement'),('S8','less than $350,000')):
        if norm(w) not in norm(Z.get(i,'')): bad(i+' does not have '+w)
print(len(C),'contracts,',len(B),'agencies,',len(G),'days,',len(Q),'quotations,',len(S),'sources')
for f in F[:40]: print('FAULT',f)
print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
