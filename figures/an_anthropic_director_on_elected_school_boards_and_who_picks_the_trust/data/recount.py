"""Adds up the gifts and the money for District 6 again out of the state's rows in this folder.  python3 -I data/recount.py"""
import csv
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
H=Path(__file__).resolve().parent; bad=[]
rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)); dt=lambda s:datetime.strptime(s.split()[0],'%m/%d/%Y').date(); us=lambda s:D(s.replace('$','').replace(',',''))
C=rd(H/'cvr_hastings.tsv'); R=rd(H/'rcpt_hastings.tsv'); X=rd(H/'expn_2173230.tsv'); last={}
for c in C: last[c['filing_id']]=max(last.get(c['filing_id'],0),int(c['amend_id']))
name={(c['filing_id'],int(c['amend_id'])):c for c in C}; print(len(R),'rows with his name in',len(last),'reports')
G=[r for r in R if r['form_type']=='A' and int(r['amend_id'])==last[r['filing_id']] and 'charter' in name[(r['filing_id'],int(r['amend_id']))]['filer_naml'].lower() and dt(r['rcpt_date'])>=datetime(2014,3,4).date()]
s=sum(D(r['amount']) for r in G); print('gifts to committees with Charter in the name since March 4, 2014:',len(G),s)
T=rd(H.parent/'tables/gifts_by_committee.tsv'); bad+=['all gifts'] if (str(len(G)),s)!=(T[-1]['gifts'],us(T[-1]['dollars'])) else []
K={}
for r in G: K.setdefault(name[(r['filing_id'],int(r['amend_id']))]['filer_id'],[]).append(D(r['amount']))
bad+=['by committee'] if sorted((len(v),sum(v)) for v in K.values())!=sorted((int(t['gifts']),us(t['dollars'])) for t in T[:-1]) else []
d=[(r['rcpt_date'].split()[0],D(r['amount'])) for r in G if r['filing_id']=='2173230']; print('to the committee in the first half of 2017:',d); bad+=['2017'] if sorted(x[1] for x in d)!=[us(t['dollars']) for t in rd(H.parent/'tables/gifts_2017.tsv')] else []
v=max(int(x['amend_id']) for x in X); six=[x for x in X if x['form_type']=='D' and int(x['amend_id'])==v and x['dist_no']=='06']; n=0
for t in rd(H.parent/'tables/district_6.tsv'):
    a=sum(D(x['amount']) for x in six if t['candidate'] in ('together',x['cand_naml'])); print('District 6,',t['candidate'],a); bad+=[t['candidate']] if a!=us(t['dollars']) else []
z=max(dt(r['rcpt_date']) for r in G); print('last gift:',z); bad+=['last'] if str(z)!='2026-04-27' else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
