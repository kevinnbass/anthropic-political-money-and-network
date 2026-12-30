"""python3 -IB build/count.py --check [--papers FOLDER] : adds the tables up again, compares them with the page, and draws the card again."""
import csv,hashlib,json,re,subprocess,sys,tempfile,html
from collections import Counter,defaultdict
from pathlib import Path
E=Path(__file__).resolve().parent.parent
def stop(w): print('count: FAIL: '+w); sys.exit(1)
def rows(n): return list(csv.DictReader((E/f'tables/{n}.tsv').read_text().splitlines(),delimiter='\t',quoting=csv.QUOTE_NONE))
def ok(c,w):
    if not c: stop(w)
C=rows('every_check_on_anthropics_own_lists'); s=lambda r:sum(int(x['dollars']) for x in r)
ok((len(C),s(C))==(48,219200),'the 48 checks'); ok((C[0]['day'],C[-1]['day'])==('2026-10-20','2026-11-02'),'first and last day')
o=[r for r in C if r['day']=='2026-10-20']; ok(len(o)==33 and len({r['who_got_it'] for r in o})==33 and {(r['kind'],r['dollars']) for r in o}=={('lawmaker','1200')},'the 33 of October 20')
ok(Counter(r['party'] for r in o)==Counter(Democratic=19,Republican=14),'parties of the 33'); ok(sum(r['campaign_for_the_election_of']=='2028' for r in o)==6,'six not on the ballot')
ok(Counter(r['party'] for r in C if r['kind']=='lawmaker')==Counter(Democratic=22,Republican=15),'parties of the 37')
f=defaultdict(int)
for r in C:
    if r['kind']=='party fund': f[r['party'],r['who_got_it']]+=int(r['dollars'])
ok(len(f)==4 and set(f.values())=={40000} and Counter(k[0] for k in f)==Counter(Democratic=2,Republican=2),'the four funds')
R=rows('what_the_receivers_reported'); T=rows('how_the_two_counts_fit_together'); lc=sorted((r['day_received'],r['dollars']) for r in R if r['receiver']=='The Leadership Council'); ok([x[0] for x in lc]==['2026-10-26','2026-11-01','2026-11-01'],'the days of receipt at the Leadership Council'); ok(s(R)==220400==int(T[-1]['dollars']) and s(T[:-1])==220400 and int(T[0]['dollars'])==s(C),'the two counts')
ok(min(r['day_received'] for r in R)=='2026-10-20','the first day in the state file')
S=rows('the_six_lawmakers_of_the_ai_tax_line'); ok(len(S)==6 and s(S)==7200 and sum(r['day']=='2026-10-20' and r['given_or_received']=='given' for r in S)==5,'the six')
ok(sum('refund' in r['note'].lower() for r in R)==2,'the two refunds')
V=rows('late_gifts_over_7500_dollars'); ok(len(V)==15 and {r['election'] for r in V}=={'2026'} and all(int(r['dollars_in_the_last_21_days'])>7500 and '2026-10-23'<=r['last_day_received']<='2026-11-02' for r in V) and sum('anthropic' in r['donor'].lower() for r in V)==3,'the late gifts')
l=[(r['day'],r['dollars']) for r in C if r['who_got_it']=='The Leadership Council']; ok(l==[('2026-10-21','7500'),('2026-10-27','32500')],'the days at the Leadership Council')
Q={r['company']:r for r in rows('four_companies_and_the_four_funds_2026')}; ok(all(float(Q['Anthropic']['all_four'])>float(Q[k]['all_four']) for k in Q if k!='Anthropic'),'the companies')
for r in Q.values(): ok(abs(sum(float(r[k]) for k in('evergreen_leadership_fund','the_leadership_council','kennedy_fund','harry_truman_fund'))-float(r['all_four']))<.011,'sum of '+r['company'])
page=(E/'README.md').read_text()
for w in('$219,200','$220,400','48 checks','33 ','$160,000','$136,000','$95,000','$88,833','22 Democrats and 15 Republicans','12 of the 15','$5,073,576','$7,500 on October 21','$32,500 on October 27','to tax data centers and AI use','$600,000','received on October 26','received on November 1'): ok(w in page,'not on the page: '+w)
for l in (E/'MANIFEST.sha256').read_text().split('\n'):
    if l:
        h,n=l.split('  ',1); ok(hashlib.sha256((E/n).read_bytes()).hexdigest()==h,'changed file '+n)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1])
    plain=lambda t:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t)))
    own=[x for n in('l3c_2074491.json','l3c_2077425.json') for x in json.loads((P/n).read_text())]
    ok(Counter((x['date'],x['amount']) for x in own)==Counter((r['day'],int(r['dollars'])) for r in C),'the lists of Anthropic, day and dollars')
    no=json.loads((P/'notices_of_anthropic.json').read_text()); ok(sum(float(x['amount']) for x in no)==170000 and sorted(float(x['amount']) for x in no if x['recipient_name']=='The Leadership Council')==[7500,32500],'Anthropic\'s notices')
    for y,n in((2026,15),(2024,0)):
        g=defaultdict(float)
        for r in json.loads((P/f'late_gifts_{y}.json').read_text()): g[r['filer_name'],r['contributor_name']]+=float(r['amount'])
        big={k:v for k,v in g.items() if v>7500}; ok(len(big)==n,f'late gifts {y}')
        if y==2026: ok(Counter((k[0].lower(),k[1].strip(),round(v)) for k,v in big.items())==Counter((r['fund'].lower(),r['donor'],int(r['dollars_in_the_last_21_days'])) for r in V),'late gifts, donor by donor'); ok(g['HARRY TRUMAN FUND','SF Impact LLC']==7500,'the refund down to the limit')
    n=0
    for q in rows('quotations'): n+=1; ok(plain(q['words']) in plain((P/q['file']).read_text(errors='replace')),'words not found: '+q['words'])
    print(n,'passages found in the documents')
from PIL import Image,ImageChops
with tempfile.TemporaryDirectory() as d:
    r=subprocess.run([sys.executable,'-IB',str(E/'build/draw_card.py'),d+'/x.png'],capture_output=True,text=True); ok(not r.returncode,'the card: '+r.stderr[-300:])
    ok(not ImageChops.difference(Image.open(d+'/x.png').convert('RGB'),Image.open(E/'CARD.png').convert('RGB')).getbbox(),'the card is another one')
print(len(C),'checks, $%s'%format(s(C),',')); print('count: PASS')
