"""Looks up in your own copies which of the laws has the ban on trade secrets, and counts the words in the bill.
python3 -I data/recount.py FOLDER"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); S={r['source_id']:r['file'] for r in rd('sources.tsv')}
def text(f): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',(P/f).read_text(encoding='utf-8',errors='replace')))))
for r in rd('tables/the_laws.tsv'):
    t=text(S[r['source_id']]); n=len(re.findall(r'not have access to any trade secrets',t)); print(r['year'],r['for_whom'],n)
    if (n==0)!=(r['on_a_rivals_secrets']=='nothing on it') or (n and r['on_a_rivals_secrets'].strip('"') not in t): bad.append(r['year'])
b=text(S['S1'])
for r in rd('tables/words_in_the_bill.tsv'):
    n=sum(len(re.findall(re.escape(w),b,re.I)) for w in r['words'].split(' or '))
    if str(n)!=r['times']: bad.append(r['words'])
for r in rd('tables/the_money.tsv'):
    a,c,d=(int(r[k].strip('$').replace(',','')) for k in ('together','direct','shares_of_joint_funds'))
    if a!=c+d: bad.append(r['senator'])
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
