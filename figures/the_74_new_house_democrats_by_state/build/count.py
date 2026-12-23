"""Counts every number of this page again from its table.  python3 -IB build/count.py --check"""
import re,sys
from decimal import Decimal as D,ROUND_HALF_UP
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
A=rows('tables/new_democrats.tsv'); S=rows('sources.tsv'); R=(O/'README.md').read_text(); X=(O/'LIMITS.md').read_text()
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
def num(x):
    try: return D(x)
    except Exception: bad('not a number: '+x[:20]); return D(0)
dol=lambda x:f"${int(D(x).quantize(D(1),ROUND_HALF_UP)):,}"
ST=dict(AZ='Arizona',CA='California',CO='Colorado',CT='Connecticut',FL='Florida',GA='Georgia',IL='Illinois',IN='Indiana',IA='Iowa',KY='Kentucky',MD='Maryland',MA='Massachusetts',MI='Michigan',MN='Minnesota',MO='Missouri',MT='Montana',NE='Nebraska',NV='Nevada',NH='New Hampshire',NJ='New Jersey',NY='New York',NC='North Carolina',OH='Ohio',PA='Pennsylvania',SC='South Carolina',TN='Tennessee',TX='Texas',VA='Virginia',WI='Wisconsin')
if len(A)!=74 or len({(r['state'],int(r['district'])) for r in A})!=74 or len({r['name'] for r in A})!=74 or {r['state'] for r in A}!=set(ST): bad('74 members, 74 seats, 29 states')
pre=[r for r in A if r['first_gift']<='2026-11-03']; late=[r for r in A if r['first_gift']=='2026-11-13']
if (len(pre),len(late))!=(50,24): bad(f'{len(pre)} by Election Day and {len(late)} ten days later')
for r in A:
    if num(r['net_usd'])-num(r['without_that_person_usd']) not in (0,7000,10500,14000): bad('with and without that person: '+r['name'])
if min(num(r['net_usd']) for r in A)!=7000: bad('the smallest sum')
no=[r['name'] for r in A if num(r['william_saunders_nov_13_usd'])!=7000]
if no!=['Eric Jones']: bad(f'without the gift of November 13: {no}')
want=[f"| {ST[r['state']]} | {int(r['district'])} | {r['name']} | {dol(num(r['net_usd']))} | {'by Election Day' if r['first_gift']<='2026-11-03' else 'ten days later'} |" for r in sorted(A,key=lambda r:(ST.get(r['state'],''),int(r['district'])))]
have=[l for l in R.split('\n') if re.match(r'\| [A-Z][A-Za-z ]+ \| \d+ \|',l)]
if have!=want: bad('the list on the page is not the table: '+str([h for h in have if h not in want][:2]))
need('# Is your new congressman on the list? All 74 new Democrats in the House, by state\n'); need('These are the 74 Democrats who come into the House of Representatives for the first time on January 3, 2027'); need(f"All 74 have such gifts, {dol(sum(num(r['net_usd']) for r in A))} in all. The smallest sum is $7,000.")
need('"By Election Day" is November 3, 2026, 50 members. "Ten days later" is November 13, 2026, 24 members: on that day one AI researcher at Anthropic gave $7,000 each to 73 of the 74, to all but Eric Jones of California.'); need("January 1, 2025 to November 23, 2026, rounded to whole dollars, refunds taken off."); need('](../every_new_house_democrat_and_anthropic/)'); need('](CARD.png)')
q={r['id']:r['words'] for r in rows('tables/quotations.tsv')}; by={r['name']:num(r['net_usd']) for r in A}; top=sorted(A,key=lambda r:-num(r['net_usd']))[:3]
if [r['name'] for r in top]!=['Scott Wiener','Manny Rutinel','Brad Lander'] or sorted(q)!=['Q1','Q2','Q3','Q4']: bad('the three biggest sums, the four passages')
for n,l in (('Scott Wiener','September 29, 2025'),('Manny Rutinel','May 17, 2024'),('Jacqui V. Irwin','September 28, 2024')):
    if len(re.findall(re.escape('| '+n+' | ')+r'[^\n]*'+re.escape(f'| {l} | {dol(by.get(n,D(0)))} |'),R))!=1: bad('the law of '+n)
need(f"The third is that of Brad Lander, {dol(by.get('Brad Lander',D(0)))}."); need('signed on May 14, 2026: "'+q.get('Q3','?')+'"'); need('"'+q.get('Q1','?')+'" and "'+q.get('Q2','?')+'"'); need('No report says that a gift was for a law.'); need('the bills of all 74 were not searched'); need('as one of three prime sponsors'); need('Rutinel is among its co-sponsors.')
for w in ('People, not the company.','It is legal,','Until November 23, 2026.','None of the 33 new Republicans**','which the Clerk calls unofficial'): need(w,X)
if [r['source_id'] for r in S]!=['S1','S2','S3','S4','S5','S6','S7','S8'] or not all(r['address'].startswith(w) for r,w in zip(S,('https://docquery.fec.gov/pdf/','https://clerk.house.gov/xml/lists/','https://www.fec.gov/data/receipts/','https://leg.colorado.gov/bills/sb24-205','https://leg.colorado.gov/bills/sb26-189','https://sd11.senate.ca.gov/news/','https://www.claimsjournal.com/','https://news.bgov.com/'))) or any(r['address'] not in R for r in S[1:2]+S[3:]) or any(not re.fullmatch('[0-9a-f]{64}',r['sha256_of_the_saved_file']) for r in S): bad('sources.tsv')
print('\n'.join('WRONG '+f for f in F) if F else f'74 members in {len(ST)} states, {len(pre)} by Election Day, {len(late)} ten days later'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
