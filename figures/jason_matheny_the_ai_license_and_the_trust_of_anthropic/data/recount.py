"""Counts three words in three papers again with another reader of the PDF (pdftotext -layout), and holds the days against each other.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv; needs pdftotext)"""
import csv,datetime,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8'),delimiter='\t')); bad=[]
F={r['source_id']:Z/r['file'] for r in rd(O/'sources.tsv')}
lay=lambda p:subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace')
for r in rd(O/'tables/words_counted.tsv'):
    t=lay(F[r['source_id']]); u=re.sub('-\\s*\\n\\s*','',t); n={w:len(re.findall('\\b'+w,u,re.I)) for w in ('Anthropic','trustee','OpenAI')}
    ok=n['Anthropic']==int(r['Anthropic'])==0 and n['trustee']==int(r['trustee']) and n['OpenAI']==int(r['OpenAI']); print(r['paper'],'|',n,'|',ok); bad+=[r['paper']] if not ok else []
d=[datetime.date(2023,6,22),datetime.date(2023,7,17),datetime.date(2023,8,1),datetime.date(2023,10,30)]
g=[(b-a).days for a,b in zip(d,d[1:])]; print('days between the form, Vox, the nine pages and the order:',g); bad+=['days'] if g!=[25,15,90] else []
R=(O/'README.md').read_text(encoding='utf-8'); H=rd(O/'tables/what_they_wrote.tsv'); bad+=['rows'] if len(H)!=7 or any(r['words'] not in R for r in H) else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
