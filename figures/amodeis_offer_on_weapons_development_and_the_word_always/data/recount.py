"""Finds the four sentences and the day of each e-mail in the court's file again and counts the words in the post and in the press.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv; needs pdftotext)"""
import csv,datetime,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); F={r['source_id']:P/r['file'] for r in rd('sources.tsv')}
sq=lambda t:re.sub('[^a-z0-9]','',t.lower()); web=lambda f:' '.join(html.unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style)[^>]*>.*?</(script|style)>',' ',f.read_text(encoding='utf-8',errors='replace')))).split())
E=[sq(x) for x in subprocess.run(['pdftotext','-raw',str(F['S1']),'-'],capture_output=True).stdout.decode('utf-8','replace').split(chr(12))]
for r in rd('tables/the_four_emails.tsv'):
    a,b=int(r['page_of_the_file'].split('-')[0]),int(r['page_of_the_file'].split('-')[-1]); t=''.join(E[a-1:b]); back=''.join(E[max(0,a-2):a]); d=datetime.datetime.strptime(r['day'],'%B %d, %Y'); day=sq(d.strftime('%A, %B ')+str(d.day)+', 2026'); ok=(sq(r['words']) in t,day in back,'darioamodei' in back); print(r['day'],'page',r['page_of_the_file'],*ok)
    if not all(ok): bad.append('the e-mail of '+r['day'])
t=web(F['S2'])
for r in rd('tables/the_words.tsv'):
    n=len(re.findall(r['word'],t,re.I)); print(r['word'],n)
    if str(n)!=r['times_in_the_post'] or len(t)<7000: bad.append('the word '+r['word'])
for r in rd('tables/the_press.tsv'):
    t=web(F[r['source_id']]); n=[str(len(re.findall(w,t,re.I))) for w in ('weapons? development','combat operations','amodei')]; print(r['who'],*n)
    if n!=[r['weapons_development'],r['combat_operations'],r['amodei']]: bad.append(r['who'])
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
