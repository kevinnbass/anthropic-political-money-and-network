"""python3 -IB spike/build/count.py --check : every number of the picture out of the two tables of the page, then the picture drawn again."""
import csv,hashlib,subprocess,sys,tempfile
from pathlib import Path
S=Path(__file__).resolve().parent.parent; T=S.parent/'tables'
tab=lambda n:list(csv.DictReader((T/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
def stop(w): print('count: FAIL: '+w); sys.exit(1)
def ck(w,a,b):
    print(w+':',a)
    if a!=b: stop(f'{w}: {a}, the picture says {b}')
v='republican_senators_and_the_partys_senate_funds'; R=tab('12_day_blocks_side_by_side.tsv'); k=[r['first_day'] for r in R].index('2026-07-13'); m=lambda r:float(r[v])
ck('bars, last day of the tall one',(len(R),R[k]['last_day']),(57,'2026-07-24')); ck('the 12 days, dollars and people',(int(m(R[k])),int(R[k]['givers'])),(674893,20))
ck('all bars before it',round(sum(map(m,R[:k]))),735000); ck('the next largest bar',(int(max(m(r) for i,r in enumerate(R) if i!=k)),max((m(r),r['first_day'][:7]) for i,r in enumerate(R) if i!=k)[1]),(341600,'2026-09'))
C={r['by_the_fund_that_took_the_gift_in']:(int(r['from_jan_1_2025_to_july_12_2026']),int(r['july_13_to_24_2026'])) for r in tab('senators_before_and_in_the_12_days.tsv')}
ck('Scott and Wicker, before and in the 12 days',(C['Tim Scott'],C['Roger F. Wicker']),((0,59500),(0,37000)))
page=(S/'README.md').read_text()+(S/'ALT.txt').read_text()
for w in ('$735,000','$674,893','20 people','$341,600','$59,500','$37,000'):
    if w not in page: stop('not on the page: '+w)
for l in (S/'MANIFEST.sha256').read_text().split('\n'):
    if l:
        a,f=l.split('  ',1)
        if hashlib.sha256((S/f).read_bytes()).hexdigest()!=a: stop('changed file '+f)
if '--no-picture' not in sys.argv:
    from PIL import Image,ImageChops
    with tempfile.TemporaryDirectory() as d:
        z=subprocess.run([sys.executable,'-IB',str(S/'build/draw_card.py'),d+'/x.png'],capture_output=True,text=True)
        if z.returncode: stop('the picture: '+z.stderr[-300:])
        if ImageChops.difference(Image.open(d+'/x.png').convert('RGB'),Image.open(S/'CARD.png').convert('RGB')).getbbox(): stop('the picture is another one')
print('count: PASS')
