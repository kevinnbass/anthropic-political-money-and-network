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
T1=rows(E/'tables/dreher_day_by_day.tsv')      # the first picture
for b in rows(E/'tables/before_and_after.tsv'):
    d=[r for r in T1 if b['from']<=r['day']<=b['to']]
    if sum(int(r['new_people_ai_world']) for r in d)!=int(b['of_them_from_the_ai_world']): stop('people from the AI world from '+b['from'])
if [f"{sum(int(r[k]) for r in T1):,}" for k in ('dollars_ai_world','dollars_everybody_else')]!=['72,000','154,975'] or '$72,000' not in page or '$154,975' not in page: stop('the sums of May 31')
K=lambda f:' '.join((E/'build/words'/f).read_text().split())      # both wordings against the words of the saved pages
V={r['sentence']:r for r in rows(E/'tables/the_two_wordings.tsv')}; old,new,june,first=K('platform_ai_2026-05-14.txt'),K('neyman_post_2026-05-21.txt'),K('platform_ai_2026-06-04.txt'),K('home_page_2026-04-16.txt')+K('announcement_2026-04-17.txt')
alt=(E/'ALT.txt').read_text()
for k,v in V.items():
    a,b,x=v['as_saved_on_may_13'],v['as_quoted_on_may_21'],v['words_added']
    if a not in old or x in old or a in new or b not in new or x not in june: stop('the wording of the '+k)
    if b[1:]!=a[1:-1]+x: stop('the added words of the '+k)
if set(V)!={'promise','danger'} or V['promise']['as_saved_on_may_13'] not in page or V['promise']['words_added'] not in page or V['promise']['as_quoted_on_may_21'] not in alt: stop('a wording on the page')
if 'catastroph' in first.lower() or 'AI companies' not in first: stop('the words of April')
for r in rows(E/'tables/what_dreher_said_about_ai.tsv'):
    if (r['day']>='2026-04-28')!=(r['before_or_after_april_28']=='after'): stop('before or after: '+r['day'])
for d,say in (('2026-05-13','23 people from the AI world had given $54,000'),('2026-05-20','24 people and $55,200')):
    q=[r for r in T1 if r['day']<=d]; p=sum(int(r['new_people_ai_world']) for r in q); u=sum(int(r['dollars_ai_world']) for r in q)
    if say not in page or not say.startswith(str(p)) or not say.endswith(f'${u:,}'): stop('the sum by '+d)
from datetime import datetime as DT
X=rows(E/'tables/twelve_people_in_three_states.tsv'); by=defaultdict(dict)      # the twelve, against the map and the page
for r in X:
    if not '2026-04-28'<=r['day']<='2026-05-03' or r['receiver'] in by[r['person']]: stop('a day or a double of the twelve: '+r['person'])
    by[r['person']][r['receiver']]=int(r['dollars'])
if len(by)!=12 or any(len(v)!=3 for v in by.values()): stop('the twelve in three states')
z={k:sum(v[k] for v in by.values()) for k in ('Will Dreher','Amish Shah','David Siffert')}
if z!={'Will Dreher':27600,'Amish Shah':39500,'David Siffert':33500} or any(f'${v:,}' not in page for v in (*z.values(),sum(z.values()))): stop('the sums of the twelve')
m={(g['person'],g['receiver'],g['day'],int(float(g['dollars']))) for g in G}; q=[r for r in X if r['person'] not in ('AC','AD')]
if len(q)!=30 or any((r['person'],r['receiver'],r['day'],int(r['dollars'])) not in m for r in q): stop('the twelve against the map')
if len({r['person'] for r in X if r['employer_on_the_gift_to_dreher']=='Anthropic'})!=7 or 'Seven of the twelve list Anthropic' not in page: stop('the seven of the twelve')
d3={r['words_on_drehers_platform'] for r in rows(E/'tables/the_three_demands_and_where_they_stood_earlier.tsv')}
if len(d3)!=3 or any(w in old or w not in new or w not in june or w not in page for w in d3): stop('the three demands')
K2={r['page']:r for r in rows(E/'tables/the_second_donation_page_two_clocks.tsv')}; me=K2["the campaign's second donation page"]; lo,hi=[next(v for k,v in K2.items() if k.endswith(e)) for e in ('before','after')]
ts=lambda r:DT.fromisoformat(r['stamp_of_the_record_eastern_time'])
for k in ('page_number','record_number'):
    u=(int(me[k])-int(lo[k]))/(int(hi[k])-int(lo[k])); e=ts(lo)+u*(ts(hi)-ts(lo))
    if not 0<u<1 or e.date()!=ts(me).date() or str(e.date())!='2026-04-28': stop('the clock of the second donation page: '+k)
H={r['where']:r for r in rows(E/'tables/what_donors_read_and_voters_heard.tsv')}; pam,ans=K('voters_pamphlet_2026.txt'),K('dreher_answer_2026-05-21.txt'); rs='the reasons I entered the race'
if 'catastroph' in pam.lower() or rs not in ans or rs not in page or not 95<=len(pam.split())<=105 or H["voters' pamphlets, August and November"]['words_like_catastrophic']!='0': stop('the pamphlet or the answer')
if 'May 14' in page or 'May 14' in alt: stop('the copy of May 13 stands as May 14')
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
