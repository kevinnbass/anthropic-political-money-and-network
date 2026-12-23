"""Counts every number of this page again from its tables.  python3 -IB build/count.py --check"""
import re,sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    for i,r in enumerate(L):
        if len(r)!=len(L[0]): bad(f'{n} line {i+1}: {len(r)} cells')
    return [dict(zip(L[0],r)) for r in L[1:]]
A=rows('tables/new_democrats.tsv'); B=rows('tables/new_republicans.tsv'); C=rows('tables/the_83.tsv'); V=rows('tables/five_companies.tsv'); Q=rows('tables/quotations.tsv'); S={r['source_id']:r for r in rows('sources.tsv')}; R=(O/'README.md').read_text(); LM=(O/'LIMITS.md').read_text(); ALL=R+LM; q={r['id']:r['words'] for r in Q}
def need(w,n=1,t=R,name='README'):
    if t.count(w)!=n: bad(f'{name}: {t.count(w)} times and not {n}: {w[:90]}')
def num(x):
    try: return D(x)
    except Exception: bad('not a number: '+x[:20]); return D(0)
key=lambda r:(r['state'],r['district'].zfill(2))
if (len(A),len(B),len(C))!=(74,33,83) or len({key(r) for r in A})!=74 or len({key(r) for r in B})!=33 or len({key(r) for r in C})!=83 or {key(r) for r in A}&{key(r) for r in B}: bad('74, 33 and 83 different seats')
if any(num(r['net_usd'])<=0 for r in A) or any(num(r['net_usd'])!=0 for r in B): bad('a Democrat without or a Republican with money')
pre=sum(r['first_gift']<='2026-11-03' for r in A); late=[r for r in A if r['first_gift']=='2026-11-13']; total=sum(num(r['net_usd']) for r in A)
if pre+len(late)!=74: bad('a first gift between Election Day and November 13')
one=[r for r in A if num(r['william_saunders_nov_13_usd'])==7000]; no=[r['name'] for r in A if num(r['william_saunders_nov_13_usd'])==0]; without=sum(num(r['without_that_person_usd'])>0 for r in A)
if len(one)!=73 or no!=['Eric Jones'] or without!=51: bad(f'{len(one)} with that gift, without it {without}, not among them {no}')
if sum(num(r['without_that_person_usd'])>=3500 for r in A)!=47: bad('47 with $3,500 or more')
for r in A:
    if num(r['net_usd'])-num(r['without_that_person_usd']) not in (0,7000,10500,14000): bad('with and without that person: '+r['name'])
    if num(r['net_usd'])<num(r['william_saunders_nov_13_usd'])+0 or num(r['without_that_person_usd'])>num(r['net_usd']): bad('the sums of '+r['name'])
g=Counter(r['group'] for r in C); first={key(r) for r in C if key(r) in {key(x) for x in A}}
if sorted(g.values())!=[2,3,5,73] or len(first)!=73 or {key(r) for r in one}!=first: bad(f'the groups of the 83: {dict(g)}')
for k,w in (('william_saunders_nov_13',7000),('lauren_foster_nov_13',1000),('benjamin_west_nov_13',1000),('dylan_mavrides_nov_16',1000)):
    if {num(r[k]) for r in C}!={D(w)}: bad(k)
if {r['passed_on'] for r in C}!={'20261116'} or len({r['fec_id'] for r in C})!=83: bad('passed on')
if sum(num(r['william_saunders_nov_13']) for r in C)!=581000: bad('$581,000')
need('# Every new Democrat in the House has campaign money from people who work at Anthropic: 74 of 74\n'); need('107 of its voting members have never been in the House before: 74 Democrats and 33 Republicans.'); need('| Members | 74 | 33 |'); need(f'| With gifts from people at Anthropic by Election Day, November 3, 2026 | {pre} | 0 |'); need('| With gifts by November 23, 2026 | 74 | 0 |'); need(f'| Sum, refunds taken off | ${total:,.0f} | $0 |')
need('William Saunders, gave $7,000 each to 83 House Democrats: $3,500 for the primary and $3,500 for the general election of 2028'); need('has 166 lines, each with the employer "Anthropic", the occupation "AI Researcher" and the total for the year, $581,000.'); need('| New Democrats with a vote | 73 |\n| Democrats who come back after a gap | 5 |\n| Democrats who came in by a special election before | 2 |\n| Delegates from Guam, the Virgin Islands and Washington, D.C. | 3 |')
j=next((r for r in A if r['name']=='Eric Jones'),{}); need('Eric Jones of California, who had $7,500 from two other people at Anthropic on September 1, 2025.')
if (j.get('net_usd'),j.get('givers'),j.get('first_gift'),j.get('last_gift'),j.get('state'))!=('7500.00','2','2025-09-01','2025-09-01','CA'): bad('Eric Jones')
need(f'For {len(late)} of the 74, November 13 is the first day'); need('**Without William Saunders it would be 51 of the 74.**'); need('passed it on by check on November 16.'); need('ActBlue has October 22, 2025 and the campaign October 21.'); need('No first gift lies between October 27 and November 12, 2026, and so the 50 are 50 by either day.'); need('givers with the same first and last name are counted as one person, and a gift that was paid back is not counted')
if any('2026-10-26'<r['first_gift']<'2026-11-13' for r in A) or next((r['first_gift'] for r in A if r['name']=='Scott Wiener'),'')!='2025-10-22' or 'gifts' in A[0]: bad('the days of the first gifts')
need('| Lauren Foster | Not Employed | November 13, 2026 | 83 |\n| Benjamin West | Trajectory Labs | November 13, 2026 | 83 |\n| Dylan Mavrides | Jane Street Capital | November 16, 2026 | 83 |')
T=[]
if len(V)!=107 or {(r['name'],r['party']) for r in V}!={(r['name'],'Democratic') for r in A}|{(r['name'],'Republican') for r in B}: bad('the 107 of the five companies')
for n,k in (('Anthropic','anthropic'),('Google','google'),('Microsoft','microsoft'),('Meta','meta'),('OpenAI','openai')):
    d=[num(r[k]) for r in V if r['party']=='Democratic']; e=[num(r[k]) for r in V if r['party']=='Republican']; T.append(f'| {n} | {sum(x>0 for x in d)} | {sum(x>0 for x in e)} | ${sum(d):,.0f} |')
need('\n'.join(T)); by={r['name']:num(r['anthropic']) for r in V}
for r in A:
    if abs(by.get(r['name'],D(-1))-num(r['net_usd']))>D('0.01'): bad('two sums for '+r['name'])
cow=[r for r in B if num(r['ads_for_usd'])>0]
if len(cow)!=1 or 'Cowan' not in cow[0]['name'] or cow[0]['ads_for_usd']!='758575.50': bad('the one Republican with ads')
need('ads for $758,575.50 from Defending Our Values PAC. $7,935,067.63 of the $8,106,067.63'); need('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.'); need('about 5,300 people on September 30, 2026'); need('had about 204,000'); need('On December 2, 2026 Reps. Don Beyer, Sara Jacobs and Celeste Maloy'); need('on November 30, 2026, Anthropic\'s CEO Dario Amodei'); need('from December 21, 2026'); need(f'Both give 74, {pre} and 0.'); need('list of the Clerk of the House'); need('of December 17, 2026, 107'); need('On January 3, 2027')
need('"'+q.get('B1','?')+'"'); need('"'+q.get('A1','?')+'"'); need('limit of $3,500 an election',1,LM,'LIMITS'); need('without William Saunders it is 47 of 74',1,LM,'LIMITS'); need('Until November 23, 2026',1,LM,'LIMITS')
if q.get('F1')!='Anthropic | AI Researcher | 20261113 | 3500.00 | 581000.00' or len(Q)!=3: bad('the line of the form')
pic=[l for l in R.split('\n') if l.startswith('![')]
if pic:
    if len(pic)!=1 or not pic[0].endswith('](CARD.png)'): bad('the picture line')
    for w in (f'New Democrats, 74 of 74: {pre} light squares by Election Day, November 3, 2026, and {len(late)} dark ones ten days later, one AI researcher gave to all of them.','New Republicans, 0 of 33: 33 empty squares, not one gift.','"Anthropic", occupation "AI Researcher", date of receipt "11 13 2026", amount "3500.00", "Earmarked for Adrian Boafo for Congress", aggregate year-to-date "581000.00"'): need(w,1,pic[0],'the picture line')
    if any(num(r['william_saunders_nov_13_usd'])!=7000 for r in late): bad('one of the late ones without that gift')
days={'January 3, 2027','December 17, 2026','November 3, 2026','November 23, 2026','November 13, 2026','November 16, 2026','September 1, 2025','January 1, 2025','September 30, 2026','December 2, 2026','November 30, 2026','December 21, 2026','October 22, 2025','November 12, 2026'}
for x in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',ALL):
    if x not in days: bad('date '+x)
for i,w in (('S1','filing 2053516, received December 2, 2026, 11 PM Eastern time'),('S2','December 17, 2026'),('S4','December 2, 2026'),('S6','November 19, 2026')):
    if w not in S.get(i,{}).get('what',''): bad(i+' '+w)
Ad={s['address'] for s in S.values()}
if sorted(S)!=['S1','S2','S3','S4','S5','S6'] or [r['source_id'] for r in Q]!=['S1','S4','S5']: bad('the six sources')
for u in re.findall(r'\]\(([^)]+)\)',ALL):
    if u.startswith('http'):
        if u not in Ad: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
for s in S.values():
    if s['address'] not in ALL: bad('source without a link '+s['source_id'])
    if not re.fullmatch(r'[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for m in F: print(m)
print(f'{len(A)} of 74 new Democrats, {pre} by Election Day, {without} without one person,',sum(num(r["net_usd"])>0 for r in B),'of 33 new Republicans'); print('count:','FAIL' if F else 'PASS'); sys.exit(bool(F))
