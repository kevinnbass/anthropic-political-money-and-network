"""python3 -IB build/count.py --check : adds up the waves by politician and by asked and not asked, holds the sums against the page, the picture in words and the lists, and draws the card again. --no-picture leaves the drawing out."""
import csv,datetime,hashlib,re,subprocess,sys,tempfile
from collections import OrderedDict
from pathlib import Path
E=Path(__file__).resolve().parent.parent
def tab(n): return list(csv.DictReader((E/'tables'/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
def stop(w): print('count: FAIL: '+w); sys.exit(1)
W=tab('waves.tsv'); O=tab('waves_to_parties_and_other_PACs.tsv'); S=tab('what_was_said_on_lesswrong.tsv'); T=tab('what_was_searched.tsv'); Z=tab('waves_in_state_races.tsv')
page=(E/'README.md').read_text(); alt=(E/'ALT.txt').read_text(); limits=(E/'LIMITS.md').read_text(); src=(E/'sources.tsv').read_text(); day=datetime.date.fromisoformat
G=OrderedDict()
for w in W:
    G.setdefault(w['politician'],[]).append(w); n=w['politician']+', '+w['first_day']; p,a=int(w['people']),int(w['of_them_anthropic'])
    if not 0<=(day(w['last_day'])-day(w['first_day'])).days<7: stop('the week of '+n)
    if p<4 or not 1<=a<p or (w['rule']=='3 and 3' and p<6) or (a<2 and w['politician']!='Tom Perriello'): stop('the people of '+n)
    if p>int(w['all_named_givers_same_days']) or int(w['dollars'])>int(w['all_their_dollars'])+1 or int(w['gifts'])<p or int(w['dollars'])<500*p: stop('gifts or dollars of '+n)
    if (w['money_asked_for_on_LessWrong']=='yes')!=bool(w['the_request']): stop('the request of '+n)
    for r in w['reports'].split():
        if r not in src: stop('a report without a source: '+r)
if len({(w['receiver'],w['first_day']) for w in W})!=len(W): stop('a wave stands twice')
ask=lambda v:any(w['money_asked_for_on_LessWrong']=='yes' for w in v); usd=lambda v:f'${v:,}'
Y=[w for w in W if w['money_asked_for_on_LessWrong']=='yes']; N=[w for w in W if w['money_asked_for_on_LessWrong']=='no']; A={p for p,v in G.items() if ask(v)}
if A!={'Alex Bores','Scott Wiener'} or A&{w['politician'] for w in N}: stop('the two who were asked for')
if {n for n in ('Alex Bores','Scott Wiener') if any(s['kind']=='asks for money' and n in s['for_whom_or_which_words'] for s in S)}!=A: stop('a request without its line')
for p in G:
    if p not in A and any(s['kind']=='asks for money' and p.split()[-1] in s['for_whom_or_which_words'] for s in S): stop('a request for '+p)
new=sum(int(v[0]['texts_naming_them_before_this_wave'])==0 for v in G.values()); first={p:int(v[0]['people']) for p,v in G.items()}
g55=sum(int(w['gifts']) for w in W); g5=sum(int(w['gifts']) for w in O); m=re.search(r'(\d+) in one wave that is left out',page); total=g55+g5+int(m[1]) if m else 0; texts=sum(int(t['posts'])+int(t['comments']) for t in T)
dem=sum(v[0]['party']=='D' for v in G.values()); y26=[w for w in W if w['first_day']>='2026']; rest=len(G)-len(A)-2
have=dict(politicians=len(G),waves=len(W),not_asked=len(G)-len(A),new=new,bores=first['Alex Bores'],wiener=first['Scott Wiener'],gifts=total); want=dict(politicians=43,waves=55,not_asked=41,new=24,bores=112,wiener=64,gifts=865)
if have!=want: stop(f'{have} instead of {want}')
for w in [f'# {len(G)} politicians got waves of gifts. Two were asked for on LessWrong.',f'{len(G)} politicians got {len(W)} waves',f'For the other {len(G)-len(A)} the search shows no request',f'{new} of the {len(G)-len(A)}',f'all {texts:,} public posts',f'{first["Alex Bores"]} people gave to Bores and {first["Scott Wiener"]} to Wiener',f'All {total} gift lines',f'{g55} in the {len(W)} waves, {g5} in five waves',f"For the other {rest} it's open",
          f"| Asked for on LessWrong | {len(Y)} | {len(A)} | {usd(sum(int(w['dollars']) for w in Y))} | {min(int(w['people']) for w in Y)} to {max(int(w['people']) for w in Y)} |",f"| Not asked for there | {len(N)} | {len(G)-len(A)} | {usd(sum(int(w['dollars']) for w in N))} | {min(int(w['people']) for w in N)} to {max(int(w['people']) for w in N)} |",
          f'{dem} of the {len(G)} are Democrats',f"{sum(w['money_asked_for_on_LessWrong']=='no' for w in y26)} of {len(y26)} waves"]:
    if w not in page: stop('not on the page: '+w)
if len(O)!=5 or len(Z)!=17 or f'The {len(Z)} waves in state races' not in limits: stop('the other tables')
if sum(float(w['how_unusual'])<5 for w in W)!=7 or 'Seven of the 55' not in page: stop('the seven that are not unusual')
for p,v in G.items():
    r=f"| {p} | {v[0]['party']} | {len(v)} | "; q=f" | {', '.join(w['people'] for w in v)} | {usd(sum(int(w['dollars']) for w in v))} | {'yes' if ask(v) else 'no'} | {v[0]['texts_naming_them_before_this_wave']} |"
    if not any(l.startswith(r) and l.endswith(q) for l in page.split('\n')): stop('the row of '+p)
for s in S:
    if s['for_whom_or_which_words'] not in page or s['address'] not in page or s['address'] not in src: stop('not on the page: '+s['day']+' '+s['who'])
    if s['words_on_the_card'] and s['words_on_the_card'] not in alt: stop('not in ALT.txt: '+s['words_on_the_card'])
for w in W:
    if f"{w['politician']} {w['people']}" not in alt: stop('not in ALT.txt: '+w['politician'])
for w in (f'{len(G)} politicians',f'{texts:,} posts',f'{len(W)} waves',f'For {rest} of these {len(G)}'):
    if w not in alt: stop('not in ALT.txt: '+w)
for f in re.findall(r'\]\(((?!http|\.\./)[^)]+)\)',page+limits):
    if not (E/f).is_file(): stop('a link to nothing: '+f)
L=[l.split('  ',1) for l in (E/'MANIFEST.sha256').read_text().split('\n') if l]
for h,f in L:
    if not (E/f).is_file() or hashlib.sha256((E/f).read_bytes()).hexdigest()!=h: stop('changed or missing file '+f)
if {f for _,f in L}!={str(p.relative_to(E)) for p in E.rglob('*') if p.is_file()}-{'MANIFEST.sha256'}: stop('the list of files is not complete')
if '--no-picture' not in sys.argv:
    from PIL import Image,ImageChops
    with tempfile.TemporaryDirectory() as d:
        r=subprocess.run([sys.executable,'-IB',str(E/'build/draw_card.py'),d+'/x.png'],capture_output=True,text=True)
        if r.returncode: stop('the picture: '+r.stderr[-300:])
        if f"{len(W)} waves {len(G)} politicians {texts} texts" not in r.stdout: stop('the numbers on the card')
        a,b=Image.open(d+'/x.png').convert('RGB'),Image.open(E/'CARD.png').convert('RGB')
        if a.size!=b.size or ImageChops.difference(a,b).getbbox(): stop('the picture is another one')
print(f"{len(W)} waves, {len(G)} politicians, {len(A)} asked for, {len(G)-len(A)} not, {new} not named before, {first['Alex Bores']} and {first['Scott Wiener']} people, {total} gift lines"); print('count: PASS')
