"""Holds this page against its tables.  python3 -IB build/count.py"""
import csv,re
from collections import Counter
from pathlib import Path
O=Path(__file__).resolve().parent.parent; T=(O/'README.md').read_text(encoding='utf-8')
r=lambda n:list(csv.DictReader(open(O/'tables'/n,encoding='utf-8'),delimiter='\t'))
A,B=r('the_seven_at_other_committees.tsv'),r('entries_without_the_company.tsv'); bad=[]
n=len({x['fec_id'] for x in A}); per=Counter(p for x in A for p in x['people_listed_at_anthropic'].split(', '))
if n!=len(A): bad.append('a committee stands twice')
for s in [f'**{n} other committees list',f"in {sum(int(x['entries']) for x in A)} entries",f"**{len(B)} entries, at {len({x['fec_id'] for x in B})} committees"]+[f'| {p} | {k} |' for p,k in per.items()]:
    if s not in T: bad.append('not on the page: '+s)
if len(per)!=7: bad.append('not seven people')
if any(x['version']!='first version' for x in B): bad.append('a corrected version')
print(*bad,sep='\n'); print('count:','FAIL' if bad else 'PASS'); raise SystemExit(bool(bad))
