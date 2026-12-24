"""Adds up everything on this page again.
python3 -IB build/count.py --check            everything on the page, from this folder alone
python3 -IB build/count.py --papers FOLDER    looks for every quotation in your own copies of the sources, known by their SHA-256"""
import hashlib,html,re,subprocess,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sq=lambda t:re.sub(r'[^0-9a-z$]','',t.lower())
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells')
    return [dict(zip(L[0],r+['']*len(L[0]))) for r in L[1:]]
S=rows('sources.tsv'); A={s['source_id']:s['address'] for s in S}; H={s['source_id']:s['sha256_of_the_saved_file'] for s in S}
Q=rows('tables/quotations.tsv'); W={z['id']:z['words'] for z in Q}
B,P,J,Z,C,U,K,V,D,Y,E,JN=(rows(f'tables/{n}.tsv') for n in ('anthropics_side_to_bonta','people_who_gave_5000_and_more','reports_of_bontas_campaign','other_gifts_of_the_three','anthropics_own_checks_named_here','the_fund_in_delaware','four_companies_and_the_two_clubs','reports_of_the_two_clubs','days','other_attorneys_general','campaigns_for_2030','anthropics_people_to_jennings'))
c=lambda x:round(float(x)*100); usd=lambda x:('-' if x<0 else '')+(f'${abs(x)//100:,}' if x%100==0 else f'${abs(x)/100:,.2f}'); rou=lambda x:f'${(x+50)//100:,}'
MN='January February March April May June July August September October November December'.split()
def dd(s):
    y,m,*d=s.split('-'); return f'{MN[int(m)-1]} {int(d[0])}, {y}' if d else f'{MN[int(m)-1]} {y}'
THREE=('Jan Leike','William Saunders','Steven Bills'); DEM,REP='Democratic Attorneys General Association','Republican Attorneys General Association'
def facts():
    f={}; f['three']={n:sum(c(r['dollars']) for r in B if r['giver']==n) for n in THREE}
    f['money']=sum(c(r['money']) for r in J); f['services']=sum(c(r['together']) for r in J)
    f['top']=[r for r in P if c(r['together'])>=1960000]; f['oth']={}
    for r in Z: x=f['oth'].setdefault(r['giver'],{}).setdefault(r['campaign'],[0,set()]); x[0]+=c(r['dollars']); x[1].add(r['day'])
    f['june']={k:v[0] for k,v in f['oth']['Jan Leike'].items() if v[1]=={'2026-06-01'}}
    f['club']={(k,y,q):sum(c(r['dollars']) for r in K if (r['company'],r['day'][:4],r['club'])==(k,y,q)) for k in ('Google','Meta','Anthropic','OpenAI') for y in ('2025','2026') for q in (DEM,REP)}
    f['in']={q:sum(c(r['taken_in']) for r in V if r['club']==q and r['from']>='2026-01-01') for q in (DEM,REP)}
    return f
def numbers():
    f=facts(); t=sum(f['three'].values()); n={}
    n.update(three=usd(t),limit=usd(max(f['three'].values())),half='$9,800',share=f"{100*t/f['money']:.1f}",money=rou(f['money']),moneys=rou(f['services']),eleven={11:'eleven'}.get(len(f['top']),'?'),rep={7:'seven'}.get(len(J),'?'))
    n.update(oc=len(f['june']),os=usd(sum(f['june'].values())),bb=usd(f['oth']['Steven Bills'].get('Becerra for Governor 2026',[0])[0]),sb=usd(f['oth']['William Saunders'].get('Becerra for Governor 2026',[0])[0]),lawmakers=55)
    n['cal']='\n'.join(f"| {dd(r['day'])} | {r['giver']} | {r['occupation_as_printed'] or 'the company'} | {usd(c(r['dollars']))} | {r['kind']} | {r['form']} no. {r['number_of_the_report']} |" for r in B)
    n['del']='\n'.join(f"| {dd(r['day'])} | {r['what']} ({r['form']} no. {r['number_of_the_form']}) | {r['who']} | {usd(c(r['dollars'])) if r['dollars'] else ''} |" for r in U)
    n['days']='\n'.join(f"| {dd(r['day'])} | {r['state']} | {r['what']} ({', '.join(f'[{w}]({i})' for w,i in zip(('source','a second one'),r['source_id'].split()))}) |" for r in D)
    g=f['club']; n['clubs']='\n'.join(f"| {k} | {usd(g[k,'2026',DEM])} | {usd(g[k,'2026',REP])} | {usd(g[k,'2026',DEM]+g[k,'2026',REP])} |" for k in ('Google','Meta','Anthropic','OpenAI'))
    n.update(anthd=usd(g['Anthropic','2026',DEM]),dagain=usd(f['in'][DEM]),ragain=usd(f['in'][REP]),clubend=dd(max(r['through'] for r in V)))
    n.update(reyesc=usd(sum(c(r['dollars']) for r in C if r['politician']=='Eloise Reyes')),reyesl=usd(f['oth']['Jan Leike'].get('Eloise Reyes for Attorney General 2030',[0])[0]))
    n['jen']=usd(sum(c(r['dollars']) for r in JN)); m={}
    for r in Y:
        x=m.setdefault(r['to'],[0,0,set()]); k=r['one_person_one_key']=='the company'; x[k]+=c(r['dollars'])
        if not k: x[2].add(r['one_person_one_key'])
    n['ags']='\n'.join(f"| {k} | {usd(v[0])+' ('+str(len(v[2]))+(' people)' if len(v[2])>1 else ' person)') if v[0] else 'nothing found'} | {usd(v[1]) if v[1] else 'nothing found'} | {usd(v[0]+v[1])} |" for k,v in sorted(m.items(),key=lambda z:-z[1][0]-z[1][1]))
    return n
def fill(t):
    n=numbers(); t=re.sub(r'\{#(\w+)\}',lambda m:str(n[m[1]]),t)
    t=re.sub(r'\{(Q\d+)\}',lambda m:W.get(m[1],'?'),t); return re.sub(r'\]\((S\d+)\)',lambda m:f']({A.get(m[1])})',t)
# --- the checks ---
def plain(p):
    if p.read_bytes()[:4]==b'%PDF': return subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout
    t=p.read_text(errors='replace')
    if t.startswith('WEBVTT'): return ' '.join(re.sub(r'<v [^>]*>','',l) for l in t.split('\n') if '-->' not in l)
    return html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>',' ',t)))
if len(sys.argv)>2 and sys.argv[1]=='--papers':
    mine={sha(p):p for p in Path(sys.argv[2]).rglob('*') if p.is_file() and p.stat().st_size<5e7}; n=0; no=[]; miss=[]; T={}
    for z in Q:
        p=mine.get(z['sha256_of_the_saved_file'])
        if not p: no.append(z['id']); continue
        if p not in T: T[p]=sq(plain(p))
        if sq(z['words']) in T[p]: n+=1
        else: miss.append(z['id'])
    print(f'{n} of {len(Q)} passages found. No copy of the paper: {", ".join(no) or "none"}. NOT FOUND: {", ".join(miss) or "none"}'); print('FAIL' if miss or not n else 'PASS'); sys.exit(bool(miss) or not n)
R=(O/'README.md').read_text().split('\n## Draw the card again\n')[0]; X=(O/'LIMITS.md').read_text()
if (O/'SHA256SUMS').exists():
    SUM=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); have={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    if set(SUM)!=have: bad('SHA256SUMS and the files: '+', '.join(sorted(set(SUM)^have)))
    for f in have&set(SUM):
        if sha(O/f)!=SUM[f]: bad('SHA256SUMS: '+f)
for p in O.rglob('*'):
    if p.is_file() and p.suffix not in ('.png','.pdf','.mp4') and re.search('/(home|mnt|tmp)/',p.read_text(errors='ignore')): bad('a path of a computer in '+p.relative_to(O).as_posix())
for z in 'sources.tsv=c1d9ebe1960c tables/anthropics_own_checks_named_here.tsv=9e5669199419 tables/anthropics_people_to_jennings.tsv=af29cd0e1ba0 tables/anthropics_side_to_bonta.tsv=275460917b5f tables/campaigns_for_2030.tsv=bfcc0e8226ea tables/days.tsv=da27ea6ae889 tables/four_companies_and_the_two_clubs.tsv=343f97831b69 tables/other_attorneys_general.tsv=04f8d8d222f9 tables/other_gifts_of_the_three.tsv=c312def6fe53 tables/people_who_gave_5000_and_more.tsv=9c8c54a36f33 tables/quotations.tsv=a57cc3529a0d tables/reports_of_bontas_campaign.tsv=6cec1e9997e2 tables/reports_of_the_two_clubs.tsv=45ea44776410 tables/the_fund_in_delaware.tsv=eb84032f89a1'.split():
    f,h=z.split('=')
    if not (O/f).exists() or sha(O/f)[:12]!=h: bad('another content than when this page was made: '+f)
for z in Q:
    if (z['address'],z['sha256_of_the_saved_file'])!=(A.get(z['source_id']),H.get(z['source_id'])): bad('address or sha256 of '+z['id'])
# what the page says in plain words
def say(ok,t):
    if not ok: bad(t)
f=facts(); g=f['club']; day=lambda s:date(*map(int,s.split('-')))
say(set(f['three'].values())=={1960000},'$19,600 from each of the three')
say([r['day'] for r in B if r['giver'] in THREE]==['2026-05-24']*2+['2026-05-26']*2+['2026-06-01']*2,'May 24, May 26 and June 1')
say(all(c(r['dollars'])==980000 for r in B if r['giver'] in THREE),'two gifts of $9,800 each')
co=[(r['day'],c(r['dollars'])) for r in B if r['giver']=='Anthropic, PBC']; say(co==[('2026-07-23',980000),('2026-08-09',-980000)] and (day('2026-08-09')-day('2026-07-23')).days==17,"the company's check and its return after 17 days")
say(len(f['top'])==11 and max(c(r['together']) for r in P)==1960000,'eleven people at the limit and nobody above it')
say({r['name'] for r in f['top'] if r['employer_as_printed']=='Anthropic'}==set(THREE),'three of the eleven list Anthropic')
say([r['name'] for r in f['top'] if r['employer_as_printed'].startswith('Trajectory')]==['Benjamin West'],'a fourth lists Trajectory Labs')
say(not any('openai' in r['employer_as_printed'].lower().replace(' ','') for r in P),'nobody lists OpenAI')
say(all(c(r['money'])+c(r['services'])==c(r['together']) for r in P+J),'money and services make together')
say(J[0]['from']=='2025-07-01' and J[-1]['through']=='2026-10-17' and all((day(b['from'])-day(a['through'])).days==1 for a,b in zip(J,J[1:])),'the reports follow each other from July 1, 2025 to October 17, 2026')
k=[r for r in B if r['giver']=='Michel Krieger']; say(len(k)==1 and k[0]['day']=='2025-11-10' and c(k[0]['dollars'])==80302 and 'Fundraising Catering' in k[0]['kind'] and (day('2025-11-10')-day('2025-10-28')).days==13,'the catering, 13 days later')
say([(r['day'],c(r['dollars']),r['came_back_on']) for r in C if r['politician']=='Mia Bonta']==[('2026-07-23',300000,'')],'the other check of July 23')
say(sum(r['politician']=='Eloise Reyes' for r in C)==2 and len(E)==8,'two checks to Reyes, eight campaigns')
say([r['dollars'] for r in U]==['','525000.00','499015.00'] and [r['day'] for r in U]==['2026-08-04','2026-08-07','2026-08-17'],'the fund in Delaware')
say(min(g['Google','2026',DEM],g['Meta','2026',DEM])>g['Anthropic','2026',DEM]==2*g['OpenAI','2026',DEM],'Google and Meta gave the Democratic club more, OpenAI half')
say(g['OpenAI','2025',DEM]==g['OpenAI','2025',REP]==7500000 and g['Anthropic','2025',DEM]+g['Anthropic','2025',REP]==0,'the clubs in 2025')
say([r['day'] for r in K if r['company']=='Anthropic' and r['club']==DEM]==['2026-07-24'],'one gift of Anthropic to the Democratic club, July 24')
last=''
for r in D:
    if r['day'][:7]<last[:7]: bad('the days are out of order: '+r['day'])
    last=r['day']
say(sum(c(r['dollars']) for r in Z if c(r['dollars'])<0)==-690000,'a return of $6,900')
r2=[c(r['dollars']) for r in Y if r['to'].startswith('Kwame Raoul')]; say(sum(r2)+1460000==7070000 and r2.count(1460000)==1,'$14,600 less than the Chicago Sun-Times')
say(len({r['to'] for r in Y})==9 and len({r['state'] for r in Y})==9 and len({r['to'] for r in Y if r['one_person_one_key']=='the company'})==4,'nine other states, the company in four of them')
say([(r['day'],r['giver'],c(r['dollars'])) for r in JN]==[('2026-03-03','Peter Lofgren',120000),('2026-03-08','Tamera Lanham',120000)],"two people to Jennings' campaign")
say(sorted(c(r['dollars']) for r in Y if r['state']=='NY')==[500000,900000,900000,900000],'four gifts in New York')
r=R.split('\n')
if len(r[0])>234: bad('the first line is too long')
if r[2]!='PICTURE_LINE_HERE' and not re.fullmatch(r'!\[[^\]]+\]\(CARD\.png\)',r[2]): bad('the picture line')
r[2]='PICTURE_LINE_HERE'
for n,got,w in (('README',r,fill((O/'build/README.template').read_text()).split('\n')),('LIMITS',X.split('\n'),fill((O/'build/LIMITS.template').read_text()).split('\n'))):
    while got and not got[-1]: got=got[:-1]
    while w and not w[-1]: w=w[:-1]
    if len(got)!=len(w): bad(f'{n}: {len(got)} lines and not {len(w)}')
    for i,(x,y) in enumerate(zip(got,w),1):
        if x!=y: bad(f'{n} line {i}: {x[:160]}')
OWN={'Anthropic','Rob Bonta for CA Attorney General 2026','Media buy','Fundraising Catering','very closely','about $475,000'}
whole=list(W.values())+[x['what'] for x in S]
cells='\n'.join(v for n in (O/'tables').glob('*.tsv') for v in [n.read_text()])
for x in OWN:
    if x not in cells: bad('short words in quotation marks that are in no table: '+x)
for t in (R,X):
    for l in t.split('\n'):
        for w in sorted(whole,key=len,reverse=True): l=l.replace(w,'@')
        for x in re.findall(r'"([^"]+)"',l):
            if x.strip('@.,; ') and x.rstrip('.,') not in OWN: bad('a passage that is in no table: '+x[:80])
    for m in re.findall(r'\]\(([^)]+)\)',t):
        if m.startswith('https:'):
            if m not in A.values(): bad('an address that is in no table: '+m)
        elif m.startswith('#'):
            if m[1:] not in {re.sub(r'[^a-z0-9 -]','',h.lower()).replace(' ','-') for h in re.findall(r'(?m)^## (.+)$',t)}: bad('a link to no heading: '+m)
        elif not m.startswith('../') and m!='CARD.png' and not (O/m).exists(): bad('a link to nothing: '+m)
print('\n'.join('WRONG '+x for x in F) if F else f'{len(B)} lines from the side of Anthropic, {len(P)} people with $5,000 and more, {len(J)} reports, {len(Z)} other gifts, {len(K)} gifts to two clubs, {len(Q)} quotations, {len(S)} sources'); print('FAIL' if F else 'PASS'); sys.exit(bool(F))
