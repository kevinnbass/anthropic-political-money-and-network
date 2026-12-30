"""python3 -IB build/count.py --check : adds up every dot of the map, compares it with the tables and the page, and draws the picture again."""
import csv,hashlib,subprocess,sys,tempfile
from collections import defaultdict
from pathlib import Path
E=Path(__file__).resolve().parent.parent
def rows(p): return list(csv.DictReader(p.read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
TWICE=0      # people who stand under two letters, because they changed the employer between two gifts
def stop(w): print('count: FAIL: '+w); sys.exit(1)
G=rows(E/'tables/every_gift_on_the_map.tsv'); P=rows(E/'tables/the_people.tsv'); W=rows(E/'tables/who_got_it.tsv'); page=(E/'README.md').read_text()
s=defaultdict(float); n=defaultdict(int); who=defaultdict(set)
for g in G: s[g['receiver']]+=float(g['dollars']); n[g['receiver']]+=1; who[g['receiver']].add(g['person'])
for w in W:
    if abs(s[w['receiver']]-float(w['dollars_from_these_people']))>.005: stop('the sum of '+w['receiver'])
    if n[w['receiver']]!=int(w['gifts']) or len(who[w['receiver']])!=int(w['people']): stop('gifts or people of '+w['receiver'])
if set(s)-{w['receiver'] for w in W}: stop('a gift to somebody who is in no row')
if {g['person'] for g in G}!={p['person'] for p in P}: stop('a person without a gift, or a gift without a person')
t=f"{sum(s.values()):,.2f}".replace('.00','')
if f'${t}' not in page: stop('the sum of all dots isn\'t on the page: $'+t)
a=sum(p['employer_on_the_latest_gifts'].lower().startswith('anthropic') for p in P)
if f'{len(P)-TWICE} people, {a} of them list' not in page: stop('the number of people')
L={p['person'] for p in P if p['group']=='Anthropic'}; F=lambda a,after: sum(float(g['dollars']) for g in G if (g['person'] in L)==a and (g['day']>'2026-08-03')==after); alt=(E/'ALT.txt').read_text()
for w,v in (('six who list Anthropic',F(True,False)),('13 others until August 3',F(False,False)),('13 others in the end',F(False,False)+F(False,True)),('six others after August 3',F(False,True))):
    if f'${v:,.0f}' not in alt: stop('ALT.txt has another sum for the '+w)
if F(True,True): stop('a gift from Anthropic after August 3')
for l in (E/'MANIFEST.sha256').read_text().split('\n'):
    if l:
        h,f=l.split('  ',1)
        if hashlib.sha256((E/f).read_bytes()).hexdigest()!=h: stop('changed file '+f)
if '--no-picture' not in sys.argv:
    from PIL import Image,ImageChops
    with tempfile.TemporaryDirectory() as d:
        o=E/'build/draw_map.py'; r=subprocess.run([sys.executable,'-IB',str(o),d+'/x.png'] if o.is_file() else [sys.executable,'-IB',str(E/'build/map.py'),str(E/'build'),d+'/x.png'],capture_output=True,text=True)
        if r.returncode: stop('the picture: '+r.stdout[-300:]+r.stderr[-300:])
        if ImageChops.difference(Image.open(d+'/x.png').convert('RGB'),Image.open(E/'CARD_2.png').convert('RGB')).getbbox(): stop('the picture is another one')
        o=E/'build/draw_second.py'
        if o.is_file():
            r=subprocess.run([sys.executable,'-IB',str(o),d+'/y.png'],capture_output=True,text=True)
            if r.returncode or ImageChops.difference(Image.open(d+'/y.png').convert('RGB'),Image.open(E/'CARD.png').convert('RGB')).getbbox(): stop('the second picture is another one')
print(len(G),'gifts,',len(P),'people,','$'+t); print('count: PASS')
