"""Multiplies the shares by the price again, reads the thirteen forms out of the list and counts the words in the transcript.
python3 -I data/recount.py [FOLDER]   (with the folder of your copies: needs pdftotext)"""
import csv,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]
F=[r['number'] for r in rd('tables/one_percent.tsv')]; n=int(F[0].replace(',','')); c=round(float(F[1].strip('$'))*100); v=n*c/100/100; print(f'1 percent of {n:,} shares at ${c/100:.2f} is ${v:,.0f}')
if F[2]!=f'${v:,.0f}' or F[3]!=f'${v/1e9:.1f} billion': bad.append('the sum')
if len(sys.argv)>1:
    P=Path(sys.argv[1]); S={r['what']:r['file'] for r in rd('sources.tsv')}
    text=lambda w:subprocess.run(['pdftotext','-layout',str(P/next(f for k,f in S.items() if w in k)),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace')
    t=text('Brookings')
    for r in rd('tables/the_search.tsv'):
        k=t.count(r['words']); print(r['words'],k)
        if str(k)!=r['times_in_the_transcript']: bad.append(r['words'])
    f=[]
    for line in text('list of papers').splitlines():
        a=line.split()
        if '450' in a and 'Withheld' in a: i=a.index('NSCAI'); f.append((a[2],a[i-2],a[i-1]))
    print(len(f),'forms, the longest:',max(f,key=lambda x:int(x[2])))
    if sorted(f)!=sorted((r['member'],r['date_on_the_list'],r['pages']) for r in rd('tables/the_forms.tsv')): bad.append('the forms')
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
