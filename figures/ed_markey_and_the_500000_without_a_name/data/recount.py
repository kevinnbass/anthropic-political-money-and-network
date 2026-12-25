"""Adds up the gifts and the payments again out of the election commission's data.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,json,sys
from collections import defaultdict
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); S=[r['file'] for r in rd('sources.tsv')]
g,c,a,m=(json.loads((P/f).read_text())['results'] for f in S[2:6]); cents=lambda x:round(x*100); money=lambda x:f'${x/100:,.2f}'
G=[r for r in g if r['memo_code']!='X']; by=defaultdict(int)
for r in G: by[r['contributor_name']]+=cents(r['contribution_receipt_amount'])
L=sorted(by.items(),key=lambda x:-x[1]); print(len(G),'gifts,',money(sum(by.values())),'largest giver',L[0][0],money(L[0][1]),'next',money(L[1][1]))
T=rd('tables/all_gifts.tsv')
if len(T)!=len(G) or sum(cents(float(r['dollars'])) for r in T)!=sum(by.values()): bad.append('all_gifts.tsv')
if 'PUBLIC FIRST ACTION' not in L[0][0] or money(L[0][1])!=rd('tables/the_gift.tsv')[0]['dollars'] or L[1][1]>=L[0][1]: bad.append('the_gift.tsv')
if [r['together'] for r in rd('tables/the_largest_givers.tsv')]!=[money(v) for k,v in L[:6]]: bad.append('the_largest_givers.tsv')
for r in rd('tables/the_nonprofits.tsv'):
    x=sum(cents(y['contribution_receipt_amount']) for y in g+m if y['memo_code']!='X' and y['contributor_name'].replace(' INC.','')==r['nonprofit'].upper()); print(r['nonprofit'],money(x))
    if money(x)!=r['gave_to_the_super_pac']: bad.append(r['nonprofit'])
E=rd('tables/every_payment.tsv')
for r,D in zip(rd('tables/both_sides.tsv'),(c,a)):
    N=[x for x in D if x['filing_form']=='F24']; w=lambda k:money(sum(cents(x['expenditure_amount']) for x in N if x['support_oppose_indicator'] in k)); X=(str(len(N)),w('S'),w('O'),w('SO')); print(r['super_pac'],*X)
    if X!=(r['payments'],r['for_its_own_candidate'],r['against_the_other_one'],r['together']): bad.append(r['super_pac'])
    M=[x for x in E if x['super_pac']==r['super_pac']]
    if len(M)!=len(N) or money(sum(cents(float(x['dollars'])) for x in M))!=X[3]: bad.append('every_payment.tsv '+r['super_pac'])
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
