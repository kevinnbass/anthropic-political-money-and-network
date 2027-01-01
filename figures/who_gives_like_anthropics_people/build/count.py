"""python3 -IB build/count.py --check : adds up every gift behind every dot, holds the sums against the tables, the page and the card's numbers, and draws the card again. --no-picture leaves the drawing out."""
import csv,datetime,hashlib,subprocess,sys,tempfile
from collections import defaultdict
from pathlib import Path
E=Path(__file__).resolve().parent.parent
def tab(n): return list(csv.DictReader((E/'tables'/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
def stop(w): print('count: FAIL: '+w); sys.exit(1)
G=tab('every_gift_in_the_clusters.tsv'); D=tab('every_cluster_on_the_card.tsv'); R=tab('companies_on_the_card.tsv'); A=tab('every_employer_with_a_cluster.tsv'); T=tab('by_trade.tsv'); K=tab('paid_back_later.tsv'); C=tab('cancer_practice_the_same_nine.tsv'); page=(E/'README.md').read_text()
g=defaultdict(list)
for x in G: g[x['cluster']].append(x)
if set(g)!={d['cluster'] for d in D}: stop('a cluster without gifts, or gifts without a cluster')
day=datetime.date.fromisoformat
for d in D:
    v=g[d['cluster']]; w=d['company']+', '+d['politician_or_fund']+', '+d['first_day']
    if round(sum(float(x['dollars']) for x in v))!=int(d['dollars']): stop('the sum of '+w)
    if len({x['person_in_this_cluster'] for x in v})!=int(d['people']) or int(d['people'])<5: stop('the people of '+w)
    if min(x['day'] for x in v)!=d['first_day'] or (day(max(x['day'] for x in v))-day(d['first_day'])).days>2: stop('the three days of '+w)
    if {(x['company'],x['politician_or_fund']) for x in v}!={(d['company'],d['politician_or_fund'])}: stop('the names of '+w)
    p=defaultdict(float)
    for x in v: p[x['person_in_this_cluster'],x['day']]+=float(x['dollars'])
    if min(p.values())<1000: stop('a person under $1,000 in '+w)
for r in R:
    v=[d for d in D if d['company']==r['company']]; pol={(d['politician_or_fund'],d['party']) for d in v}
    if round(sum(float(x['dollars']) for x in G if x['company']==r['company']))!=int(r['dollars']) or len(v)!=int(r['clusters']): stop('dollars or clusters of '+r['company'])
    if len(pol)!=int(r['politicians_and_funds']) or [sum(q==k for _,q in pol) for k in('Democrat','Republican','fund')]!=[int(r[k]) for k in('democrats','republicans','joint_funds')]: stop('politicians of '+r['company'])
if {d['company'] for d in D}-{r['company'] for r in R}: stop('a dot without a row')
FULL={'New York Cancer & Blood':'New York Cancer & Blood Specialists','Apollo':'Apollo Global Management'}
hi={a['employer']:a for a in A if a['gifts_from_dollars']=='1000'}; tr={t['employer']:t for t in T}
for r in R:
    n=FULL.get(r['company'],r['company']); a=hi.get(n); t=tr[n]
    if ((int(a['politicians_and_funds']),int(a['dollars'])) if a else (0,0)) != (int(r['politicians_and_funds']),int(r['dollars'])): stop('the long list has another number for '+n)
    if (t['politicians_and_funds'],t['dollars'],t['people_who_gave_1000_or_more'])!=(r['politicians_and_funds'],r['dollars'],r['people_who_gave_1000_or_more']): stop('by_trade.tsv has another number for '+n)
if {n for n,a in hi.items() if int(a['politicians_and_funds'])>=7}!={FULL.get(r['company'],r['company']) for r in R if int(r['politicians_and_funds'])>=7}: stop('somebody with seven or more is missing on the card')
# October 1 to 14, 2026 stands in the pre-election reports, which the FEC's gift file mostly lacks: that file gave 2 clusters there
october=lambda D:sum('2026-10-01'<=d['first_day']<='2026-10-14' for d in D)
if october(D)<10: stop('the clusters of October 1 to 14 are missing')
if october([d for d in D if not '2026-10-01'<=d['first_day']<='2026-10-14']+D[:2])>=10: stop('the control: a count without October was not seen')
WORD='none one two three four five six'.split(); top=max(int(t['politicians_and_funds']) for t in T if t['trade']=='Banks'); lo=sorted(((int(a['politicians_and_funds']),a['employer']) for a in A if a['gifts_from_dollars']=='500'),reverse=True); n19=R[0]['politicians_and_funds']
need=[f"# People at Anthropic: {n19} politicians. At any bank: {WORD[top]} at most.",f"for {n19} politicians and joint funds",f"{len(G):,} gifts behind the {len(D)} dots",f"{R[0]['people_who_gave_1000_or_more']} people at Anthropic gave"]+[f"({n})" for n,e in lo if n>=int(n19)]
for w in need:
    if w not in page: stop('not on the page: '+w)
if sum(n>int(n19) for n,_ in lo)!=2: stop('the page says two are ahead from $500 up')
own=R[0]; back=sum(int(k['dollars']) for k in K if k['company']=='Anthropic'); per=defaultdict(set)
for c in C: per[c['giver']].add(c['politician_or_fund'])
for w in [f"${int(own['dollars']):,}",f"${back:,}",f"{len(C)} gifts",f"${sum(float(c['dollars']) for c in C):,.0f}",f"{sum(len(v)==9 for v in per.values())} of the {len(per)}"]+[f"| {r['company']} | {r['trade']} | {r['politicians_and_funds']} | {r['democrats']} | {r['republicans']} | {r['joint_funds']} | {r['people_in_4_or_more']} | ${int(r['dollars']):,} | {r['people_who_gave_1000_or_more']} |" for r in R]:
    if w not in page: stop('not on the page: '+w)
for l in (E/'MANIFEST.sha256').read_text().split('\n'):
    if l:
        h,f=l.split('  ',1)
        if hashlib.sha256((E/f).read_bytes()).hexdigest()!=h: stop('changed file '+f)
if '--no-picture' not in sys.argv:
    from PIL import Image,ImageChops
    with tempfile.TemporaryDirectory() as d:
        r=subprocess.run([sys.executable,'-IB',str(E/'build/draw_card.py'),d+'/x.png'],capture_output=True,text=True)
        if r.returncode: stop('the picture: '+r.stderr[-300:])
        if ImageChops.difference(Image.open(d+'/x.png').convert('RGB'),Image.open(E/'CARD.png').convert('RGB')).getbbox(): stop('the picture is another one')
print(len(G),'gifts,',len(D),'dots,',len(R),'companies'); print('count: PASS')
