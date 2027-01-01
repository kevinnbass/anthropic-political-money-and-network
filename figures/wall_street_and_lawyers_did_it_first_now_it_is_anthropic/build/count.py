"""python3 -IB build/count.py --check : adds up every gift behind every dot, holds it against the dots, the rows of the card, the speed table and the page, and draws the picture again. Ends in PASS or FAIL.
python3 -IB build/count.py --control : spoils one gift, one day and one row in memory, takes the groups of October 1 to 14 out, and must fail each time."""
import csv,sys,json,re,datetime as dt
from collections import defaultdict,Counter
from pathlib import Path
H=Path(__file__).resolve().parent.parent
tab=lambda n:list(csv.DictReader(open(H/'tables'/n),delimiter='\t',quoting=csv.QUOTE_NONE)); day=dt.date.fromisoformat
class Bad(Exception): pass
def need(c,w):
    if not c: raise Bad(w)
def run(G,D,Q,F,S,K,T):
    g=defaultdict(list)
    for x in G: g[x['election'],x['cluster']].append(x)
    per=defaultdict(list)
    for k,v in g.items():
        a=[day(x['day']) for x in v]; need(len({x['person_in_this_cluster'] for x in v})>=5,f'five people {k}'); need((max(a)-min(a)).days<=2,f'three days {k}')
        c=Counter()
        for x in v: c[x['person_in_this_cluster'],x['day']]+=float(x['dollars'])
        need(min(c.values())>=1000,f'$1,000 each {k}'); need(len({x['politician_or_fund'] for x in v})==1,f'one receiver {k}')
        per[k[0],v[0]['politician_or_fund']].append((sum(float(x['dollars']) for x in v),len({x['person_in_this_cluster'] for x in v}),min(a)))
    need(set(per)=={(d['election'],d['politician_or_fund']) for d in D},'dots and gifts have the same receivers')
    for d in D:
        v=per[d['election'],d['politician_or_fund']]; need(abs(sum(x[0] for x in v)-float(d['dollars']))<1,f'dollars {d}'); need(len(v)==int(d['clusters']) and str(min(x[2] for x in v))==d['first_day'],f'clusters {d}'); need(max(x[1] for x in v)<=int(d['colleagues'])<=sum(x[1] for x in v),f'colleagues {d}')
    need([q['election'] for q in Q]==[str(y) for y in range(2000,2027,2)],'fourteen elections')
    for q in Q:
        v=[d for d in D if d['election']==q['election']]; need([sum(d['kind']==k for d in v) for k in('politician','shared fund')]==[int(q['politicians']),int(q['shared_funds'])],f'number of dots {q}')
        need(abs(sum(int(d['dollars']) for d in v)-int(q['dollars']))<=len(v),f'dollars of the row {q}'); need(abs(round(int(q['dollars'])*K[q['election']])-int(q['dollars_2026']))<=2,f'2026 dollars {q}')
        f=[x for x in F if x['election']==q['election'] and x['from_dollars']=='1000']; need(f[0]['employer']==q['employer'] and int(f[0]['politicians_and_shared_funds'])==len(v)>int(f[1]['politicians_and_shared_funds']),f'first place {q}'); need(f[0]['people_in_clusters']==q['people'],f'people {q}')
    A=sorted(d['first_day'] for d in D if d['election']=='2026' and d['kind']=='politician'); need((A[0],A[9])==('2025-10-20','2026-08-13'),'first and tenth politician'); need((S[0]['employer'],S[1]['employer'])==('ANTHROPIC','GLOBAL CROSSING') and int(S[0]['days_from_first_politician_to_tenth'])==(day(A[9])-day(A[0])).days and float(S[1]['months'])>15.5,'speed')
    b=[x for x in G if x['election']=='2026' and x['politician_or_fund']=='BORES ALE' and x['day']<='2025-10-21']; need(len({x['person_in_this_cluster'] for x in b})==21 and sum(float(x['dollars']) for x in b)==129000,'21 people, $129,000')
    n={q['election']:int(q['politicians'])+int(q['shared_funds']) for q in Q}
    L=Q[-1]; old=[n[y] for y in n if y!='2026']; W={5:'five',7:'seven'}
    late={d['politician_or_fund'] for d in D if d['election']=='2026' and '2026-10-01'<=d['first_day']<='2026-10-14'}; need(late=={'CUELLAR HEN','BOOKER COR','BENNETT REB'},f'the groups of October 1 to 14: {sorted(late)}')
    s=[x for x in F if x['election']=='2026' and x['from_dollars']=='500']; need([(x['employer'],x['politicians_and_shared_funds']) for x in s[:3]]==[('BROWNSTEIN HYATT','30'),('BGR','25'),('ANTHROPIC',str(n['2026']))],'from $500 up')
    for w in(f"| {n['2026']} | {L['people']} | ${int(L['dollars']):,} | ${int(L['dollars_2026']):,} | {L['second_place']} {L['second_has']} |",f"{L['politicians']} politicians and two shared funds",f"in {W[sum(x>n['2026'] for x in old)]} elections the first had more, in {W[sum(x<n['2026'] for x in old)]} fewer",f"the same {n['2026']} and ${int(L['dollars']):,}",'Brownstein Hyatt (30) and BGR (25) are ahead of Anthropic (19)','$108,500',f"**{n['2006']}** in 2006",f"**{n['2008']}** in 2008",f"**{n['2024']}** in 2024",f"**{n['2026']}** in 2026",'21 people','$129,000','297 days'): need(w in T,'page: '+w)
def load(): return [tab('gifts.tsv'),tab('dots.tsv'),tab('leaders.tsv'),tab('first_five_each_election.tsv'),tab('speed.tsv'),json.load(open(H/'tables/to_2026_dollars.json')),(H/'README.md').read_text()]
if '--control' in sys.argv:
    def a(L): L[0][0]['dollars']='900'
    def b(L): L[0][0]['day']='1999-01-01'
    def c(L): L[2][-1]['dollars_2026']='1'
    def e(L):
        gone={d['politician_or_fund'] for d in L[1] if d['election']=='2026' and '2026-10-01'<=d['first_day']<='2026-10-14'}
        for i in(0,1): L[i]=[x for x in L[i] if not(x['election']=='2026' and x['politician_or_fund'] in gone)]
    for f in(a,b,c,e):
        L=load(); f(L)
        try: run(*L); print('CONTROL MISSED',f.__name__); sys.exit(1)
        except Bad as e: print('control caught:',str(e)[:70])
try: L=load(); run(*L); print(f'{len(L[0])} gifts, {len(L[1])} dots, 14 rows: PASS')
except Bad as e: print('FAIL',e); sys.exit(1)
if '--check' in sys.argv:
    import subprocess,tempfile
    from PIL import Image,ImageChops
    with tempfile.TemporaryDirectory() as t:
        z=subprocess.run([sys.executable,'-IB',str(H/'build/draw_card.py'),t+'/x.png'],capture_output=True,text=True); a,b=Image.open(H/'CARD.png').convert('RGB'),Image.open(t+'/x.png').convert('RGB') if not z.returncode else None
        if z.returncode or a.size!=b.size or sum(ImageChops.difference(a,b).convert('L').histogram()[40:])>a.size[0]*a.size[1]*.002: print('FAIL the picture drawn again is another one',z.stderr[-200:]); sys.exit(1)
print('count: PASS')
