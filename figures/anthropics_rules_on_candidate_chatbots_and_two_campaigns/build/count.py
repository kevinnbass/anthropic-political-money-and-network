"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
# the sentences of the page and of its limits, in their order
README=['# In 2024 Anthropic\'s rules didn\'t let a candidate build a chatbot of himself. In November 2026 a new sentence came in that "does not prohibit clearly disclosed parody". In between, two campaigns had their bots on Claude', '| Day | What | In the words of the paper |', '| February 16, 2024 | Anthropic\'s rule for the elections | ["we don\'t allow candidates to use Claude to build chatbots that can pretend to be them"', '| September 15, 2025 | A new version, the ban on campaigns is gone | ["this blanket approach also limited legitimate use of Claude"', '| April 1, 2026 | Colin Allred\'s puppy | ["in the form of Allred\'s 6-month-old puppy"', '| August 3, 2026 | The bot of Connie Chan goes up | ["The chatbot launched on Monday, Aug. 3"', '| October 1, 2026 | Scott Wiener apologizes at a debate | ["It was a terrible mistake"', '| November 12, 2026 | The new sentence is in force | ["', '## The bot of Connie Chan', "In 2026 Scott Wiener, then a state senator from San Francisco, ran for Congress against Connie Chan of the city's Board of Supervisors, both Democrats. Anthropic had backed his law on AI safety, SB 53, in [September 2025", 'On Monday, August 3, 2026 his campaign put up a website with a chatbot that spoke as Chan. By [Mission Local', '[SFist', 'called it an', '[Gazetteer SF', 'wrote on August 4 that the site', 'Then came the questions about her accent. [SFist', 'on August 7:', "Wiener's side, told by [GrowSF", ', a group that backs him:', 'And, by SFist:', 'Before he took it down he stood by the bot, SFist writes, and said', 'He took it down on Friday, August 7. At a debate on October 1 he told Chan, by [CalMatters', 'He won the seat, [Ballotpedia', 'reports.', '### The money', 'This page is about rules and not about money. But SFist writes in the same piece:', 'The super PAC is Abundant Future, and it got $3.5 million from Public First Action ([our page on that group', '), a political group that Anthropic has given money to. A spokesperson of the group told [Mission Local', 'in October:', 'By the same piece Wiener said at the debate of October 13:', 'No filing says whose money the group passed on. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on [July 21', ". It says that its money can't be used to influence elections.", '## The puppy', 'Colin Allred ran for Congress in Dallas. [The Texas Tribune', "on April 1, 2026, on a chatbot on his campaign's site that ran on Claude:", 'Julie Johnson, the member of Congress he was running against, told the paper:', 'Allred said in the same piece that the bot helped people find out how to vote.', '## The rules, one after the other', '**February 2024.** [Anthropic on the elections', '**September 2025.** [A new version', ', and the ban on campaigns is gone:', 'In [those rules', ', which counted in August 2026, too, stands:', 'And in the part on elections:', "On the archive's page the rules are folded shut, a click on each heading opens them. We took the text out of the file of that page.", '**November 12, 2026.** [The next version', 'has it like this, on page 7:', 'And on page 8, in the part on elections, it forbids to', "So a label alone isn't enough. A bot that plays another candidate has to be a parody that everybody can see is one.", "[Today's rules", ', in force since December 8, have all three sentences. The word "parody" in the four papers:', '| Paper | "parody" |', '| [The rules since September 15, 2025', '| [The post of October 8, 2026', '| [The rules since November 12, 2026', '| [The rules since December 8, 2026', "Anthropic's [post on the new rules", 'of October 8 says:', "It doesn't mention the sentence on parody. Fooling voters is still banned.", '## Who has written about it', '[The Fogline', ", a newsletter from San Francisco, had the bot and the rule of 2024 on August 25, 2026. It also tells of a chatbot of the candidate Dean Phillips in January 2024, for which OpenAI threw out the company behind it. The new sentence and the puppy came later or aren't in it. [PPC Land", ', a trade paper on advertising, has the new sentence on parody and writes that "', '". It doesn\'t have the bot. We found no piece that has both.', '## What speaks for them', "- **It was labeled as a parody,** Wiener's side says, and he took it down on the fifth day and apologized.", "- **Chan's campaign had asked the bot about her accent.** That's how the answers came out.", '- **Anthropic dropped the old ban openly** and said why.', '- **A labeled parody was probably fine before November, too,** because the old sentence is about misleading people.', '- **Nothing shows that the new sentence has to do with the bot.**', '- **His law is about the largest AI companies and about catastrophes,** not about bots in campaigns.', '## What is in this folder', '- **The tables:** [the days', ', [the word parody', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. The rules are the ones for Claude itself. Please read them yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and counts the word "parody" in the four papers of Anthropic again. Its last line is `recount: PASS`. It needs pdftotext.']
LIMITS=['# What this page does not show', "- **That the bot broke Anthropic's rules.** The ban on campaigns had been gone for almost a year.", '- **That the rule was changed because of the bot,** or for Scott Wiener.', '- **That Anthropic knew of the bot** or had a word on it. We found none.', '- **What the bot answered, word for word.** The site is gone, and the papers give different parts.', '- **That Wiener wanted the answers about the accent.**', "- **Who paid for whose campaign.** SFist has a sentence on it and Mission Local has the group's answer, both stand on the page. We didn't check more of it here.", '- **That the puppy bot ran on Claude until the election.** The paper on it is from April 1, 2026.', '- **All versions of the rules.** We read the ones named here. There were others in between.', '- **That nobody has put the two next to each other.** We only found no piece that does.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S8', 'Anthropic', '-', '1a8ed616eab9'), ('S9', 'Mission Local', '-', 'e123189d5b25'), ('S9', 'Mission Local', '-', '80637abe60c8'), ('S10', 'SFist', '-', '66af1b1f2dd0'), ('S12', 'Gazetteer SF', '-', 'c1fccc3c0b66'), ('S11', 'SFist', '-', 'ca25283f3c42'), ('S13', 'GrowSF', '-', 'bbcb5ddd7476'), ('S11', 'SFist', '-', '0058af53d5ca'), ('S14', 'Scott Wiener', '-', 'a70be489d94d'), ('S14', 'Scott Wiener', '-', '74ecc69ad717'), ('S16', 'The Texas Tribune', '-', 'c3739f1f46de'), ('S1', 'Anthropic', '-', '92abddce5dee'), ('S1', 'Anthropic', '-', 'fbe59bacbc5e'), ('S6', 'Anthropic', '-', '4727557cba30'), ('S6', 'Anthropic', '-', '007d13f2f798'), ('S3', 'Anthropic', '-', '98266113bbb3'), ('S4', 'Anthropic', '7', 'cd0958325b02'), ('S4', 'Anthropic', '7', '029595537fec'), ('S3', 'Anthropic', '-', 'a5f93cb58d8e'), ('S4', 'Anthropic', '8', '17bbe40a3b3c'), ('S18', 'PPC Land', '-', '5489107c4977'), ('S16', 'Julie Johnson', '-', '49a6de49e23c'), ('S11', 'SFist', '-', '73a439ac495c'), ('S11', 'SFist', '-', 'd168bfb23e91'), ('S19', 'Scott Wiener', '-', '6f5367235b53'), ('S19', 'Public First Action', '-', 'a1c2a8404382'), ('S7', 'Anthropic', '-', '31e37e574b6b')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_days.tsv': [('February 16, 2024', "Anthropic's rule for the elections", "we don't allow candidates to use Claude to build chatbots that can pretend to be them", 'S1'), ('September 15, 2025', 'A new version, the ban on campaigns is gone', 'this blanket approach also limited legitimate use of Claude', 'S6'), ('April 1, 2026', "Colin Allred's puppy", "in the form of Allred's 6-month-old puppy", 'S16'), ('August 3, 2026', 'The bot of Connie Chan goes up', 'The chatbot launched on Monday, Aug. 3', 'S9'), ('October 1, 2026', 'Scott Wiener apologizes at a debate', 'It was a terrible mistake', 'S14'), ('November 12, 2026', 'The new sentence is in force', 'This does not prohibit clearly disclosed parody, satire, or fiction.', 'S5')], 'the_words.tsv': [('The rules since September 15, 2025', '0', 'S2'), ('The post of October 8, 2026', '0', 'S7'), ('The rules since November 12, 2026', '1', 'S4'), ('The rules since December 8, 2026', '1', 'S5')]}
SHOWN={'the_days.tsv': ['day', 'what', 'words'], 'the_words.tsv': ['paper', 'parody']}
# files with their hashes
DATA={'data/recount.py': 'fcfc7b1691b8e4c0039e75e29a2982d3931ebe31f2ef9021fe82d33aa4694f25'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(20)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(27)] or any(z['source_id'] not in AD for z in Q): bad('ids')
    if [(z['source_id'],z['who'],z['page'],hashlib.sha256(z['words'].encode()).hexdigest()[:12]) for z in Q]!=PLACES: bad('who, the page, or the words of a quotation')
    for n,W in TABLES.items():
        G=rows('tables/'+n)
        if [tuple(r.values()) for r in G]!=W: bad('tables/'+n)
        for r in G:
            for c in SHOWN[n]:
                if norm(r[c]) not in norm(Y): bad('tables/'+n+': not on the page: '+r[c][:60])
    if sorted(p.name for p in (O/'tables').iterdir())!=sorted(list(TABLES)+['quotations.tsv']): bad('the list of tables')
    for n,x in DATA.items():
        if hashlib.sha256((O/n).read_bytes()).hexdigest()!=x: bad('changed: '+n)
    pass
except (KeyError,ValueError,IndexError,TypeError,StopIteration,OSError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if z['words'] not in Y: bad(z['id']+' does not stand on the page')
for z in S:
    if z['address']!='-' and '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/public_first_action_43_million_without_names']: bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        def read(i):  # {page: text}; '-' is the whole paper
            b=G[i].read_bytes()
            if b[:4]==b'%PDF':
                r=subprocess.run(['pdftotext','-raw',str(G[i]),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
                d={str(k+1):norm(x) for k,x in enumerate(r)}; d['-']=norm(''.join(r)); return d
            t=b.decode('utf-8','replace')
            if b[:1]==b'{':
                out=[]
                def walk(o):
                    if isinstance(o,dict): [out.append(v) if k=='text' and isinstance(v,str) else walk(v) for k,v in o.items()]
                    elif isinstance(o,list): [walk(v) for v in o]
                walk(json.loads(t)); return {'-':norm(' '.join(out))}
            s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t)))); d={'-':norm(s)}
            m=[(x.start(),x[1]) for x in re.finditer(r'(\d{1,3}) Table of Contents',s)]
            if len(m)>200:  # the prospectus: a page's number stands before the page
                for k,(a,q) in enumerate(m): d[q]=d.get(q,'')+norm(s[a:m[k+1][0] if k+1<len(m) else None])
            return d
        R={i:read(i) for i in G}
        for z in Q:
            d=R[z['source_id']]; a=z['page'].split('-') if z['page']!='-' else ['-']; where=''.join(d.get(str(k),'') for k in range(int(a[0]),int(a[-1])+1)) if a[0].isdigit() else d['-']
            if norm(z['words']) not in where: bad(z['id']+' is not in the copy of '+z['source_id']+' as the table says')
        print(len(Q),'quotations looked up in',len(S),'papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,OSError,subprocess.SubprocessError) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(TABLES),'other tables,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
