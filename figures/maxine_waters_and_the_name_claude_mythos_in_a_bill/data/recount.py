"""Counts the vote again out of the committee's paper, name by name.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv, needs pdftotext)"""
import csv,datetime,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); F={r['source_id']:Z/r['file'] for r in rd(O/'sources.tsv')}; bad=[]
pdf=lambda k,*a:subprocess.run(['pdftotext',*a,str(F[k]),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace')
t=pdf('S2','-layout'); T=rd(O/'tables/the_vote.tsv'); v={}
for l in t.split('\n'):
    for n in [x['member'] for x in T]:
        i=l.find(' '+n+'  ') if l.rstrip()!=' '*(len(l.rstrip())-len(n))+n else l.find(n)
        if i<0: continue
        nxt=min([l.find(' '+m['member'],i+3) for m in T if l.find(' '+m['member'],i+3)>0] or [len(l)]); v[n]='X' in l[i+len(n)+1:nxt]
d=[x for x in T if x['party']=='Democrat']; r=[x for x in T if x['party']=='Republican']; y=sum(v.get(x['member'],False) for x in d); n=sum(v.get(x['member'],False) for x in r)
print('Democrats with a mark:',y,'of',len(d),'Republicans with a mark:',n,'of',len(r)); bad+=['vote'] if (y,n)!=(23,30) or '(23-30)' not in t else []
bad+=['table'] if sum(x['vote']=='yes' for x in d)!=y or sum(x['vote']=='no' for x in r)!=n or any(x['vote'] not in ('yes','no mark') for x in d) else []
p=pdf('S4','-raw').split('\f'); s=[i+1 for i,x in enumerate(p) if 'Mythos' in x]; print('pages of the report with Mythos:',s); bad+=['report'] if 10 in s or 22 not in s else []
a=(O/'data/the_amendment_read_by_eye.txt').read_text(encoding='utf-8'); print('times Claude Mythos in the amendment:',a.count('Claude Mythos')); bad+=['amendment'] if a.count('similar to or more advanced than Claude Mythos')!=2 else []
D=datetime.date; k=(D(2026,5,13)-D(2026,4,7)).days; print('days from April 7 to May 13:',k); bad+=['days'] if k!=36 or 'five weeks and a day' not in (O/'README.md').read_text(encoding='utf-8') else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
