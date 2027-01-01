"""python3 -IB build/count.py --check : adds up the tables, tests the rule on every row, holds the sums against the page and the words of the picture, and draws both cards again. --no-picture leaves the drawing out."""
import csv,hashlib,subprocess,sys,tempfile
from collections import defaultdict
from pathlib import Path
E=Path(__file__).resolve().parent.parent
def tab(n): return list(csv.DictReader((E/'tables'/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
def stop(w): print('count: FAIL: '+w); sys.exit(1)
J=tab('every_jump.tsv'); N=tab('near_misses.tsv'); S=tab('spellings_counted.tsv'); M=tab('anthropic_by_month.tsv'); B=tab('anthropic_by_size_of_giver.tsv'); RP=tab('anthropic_by_report.tsv'); JS=tab('jane_street_no_jump.tsv')
K={int(r['year']):float(r['factor']) for r in tab('to_2026_dollars.tsv')}; C={r['what']:int(r['count']) for r in tab('anthropic_counts.tsv')}
page,lim,alt=((E/n).read_text() for n in('README.md','LIMITS.md','ALT.txt'))
b4,af='dollars_before_in_2026_dollars','dollars_in_2026_dollars'; seen=defaultdict(dict)
for r in S:
    k=r['company'],int(r['election']); w=r['employer_as_printed']
    if seen[k].get(w,int(r['dollars']))!=int(r['dollars']): stop('one spelling with two sums')
    seen[k][w]=int(r['dollars'])
def rule(r): return int(r['people'])>=30 and int(r[b4])<250000 and int(r[af])>1000000
for r in J+N:
    w=r['company']+' '+r['election']; y=int(r['election'])
    for a,b,z in(('dollars',af,y),('dollars_before',b4,y-2)):
        s=sum(seen[r['company'],z].values())
        if abs(s-int(r[a]))>len(seen[r['company'],z]): stop(f'the spellings of {w} add up to {s}')
        if abs(int(r[a])*K[z]-int(r[b]))>2: stop('2026 dollars of '+w)
if not all(map(rule,J)) or any(map(rule,N)): stop('the rule')
if [int(r[af]) for r in J]!=sorted((int(r[af]) for r in J),reverse=True) or J[0]['company']!='Anthropic': stop('the order')
if int(J[1][af])>=2.45e6 or not 20<=len(J)-1<=27: stop('two dozen, or $2.4 million')
A=J[0]; m=lambda p,k:sum(int(x[k]) for x in M if x['month'][:4] in p)
if abs(m(('2023','2024'),'dollars')-int(A['dollars_before']))>5 or abs(m(('2025','2026'),'dollars')-int(A['dollars']))>12: stop('the months')
if sum(int(x['dollars']) for x in B)!=int(A['dollars']) or sum(int(x['people']) for x in B)!=int(A['people']): stop('the sizes of givers')
if sum(int(x['people']) for x in B[2:])!=C['gave_17500_or_more'] or 2*C['gave_17500_or_more']<C['people_2026_at_least']: stop('half gave $17,500')
for y,q in(('2024','dollars_before'),('2026','dollars')):
    if sum(C[k+'_'+y] for k in('candidates','joint_funds','leadership_PACs'))!=C['dollars_'+y] or C['dollars_'+y]!=int(A[q]): stop('candidates, joint funds and leadership PACs of '+y)
if m(('2025','2026'),'gifts')!=C['gifts_2026'] or 2*C['ten_largest_givers_dollars']<=C['dollars_2026']: stop('gifts, or ten people gave more than half')
# the gifts of every month again out of the single reports; October 1 to 14 stands in the pre-election reports, which the FEC's gift file mostly lacks
def reports(RP,M):
    s=defaultdict(float); n=defaultdict(int)
    for r in RP: s[r['month_of_the_gifts']]+=float(r['dollars']); n[r['month_of_the_gifts']]+=int(r['gifts'])
    for x in M:
        if x['month']>='2025' and (abs(s[x['month']]-int(x['dollars']))>1 or n[x['month']]!=int(x['gifts'])): return 'the reports of '+x['month']+' add up to another sum'
    if round(sum(s.values()))!=C['dollars_2026'] or len({(r['report'],r['month_of_the_gifts']) for r in RP})!=len(RP): return 'the sum of all reports'
    if len({r['report'] for r in RP if r['period_from']=='2026-10-01' and r['period_to']=='2026-10-14'})<30: return 'the pre-election reports of October are missing'
if reports(RP,M): stop(reports(RP,M))
if not reports([r for r in RP if r['period_to']!='2026-10-14'],M): stop('the control: a count without the pre-election reports was not seen')
d=lambda v:f'${int(v):,}'
def want(J,N):
    o=[f"{len(J)-1} other times, by {len({r['company'] for r in J[1:]})} employers",d(C['ten_largest_givers_dollars']),d(C['joint_funds_2026']),d(C['candidates_2026']),d(C['leadership_PACs_2026']),d(JS[2]['dollars']),d(JS[1]['dollars']),f"{C['gave_17500_or_more']} of the {C['people_2026_at_least']}"]
    for i,r in enumerate(J+N):
        a=i==0; o.append(f"| {r['company']} | {r['trade']} | {r['election']} | {r['people_before']} | {'at least ' if a else ''}{r['people']} | {d(r['dollars_before'] if a else r[b4])} | {d(r['dollars'] if a else r[af])} |")
    return o
for w in want(J,N):
    if w not in page: stop('not on the page: '+w)
if all(w in page for w in want([dict(J[0],people='124')]+J[1:],N)): stop('the control: a wrong number was not seen')
for i,r in enumerate(J[:11]):
    a=i==0; w=f"{r['people_before']} to {'at least ' if a else ''}{r['people']} people, {d(r['dollars_before'] if a else r[b4])} to ${int(r['dollars'] if a else r[af])/1e6:.1f} million"
    if w not in alt: stop('not in ALT.txt: '+w)
if d(C['typing_errors_left_out_dollars']) not in lim or d(J[-1][af]) not in lim: stop('a number of LIMITS.md')
if '--no-picture' not in sys.argv:
    from PIL import Image,ImageChops
    with tempfile.TemporaryDirectory() as t:
        for p,c in(('draw_card.py','CARD.png'),('draw_second.py','CARD_2.png')):
            r=subprocess.run([sys.executable,'-IB',str(E/'build'/p),t+'/x.png'],capture_output=True,text=True)
            if r.returncode: stop(c+': '+r.stderr[-300:])
            x,y=Image.open(t+'/x.png').convert('RGB'),Image.open(E/c).convert('RGB')
            if x.size!=y.size or ImageChops.difference(x,y).getbbox(): stop(c+' is another picture')
for l in (E/'MANIFEST.sha256').read_text().split('\n'):
    if l:
        h,f=l.split('  ',1)
        if hashlib.sha256((E/f).read_bytes()).hexdigest()!=h: stop('changed file '+f)
print(len(J),'jumps,',len(N),'just outside,',len(S),'lines of spellings,',C['gifts_2026'],'gifts at Anthropic'); print('count: PASS')
