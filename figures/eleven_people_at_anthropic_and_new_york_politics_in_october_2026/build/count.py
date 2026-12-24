"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,io,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); A={s['source_id']:s for s in S}; R,LI=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); Y=R+LI
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
G=rows('tables/gifts.tsv'); B=rows('tables/box.tsv'); V=rows('tables/five.tsv'); C=rows('tables/cosponsors.tsv'); LB=rows('tables/lobbied.tsv'); OC=rows('tables/other_companies.tsv'); OG=rows('tables/other_companies_gifts.tsv')
f=lambda s,k='dollars':float(s[k]); big=lambda x:f'${x:,.0f}'; usd=lambda x:f'${x:,.2f}'
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,21)] or [q['source_id'] for q in Q]!=['S14','S15','S17','S13','S16','S16']: bad('ids of the sources or quotations')
for q in Q: need(q['words'])
total=sum(map(f,G)); people={g['giver'] for g in G}; empty=[g for g in G if g['employer_and_job_box']=='empty']; word=[g for g in G if 'ANTHROPIC' in g['employer_and_job_box'].upper()]
if len({g['line_id'] for g in G})!=len(G) or len(empty)+len(word)!=len(G): bad('gifts: a line twice, or a box with another word')
if not all('2026-10-05'<=g['day']<='2026-10-28' for g in G): bad('gifts: a day')
if (total,len(G),len(people),sum(map(f,word)),len(word),sum(map(f,empty)),len(empty))!=(625000,46,11,56000,12,569000,34): bad('gifts: the sums')
if any((g['how_we_know']=='named')!=(g['employer_and_job_box']!='empty') for g in G) or [f(g) for g in G if g['how_we_know']=='federal report']!=[100000.0]: bad('gifts: how we know')
five=[v for v in V if v['who']!="the Speaker's PAC"]; H={g['giver'] for g in G if g['who_got_it'] in {v['who'] for v in five}}
by=lambda w:[g for g in G if g['who_got_it']==w]
if len(five)!=5 or len(H)!=8: bad('five: number of lawmakers or givers')
for v in V:
    a=by(v['who'])
    if (sum(map(f,a)),len(a),len({x['giver'] for x in a}))!=(float(v['dollars_from_people_at_anthropic']),int(v['gifts']),int(v['people'])): bad('five: not the gifts: '+v['who'])
    if v in five:
        extra='' if v['people']=='8' else ' (from five of the eight)'
        need(f"| {v['who']}{extra} | {big(float(v['dollars_from_people_at_anthropic']))} | {big(float(v['dollars_from_everybody_else']))} |")
        if {f(x) for x in a}!={5000.0 if 'Senator' in v['who'] else 3000.0}: bad('five: a gift that is not the limit: '+v['who'])
a,e=(sum(float(v[k]) for v in five) for k in ('dollars_from_people_at_anthropic','dollars_from_everybody_else'))
need(f'| **Together** | **{big(a)}** | **{big(e)}** |'); need(f"That's {round(100*a/(a+e))} cents of every dollar that people gave to these five in that month.")
one=[h for h in H if len({g['day'] for g in G if g['giver']==h and g['who_got_it'] in {v['who'] for v in five}})==1]; need({7:'Seven'}.get(len(one),'XX')+' of the eight gave to all of theirs on one single day.')
z=sorted(g['day'] for g in by('Senator Kristen Gonzalez'))
if z!=['2026-10-07','2026-10-12','2026-10-13','2026-10-20','2026-10-26']: bad('Gonzalez: the days')
for w,n in (('the state party','New York State Democratic Committee'),("the Speaker's PAC",'Speaker Heastie PAC'),("the Assembly Democrats' campaign committee",'NYS Democratic Assembly Campaign Committee'),("the Senate Democrats' campaign committee",'NYS Democratic Senate Campaign Committee'),('Attorney General Letitia James','Attorney General Letitia James')):
    x=by(w); need(f"| {n} | {big(sum(map(f,x)))} | {len({g['giver'] for g in x})} |")
u=lambda w:{g['giver'] for g in by(w)}
if not (u("the Assembly Democrats' campaign committee")==u("the Senate Democrats' campaign committee")<u('the state party')): bad('the campaign committees: not the same person')
for b in B: need(f"| {b['committee_as_filed']} | {int(b['gifts_of_1000_and_more_since_january_2025']):,} | {b['with_employer_or_job']} |")
if sum(b['with_employer_or_job']=='0' for b in B)!=7 or len(B)!=10 or {b['committee_as_filed'] for b in B}!={g['committee_as_filed'] for g in G}: bad('box: the committees')
if (len(C),sum(c['house']=='Senate' for c in C))!=(63,16): bad('co-sponsors: the number')
have={(c['house'],c['name_as_the_page_has_it'].upper()) for c in C}
if len(have)!=63 or not {('Senate','GONZALEZ'),('Senate','BAILEY'),('Assembly','ROZIC'),('Assembly','SOLAGES'),('Assembly','CRUZ')}<=have: bad('co-sponsors: one of the five')
need(f'So had {len(C)-5} other lawmakers ([all {len(C)}](tables/cosponsors.tsv)).')
wh=lambda k:{l['period_of_2026'] for l in LB if k in l['whom']}
if (wh('Gonzalez'),wh('Attorney General'),wh('Heastie'))!=({'Jan/Feb','Mar/Apr','May/June'},{'May/June'},{'July/Aug'}) or wh('Rozic')|wh('Solages')|wh('Cruz')|wh('Bailey'): bad('lobbied: the periods')
for c in OC:
    if c['company']=='Anthropic': n=(len(word),sum(map(f,word)),len(empty),sum(map(f,empty)))
    else:
        x=[g for g in OG if g['company']==c['company']]; m=[g for g in x if g['how_we_know']=='named']; k=[g for g in x if g['how_we_know']!='named']; n=(len(m),round(sum(map(f,m)),2),len(k),round(sum(map(f,k)),2))
    if n!=(int(c['by_the_name_gifts']),float(c['by_the_name_dollars']),int(c['empty_box_gifts']),float(c['empty_box_dollars'])): bad('other companies: not the lines: '+c['company'])
    if n!=(0,0,0,0): need(f"| {c['company']} | {usd(n[1]) if n[0] else 'none found'} | {usd(n[3]) if n[2] else 'none found'} |")
if [c['company'] for c in OC if float(c['by_the_name_dollars'])+float(c['empty_box_dollars'])==0]!=['OpenAI','Andreessen Horowitz'] or len({g['line_id'] for g in OG})!=len(OG) or any(g['day'][:7]!='2026-10' for g in OG): bad('other companies: who has none, a line twice or a day')
need('| OpenAI, Andreessen Horowitz | none found | none found |'); need('| [Gifts of $1,000 and more]('); need(') from people since January 2025 | Gifts | With an employer or a job |')
for w in ('eleven people who work at Anthropic gave $625,000 in New York politics','If you search the state\'s register for Anthropic, you find $56,000','This page has [46 of them](','all from October 5 to 28, 2026','**Gonzalez was attacking the companies in the same weeks.** The first $5,000 came on October 7.','the day of the third gift','The other gifts came on October 12, 20 and 26.','so the $25,000 is in no sum here.','which is in force from January 1, 2027.','it says Anthropic, $56,000. On the other 34 lines, $569,000, it\'s empty.','**So nobody here is singled out.**','seven of these ten committees never fill it in','For one gift, $100,000 to the state party, it takes [a federal report](','An empty box can hide somebody from us, too.','**It does not show that anybody hid something, that anybody promised something, or that Anthropic asked its people to give.**','Claude, which is made by Anthropic, read the register and wrote this page.','**It was the month before an election.**','**One of the five is among the industry\'s loudest critics.**','**People give to those who backed a law that they like.** 63 lawmakers','**Anthropic says openly that it wants such laws.**','**It\'s their own money.**','is $24,012.50 to the Democrats of Nassau County on October 13, 2026.','**Money came from the other side as well.**','one of Google\'s founders gave [$1,000,000](','A twelfth person at the company gave $10'): need(w)
for w in ('**That anybody hid something.**','**That Anthropic asked its people to give, or paid for it.**','**That somebody planned it together.**','**That any of the ten promised or did something for it.**','**That a gift was too large.**','So $625,000 is what we can prove','**What everybody gave to these ten.**','$75,000 on October 21 (line 26900669)'): need(w,LI)
for s in S:
    if '('+s['address']+')' not in Y: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for u in re.findall(r'\]\(([^)\s]+)\)',Y):
    if u.startswith('http'):
        if u not in {s['address'] for s in S}|{'https://data.ny.gov/d/e9ss-239a'}: bad('address '+u)
    elif u.startswith('../'):
        if u!='../three_attorneys_general_who_can_sue_anthropic/README.md': bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
norm=lambda t:re.sub(r'[\s-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u00a0',' ')).lower()
if '--papers' in sys.argv:
    got={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; Z={}
    for i,s in A.items():
        p=got.get(s['sha256_of_the_saved_file'])
        if not p: bad('no copy of '+i); continue
        Z[i]=p
    reg=lambda i:list(csv.DictReader(io.StringIO(Z[i].read_text(encoding='utf-8')))) if i in Z else []
    text=lambda i:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',Z[i].read_text(encoding='utf-8',errors='replace'))))) if i in Z else ''
    pdf=''
    if 'S17' in Z:
        import subprocess
        try: pdf=subprocess.run(['pdftotext',str(Z['S17']),'-'],capture_output=True,text=True).stdout
        except FileNotFoundError: print('pdftotext is missing, the report of Anthropic was not read')
    n=0
    for q in Q:
        if q['source_id']=='S17' and not pdf: continue
        if norm(q['words']) in norm(pdf if q['source_id']=='S17' else text(q['source_id'])): n+=1
        else: bad(q['id']+' is not in the copy of '+q['source_id'])
    print(n,'of',len(Q),'quotations found in the papers')
    line=lambda r:(r['filing_trans_id'],r['sched_date'][:10],f"{float(r['org_amt']):.2f}",r['cand_comm_name'])
    if sorted(map(line,reg('S1')))!=sorted((g['line_id'],g['day'],g['dollars'],g['committee_as_filed']) for g in G): bad('gifts: not the lines of the register')
    box=lambda r:' / '.join(x for x in (r['employer'].strip(),r['emp_occupation'].strip()) if x) or 'empty'
    if {r['filing_trans_id']:(f"{r['flng_ent_first_name']} {r['flng_ent_last_name']}",box(r)) for r in reg('S1')}!={g['line_id']:(g['name_as_filed'],g['employer_and_job_box']) for g in G}: bad('gifts: a name or a box')
    if {r['filing_trans_id'] for r in reg('S2')}!={g['line_id'] for g in word}: bad('gifts: not the lines with the word Anthropic')
    L=lambda s:re.sub('[^A-Z]','',(s or '').upper()); street=lambda r:re.sub('[^A-Z0-9]','',(r['flng_ent_add1'] or '').upper())[:9]; fam=lambda r:{'ZEIGLER':'ZIEGLER'}.get(L(r['flng_ent_last_name']),L(r['flng_ent_last_name']))
    known={(fam(r),street(r)) for r in reg('S1')+reg('S5') if 'ANTHROPIC' in (r['employer']+r['emp_occupation']).upper()}; how={r['filing_trans_id']:'named' if box(r)!='empty' else 'same street as a line that says Anthropic' if (fam(r),street(r)) in known else 'federal report' for r in reg('S1')}
    if how!={g['line_id']:g['how_we_know'] for g in G}: bad('gifts: how we know, by the streets')
    if 'S18' in Z and not any(p[:1]==['SA11AI'] and 'Ziegler' in p and '2634 Dana St' in p and 'Anthropic Pbc' in p for p in (l.split('\x1c') for l in Z['S18'].read_text(encoding='latin1').split('\n'))): bad('the federal report: no such line')
    if sorted((r['filer_id'],r['gifts'],str(max(int(r['employer_box']),int(r['occupation_box'])))) for r in reg('S3'))!=sorted((b['committee_number'],b['gifts_of_1000_and_more_since_january_2025'],b['with_employer_or_job']) for b in B): bad('box: not the answer of the register')
    ids={g['line_id'] for g in G}
    for v in V:
        a=[r for r in reg('S4') if r['filer_id']==v['committee_number'] and r['filing_sched_abbrev']=='A' and r['cntrbr_type_desc']=='Individual' and r['filing_trans_id'] not in ids]
        if (f"{sum(float(r['org_amt']) for r in a):.2f}",str(len(a)),str(len({(r['flng_ent_first_name']+r['flng_ent_last_name']).upper() for r in a})))!=(v['dollars_from_everybody_else'],v['gifts_of_everybody_else'],v['everybody_else']): bad('five: everybody else, '+v['who'])
    X={'Google':r'\b(GOOGLE|ALPHABET|DEEPMIND)\b','Meta':r'\b(META|FACEBOOK)\b','Microsoft':r'\bMICROSOFT\b','Nvidia':r'\bNVIDIA\b','OpenAI':r'\bOPEN ?AI\b','Andreessen Horowitz':r'\b(A16Z|ANDREESSEN)\b'}
    if sorted((c,r['filing_trans_id'],f"{float(r['org_amt']):.2f}") for r in reg('S6') for c,x in X.items() if re.search(x,(r['employer']+' '+r['emp_occupation']).upper()))!=sorted((g['company'],g['line_id'],g['dollars']) for g in OG if g['how_we_know']=='named'): bad('other companies: not the lines with the name')
    if sorted(map(line,(r for r in reg('S7') if box(r)=='empty')))!=sorted((g['line_id'],g['day'],g['dollars'],g['who_got_it']) for g in OG if g['how_we_know']!='named'): bad('other companies: not the lines with an empty box')
    for i,h in (('S10','Senate'),('S11','Assembly')):
        m=re.search(r'COSPNSR (.*?) MLTSPNSR',text(i))
        if not m or [x.strip() for x in m[1].split(',')]!=[c['name_as_the_page_has_it'] for c in C if c['house']==h]: bad('co-sponsors: not the page of the '+h)
    K=('Heastie','Gonzalez','Attorney General','Rozic','Solages','Cruz','Bailey'); w3=lambda r:r['party_name'] or r['person_lobbied'] or r['government_body']
    if sorted({(r['reporting_period'],r['form_submission_id'],r['filing_type'],w3(r),r['focus_identifying_number']) for r in reg('S8') if any(k in r['party_name']+r['person_lobbied']+r['government_body'] for k in K)})!=sorted(tuple(l.values()) for l in LB): bad('lobbied: not the lines of the register')
    if 'The attorney general may bring a civil action' not in text('S12'): bad('section 1427')
    if 'S19' in Z and (any(r['filer_id'] in {b['committee_number'] for b in B} for r in reg('S19')) or [(r['sched_date'][:10],r['org_amt'],r['cand_comm_name']) for r in reg('S19') if float(r['org_amt'])>1000]!=[('2026-10-13','24012.5','Nassau County Democratic Committee')]): bad('the company itself')
    if [(r['sched_date'][:10],float(r['org_amt']),r['flng_ent_last_name']) for r in reg('S20')]!=[('2025-10-28',1e6,'Brin')]: bad('the founder')
    if 'S9' in Z:
        import subprocess
        try:
            t=re.sub(r'\s+',' ',subprocess.run(['pdftotext','-layout',str(Z['S9']),'-'],capture_output=True,text=True).stdout)
            for a,b in (('GENERAL/SPECIAL SENATE LIMIT','5,000'),('ASSEMBLY GENERAL/SPECIAL LIMIT','3,000')):
                i=t.find(a)
                if i<0 or b not in t[i:i+90]: bad('the limits: '+a)
        except FileNotFoundError: print('pdftotext is missing, the limits were not read')
print('\n'.join(F) if F else f'{len(G)} gifts, {len(people)} people, {big(total)}, {len(S)} sources'); print('count: '+('FAIL' if F else 'PASS')); sys.exit(1 if F else 0)
