"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import datetime,hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
DA,Q,RE,TW,CR=(rows('tables/'+n+'.tsv') for n in('the_days','quotations','the_reports','the_twelve_bills','the_record')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\ufb01':'fi','\ufb02':'fl','\ufb00':'ff'}); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower()
at=lambda w:next(i for i,a in AD.items() if w in a)
# the sentences of the page and of its limits, in their order
README=["# Dario Amodei urged Congress to pass three bills by name, all on chips. The bill that makes sellers of DNA check their orders wasn't one of them. In June 2026 he had signed a letter for such a law", "Two of the things that Anthropic's CEO wants from Congress, side by side: tighter rules for the export of chips, and a check on who orders DNA and what for. He has asked for both. This page shows what he asked for by name, what Anthropic's lobbying reports name, and what Congress did.", '## The days', '| Day | What happened | Source |', "**What came next:** By December 21, 2026 S. 3741 hadn't had a vote since the committee. [The government's status file", ', last changed on December 1, 2026, shows none, and the index of the Congressional Record from December 1 to 21, [sixteen issues', ", doesn't list the bill at all. The chip bill is in two of them. A bill of the 119th Congress that isn't passed by January 3, 2027 ends with that Congress.", '## What he said about DNA', 'In [January 2026', 'he wrote about people who might use AI to destroy: "', 'One gap that he names is that companies sell DNA on order, and that "', '". He wrote: "', '". He also wrote: "', 'In [June', 'he signed a letter: "', '". And: "', '" The letter doesn\'t name a bill.', '## The bill', '[S. 3741', ', the Biosecurity Modernization and Innovation Act, is by Tom Cotton (R) and Amy Klobuchar (D), senators in the 119th Congress. Five Republicans and five Democrats were on it: Cotton, Budd, McCormick, Banks and Young, and Klobuchar, Coons, Hickenlooper, Hassan and Slotkin. A bill of the same name was in the House, [H.R. 10197', ', with two of each.', 'The sellers would have to do two things above all:', 'A "covered sequence" is one that could be dangerous. The Secretary of Commerce keeps the list.', "**Anthropic was for it.** The [release of the bill's sponsors", 'lists as supporters, among others, "', '". That was on the day of the committee\'s vote.', '## What he asked for by name', 'On [November 30', 'he published [an essay on AI laws', '. One sentence in it asks Congress to pass bills: "', 'His reason stands right before it: "', '" In January he called keeping chips and chip machines from China\'s rulers "', 'The words "DNA", "synthesis" and "screening" aren\'t in the November essay. The danger itself is in it: he writes about AI that could help to build a biological weapon, and he wants AI models to be tested for that.', '## What Congress did', '[S. 6088', 'was introduced on December 20 and through both houses on December 21. It has a version of each of the three bills:', '| His bill | In S. 6088 |', '| AI OVERWATCH | Section 2, license requirement for exports of the best chips to countries of concern |', '| MATCH | Section 3, controls on the machines that make chips, together with allies |', '| Chip Security | Section 4, chip security |', 'It took two days as a bill of its own. Parts of it had been in other bills since 2025. Neither "DNA" nor "nucleic" stands in it.', '## What the lobbying reports name', 'There are 68 quarterly reports for Anthropic from 2023 to September 2026, its own and those of the firms it pays. We searched each one for chips and export controls, and for DNA, genes and biology.', '| Quarter | Reports | With chips or export controls | With DNA, genes or biology |', "The DNA bill was introduced on January 29, 2026, so it couldn't be in a report before that. No report before 2025 has any of these words.", "The one report with biology in it is [Anthropic's own", 'for July to September 2026, and what it names there is the bill: "', "**In the quarter of the letter,** April to June 2026, Anthropic's own report has twelve bills by number:", '| Bill | Name in the report |', '## The other side', '- **He did ask for it.** The letter of June is a public call on Congress, with his name in the third place.', '- **A report names bills, not talks.** It also has general lines such as "Artificial Intelligence Legislation, Regulations, and Standards". Somebody may have talked about DNA checks under one of them.', '- **In California Anthropic backed such a law.** AB 1864 "', '", its author wrote on [June 4, 2026', '. It was signed on [September 30, 2026', "- **The White House didn't wait for Congress.** By [its policy of November 5", 'whoever gets federal money has to buy from checked suppliers: "', '". That\'s July 13, 2027. No federal law makes every seller check every order.', '- **Many sellers check their orders already,** without a law. The letter says so.', "- **Others don't name it more often.** OpenAI's lobbying reports have neither the DNA bill nor chips.", '## Our other pages on this', "- [The trade group's letter and Amodei on the three chip bills", '- [The three chip bills in the text of the defense bill', "- [Chip bills in seven companies' lobbying reports", '- **The tables:** [the days', ', [all 68 reports', ', [the Congressional Record', ', [the twelve bills', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read the papers and wrote this page. Dario Amodei is Anthropic's CEO. Please read the papers yourself, every address is here.", '## Check it', 'python3 -IB build/count.py --check', 'It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` counts the 68 reports again and looks up every quotation and every day in your own copies of the sources (it needs `pdftotext`).']
LIMITS=['# What this page does not show', '- **That Amodei or Anthropic was against the DNA bill.** They were for it.', '- **That he never asked Congress for DNA checks.** He did, in June. The three bills are the ones that he named in November.', "- **Why the bill isn't in his November essay.** He doesn't say. If there is a later word of his or of Anthropic's for this bill by name, it isn't on record here.", "- **What Anthropic's lobbyists talked about.** The reports name bills and subjects, nobody writes down the talks.", "- **That the chip bill took the DNA bill's place,** or that anybody blocked it.", '- **That the DNA bill would work.** We say nothing about that.', '- **That biology worries him most of all.** The sentence stands in the part of the essay on people who might use AI to destroy. He has other worries in other parts.', '- **That S. 3741 was lost in December 2026.** It could pass until January 3, 2027.', "- **OpenAI's reports, to repeat it.** We looked through them, and they aren't among the files that the program reads.", "- **An amended report.** There is one, Anthropic's own for April to June 2025. It isn't counted, the original is."]
DAYS=[('January 2026', "Amodei's essay on the dangers of AI: he's for a law that makes the sellers of DNA check their orders"), ('January 29, 2026', 'A bill for that is introduced in the Senate, S. 3741'), ('June 4, 2026', 'Amodei, Sam Altman of OpenAI and Demis Hassabis of Google DeepMind sign a letter to lawmakers for such a law'), ('July 20, 2026', "Anthropic files its own lobbying report for April to June. It names twelve bills by number, and S. 3741 isn't one of them"), ('October 20, 2026', 'Anthropic files its report for July to September. S. 3741 is on it for the first time'), ('November 5, 2026', 'The White House makes the check a condition for federal money'), ('November 18, 2026', 'The Senate Commerce Committee passes S. 3741'), ('November 20, 2026', "S. 3741 is on the Senate's calendar, ready for a vote"), ('November 30, 2026', "Amodei's essay on AI laws: he urges Congress to pass three bills by name, all on chips"), ('December 20, 2026', 'A chip bill is introduced in the Senate and passes it on the same day, S. 6088'), ('December 21, 2026', 'The House passes S. 6088, 331 to 0')]
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
M=['January to March','April to June','July to September','October to December']; Z=['2025 Q1','2025 Q2','2025 Q3','2025 Q4','2026 Q1','2026 Q2','2026 Q3']
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(17)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(15)] or any(z['source_id'] not in AD for z in Q+DA): bad('ids')
    if [(r['day'],r['what_happened']) for r in DA]!=DAYS: bad('the days')
    for r in DA:
        if T.count(f"| {r['day']} | {r['what_happened']} | [{r['source_id']}]({AD[r['source_id']]}) |\n")!=1: bad('a day on the page: '+r['day'])
    k=[datetime.datetime.strptime(r['day'],'%B %d, %Y') for r in DA[1:]]
    if k!=sorted(k): bad('the order of the days')
    # the count of the reports, made again from the table
    if len(RE)!=68 or len({r['address'] for r in RE})!=68: bad(f'{len(RE)} reports')
    for r in RE:
        if r['chips'] not in('yes','no') or r['dna_genes_or_biology'] not in('yes','no') or (r['chips']=='yes')!=(r['the_words']!='-') or not re.fullmatch(r'20\d\d Q[1-4]',r['quarter']) or not re.fullmatch(r'https://lda\.gov/filings/public/filing/[0-9a-f-]{36}/print/',r['address']) or r['filed']<=r['quarter'][:4]: bad('a report: '+str(r)[:120])
        if r['chips']=='yes' and not re.search('(?i)chip|semiconductor|export control|diffusion rule|overwatch|match act|gain ai',r['the_words']): bad('the words of a report')
    if sorted({r['quarter'] for r in RE if r['quarter']>='2025'})!=Z: bad('the quarters')
    for q in Z:
        y=[r for r in RE if r['quarter']==q]; l=f"| {M[int(q[-1])-1]} {q[:4]} | {len(y)} | {sum(r['chips']=='yes' for r in y)} | {sum(r['dna_genes_or_biology']=='yes' for r in y)} |\n"
        if T.count(l)!=1: bad('a quarter on the page: '+q)
        if not any(r['chips']=='yes' for r in y): bad('a quarter without chips: '+q)
    if any('yes' in(r['chips'],r['dna_genes_or_biology']) for r in RE if r['quarter']<'2025'): bad('a report before 2025')
    if [(r['quarter'],r['filer'],r['address'][38:46]) for r in RE if r['dna_genes_or_biology']=='yes']!=[('2026 Q3','ANTHROPIC','d0b9f104')]: bad('the DNA bill')
    if sum(r['chips']=='yes' for r in RE)!=19: bad('reports with chips')
    if len(TW)!=12 or 'S. 3741' in [r['bill'] for r in TW]: bad('the twelve bills')
    for r in TW:
        if T.count(f"| {r['bill']} | {r['name_in_the_report']} |\n")!=1: bad('a bill on the page: '+r['bill'])
    if [r['issue'][8:] for r in CR]!=['01','02','03','04','07','08','09','10','11','14','15','16','17','18','19','21'] or any(r['s_3741']!='no' or r['hr_10197']!='no' or r['address']!=f"https://www.govinfo.gov/metadata/pkg/CREC-{r['issue']}/mods.xml" or not r['issue'].startswith('2026-12-') for r in CR) or [r['issue'] for r in CR if r['s_6088']=='yes']!=['2026-12-19','2026-12-21']: bad('the Congressional Record')
    if len(re.findall(r'(?m)^\| (?:S\.|H\.R\.) \d+ \| ',T))!=12 or len(re.findall(r'(?m)^\| (?:January|April|July|October) to [A-Z][a-z]+ 20\d\d \| ',T))!=7: bad('a row too many')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count('"'+z['words']+'"')!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
bare=re.sub(r'\]\([^)]*\)',']',Y); D='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
if set(re.findall(D+r' \d\d?(?!\d)(?:, 20\d\d)?\b',bare))!=set(['December 1', 'December 1, 2026', 'December 20', 'December 20, 2026', 'December 21', 'December 21, 2026', 'January 29, 2026', 'January 3, 2027', 'July 13, 2027', 'July 20, 2026', 'June 4, 2026', 'November 18, 2026', 'November 20, 2026', 'November 30', 'November 30, 2026', 'November 5', 'November 5, 2026', 'October 20, 2026', 'September 30, 2026']): bad('a day on the page')
for z in S:
    if '('+z['address']+')' not in Y and 'part ' not in z['what']: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
if [z['address'] for z in S if 'part ' in z['what']]!=[f'https://lda.gov/api/v1/filings/?client_name=anthropic&ordering=dt_posted&page={i}&page_size=25' for i in(1,2,3,4)]: bad('the four parts of the register')
OURS=['https://github.com/kevinnbass/members-claims-checked/tree/main/trade_groups_letter_and_amodei_on_the_three_chip_bills_dec21_2026', 'https://github.com/kevinnbass/chip-rules-record/tree/main/figures/three_chip_acts_in_the_defense_bill', 'https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL23-chip-bills-in-seven-companies-lobbying-reports']
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a not in OURS: bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; m=0
        def text(i):
            if i not in C:
                p=G[i]; b=p.read_text(encoding='utf-8',errors='replace') if p.suffix!='.pdf' else ''
                C[i]='\n'.join(subprocess.run(['pdftotext',k,str(p),'-'],capture_output=True,text=True).stdout for k in('-layout','-raw')) if p.suffix=='.pdf' else ' '.join(a['description'] or '' for r in json.loads(b)['results'] for a in r['lobbying_activities']) if 'lda_' in p.name else b if p.suffix=='.json' else html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style)\b.*?</\1>|&lt;DELETED&gt;.*?&lt;/DELETED&gt;|<DELETED>.*?</DELETED>',' ',b)))
            return C[i]
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {x} on the page, {y} in the paper')
        flat=lambda i:re.sub(r'\s+',' ',text(i))
        k=0
        for z in Q:
            if norm(z['words']) in norm(text(z['source_id'])): k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        print(k,'of',len(Q),'quotations found in the papers')
        for r in CR:
            p=have.get(r['sha256_of_the_saved_file'])
            if not p: bad('no copy of the Congressional Record of '+r['issue']); continue
            b=p.read_text(encoding='utf-8',errors='replace'); n=lambda t,k:any(f'number="{k}"' in x and f'type="{t}"' in x for x in re.findall('<bill [^>]*>',b)); eq('the Record of '+r['issue'],(r['s_3741'],r['hr_10197'],r['s_6088'],True,int(r['bills_of_this_congress_listed'])),tuple('yes' if n(*z) else 'no' for z in(('S','3741'),('HR','10197'),('S','6088')))+('CREC-'+r['issue'] in b,len({tuple(sorted(re.findall(r'(?:number|type)="\w+"',x))) for x in re.findall('<bill [^>]*>',b) if 'congress="119"' in x})))
        # the 68 reports, counted again out of the register's own files by another rule: word by word
        L=[r for i in(1,2,3,4) for r in json.loads(G[at(f'page={i}&')].read_text(encoding='utf-8'))['results']]; eq('papers in the register',(80,80),(len(L),len({r['filing_uuid'] for r in L}))); N=[r for r in L if r['filing_type'] in('Q1','Q2','Q3','Q4')]; eq('quarterly reports',68,len(N))
        for r in N:
            w=' '.join(re.findall('[a-z0-9]+',' '.join(a['description'] or '' for a in r['lobbying_activities']).lower())); t=next(x for x in RE if r['filing_uuid'] in x['address']); u=set(w.split())
            eq('a report of '+t['quarter'],(t['quarter'],t['filed'],t['filer'],t['chips'],t['dna_genes_or_biology']),(f"{r['filing_year']} {r['filing_type']}",r['dt_posted'][:10],re.sub(r'\s+',' ',r['registrant']['name']).strip(),'yes' if u&{'chip','chips','semiconductor','semiconductors','overwatch','diffusion'} or 'export control' in w or 'match act' in w or 'gain ai' in w else 'no','yes' if '3741' in u or any(x.startswith(('bio','gene','nucle','synth','pathogen','dna')) and x not in('nuclear','genesis','general','generally','generate','generated','generation','generative','biometric','biometrics') for x in u) else 'no'))
            for x in t['the_words'].split(', '):
                if x!='-': eq('a word',True,x.lower() in ' '.join(a['description'] or '' for a in r['lobbying_activities']).lower())
        g=next(r for r in N if r['filing_uuid'].startswith('812e5787')); w='\n'.join(a['description'] for a in g['lobbying_activities']); eq('the twelve',sorted(re.sub(r'\D','',x['bill']) for x in TW),sorted(set(re.findall(r'(?:H\.R|S)\.\s?(\d+)\s*-',w)))); eq('their names',True,all(x['name_in_the_report'] in w for x in TW)); eq('its day',('ANTHROPIC','2026-07-20'),(g['registrant']['name'],g['dt_posted'][:10]))
        s=G[at('119s3741.xml')].read_text(encoding='utf-8'); P=re.findall(r'<fullName>Sen\. ([^,<]+)[^<]*\[([RD])-',s); eq('the ten',(['Banks','Budd','Cotton','McCormick','Young'],['Coons','Hassan','Hickenlooper','Klobuchar','Slotkin']),tuple(sorted({a for a,b in P if b==p}) for p in 'RD')); a=sorted(set(re.findall(r'<actionDate>([\d-]+)</actionDate>',s))); eq('the days of S. 3741',('2026-01-29','2026-11-20'),(a[0],a[-1])); eq('last changed',True,re.search(r'<updateDate>2026-12-01',s) is not None and not re.search(r'<updateDate>2026-12-(?!01)',s)); eq('the calendar',True,'Placed on Senate Legislative Calendar under General Orders. Calendar No. 728.' in s)
        s=G[at('119hr10197.xml')].read_text(encoding='utf-8'); eq('the House',(2,2),tuple(len(set(re.findall(r'<fullName>(Rep\.[^<]*\['+p+r'-[^<]*)',s))) for p in 'RD'))
        s=G[at('119s6088.xml')].read_text(encoding='utf-8'); eq('S. 6088',True,all(w in s for w in('<introducedDate>2026-12-20','passed without amendment by Unanimous Consent','331 - 0 (Roll no. 382)'))); eq('its days',True,re.search(r'<actionDate>2026-12-21</actionDate>\s*(?:<actionTime>[^<]*</actionTime>\s*)?<text>[^<]*331 - 0',s) is not None)
        s=flat(at('119s6088enr')); eq('its sections',True,all(w in s for w in('SEC. 2. LICENSE REQUIREMENT FOR EXPORTS OF COVERED INTEGRATED CIRCUITS TO COUNTRIES OF CONCERN','SEC. 3. MULTILATERAL ALIGNMENT OF CONTROLS ON SEMICONDUCTOR MANUFACTURING EQUIPMENT','SEC. 4. CHIP SECURITY'))); eq('DNA in it',0,len(re.findall(r'(?i)\bDNA\b|nucleic',s)))
        s=flat(at('pace-the-frontier-part-2')); eq('words of the essay',(0,0,0,True),(len(re.findall(r'\bDNA\b',s)),len(re.findall('(?i)synthesis',s)),len(re.findall('(?i)screening',s)),'build a biological weapon' in s and 'risks related to biology' in s))
        s=flat(at('adolescence')); i=s.find('Biology is by far the area'); eq('where it stands',True,'kill millions of people' in s[i-900:i]); i=s.find('perhaps the most important single action'); eq('chips and China',True,'not be selling chips, chip-making tools, or datacenters to the CCP' in s[i-420:i])
        s=norm(text(at('thefai.org'))); eq('the signers',(True,True,True),(re.search(r'sincerely,demishassabisceo,googledeepmind.{0,90}?samaltmanceoandcofounder,openaidarioamodeiceoandcofounder,anthropic',s) is not None,'june4,2026' in s,'alreadyscreenandrecordordersvoluntarily' in s))
        j=json.loads(G[at('x.com')].read_text(encoding='utf-8'))['status']; eq('X',True,'Nov 30' in j['created_at'] and '2026' in j['created_at'] and j['author']['screen_name']=='DarioAmodei' and 'second part' in j['text'])
        s=flat(at('cotton.senate.gov')); eq('Cotton',True,'November 18, 2026' in s and 'Passes Senate Commerce Committee' in s); s=text(at('NSTM-6')); eq('the White House',(True,'2027-07-13'),('November 5, 2026' in s,str(datetime.date(2026,11,5)+datetime.timedelta(250))))
        s=flat(at('20260604')); eq('Berman',True,'AB 1864 is co-sponsored by' in s); s=flat(at('20260930')); eq('signed',True,'Wednesday, September 30, 2026' in s and 'Governor Gavin Newsom signed Assembly Bill 1864 into law' in s)
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(DA),'days,',len(RE),'reports')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
