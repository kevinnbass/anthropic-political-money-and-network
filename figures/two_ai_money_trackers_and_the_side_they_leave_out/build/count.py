"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources and the nine reports in a folder: python3 -IB build/count.py --papers FOLDER"""
import collections,csv,hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
AB,RE,RA,WO,Q=(rows('tables/'+n+'.tsv') for n in('ads_on_bores','the_reports','the_races','the_words','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-'}); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower(); m2=lambda x:f'${x:,.2f}'; su=lambda R,k='dollars':round(sum(float(r[k]) for r in R),2)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(16)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(20)] or any(z['source_id'] not in AD for z in Q+WO): bad('ids of the sources or quotations')
    P=[r for r in AB if r['for_or_against']=='for']; C=[r for r in AB if r['for_or_against']=='against']
    if (len(P),len(C),len(AB),su(P),su(C))!=(115,56,171,15034048.24,8155897.68) or {r['super_pac'] for r in P}!={'Jobs and Democracy PAC'} or {r['super_pac'] for r in C}!={'Think Big'} or (min(r['day'] for r in P),max(r['day'] for r in P))!=('2026-02-19','2026-06-23'): bad('the ads on Bores')
    need(f"| For Alex Bores | $0 | {m2(su(P))}, Jobs and Democracy PAC, 115 lines, February 19 to June 23, 2026 |"); need(f"| Against Alex Bores | $8,166,098 | {m2(su(C))}, Think Big, 56 lines |"); need(f"Next come the {m2(su(C))} against him and $4,801,987.33 for Darline Graham in South Carolina ([our table of both sides](")
    if 8166098-8155898!=10200: bad('the difference')
    if len(RE)!=9 or {r['report'] for r in RE}!={r['report'] for r in AB} or any(r['address']!=f"https://docquery.fec.gov/dcdev/posted/{r['report']}.fec" or not re.fullmatch('[0-9a-f]{64}',r['sha256']) for r in RE) or any(r['super_pac']!={a['report']:a['super_pac'] for a in AB}.get(r['report']) for r in RE): bad('the nine reports')
    if len({r['race'] for r in RA})!=14 or len({r['race'] for r in RA if r['on_the_websites_list']=='no'})!=11 or len(RA)!=16 or any((r['on_the_websites_list']=='yes')!=bool(r['whom_the_website_shows']) or r['on_the_websites_list'] not in('yes','no') or r['for_or_against'] not in('for','against') for r in RA) or [r['dollars_of_public_first_actions_super_pacs'] for r in RA if r['race']=='CO-8']!=['599445.00']: bad('the 14 races')
    if {(r['race'],r['candidate']) for r in RA}!={('NY-12','Alex Bores'),('NC-4','Valerie Foushee'),('TX-35','Carlos De La Cruz'),('UT-3','Celeste Maloy'),('AL-2','Rhett Marques'),('TX-9','Alex Mealer'),('TX-9','Briscoe Cain'),('FL-25','Scott Singer'),('FL-25','Dan Franzese'),('OK Senate','Kevin Hern'),('GA-11','John Cowan'),('CO-8','Gabe Evans'),('OH-7','Brian Poindexter'),('TX-33','Colin Allred'),('NE Senate','Pete Ricketts'),('PA-7','Bob Brooks')}: bad('a race and its candidate')
    if [r['source_id'] for r in WO]!=['S1','S2','S3','S4','S5','S6','S7','S10'] or any((r['anthropic'],r['public_first'],r['jobs_and_democracy'])!=('0','0','0') for r in WO): bad('the words')
    if any(r['page']!={z['source_id']:z['what'] for z in S}.get(r['source_id']) for r in WO): bad('the name of a page')
except (KeyError,ValueError,IndexError,TypeError,StopIteration) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count(z['words'])!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
for w in ('# A website that tracks AI money in our elections has $0 for Alex Bores. The reports to the FEC have $15,034,048\n','is a project of the progressive group Demand Progress. It started on June 10, 2026, with a release called','We looked at it on December 24, 2026.',"Alex Bores ran for Congress in New York's 12th district, in the primary of June 23, 2026. The website's [page on that race](","- **It's the most that either side's super PACs spent on anybody.**","- **The website's number against him is $10,200 higher,** because it adds one bill twice. The ads ran on June 8 and were paid on August 21, 2026. The June report has the bill as a memo, which isn't added, and the August report has the payment.",'- **No other super PAC is named on that page.** The words "Anthropic", "Public First" and "Jobs and Democracy" don\'t stand on any of the seven pages of the website that we saved ([every count](','in the whole file, with the parts that a reader doesn\'t see)','One of the eleven, Colorado\'s 8th, is a focus race on the website\'s front page, with "watching" and no sum. Public First Action\'s side reports $599,445 of ads there.',"## The website says openly that it's about one side\n",'- **On its page about itself:**','- **In its method:**','- **On its page about Bores himself:**',"There's also a line on \"Other AI/tech PACs\" with",'and "direct corporate PAC tracking". We read that as companies\' own PACs and don\'t know if it will bring this one.','- **Leading the Future is bigger.** Its super PACs report $37,611,301.95 of ads in this election, Public First Action\'s $26,355,636.59.','The page on the race doesn\'t say that it\'s about one side. Only the menu at its top has "About LTF".',"New York's 12th is one of the seven focus races on the front page. So by its own words the website collects this super PAC's reports, too, and an editor decides which ones the public sees.",'The American Prospect got to see the website first, and wrote on the day it started ([article](','**Those are the words of the writer, Ryan Cooper.** He gives the group\'s reason. We found no place where the group itself says "less evil". LTF is Leading the Future.','In the same article Colin McGlynn, an AI policy adviser at Demand Progress, says of the two sides:','The group has a reason of its own to go after Leading the Future:',"That's the word in the release. We added up who gave to the super PACs of both sides, up to November 23, 2026 ([our table](",'| From givers with a name | $75,850,000 | $4,431,600 |',"| From the side's own nonprofit | $4,000,000 | $24,334,052.67 |",'| **With a name, of every dollar** | **95 cents** | **15 cents** |',"Jobs and Democracy PAC is one of the three on the right. Public First Action's spokesperson told [ABC News](",'on April 2, 2026:',"They did, and most of what stands there is the name Public First Action. A nonprofit like this mostly doesn't have to name its donors. Leading the Future has one, too, it's the other 5 cents.","Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections. No filing says whose money paid for the ads. ([February](",'Its own words:',"Public First Action's super PACs paid for ads in 14 races. (In a 15th, against Jesse Jackson Jr. in Illinois, the report says $0.) The website has a [list of 50 races](","- **It isn't complete for that side, either.** Building the Future, a fourth super PAC on Leading the Future's side, reports $2,510,605.56 of ads for Darline Graham in October 2026, and the website doesn't have them. Its number for Graham is $2,291,382, the reports have $4,801,987.33.","Eleven of the 14 aren't on it. The other three are, with the money of Leading the Future alone ([all 14](",'belongs to a campaign called Bleeding the Future, a project of Firewall Action.','- **What it says it does:**','- **Where its numbers come from:**',"- **What it's about, in its first sentence:**",'"Anthropic" and "Public First" don\'t stand on that page either.',"Claude, which is made by Anthropic, read the papers and wrote this page. It's about a side that Anthropic gave to."): need(w)
for w in ('**That anybody asked for the gap.** We found nothing that says that Anthropic or Public First Action asked for it, paid for it or knew of it.','**That the group said "less evil".** The magazine\'s writer did.','**What the website looked like in June.** We have it as it stood on December 24, 2026.',"**That the website is complete for the side it does show.** What it shows is what the reports say, but for the $10,200. Building the Future, a fourth super PAC on Leading the Future's side, isn't there: $2,510,605.56 of ads for Darline Graham in October 2026. So not every gap has to be a choice.","**That Anthropic's money paid for an ad.** No filing says so, and Anthropic says that it can't.",'**Anything against Alex Bores.**','**Who pays for the two websites.**','**All ads about AI in this election.**'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)',']',Y); D='(?:January|February|March|April|May|June|July|August|September|October|November|December|Feb\\.)'
if set(re.findall(D+r' \d\d?(?:, 20\d\d)?\b',bare))!={'June 10, 2026','December 24, 2026','June 23, 2026','February 19','June 8','August 21, 2026','November 23, 2026','April 2, 2026','Feb. 12, 2026','July 21'}: bad('a day on the page')
if set(re.findall(r'\$[\d,.]*\d\+?(?: million)?',bare))!={'$0','$15,034,048','$15,034,048.24','$8,166,098','$8,155,897.68','$4,801,987.33','$2,510,605.56','$2,291,382','$10,200','$599,445','$37,611,301.95','$26,355,636.59','$75,850,000','$4,431,600','$4,000,000','$24,334,052.67','$20 million','$140 million'}: bad('a sum on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}|{r['report']:have.get(r['sha256']) for r in RE}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        X={}; m=0
        raw=lambda i:G[i].read_text(encoding='latin-1' if G[i].suffix=='.fec' else 'utf-8',errors='replace')
        def text(i,s=' '):
            if (i,s) not in X: X[i,s]=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',s,re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',raw(i)))))
            return X[i,s]
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {str(x)[:90]} on the page, {str(y)[:90]} in the paper')
        k=0
        for z in Q:
            i=z['source_id']
            if norm(z['words']) in norm(text(i,'')): k+=1
            else: bad(z['id']+' is not in the copy of '+i)
        print(k,'of',len(Q),'quotations found in the papers')
        c=re.search(r'Big AI super PAC spending in this race (.*?) Download social graphic',text('S1'))[1]; eq('the page on the race',('+ $0 / − $8,166,098',20),(re.search(r'Alex Bores (.*)$',c)[1],c.count(' / ')))
        eq('no other super PAC on that page',0,len(re.findall(r'super PACs? (?!spending)|Jobs and|Public First|Leading the Future',c)))
        w=lambda i,x:len(re.findall(x,raw(i),re.I))
        for r in WO: eq('the words on '+r['source_id'],tuple(r[c] for c in('anthropic','public_first','jobs_and_democracy','leading_the_future')),tuple(str(w(r['source_id'],x)) for x in('anthropic','public first','jobs and democracy','leading the future')))
        f=text('S3'); eq('Colorado and the menu',True,'CO-8 watching —' in text('S3') and 'About LTF' in text('S1') and 'Leading the Future' not in text('S1')); eq('the seven focus races',True,'7 races we’re watching closely' in f and all(x in f[f.index('Focus races'):] for x in('KY-4','CO-1','UT-1','MT-SEN-2','IA-SEN-2','CO-8','NY-12')))
        L=re.findall(r'(\d{4}-\d\d-\d\d) Think Big .*? — OPPOSE −\$([\d,]+) FILING',text('S6')); s=collections.Counter(int(b.replace(',','')) for a,b in L); eq('June 8 twice on the website',[('2026-06-08','10,200')]*2,[x for x in L if x[1]=='10,200']); eq('the lines on the website',len(C)+1,len(L)); eq('the sum on the website, to the rounding',True,abs(sum(k*v for k,v in s.items())-8166098)<=30)
        SE=[]
        for r in RE:
            R=[[c.strip().strip('"') for c in l.split('\x1c')] for l in raw(r['report']).split('\n')]; h=R[1]; u=lambda x:f'{x[:4]}-{x[4:6]}-{x[6:]}'; eq('head of '+r['report'],(r['committee_id'],r['since'],r['until']),(h[1],u(h[13]),u(h[14])))
            SE+=[(r['report'],x[2],x) for x in R if x[0]=='SE']
        B2=[(a,b,'X' in x,'20260608' in x and '20260821' in x) for a,b,x in SE if '10200.00' in x]; eq('one bill in two reports',[('2014935','SE.4752',False,True),('2047623','SE.4757',True,True)],sorted(B2)); K={(a,b):x for a,b,x in SE}; ok=0
        for a in AB:
            x=K.get((a['report'],a['line_in_the_report']))
            if x and any(c in x for c in(f"{float(a['dollars']):.2f}",)) and a['day'].replace('-','') in x and ('BORES' in ' '.join(x).upper()) and {'for':'S','against':'O'}[a['for_or_against']] in x: ok+=1
            else: bad('line '+a['report']+' '+a['line_in_the_report'])
        eq('the lines on Bores in the reports',171,ok); A=list(csv.DictReader(raw('S15').splitlines(),delimiter='\t',quoting=csv.QUOTE_NONE)); B=lambda R:sorted(tuple(r[c] for c in('for_or_against','super_pac','day','dollars','report','line_in_the_report')) for r in R); eq('our table of the ads',B(AB),B([r for r in A if r['name']=='Alex Bores']))
        eq('both sides',('37611301.95','26355636.59'),tuple(f"{su([r for r in A if r['side']==x]):.2f}" for x in('Leading the Future','Public First Action'))); n=collections.Counter()
        for r in A: n[r['side'],r['name'],r['for_or_against']]+=float(r['dollars'])
        eq('the three biggest',[('Alex Bores','for',15034048.24),('Alex Bores','against',8155897.68),('Darline Graham','for',4801987.33)],[(a[1],a[2],round(v,2)) for a,v in n.most_common(3)])
        eq('Building the Future',('2510605.56',['2026-10'],{'for'},480198733,True,0),(f"{su([r for r in A if r['super_pac']=='Building the Future']):.2f}",sorted({r['day'][:7] for r in A if r['super_pac']=='Building the Future'}),{r['for_or_against'] for r in A if r['super_pac']=='Building the Future' and r['name']=='Darline Graham'},round(100*n['Leading the Future','Darline Graham','for']),'Darline Graham — · South Carolina · sc-sen-2 · SENATE +$2,291,382' in text('S3'),sum(w('S'+str(i),'building the future') for i in range(1,8)))); eq('Illinois',{'0.00'},{r['dollars'] for r in A if r['side']=='Public First Action' and 'Jackson' in r['name']}); eq('the races',sorted((r['candidate'],r['for_or_against'],r['dollars_of_public_first_actions_super_pacs']) for r in RA),sorted((a[1],a[2],f'{v:.2f}') for a,v in n.items() if a[0]=='Public First Action' and v>0))
        W={x[0]:x[1:] for x in re.findall(r'\b([A-Z]{2}(?:-\d+)?) (?:Targeted|Backed)(?: Non-focus)? .{0,400}?candidates? · Leader: ([^(]+?) \( ([−+]\$[\d.,KM]+) (for|against) \) Total tracked',text('S7'))}; eq('the races on the website',50,len(W))
        for r in RA: v=W.get(r['race'].replace(' Senate','')); eq('the race '+r['race'],r['whom_the_website_shows'],f'{v[0]}, {v[1]} {v[2]}' if v else '')
        g=collections.Counter()
        for r in csv.DictReader(raw('S16').splitlines(),delimiter='\t',quoting=csv.QUOTE_NONE): g[r['group'],r['kind']]+=float(r['dollars'])
        eq('who gave',(75850000.0,4000000.0,4431600.0,24334052.67),tuple(round(g[a,b],2) for a in('Leading the Future','Public First Action') for b in('with a name','own nonprofit'))); eq('cents',(95,15),tuple(round(100*g[a,'with a name']/(g[a,'with a name']+g[a,'own nonprofit'])) for a in('Leading the Future','Public First Action')))
        eq('days of the papers',True,'June 10, 2026' in text('S8') and 'by Ryan Cooper June 10, 2026' in text('S9') and 'Colin McGlynn, an AI policy adviser at Demand Progress' in text('S9') and 'exclusive preview' in text('S9')); eq('the owner of the second website',True,'Project of Firewall Action' in text('S10') and 'Bleeding the Future' in text('S10')); eq('Anthropic',True,all('$20 million' in text(i) for i in('S13','S14')))
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(AB),'ads for and against Bores,',len(RA),'lines on the 14 races')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
