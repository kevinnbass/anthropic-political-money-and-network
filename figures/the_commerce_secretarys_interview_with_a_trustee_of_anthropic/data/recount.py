"""Counts the names in four papers again and compares the two versions of Anthropic's page.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); S=[r['file'] for r in rd('sources.tsv')]
raw=lambda f:(P/f).read_text(encoding='utf-8',errors='replace')
text=lambda f:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',raw(f)))))
for r,f in zip(rd('tables/the_search.tsv'),S[:4]):
    t=text(f); n=tuple(str(t.count(w)) for w in('Christiano','OpenAI','Anthropic')); print(r['paper'],*n)
    if n!=(r['christiano'],r['openai'],r['anthropic']): bad.append(r['paper'])
w='to take a new role as the Head of AI Safety at the U.S. AI Safety Institute'; a,b=(text(f).count(w) for f in S[4:6]); print('the sentence on where he went: first version',a,'second version',b)
if (a,b)!=(1,0): bad.append('the two versions')
c=rd('tables/the_calendar.tsv'); n=sum(int(r['days_that_can_be_read']) for r in c[:-1]); k=sum(len(r['days_with_sam_altman'].split(', ')) for r in c[:-1] if r['days_with_sam_altman']!='-'); print('the calendar:',n,'days,',k,'with Sam Altman')
if (str(n),str(k))!=(c[-1]['days_that_can_be_read'],c[-1]['days_with_sam_altman']): bad.append('the_calendar.tsv')
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
