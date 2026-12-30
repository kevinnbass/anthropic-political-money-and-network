"""python3 -IB build/count.py --check : adds up every dot by name and by person, holds the sums against the tables, README.md, ALT.txt and the words on both pictures, checks the manifest and draws both pictures again.
Prints "count: PASS" or what is wrong. --no-picture leaves the drawing out."""
import ast,csv,datetime as dt,hashlib,subprocess,sys,tempfile
from collections import Counter,defaultdict
from decimal import Decimal as X
from pathlib import Path
E=Path(__file__).resolve().parent.parent; bad=[]
def rows(n): return list(csv.DictReader((E/'tables'/n).read_text(encoding='utf8').rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
def eq(what,got,want):
    if got!=want: bad.append(f'{what}: {got}, not {want}')
def there(what,words,text):
    if words not in text: bad.append(f'{what} has no "{words}"')
MON=['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.']; o=lambda s:dt.date.fromisoformat(s).toordinal()
usd=lambda v:f'${v:,.0f}'
def days(a,b):
    a,b=dt.date.fromisoformat(a),dt.date.fromisoformat(b); return f'{MON[a.month-1]} {a.day}'+('' if a==b else f' to {b.day}' if a.month==b.month else f' to {MON[b.month-1]} {b.day}')+f', {a.year}'
G=rows('every_gift.tsv'); N=rows('receivers.tsv'); P={r['letter']:r['group'] for r in rows('people.tsv')}; S=rows('the_second_picture.tsv'); T=rows('the_same_twelve.tsv'); L=rows('the_tests.tsv'); F=rows('federal_reports.tsv')
page,alt,lim=[(E/n).read_text(encoding='utf8') for n in('README.md','ALT.txt','LIMITS.md')]
by=defaultdict(list); person=defaultdict(X)
for g in G: by[g['row']].append(g); person[g['letter']]+=X(g['dollars'])
total=sum(person.values())
eq('names',len(by),35); eq('gifts',len(G),509); eq('dollars',total,X('3757728.58')); eq('people',(len(person),set(person)==set(P)),(21,True)); eq('a dot twice',len({(g['row'],g['day'],g['letter']) for g in G}),509)
eq('groups',sorted(Counter(P.values()).items()),[('AI safety group',4),('Anthropic',13),('Google',1),('Jane Street',1),('OpenAI',1),('not employed',1)])
for p in rows('people.tsv'):
    v=[g for g in G if g['letter']==p['letter']]; eq('person '+p['letter'],(len({g['row'] for g in v}),len(v),person[p['letter']]),(int(p['names_of_the_35']),int(p['gifts']),X(p['dollars'])))
second={}
for r in N:
    k=r['row']; v=by[k]; w={g['letter'] for g in v}; eq(k,(len(w),len(v),sum(X(g['dollars']) for g in v)),(int(r['people']),int(r['gifts']),X(r['dollars'])))
    if len(w)<10: bad.append(k+': fewer than ten people')
    n,d=max((len({g['letter'] for g in v if s<=o(g['day'])<=s+2}),-s) for s in {o(g['day']) for g in v}); near=[g for g in v if -d<=o(g['day'])<=-d+2]
    eq(k+', busiest days',(n,min(g['day'] for g in near),max(g['day'] for g in near)),(int(r['most_people_in_three_days']),r['first_of_these_days'],r['last_of_these_days']))
    if n>=8: second[k]=(n,{(g['day'],g['letter'],g['dollars']) for g in near})
    there('README',f"| {r['name']} | {r['role']} | {r['party']} | {r['people']} | {r['gifts']} | {usd(X(r['dollars']))} | {n}, {days(r['first_of_these_days'],r['last_of_these_days'])} |",page)
    there('ALT',f"{r['name']} {r['people']} people, {r['gifts']} gifts, {usd(X(r['dollars']))}",alt)
eq('rows of receivers.tsv',{r['row'] for r in N},set(by))
eq('second picture, rows',len(second),13); eq('second picture, dots',{k:v for k,(n,v) in second.items()},{k:{(s['day'],s['letter'],s['dollars']) for s in S if s['row']==k} for k in {s['row'] for s in S}})
for k,(n,v) in second.items(): there('ALT, second picture',f'{k} {n}',alt.split('Picture 2')[-1])
pol=[r for r in N if r['party']=='Democrat' and 'party' not in r['role']]; kinds=(len(pol),sum('party' in r['role'] for r in N),sum(r['party']=='a PAC' for r in N)); eq('politicians, parties, PACs',kinds,(28,2,5))
top=lambda k:{(g['day'],g['letter'],X(g['dollars'])) for g in by[k] if '2026-09-01'<=g['day']<='2026-09-30' and X(g['dollars'])==3500}
three=[top(k) for k in('Josh Turek','Troy Jackson','Adam Schiff')]; eq('the same twelve',(three[0]==three[1]==three[2],len(three[0])),(True,12)); eq('the_same_twelve.tsv',{(t['day'],t['letter'],X(t[c])) for t in T for c in('to_josh_turek','to_troy_jackson','to_adam_schiff')},three[0])
z=[g for g in G if g['through_zinc']]; eq('through Zinc',(len(z),dict(Counter(g['row'] for g in z))),(40,{'James Talarico':10,'Roy Cooper':10,'Steven Horsford':8,'Chris Pappas':4,'Jon Ossoff':4,'Manny Rutinel':4}))
eq('Talarico and Cooper, the same ten',{(g['letter'],g['day']) for g in by['James Talarico']},{(g['letter'],g['day']) for g in by['Roy Cooper']})
eq('smallest gift',(min(X(g['dollars']) for g in G if g['state']=='US')>=500,min(X(g['dollars']) for g in G)>=100),(True,True))
eq('federal reports',{n for g in G if g['state']=='US' for n in g['report'].split('+')},{f['report'] for f in F})
anth=sum(v for l,v in person.items() if P[l]=='Anthropic'); two=sum(X(r['dollars']) for r in N if r['row'] in('Xavier Becerra','Jonathan Kreiss-Tomkins'))
for l in L:
    if abs(float(l['real'])/float(l['by_luck_average'])-float(l['times']))>.06: bad.append('times of '+l['test'])
    there('README',f"| {int(l['real']):,} | {float(l['by_luck_average']):,.0f} | {l['times']} |",page)
for w in('21 people. The same names. Often within three days.',f'{len(G)} gifts',usd(total),usd(anth),usd(two),f'{round(100*two/total)} percent',f'{len(z)} of the {len(G)} gifts',usd(sum(X(g['dollars']) for g in z)),'694 people','Ro Khanna (13 of the 21)',"Anthropic's own PAC (11 of the 21)",'Of the 35, 28 are politicians, five are PACs and two are Democratic parties'): there('README',w,page)
for w in('Ro Khanna (13 of the 21)',"Anthropic's own PAC (11 of the 21)"): there('LIMITS',w,lim)
for w in('35 rows',f'{len(G)} dots',usd(total)): there('ALT',w,alt)
for d in sorted({t['day'] for t in T}): there('README, the twelve',f"| {days(d,d)} | {', '.join(t['letter'] for t in T if t['day']==d)} |",page)
# the words on the pictures: the drawing program computes the sums, these are the ones it has as words
src=(E/'build/draw_card.py').read_text(encoding='utf8'); said=' '.join(n.value for n in ast.walk(ast.parse(src)) if isinstance(n,ast.Constant) and isinstance(n.value,str))
for w in('21 people. The same names.','These 35 names got money from at least ten of the 21',f'At {len(second)} of these names, eight or more of the 21 gave within three days.',f'At each of these {len(second)}, eight or more of the 21 gave within three days.',' to 35 names, each of them backed by at least ten of the 21.','13 people','4 people',f"{usd(sum(X(g['dollars']) for g in by['Ben Ray Luján'])-47000)} of Luján went to a PAC"): there('the drawing program',w,said)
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
            for n in('CARD.png','CARD_2.png'):
                a,b=[Image.open(q/n).convert('RGB') for q in(Path(d),E)]
                if a.size!=b.size or ImageChops.difference(a,b).getbbox(): bad.append(n+' is another picture')
if bad: print('count: FAIL: '+'\n  '.join(bad)); sys.exit(1)
print(len(by),'names,',len(person),'people,',len(G),'gifts,',usd(total)); print('count: PASS')
