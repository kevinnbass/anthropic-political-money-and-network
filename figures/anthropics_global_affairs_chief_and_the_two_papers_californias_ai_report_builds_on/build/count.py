"""Counts the footnotes again and holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
FN,DA,Q=(rows('tables/'+n+'.tsv') for n in('the_108_footnotes','days','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
norm=lambda t:re.sub(r'[\s\u200b\u2060-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).lower()
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(14)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(26)] or any(z['source_id'] not in AD for z in Q+DA): bad('ids of the sources or quotations')
    if [r['footnote'] for r in FN]!=[str(k) for k in range(1,109)] or [int(r['pdf_page']) for r in FN]!=sorted(int(r['pdf_page']) for r in FN) or any(not r['text'] for r in FN): bad('108 footnotes in their order')
    c=[r['footnote'] for r in FN if 'Trust but Verify' in r['text']]
    if [r['footnote'] for r in FN if r['cites_trust_but_verify']=='yes']!=c or any(r['cites_trust_but_verify'] not in('yes','no') for r in FN): bad('the column on Trust but Verify')
    need(f'## The report cites the second paper in {len(c)} of its {len(FN)} footnotes\n'); need('- **Footnotes '+', '.join(c[:-1])+' and '+c[-1]+'.** Here are [all 108](')
    if len(c)!=14 or sum('22757' in r['text'] for r in FN)!=9 or sum('OpenAI' in r['text'] for r in FN)!=17 or any(re.search('cu[eé]llar',r['text'],re.I) for r in FN): bad('the counts out of the footnotes')
    M='January February March April May June July August September October November December'.split(); L=[l.split(' | ',1) for l in T.split('\n') if re.match(r'\| [A-Z][a-z]+ (\d+, )?20\d\d \|',l)]
    if len(L)!=len(DA)!=0 or len(DA)!=10: bad('the days on the page')
    for r,l in zip(DA,L):
        y,m,*d=r['day'].split('-'); w=M[int(m)-1]+(f' {int(d[0])}, ' if d else ' ')+y
        if l[0]!='| '+w: bad('a day: '+r['day'])
        if '('+AD[r['source_id']]+')' not in l[1]: bad('source of the day '+r['day'])
    if [r['what'] for r in DA]!=['Governor Newsom asks three people for a report, Cuéllar is one of them','The California Report on Frontier AI Policy, Cuéllar is one of three co-leads','analysis of SB 53 by a committee of the Assembly','Anthropic announces Cuéllar as a new member of its trust','Cuéllar steps down as president of the Carnegie Endowment','Anthropic announces that Cuéllar will join as its first Chief Global Affairs Officer','Trust but Verify, Cuéllar is one of 13 authors',"the state's report","Cuéllar's praise in The Center Square","Anthropic's principles for a law"]: bad('the words of the days')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    k={'Q26':2}.get(z['id'],1)
    if T.count(z['words'])!=k: bad(f"{z['id']} stands {T.count(z['words'])} times on the page and not {k}")
for w in ("# Anthropic's chief global affairs officer praised California's new AI report. He's an author of the two papers that it builds on, and his name isn't in it. He's in the \"et al.\"\n","On November 16, 2026 California's Government Operations Agency gave the governor [AI Safety in 2026 and Beyond](",'is a sentence in its introduction, and footnote 8 stands behind it:','**Mariano-Florentino (Tino) Cuéllar is an author of both.** He led the first one with two others, and he\'s one of the 13 authors of the second one. "Et al." means "and others".','| Governor Newsom asks three people for a report, Cuéllar is one of them ([page 6 of the report](','comes out. Cuéllar is one of three "co-leads", 23 people wrote it |',"| A committee of the Assembly writes about the bill that became California's AI law, SB 53:",'([analysis](','), page 2) |','as a new member of its trust. The trust helps the company','| He steps down as president of the Carnegie Endowment ([announced in January](','on what California should do with SB 53. He\'s one of the authors |',"| [The state's report](",') prints his praise for it |','| [Anthropic asks for the law](',"We read them all, and no other paper stands in more of them. The runner-up is California's AI law itself, in nine. (The name of OpenAI stands in 17, with many different papers and posts.)","- **His name stands on none of the report's 85 pages.**",'- **The report thanks a lead writer of both papers,**','([page 85](','he has three stars behind his name. The line with the three stars:','([PDF, page 5](','a former judge and more. Anthropic isn\'t in it. The PDF has no biographies.','- **That he had been a trustee at Anthropic since January,** while he still ran Carnegie, isn\'t in the paper.','said Tino Cuéllar, the chief global affairs officer at Anthropic\n','Neither story says that he\'s an author of what the report builds on.','- **CalMatters** ends on the report of 2025, as one more voice for the same thing:','It doesn\'t say who led that panel.','IVOs are independent organizations that would check the big AI companies.','| **Trust but Verify,** November 10 |','([PDF, page 97](',"| **The state's report,** November 16 |",'([page 40](','| **Anthropic,** December 15 |','- **"Et al." is how footnotes work.** Nobody writes out 23 names. Both papers have his name in the open on their first pages.','Twelve other people wrote it with him,',"- **The paper isn't always kind to Anthropic.**","- **The state wants something that Anthropic doesn't.** The report wants a way to shut AI models down. Anthropic had written to the governor in October that a \"kill switch\" for whole models could give a",'- **Anthropic didn\'t hide his part in the first paper.** When it hired him it wrote that he','([August 4](','Reuters had it that day, too:','One of them is at California\'s Office of Emergency Services now, two are at Coefficient Giving, a foundation, and one who advised on the paper is at OpenAI.',"- **We're not the first to see him in both papers.**","It doesn't say that he's at Anthropic.",'The page numbers here are those of the PDF. The numbers printed on the pages are one lower in the state\'s report and seven lower in Carnegie\'s paper.','**It does not show that he had a part in the state\'s report.**','Claude, which is made by Anthropic, read the papers and wrote this page. It read the 108 footnotes and both news stories to the end.'): need(w)
for w in ("**That he had a part in the state's report.** We found nothing that says so.",'**That Anthropic wrote or paid for any of the three papers.** We found nothing on that, either.','**That anybody hid something.**','**That the agency or the reporters knew it and left it out.**','**That a rule was broken.**','**What he wrote himself.** The first report had 23 people and the second paper 13.',"**That the state's report follows the second paper because of him.** It came out six days later",'**What other papers say.**'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)','',Y)
if set(re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d\d?(?:, 20\d\d)?\b',bare))!={'November 16, 2026','June 17, 2025','November 10, 2026','July 16, 2025','January 21, 2026','August 4, 2026','November 23, 2026','December 15, 2026','November 10','November 16','December 15','August 4'} or set(re.findall(r'\bSB \d+',bare))!={'SB 53'} or not set(re.findall(r'\b20\d\d\b',bare))<={'2021','2024','2025','2026','2027'}: bad('a day, a year or the bill on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a not in('CARD.png','../three_governments_and_the_people_who_went_to_anthropic') and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; N={}; m=0
        def text(i):
            if i not in C:
                p=G[i]; C[i]=[subprocess.run(['pdftotext',*o,str(p),'-'],capture_output=True,text=True).stdout for o in(['-layout'],[])] if p.suffix=='.pdf' else [html.unescape(re.sub(r'<[^>]+>',s,re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace')))) for s in('',' ')]
            return C[i]
        def inn(w,i):
            if i not in N: N[i]=[norm(t) for t in text(i)]
            return any(norm(w) in t for t in N[i])
        by=lambda n:next(z['source_id'] for z in S if n in z['address']); flat=lambda n:re.sub(r'\s+',' ',text(by(n))[1]); pages=lambda n:[re.sub(r'\s+',' ',p) for p in text(by(n))[0].split('\f')]
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {x} on the page, {y} in the paper')
        k=0
        for z in Q:
            if inn(z['words'],z['source_id']): k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        print(k,'of',len(Q),'quotations found in the papers')
        P=pages('FINAL_-AI-Safety'); g=text(by('FINAL_-AI-Safety')); PN=[norm(p) for p in P]
        for r in FN: eq('footnote '+r['footnote'],True,norm(r['footnote']+r['text'])[:60] in PN[int(r['pdf_page'])-1] and (norm(r['text']) in PN[int(r['pdf_page'])-1] or norm(r['text']) in norm(g[1]) or norm(r['text'])[-25:] in PN[int(r['pdf_page'])-1]+PN[min(int(r['pdf_page']),len(PN)-1)]))
        eq('the state cites the second paper',14,len(re.findall(r'Trust but\s+Verify',g[0]))); eq('his name in the state\'s report',0,len(re.findall(r'cu[eé]llar|florentino|\btino\b',g[1],re.I))); eq('pages',85,len([p for p in g[0].split('\f')[:-1]]))
        for w,n,p in(('central role in the conception','FINAL_-AI-Safety',85),('require the use of licensed IVOs','FINAL_-AI-Safety',40),('now at Anthropic','FrontierAI-v8',5),('phasing in rules','FrontierAI-v8',97),('incentivize the market','FrontierAI-v8',97),('In September 2024, Governor Gavin Newsom requested','June-17-2025',6),('seeks to implement','apcp-analysis',2)): eq(w,[p],[i+1 for i,x in enumerate(pages(n)) if w in x])
        for n,p,q in(('FINAL_-AI-Safety',85,84),('FINAL_-AI-Safety',40,39),('FrontierAI-v8',97,90)): eq(f'printed number of page {p}, {n}',True,str(q) in re.findall(r'\b\d+\b',(lambda x:x[:60]+' '+x[-60:])(pages(n)[p-1].strip())))
        a=pages('June-17-2025')[1]; b=a[a.index('CO-LEADS'):a.index('How to cite')]; q=a[a.index('Full Citation:')+14:a.index('“The California')]; eq('people of the first report',23,len([x for x in q.split(',') if re.search(r'[A-Z][a-zé]{2,}|Ho\b',x)])); eq('co-lead',True,'Cuéllar' in b[:b.index('LEAD WRITERS')])
        c=flat('carnegieendowment.org/research'); i=c.index('Scott Singer'); a=c[i:c.index('Published on',i)]; eq('authors of the second paper',(13,True),(len([x for x in a.split(',') if x.strip()]),'Cuéllar' in a)); i=c.index('was previously the tenth president'); j=c.index('Ian Klaus',i); eq('Anthropic in the short biography',False,'Anthropic' in c[i:j]); eq('a former judge',True,'former justice' in c[i:j]); eq('three stars',(True,True),('Cuéllar, Carnegie Endowment for International Peace***' in c,'*** Work completed at Carnegie Endowment for International Peace, now at Anthropic' in c)); eq('others who changed jobs',(1,2,1),tuple(len(re.findall('now at '+w,c)) for w in('California Office of Emergency Services','Coefficient Giving','OpenAI')))
        eq('trustee in the second paper',[],[x for x in re.findall(r'.{60}[Tt]rustee.{40}',flat('FrontierAI-v8')) if 'Anthropic' in x or 'Cuéllar' in x]); eq('the board',True,'Cuéllar as a new member of the Trust' in flat('mariano-florentino')); eq('asked by the governor in 2024',True,'Dr. Mariano-Florentino Cuéllar, President of the Carnegie Endowment for International Peace; and Dr. Jennifer Tour Chayes' in pages('June-17-2025')[5]); eq('steps down in July','its tenth president, will step down in July 2026' in flat('to-step-down'),True)
        for n in('14e7538e','newsom-touts'): x=flat(n); eq('no word on the papers, '+n,(1,False),(len(re.findall('Tino Cuéllar',x)),bool(re.search(r'co-?le(?:d|ad)|co-?author|Trust but Verify|et al',x))))
        eq('the newsletter',(1,False),(len(re.findall('Tino Cuéllar',flat('six-days'))),bool(re.search(r'Cuéllar[^.]*Anthropic|Anthropic[^.]*Cuéllar',flat('six-days')))))
        for n,d in(('FINAL_-AI-Safety','November 16, 2026'),('June-17-2025','June 17, 2025'),('apcp-analysis','Date of Hearing: July 16, 2025'),('mariano-florentino','Published Jan 21, 2026'),('news/tino-cuellar','Published Aug 4, 2026'),('carnegieendowment.org/research','Published on Nov 10, 2026'),('14e7538e','Monday, November 23'),('newsom-touts','Published November 18, 2026'),('policy-principles','Dec 15, 2026')): eq('the day, '+n,True,d in flat(n))
        eq('the letter of October',True,bool(re.search(r'Anthropic, in its \W*letter',flat('kelo.com'))))
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(FN),'footnotes,',sum(r.get('cites_trust_but_verify')=='yes' for r in FN),'cite Trust but Verify,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
