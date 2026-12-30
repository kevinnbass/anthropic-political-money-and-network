"""python3 -IB build/count.py --check : adds up every gift behind every dot, holds the sums against the tables and the page, and draws the card again. --no-picture leaves the drawing out."""
import csv,datetime,hashlib,subprocess,sys,tempfile
from collections import defaultdict
from pathlib import Path
E=Path(__file__).resolve().parent.parent
def tab(n): return list(csv.DictReader((E/'tables'/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
def stop(w): print('count: FAIL: '+w); sys.exit(1)
R=tab('employers_with_20_or_more_people.tsv'); G=tab('every_gift_from_these_employers.tsv'); W=tab('all_gifts_to_dodd_by_week.tsv'); M=tab('all_gifts_to_dodd_by_month.tsv'); S=tab('all_gifts_to_dodd.tsv'); O=tab('who_else_got_money_from_the_seven.tsv'); page=(E/'README.md').read_text()
g=defaultdict(list)
for x in G: g[x['employer']].append(x)
if set(g)!={r['employer'] for r in R}: stop('an employer without a row')
for r in R:
    v=g[r['employer']]
    if (len({x['person_at_this_employer'] for x in v}),len(v),sum(int(x['dollars']) for x in v),sum(x['day']<'2006-11-17' for x in v))!=tuple(int(r[k]) for k in('people','gifts','dollars','gifts_before_nov_17')): stop('people, gifts or dollars of '+r['employer'])
    if int(r['people'])<20 or not all('2006-11-08'<=x['day']<='2006-12-31' for x in v): stop('the 20 people or the days of '+r['employer'])
    w=f"| {r['employer']} | {r['trade']} | {r['people']} | {r['gifts']} | ${int(r['dollars']):,} | {r['gifts_before_nov_17']} | {r['people_before_the_election']} |"
    if w not in page: stop('not on the page: '+w)
if len({(x['dollars']) for x in g['AIG Financial Products']})!=1 or g['AIG Financial Products'][0]['dollars']!='2100' or min(x['day'] for x in g['AIG Financial Products'])<'2006-11-17': stop('the AIG gifts: all $2,100, all after the email')
a,b=S
for k in('gifts','dollars'):
    if sum(int(w[k]) for w in W)!=int(b[k]): stop('the weeks don\'t add up: '+k)
    if sum(int(m[k]) for m in M)!=int(a[k])+int(b[k]): stop('the months don\'t add up: '+k)
wk=defaultdict(int)
for x in G: q=datetime.date.fromisoformat(x['day']); wk[max(str(q-datetime.timedelta(q.weekday())),'2006-11-08')]+=1
if any(wk[w['week_begins']]>int(w['gifts']) for w in W) or set(wk)-{w['week_begins'] for w in W}: stop('a week with more dots than gifts')
f=[r for r in R if r['kind']=='finance']; pe=sum(int(r['people']) for r in f); do=sum(int(r['dollars']) for r in f)
for w in(f'{pe} people',f'${do:,}',f"{int(b['people']):,} people",f"${int(b['dollars']):,}",f"{100*pe/int(b['people']):.0f}% of the people and {100*do/int(b['dollars']):.0f}% of the dollars"):
    if w not in page: stop('not on the page: '+w)
for r in f:
    v=[o for o in O if o['employer']==r['employer']]
    if v[0]['people']!=r['people'] or any(int(o['people'])>12 for o in v[1:]): stop('the other campaigns of '+r['employer'])
T7=tab('seven_firms.tsv'); B7=tab('seven_firms_by_week.tsv'); O7={r['what']:int(r['count']) for r in tab('the_two_periods.tsv')}
for r in T7:
    q=next(x for x in f if x['employer']==r['firm'])
    if (r['people_nov8_dec31_2006'],r['dollars_nov8_dec31_2006'])!=(q['people'],q['dollars']): stop('the first picture: '+r['firm'])
# one person stands at two firms in 2003 and 2004
if (sum(int(r['people_2003_04']) for r in T7)-1,sum(int(r['dollars_2003_04']) for r in T7))!=(O7['people_2003_04'],O7['dollars_2003_04']) or (pe,do)!=(O7['people'],O7['dollars']): stop('the two periods')
if f"{O7['people_2003_04']} people" not in page or f"${O7['dollars_2003_04']:,}" not in page: stop('2003 and 2004 on the page')
for l in (E/'MANIFEST.sha256').read_text().split('\n'):
    if l:
        h,n=l.split('  ',1)
        if hashlib.sha256((E/n).read_bytes()).hexdigest()!=h: stop('changed file '+n)
if '--no-picture' not in sys.argv:
    from PIL import Image,ImageChops
    with tempfile.TemporaryDirectory() as d:
        r=subprocess.run([sys.executable,'-IB',str(E/'build/draw_card.py'),d+'/x.png'],capture_output=True,text=True)
        if r.returncode: stop('the picture: '+r.stderr[-300:])
        if ImageChops.difference(Image.open(d+'/x.png').convert('RGB'),Image.open(E/'CARD_2.png').convert('RGB')).getbbox(): stop('the picture is another one')
        r=subprocess.run([sys.executable,'-IB',str(E/'build/draw_first.py'),d+'/y.png'],capture_output=True,text=True)
        if r.returncode or ImageChops.difference(Image.open(d+'/y.png').convert('RGB'),Image.open(E/'CARD.png').convert('RGB')).getbbox(): stop('the first picture is another one')
print(len(G),'gifts,',len(R),'employers,',f'${do:,} from the seven'); print('count: PASS')
