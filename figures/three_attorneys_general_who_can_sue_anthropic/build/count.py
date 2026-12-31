"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,G,S,V=rows('tables/quotations.tsv'),rows('tables/gifts.tsv'),rows('sources.tsv'),rows('tables/the_three_laws.tsv'); R,X=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+X; ids={s['source_id']:s for s in S}; K={q['id']:q for q in Q}
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,15)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,23)]: bad('ids of the sources or quotations')
if [q['source_id'] for q in Q]!='S8 S1 S4 S4 S7 S7 S3 S3 S2 S5 S7 S3 S2 S5 S7 S12 S12 S13 S2 S5 S7 S2'.split(): bad('a quotation with another source')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
for q in Q: need(q['words'],X if q['id']=='Q17' else R)
c=lambda r:round(float(r['dollars'])*100); usd=lambda x:'$'+f'{x/100:,.2f}'.replace('.00',''); own=lambda r:r['employer_as_printed']=='the company'; MON='January February March April May June July August September October November December'.split(); d=lambda x:f'{MON[int(x[5:7])-1]} {int(x[8:])}'
if len(G)!=20 or len({(g['line'],g['to']) for g in G})!=20 or [g['day'] for g in G]!=sorted(g['day'] for g in G): bad('the lines of the gifts')
if any(g['source_id']!={'California':'S9','Illinois':'S10','New York':'S11'}[g['state']] or (not own(g) and not g['employer_as_printed'].startswith('Anthropic')) for g in G): bad('a gift with another source or employer')
Y=[g for g in G if g['day']>='2026']; T=[]; B10=rows('tables/people_to_raoul_2026.tsv')
if [(b['person'],b['dollars_in_2026']) for b in B10[:2]]!=[('Daniel Ziegler','22500.00'),('William Saunders','16500.00')] or [float(b['dollars_in_2026']) for b in B10]!=sorted((float(b['dollars_in_2026']) for b in B10),reverse=True) or len(B10)!=9 or any(sum(c(g) for g in Y if g['to']=='Kwame Raoul' and g['giver']==b['person'])!=round(float(b['dollars_in_2026'])*100) for b in B10[:2]): bad('the biggest of Raoul')
need('Daniel Ziegler with $22,500 and William Saunders with $16,500')
for v in V:
    n=v['attorney_general']; P=[g for g in Y if g['to']==n and not own(g)]; own_=[c(g) for g in Y if g['to']==n and own(g)]; k=sum(own_)
    if any(g['state']!=v['state'] for g in P): bad('a gift in another state')
    T.append(f"| {n}, {v['state']} | {usd(sum(map(c,P)))} ({len({g['giver'] for g in P})} people) | {usd(k) if k else '$9,800 came and went back' if own_ else 'nothing found'} | {d(min(g['day'] for g in P))} to {d(max(g['day'] for g in P))} |")
if [l for l in R.split('\n') if re.match(r'\| (Rob|Letitia|Kwame) ',l)]!=T or len(T)!=3: bad('the table of the money')
sm=lambda n,w=None:sum(c(g) for g in Y if g['to']==n and (w is None or g['giver'] in w))
three=('Steven Bills','William Saunders','Jan Leike')
if [sm('Rob Bonta',three),sm('Kwame Raoul'),sm('Letitia James')]!=[5880000,5610000,3200000] or any(sm('Rob Bonta',(p,))!=1960000 for p in three): bad('the three sums')
if [sm(n,('William Saunders',)) for n in ('Rob Bonta','Letitia James','Kwame Raoul')]!=[1960000,900000,1650000] or {n for n in {g['giver'] for g in Y} if len({g['to'] for g in Y if g['giver']==n and not own(g)})==3}!={'William Saunders'}: bad('the one who gave to all three')
if sorted(n for n in {g['giver'] for g in Y if not own(g)} if len({g['to'] for g in Y if g['giver']==n})==2)!=['Jan Leike','Steven Bills']: bad('who gave to two')
need(f"{usd(sum(c(g) for g in Y if g['giver']=='William Saunders'))} together"); need('gave $58,800 of it, Steven Bills, William Saunders and Jan Leike, $19,600 each'); need('Together with the company Kwame Raoul got $56,100'); need('$2,315,257 since July 2025'); need('$10,827,181 in gifts since January 2023, before $797,470 of refunds'); need('$9,800, after 17 days')
if [(g['day'],c(g)) for g in G if own(g) and g['to']=='Rob Bonta']!=[('2026-07-23',980000),('2026-08-09',-980000)]: bad('the check that came back')
J=sorted(int(g['day'][8:]) for g in G if g['to']=='Letitia James')
if J[-1]-J[0]+1!=6: bad('the six days')
need('all came within six days'); need('William Saunders, an AI researcher at Anthropic,'); need('Her office wrote on [November 17, 2026]('); need('by Daniel Ziegler on March 12, 2026, is filed',X)
if [(g['day'],g['giver'],g['to'],c(g)) for g in G if g['day']<'2026']!=[('2025-11-06','Catherine Olsson','Rob Bonta',25000),('2025-11-10','Michel Krieger','Rob Bonta',80302)]: bad('the two gifts of 2025')
need('$9,800 came and went back'); need('| nothing found |'); need("no line of the law that we found says that this office has to tell the attorney general")
B=[f"| {v['state']} | {v['who_gets_the_report']} | {v['how_fast']} | {v['kept_from_records_requests']} | {v['first_summary_without_names']} |" for v in V]
if [l for l in R.split('\n') if re.match(r'\| (California|New York|Illinois) \|',l)]!=B: bad('the table of the reports')
if [(v['state'],v['in_force_from'],v['who_can_sue_for_the_penalty'],v['how_fast'],'attorney general' in v['who_gets_the_report'],v['kept_from_records_requests'],v['first_summary_without_names'][-4:]) for v in V]!=[('California','January 1, 2026','the attorney general','15 days',False,'yes','2027'),('New York','January 1, 2027','the attorney general','72 hours',False,'yes','2028'),('Illinois','January 1, 2027','the attorney general','72 hours',True,'yes','2029')]: bad('the three laws')
need("California's law is in force since January 1, 2026. New York's and Illinois' begin on January 1, 2027."); need('**The states\' files show who gave what and when, not that the money had to do with a decision.** Gifts of employees are their own gifts and not the company\'s.'); need('**Nobody who gave to these three campaigns lists OpenAI**'); need('read and counted by Claude, which is made by Anthropic, the company in question'); need('In all three states the company then has 24 hours'); need("goes to an office that is not the attorney general's,** and nobody has to tell the attorney general.")
for w in ('**No finding.** Nothing here says that anybody broke a rule','**"One person can sue" means the penalty for breaking the law.**','**The reports are not secret from everybody.**','is filed as "Student" and "MIT". It is left out','That is $14,600 more than here.','**Employers are what the giver wrote.**','**What a company has to publish by itself.**','from what this part of the law asks have to stand in it','None of these papers has to name an incident.','gave Kwame Raoul\'s campaign $50,000 on October 19, 2026','worked at OpenAI before.','None is taken from another register.','but it gave to a club that gave to one of them','121 of them with a gift dated in 2026, through November 16, 2026'): need(w,X)
for s in S:
    if '('+s['address']+')' not in A and s['source_id'] not in ('S6','S9','S10','S11'): bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
ok={s['address'] for s in S}|{'https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL9-three-states-shared-wording-california-new-york-illinois'}
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in ok: bad('address '+u)
    elif u.startswith('#'):
        if u[1:] not in {re.sub(r'[^a-z0-9 -]','',l.lstrip('# ').lower()).replace(' ','-') for l in R.split('\n') if l.startswith('#')}: bad('anchor '+u)
    elif u!='CARD.png' and not u.startswith('../') and not (O/u).exists(): bad('no file '+u)
flat=lambda x:x.replace('’',"'").replace('“','"').replace('”','"'); pool=[q['words'] for q in Q]+['One person can sue','Student','MIT','Material deviations']; body='\n'.join(l for l in A.split('\n') if not l.startswith('!['))
for x in re.findall(r'"([^"\n]+)"',body)+[l[2:] for l in A.split('\n') if l.startswith('> ')]:
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
days={'January 1, 2026','January 1, 2027','January 1, 2028','January 1, 2029','November 17, 2026','December 11, 2026','December 23, 2026','December 24, 2026','March 12, 2026','October 19, 2026','November 16, 2026'}
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',A):
    if x not in days: bad('date '+x)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'\s+','',flat(t).replace('\u200b','').replace('\u2060','').replace('\u00ad','')); seen={}
    def words(p):
        b=p.read_bytes()
        if b[:4]==b'%PDF':
            t=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout; return norm('\n'.join(l for l in t.split('\n') if not re.match(r'\s*(Public Act 104-0538|SB0315 Enrolled.*|\d+\s+(Our assessment)?)\s*$',l)))
        return norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',b.decode('utf-8','replace')))))
    for q in Q:
        p=by.get(ids[q['source_id']]['sha256_of_the_saved_file'])
        if not p: bad(q['id']+' no copy of '+q['source_id']); continue
        if p not in seen: seen[p]=words(p)
        t=seen[p]; w=norm(q['words'])
        if w in t: print(q['id'],'found in',p.name)
        else: bad(q['id']+' is not in '+p.name)
print(f'{len(G)} lines of gifts, {len(V)} laws, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
