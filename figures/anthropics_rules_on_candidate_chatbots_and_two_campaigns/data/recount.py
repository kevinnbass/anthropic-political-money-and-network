"""Counts the word parody in four papers of Anthropic again.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv; needs pdftotext)"""
import csv,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); F={r['source_id']:P/r['file'] for r in rd('sources.tsv')}
for r in rd('tables/the_words.tsv'):
    b=F[r['source_id']].read_bytes(); t=subprocess.run(['pdftotext','-raw',str(F[r['source_id']]),'-'],capture_output=True).stdout.decode('utf-8','replace') if b[:4]==b'%PDF' else b.decode('utf-8','replace')
    if r['parody']!='0': t=re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style)[^>]*>.*?</(script|style)>',' ',t))
    n=len(re.findall('(?i)parody',t)); print(r['paper'],n,len(t),'signs')
    if str(n)!=r['parody'] or len(t)<5000: bad.append(r['paper'])
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
