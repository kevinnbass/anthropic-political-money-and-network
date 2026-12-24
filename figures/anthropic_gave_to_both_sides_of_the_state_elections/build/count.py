"""Holds this page against its tables.  python3 -IB build/count.py --check      With copies of the sources: python3 -IB build/count.py --papers FOLDER"""
import collections,hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,C,X,V,G,Y,T,S=(rows(n) for n in ('tables/quotations.tsv','tables/checks_from_anthropic.tsv','tables/company_lines.tsv','tables/companies.tsv','tables/the_seven_groups.tsv','tables/by_year.tsv','tables/gopac_biggest_givers.tsv','sources.tsv'))
R,L=((O/n).read_text(encoding='utf-8') for n in ('README.md','LIMITS.md')); A=R+L; K={s['source_id']:s for s in S}
flat=lambda x:x.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')
def need(w,t=R,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
us=lambda v:f'${v:,.0f}'; MON='January February March April May June July August September October November December'.split(); dd=lambda x:f'{MON[int(x[5:7])-1]} {int(x[8:10])}'
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,9)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,10)]: bad('ids of the sources or quotations')
if ' '.join(q['source_id'] for q in Q)!='S2 S2 S3 S4 S5 S6 S6 S7 S8': bad('a quotation with another source')
for q in Q: need('"'+q['words']+'"')
ORDER=['DLCC','GOPAC','RSLC','DGA','RGA','DAGA','RAGA']; SIDE=dict(zip(ORDER,('Democratic','Republican','Republican','Democratic','Republican','Democratic','Republican'))); LAW=ORDER[:3]
if [(g['group'],g['side']) for g in G]!=list(SIDE.items()) or [g['raises_money_for'] for g in G]!=['state legislatures']*3+['governors']*2+['attorneys general']*2 or {g['reports_until'] for g in G}!={'2026-11-23'}: bad('the seven groups')
NAMES={'DLCC':'Democratic Legislative Campaign Committee','GOPAC':'GOPAC, Inc.','RSLC':'Republican State Leadership Committee - RSLC','DGA':'Democratic Governors Association','RGA':'Republican Governors Association','DAGA':'Democratic Attorneys General Association, Inc.','RAGA':'Republican Attorneys General Association'}
if {g['group']:g['name_in_the_file'] for g in G}!=NAMES: bad('names of the groups')
# the companies out of their single lines
COS=['Anthropic','Google','Waymo','Amazon','Meta','Oracle','Microsoft','OpenAI','Nvidia']; M=collections.Counter(); W=collections.defaultdict(lambda:[0.0,0.0])
if len({(x['form'],x['transaction']) for x in X})!=len(X): bad('a line that stands there twice')
for x in X:
    if not re.search({'Meta':r'^(meta|facebook)','OpenAI':r'^open\s?ai'}.get(x['company'],x['company'].lower()),x['giver_as_printed'].lower()): bad('a giver under the wrong company: '+x['giver_as_printed'])
    if 'pac' in x['giver_as_printed'].lower().split(): bad('a PAC among the companies: '+x['giver_as_printed'])
    if not '2026-01-01'<=x['day']<='2026-11-23': bad('a day outside the reports: '+x['day'])
    M[(x['company'],x['group'])]+=float(x['dollars']); w=W[(x['company'],x['group'],re.sub(r'\W','',x['giver_as_printed'].lower()))]; w[0]+=float(x['dollars']); w[1]=max(w[1],float(x['running_total_as_printed']))
off=collections.defaultdict(list)
for k,w in W.items():
    if w[0]!=w[1]: off[k[:2]].append(w)
for k,w in off.items():
    if max(x[1] for x in w) not in (sum(x[0] for x in w),M[k]): bad('lines that do not add up to the running total: '+' '.join(k))
s=lambda c,gs:sum(M[(c,g)] for g in gs); DEM=[g for g in ORDER if SIDE[g]=='Democratic']; REP=[g for g in ORDER if SIDE[g]=='Republican']
if [v['company'] for v in V]!=COS: bad('the nine companies')
for v in V:
    if any(float(v[g])!=M[(v['company'],g)] for g in ORDER) or float(v['three_for_lawmakers'])!=s(v['company'],LAW) or float(v['all_seven'])!=s(v['company'],ORDER): bad('the sums of '+v['company'])
key=lambda x:(x['form'],x['transaction'],x['group'],x['day'],x['giver_as_printed'],x['dollars'],x['running_total_as_printed'])
if sorted(map(key,C))!=sorted(key(x) for x in X if x['company']=='Anthropic') or len(C)!=19 or [c['day'] for c in C]!=sorted(c['day'] for c in C) or any(c['side']!=SIDE[c['group']] for c in C): bad('the checks from Anthropic')
if any((c['state']=='FL')!=(c['group']=='GOPAC') for c in C) or {c['city'].lower() for c in C if c['group']!='GOPAC'}!={'san francisco'}: bad('the city that the groups print')
for g in G:
    if float(g['from_anthropic'])!=M[('Anthropic',g['group'])]: bad('Anthropic at '+g['group'])
an=lambda gs:s('Anthropic',gs); tot={g['group']:float(g['dollars_2026']) for g in G}
def table(first,want):
    got=[l for l in R.split('\n') if re.match(first,l)]
    if got!=want: bad('the table that begins with '+want[0][:40])
table(r'\| (March|May|June|July|August|September|October) \d',[f"| {dd(c['day'])} | {c['group']} | {c['side']} | {us(float(c['dollars']))} | {c['form']} |" for c in C])
table(r'\| (DLCC|GOPAC|RSLC|DGA|RGA|DAGA|RAGA) ',[f"| {g['group']} | {g['side']} | {g['raises_money_for']} | {us(float(g['from_anthropic']))} | {us(tot[g['group']])} |" for g in G])
table(r'\| ('+'|'.join(COS)+') ',[f"| {c} | {us(s(c,LAW))} | {us(M[(c,'DLCC')])} | {us(M[(c,'GOPAC')]+M[(c,'RSLC')])} | {us(s(c,ORDER))} |" for c in COS])
yr=lambda y,c:sum(float(r[c]) for r in Y if r['year']==y); table(r'\| 20\d\d ',[f"| {y} | {sum(int(r['lines']) for r in Y if r['year']==y):,} | {us(yr(y,'anthropic'))} | {us(yr(y,'google'))} | {us(yr(y,'openai'))} |" for y in ('2023','2024','2025','2026')])
if len(Y)!=28 or any(float(r['anthropic'])!=0 for r in Y if r['year']!='2026') or not all(yr(y,'google')>0 for y in ('2023','2024','2025','2026')): bad('the years before')
for r in Y:
    if r['year']=='2026' and (float(r['anthropic']),float(r['google']),float(r['openai']))!=(M[('Anthropic',r['group'])],M[('Google',r['group'])],M[('OpenAI',r['group'])]): bad('the year 2026 at '+r['group'])
if {r['group']:r['lines'] for r in Y if r['year']=='2026'}!={g['group']:g['lines_2026'] for g in G}: bad('the lines of 2026')
if [t['giver'] for t in T]!=['Conservatives for a Better Florida','RAI Services Company','Anthropic','Altria Client Services','Miami United'] or [float(t['dollars_2026']) for t in T]!=sorted((float(t['dollars_2026']) for t in T),reverse=True) or float(T[2]['dollars_2026'])!=an(['GOPAC']): bad("GOPAC's five biggest givers")
two=an(['GOPAC','RSLC']); o15=sum(float(c['dollars']) for c in C if c['day']=='2026-10-15'); o21=sum(float(c['dollars']) for c in C if c['day']=='2026-10-21')
for w in (f"# Anthropic gave {us(an(['DLCC']))} to the Democrats' group for state legislatures in 2026, and {us(two)} to two Republican groups that want to win the same legislatures",f"In 2026 Anthropic gave money to all three, {us(an(LAW))} together, by the groups' own reports to the IRS. In 2025 it isn't in the reports of any of them.",
 f"**To the three groups for lawmakers: {us(an(LAW))}.** {us(an(['GOPAC']))} to GOPAC, where only two others gave more in 2026",f"{us(an(['RSLC']))} to the RSLC and {us(an(['DLCC']))} to the DLCC.",f"**Two of these checks are six days apart.** On October 15 GOPAC got {us(o15)}, and on October 21 the DLCC got {us(o21)}. The election was on November 3.",
 f"**All seven together: {us(an(ORDER))},** {us(an(REP))} on the Republican side and {us(an(DEM))} on the Democratic one.",'**To all seven groups Google and OpenAI gave more than Anthropic did.**',f"governors ({us(s('OpenAI',['DGA','RGA']))}) and attorneys general ({us(s('OpenAI',['DAGA','RAGA']))})",f"with it Google comes to {us(s('Google',LAW)+s('Waymo',LAW))} for the three groups for lawmakers, still less than Anthropic",
 "**It's legal and it's common, and no paper that we found ties a check to a law, a vote or a race.** Google, Amazon, Meta and Oracle gave to both sides, too.","Anthropic's first check to any of them is of March 30, 2026.",'which is made by Anthropic, the company in this story','We found no word from the company on the seven groups.',"AI doesn't come up",'for a story on tech money in Florida, it said in a statement on October 23, 2026'): need(w)
if not (s('Google',ORDER)>an(ORDER) and s('OpenAI',ORDER)>an(ORDER) and s('Google',LAW)+s('Waymo',LAW)<an(LAW) and s('OpenAI',LAW)==0 and all(M[(c,'DLCC')]>0 and M[(c,'GOPAC')]+M[(c,'RSLC')]>0 for c in ('Google','Amazon','Meta','Oracle')) and C[0]['day']=='2026-03-30'): bad('a comparison in words')
lt=sum(tot[g] for g in LAW)
for w in (f"list {us(lt)} as money received in 2026. Anthropic's part of it is {100*an(LAW)/lt:.1f} percent. To GOPAC alone it is {100*an(['GOPAC'])/tot['GOPAC']:.1f} percent.",'**No finding.** Nothing here says that anybody broke a rule','They cover January 1 to November 23, 2026',"**GOPAC prints an address in Florida** and not the company's in San Francisco. Other public records support that the giver is the company.",'The check can have been written earlier.','The rules of single states on what a group does with the money were not checked.',"$2,500 from Microsoft's to the DAGA is left out",'$950,000 to the DGA Victory Fund','in every year since 2007','Anthropic stands in none before 2026.','The groups may well do something on AI.','Nothing here says that somebody from Anthropic did.','in the copy that Yahoo printed','Anthropic is not in them'): need(w,L)
for x in S:
    if '('+x['address']+')' not in A: bad('source without a link: '+x['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',x['sha256_of_the_saved_file']): bad('hash of '+x['source_id'])
for u in re.findall(r'\]\(([^)]+)\)',A):
    if u.startswith('http'):
        if u not in {x['address'] for x in S}: bad('address '+u)
    elif u not in ('CARD.png','../anthropic_state_money_by_party/','../../tables/state_lines.tsv') and not (O/u).exists(): bad('no file '+u)
body='\n'.join(l for l in A.split('\n') if not l.startswith('![')); pool=[q['words'] for q in Q]+["AI doesn't come up",'Legal','Not in the reports','Google, Inc.','Google Client Services LLC','About']
for x in re.findall(r'"([^"\n]+)"',body):
    if not any(x.strip('., ') in w for w in pool): bad('words that are in no table: '+x[:80])
for x in re.findall(r'(?:'+'|'.join(MON)+r') \d{1,2}, 20\d\d',body):
    if x not in {'December 24, 2026','March 30, 2026','October 23, 2026','November 23, 2026'}: bad('date '+x)
if '--papers' in sys.argv:
    P=Path(sys.argv[sys.argv.index('--papers')+1]); by={hashlib.sha256(p.read_bytes()).hexdigest():p for p in P.rglob('*') if p.is_file()}; norm=lambda t:re.sub(r'[\s\u200b\u2060\u00ad]+','',flat(t)); n=0
    for q in Q:
        p=by.get(K[q['source_id']]['sha256_of_the_saved_file'])
        if not p: bad(q['id']+' no copy of '+q['source_id']); continue
        t='\n'.join(l for l in subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout.replace('\f','\n').split('\n') if not re.fullmatch(r'\s*(\d+|Our assessment)?\s*',l)) if p.suffix=='.pdf' else html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style)\b.*?</\1>','',p.read_bytes().decode('utf-8','replace'))))
        if norm(q['words']) in norm(t): n+=1
        else: bad(q['id']+' is not in '+p.name)
    print(n,'of',len(Q),'quotations found in the papers')
    for i in ('S2','S3','S4','S5','S6'):
        p=by.get(K[i]['sha256_of_the_saved_file']); t=html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',p.read_bytes().decode('utf-8','replace')))) if p else 'AI'
        if re.search(r'\bA\.?I\b|(?i:artificial\s+intelligence)',t): bad('AI comes up in '+i)
print(f'{len(C)} checks, {len(X)} lines of {len(COS)} companies, {len(Y)} rows of years, {len(Q)} quotations, {len(S)} sources'); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
