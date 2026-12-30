"""python3 -IB build/count.py --check : adds up every day, window and gift, holds the sums against names.tsv, README.md, ALT.txt and LIMITS.md, checks the manifest and draws the picture again.
Prints "count: PASS" or what is wrong. --no-picture leaves the drawing out."""
import csv,datetime as dt,hashlib,subprocess,sys,tempfile
from collections import defaultdict
from decimal import Decimal as X
from pathlib import Path
E=Path(__file__).resolve().parent.parent; bad=[]
def rows(n): return list(csv.DictReader((E/'tables'/(n+'.tsv')).read_text(encoding='utf8').rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
def eq(what,got,want):
    if got!=want: bad.append(f'{what}: {got}, not {want}')
def there(what,words,text):
    if words not in text: bad.append(f'{what} has no "{words}"')
o=lambda s:dt.date.fromisoformat(s).toordinal(); page,alt,lim=[(E/n).read_text(encoding='utf8') for n in('README.md','ALT.txt','LIMITS.md')]
N={r['name']:r for r in rows('names')}; D=rows('daily_counts'); W=rows('three_day_windows'); G=rows('gifts_of_the_21')
day=defaultdict(dict); win=defaultdict(dict); red=defaultdict(lambda:defaultdict(set))
for r in D: day[r['name']][int(r['days_from_the_wave'])]=r
for r in W: win[r['name']][int(r['days_from_the_wave'])]=r
for g in G: red[g['name']][int(g['days_from_the_wave'])].add(g['letter']); eq('day of a gift',o(g['day'])-o(N[g['name']]['first_day']),int(g['days_from_the_wave']))
eq('names',(len(N),len(day),len(win),sum(r['in_the_sum']=='yes' for r in N.values())),(28,28,28,25)); s21=u21=so=uo=0.; high=[]
for k,r in N.items():
    a=o(r['first_day']); 
    if sorted(day[k])!=list(range(-45,48)): bad.append(k+': a day is missing in daily_counts.tsv'); continue
    for i,q in day[k].items(): eq(f'{k}, day {i}',(o(q['day'])-a,int(q['the_21'])),(i,len(red[k][i])))
    use=[]
    for i,q in win[k].items():
        b=[day[k][i+j]['others'] for j in range(3)]; v=[int(x or 0) for x in b]; n=int(q['others'])
        if not max(v)<=n<=sum(v): bad.append(f'{k}, window {i}: {n} others, but {v} by day')
        eq(f'{k}, window {i}, the 21',int(q['the_21']),len(red[k][i]|red[k][i+1]|red[k][i+2])); eq(f'{k}, window {i}, part',q['part'],'the wave' if i==0 else 'usual' if abs(i)>2 else 'overlaps the wave, not counted')
        if abs(i)>2: use.append((n,int(q['the_21'])))
    c=win[k][0]; m=sum(x for x,_ in use)/len(use); l=sum(x<int(c['others']) for x,_ in use)
    eq(k,(int(c['the_21']),int(c['others']),round(m,2),round(sum(y for _,y in use)/len(use),2),len(use),l),(int(r['the_21']),int(r['others']),float(r['others_usual']),float(r['the_21_usual']),int(r['usual_windows']),int(r['windows_with_fewer_others'])))
    if int(c['the_21'])<max(y for _,y in use): bad.append(k+': another three days had more of the 21')
    if r['in_the_sum']=='yes':
        s21+=int(c['the_21']); u21+=float(r['the_21_usual']); so+=int(c['others']); uo+=m; high+=[k] if l/len(use)>=.9 else []
    there('README',f"| {r['name']} | {r['role']} |",page); there('README, '+k,f"| {r['the_21']} | {int(r['others']):,} | {m:,.0f} |",page)
    if r['in_the_sum']=='yes' or k=='Alex Bores': there('ALT',f"{k} {r['the_21']}, {int(r['others']):,}, {m:,.0f}",alt)
eq('the sums',(s21,3<u21<4,so,round(uo)),(157,True,1121,1337)); eq('busiest tenth',sorted(high),['Americans for Responsible Innovation PAC','Eric Chung','Tom Perriello'])
c=[g for g in G if g['name']=='Greg Casar' and 0<=int(g['days_from_the_wave'])<=2]; eq('Casar',(len({g['letter'] for g in c}),sum(X(g['dollars']) for g in c),N['Greg Casar']['others']),(12,X(42000),'0'))
three=[{(g['letter'],g['day']) for g in G if g['name']==k and '2026-09-01'<=g['day']<='2026-09-03'} for k in('Josh Turek','Troy Jackson','Adam Schiff')]; eq('Sept. 1 to 3',(three[0]==three[1]==three[2],len(three[0]),len({l for l,_ in three[0]})),(True,9,9))
S=rows('days_searched_for_news'); V=rows('news'); hit=lambda r:any(v['name']==r['name'] and v['tested_day']==r['day'] and v['kind']=='AI news' and 1<=int(v['days_before'])<=14 for v in V)
real=[r for r in S if r['kind']!='drawn by lot']; lot=[r for r in S if r['kind']=='drawn by lot']; eq('AI news',(sum(map(hit,real)),len(real),sum(map(hit,lot)),len(lot)),(2,35,13,175)); eq('AI news at',sorted(r['name'] for r in real if hit(r)),['Greg Casar','Mallory McMorrow'])
H=rows('what_happened_on_news_days'); kind=lambda w:[r for r in H if r['kind']==w]; top=lambda v:sum(float(r['rank'])>=.9 for r in v); a=kind('AI news')
eq('news days',(len(a),len({r['name'] for r in a}),top(a),sum(int(r['of_the_694']) for r in a)),(14,8,0,1)); eq('starts of politicians',(top(q:=[r for r in kind('campaign starts') if r['name']!='Americans for AI Accountability']),len(q)),(4,4)); eq('primaries',(top(kind('won a primary or a nomination')),len(kind('won a primary or a nomination'))),(2,5))
A=rows('politicians_in_the_lobbys_ads'); eq('ads',(len(A),sum(r['people_of_the_21_who_gave']=='0' for r in A),sum(r['ads']=='for' for r in A)),(50,31,49))
C=[r for r in rows('the_wider_circle') if r['name'] not in('Alex Bores','Scott Wiener','Manny Rutinel')]; eq('the wider circle',(len(C),sum(int(r['the_21']) for r in C),sum(int(r['other_673']) for r in C),round(sum(float(r['usual_21']) for r in C)),round(sum(float(r['usual_673']) for r in C))),(32,191,26,4,7))
eq('small donors',sorted(r['name'] for r in rows('small_donors_through_actblue') if float(r['rank'])>=.9),['American Dream for All PAC','Mallory McMorrow']); J=sum(int(r['dollars']) for r in rows('joint_orders')); eq('joint orders in percent',round(100*J/3757729),6)
import statistics as st
U=defaultdict(list)
for r in W:
    if abs(int(r['days_from_the_wave']))>2 and r['part']=='usual': U[r['name']].append(int(r['others']))
eq('the medians',round(sum(st.median(U[k]) for k,r in N.items() if r['in_the_sum']=='yes'),-1),1070); eq('people in the 157',len({g['letter'] for g in G if N[g['name']]['in_the_sum']=='yes' and 0<=int(g['days_from_the_wave'])<=2}),17); eq('with the three',(sum(int(r['others']) for r in N.values()),round(sum(float(r['others_usual']) for r in N.values()))),(1577,1355)); eq('Casar on Friday',len({g['letter'] for g in c if g['day']=='2026-08-21'}),9)
for r in rows('who_came_when_somebody_asked'): v=list(r.values()); there('README, who came',f'| {v[3]} | {v[4]} |',page)
for r in rows('the_tests'): there('README, tests','| '+' | '.join(r.values())+' |',page)
for r in rows('quotations'): there('README, quotations',r['words'],page); there('README, quotations',r['address'],page)
for w in("# These 21 people gave in bursts. The other donors didn't move.",'17 of the 21 gave 157 times','gave 1,121 times. Their average for three days is 1,337, and their median is 1,070','Their usual number is 3 or 4','before 2 of the 35 bursts','Before 175 days drawn by lot it was 13','31 of the 50 politicians','for 49 of the 50','At 22 of the 25 names','On 14 days with AI news about eight','4 of 4','2 of 5','$42,000','about 6 percent of the money'): there('README',w,page)
for w in('157 times one of the 21 gave','1,121 times somebody else gave, average 1,337, median 1,070','25 rows'): there('ALT',w,alt)
there('LIMITS','1,121 other donors',lim)
listed={f.relative_to(E).as_posix() for f in E.rglob('*') if f.is_file()}-{'MANIFEST.sha256'}; M=dict(reversed(l.split('  ',1)) for l in (E/'MANIFEST.sha256').read_text().split('\n') if l)
if set(M)!=listed: bad.append('manifest and folder differ: '+', '.join(sorted(set(M)^listed)))
for f,h in M.items():
    if (E/f).is_file() and hashlib.sha256((E/f).read_bytes()).hexdigest()!=h: bad.append('changed file '+f)
if '--no-picture' not in sys.argv:
    from PIL import Image,ImageChops
    with tempfile.TemporaryDirectory() as d:
        r=subprocess.run([sys.executable,'-IB',str(E/'build/draw_card.py'),d],capture_output=True,text=True)
        if r.returncode: bad.append('the drawing program: '+r.stderr[-300:])
        else:
            if "the 21 157 others 1121 usual 1337" not in r.stdout: bad.append('the numbers on the picture: '+r.stdout)
            p,q=[Image.open(z/'CARD.png').convert('RGB') for z in(Path(d),E)]
            if p.size!=q.size or ImageChops.difference(p,q).getbbox(): bad.append('CARD.png is another picture')
if bad: print('count: FAIL: '+'\n  '.join(bad[:20])); sys.exit(1)
print('25 names: the 21 gave',int(s21),'times, usual',round(u21,1),'| others',int(so),'usual',round(uo)); print('count: PASS')
