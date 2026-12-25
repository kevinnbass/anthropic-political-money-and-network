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
README=['# In June 2024 Jack Clark, a co-founder of Anthropic, wrote about giving governments power over AI: "I guarantee we will not be able to take it back." In November 2026 Anthropic\'s CEO asked for a law that lets a government agency block AI models that don\'t meet its requirements', 'Clark wrote it on June 3, 2024, in [the newsletter Import AI', ". It was a look back at an older AI model, GPT-2, and at Clark's own part in the debate about it. [Fortune", 'calls the writer "', '## What Clark wrote about the ratchet', '## The list, next to what Anthropic asks for now', '"Nothing found" means that we found nothing like it in three papers: the article of June 2026, the CEO\'s essay of November 2026 and Anthropic\'s framework of June 2026.', '| Idea on the list | Clark, June 3, 2024 | Anthropic or its CEO, 2026 | How near |', '| A license to develop AI | "', '" (November 2026) | Near, not the same |', '| Rules that make it harder and more expensive to deploy large open models | "', '" | Nothing found | Nothing found |', '| Shutting down AI development worldwide for some time | "', '" (June 4, 2026) | Near, not the same |', '| New government offices for compliance | "', '" (June 2026) | Near, not the same |', '| The word safety as a catch-all | "', '" | Nothing found | Nothing found |', '**Why "near" isn\'t "the same":**', '- **The license.** None of the three papers asks for a license to develop AI. The CEO wants tests, a set of requirements, and a power to block a model that doesn\'t meet them. The licenses in these papers are for the people who test: "', '- **The stop.** The article wants an option to pause, agreed on by many labs and checked. The CEO wrote in November: "', "- **The office.** The framework wants a government agency with power over AI models. It doesn't say that this has to be a freshly made one. The CEO names CAISSI, which tests Anthropic's models already.", '- **The word safety.** The framework names its dangers one by one: "', '## What Anthropic asks for', '- **The CEO.** Dario Amodei, ["We Must Pace the Frontier, Part 2"', ', November 2026: "', '" It should be a law: "', '" And: "', '" The items are the five points of the essay. The power to block is in the second and the fifth.', "- **The company.** [Anthropic's Advanced AI Framework", ', June 2026: "', '- **Its draft for a law** goes another way: the government has to ask a judge. We have [a page on it', "## The article with Clark's name on it", '["When AI builds itself"', "came out two years and one day after the newsletter. The page carries the day in its data, and [the Institute's list", 'prints it: "', '- **Who wrote it:** "', '- **The doubt:** "', '- **When Anthropic would stop:** "', '- **Who has to join:** "', '- **What\'s open:** "', "This is about a pause that labs agree on. The article doesn't say that a government should get the power to block a model.", '## What speaks for Clark and for Anthropic', '- **Clark wasn\'t against all rules.** The newsletter quotes an older text: "', '" And Clark adds: "', '- **Clark left the door open:** "', '" And: "', '" Right behind it: "', '- **There\'s a "yet" in it.** On the word safety, Clark\'s worry was about rules that weren\'t backed up by numbers so far. Two years later there may be more to go on.', '- **Clark says that the danger has changed.** On September 14, 2026 the BBC had an interview with Clark. The Next Web wrote [the next day', '" Those are the paper\'s words for what Clark said.', '- **Clark still had the worry in 2026.** In [Import AI 456', 'of May 11, 2026, in brackets, on a plan of others for more government powers: "', '". So we don\'t say that Clark has dropped the view of 2024.', '- **Anthropic asks for limits.** The framework: "', '" One option in it: "', '" The CEO wants a clear process, too, as quoted above.', '## Others have written about this', '- **Zvi Mowshowitz** quoted the same list [on June 6, 2024', '" The complaint there was that Anthropic warned of too many rules.', '- **Shakeel Hashim** answered the essay in [Transformer', 'on June 12, 2024: "', '- **Neil Chilson** used the same word against Anthropic in the [Washington Examiner', 'on June 30, 2026: "', '" The article doesn\'t mention Clark\'s essay.', "We found nobody who puts the list of 2024 next to what Anthropic asks for in 2026. We didn't look everywhere.", '- **The tables:** [the list and what Anthropic asks for now', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read the newsletter, the article, the essay and the framework and wrote this page. It's about Anthropic and its people. Please read them yourself, the addresses are here.", '## Check it', 'python3 -IB build/count.py --check', 'It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. That needs the program `pdftotext`.']
LIMITS=['# What this page does not show', '- **That Clark asks for the power to block AI models.** We found nothing where Clark does.', '- **That Clark was wrong in 2024 or is wrong now.**', "- **That Clark wrote the newsletter for Anthropic.** It's Clark's own.", "- **Why anybody's view changed,** or that Clark's view of the ratchet has changed at all.", "- **That the two years made no difference.** The AI of 2026 isn't the AI of 2024.", "- **That Anthropic asks for a license to develop AI,** or for a stop of all AI work in the world. It doesn't in the papers we read.", '- **That Anthropic has never said more on open models.** We looked in three papers, not in everything it has published.', "- **That the CEO's essay is the company's official plan.** It's signed by the CEO alone.", '- **That any of this is law.** These are proposals.', '- **That the article of June 2026 stands as it did on the first day.** We have it as it stood on December 25, 2026, with an update marked 9/18/2026.', '- **Who is right.**']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Jack Clark', '-', '421f6e3cc26b'), ('S1', 'Jack Clark', '-', 'ef9810d7b24d'), ('S1', 'Jack Clark', '-', '94607ea86621'), ('S1', 'Jack Clark', '-', 'f00c5e2962ec'), ('S1', 'Jack Clark', '-', '8291d332f282'), ('S1', 'Jack Clark', '-', 'c0405d624f10'), ('S1', 'Jack Clark', '-', 'fd431fc75322'), ('S1', 'Jack Clark', '-', '87ff39a44292'), ('S1', 'Jack Clark', '-', '45066bb32644'), ('S1', 'Jack Clark', '-', '2a7f2856f23c'), ('S1', 'Jack Clark', '-', '375bee88f2fc'), ('S1', 'Jack Clark', '-', '4e906470328d'), ('S1', 'Jack Clark', '-', 'a0a25eb0c807'), ('S1', 'Jack Clark', '-', 'd00e81ee6a6a'), ('S1', 'Jack Clark', '-', '3ab101944403'), ('S1', 'Jack Clark', '-', '0d71f445ee09'), ('S1', 'Jack Clark', '-', '0d308f7f8e79'), ('S1', 'Jack Clark', '-', '89fe88669ea1'), ('S2', 'Marina Favaro and Jack Clark', '-', '5e01fa2812d0'), ('S2', 'Marina Favaro and Jack Clark', '-', 'd82af2df3832'), ('S2', 'Marina Favaro and Jack Clark', '-', '4bdced53e1ae'), ('S2', 'Marina Favaro and Jack Clark', '-', 'b17b6bb16e97'), ('S2', 'Marina Favaro and Jack Clark', '-', '363297799e63'), ('S2', 'the article', '-', '8d19dff1aa2a'), ('S3', 'Dario Amodei', '-', 'abaca4c11305'), ('S3', 'Dario Amodei', '-', '99a3ae8cc3c0'), ('S3', 'Dario Amodei', '-', 'af8c12f2485c'), ('S3', 'Dario Amodei', '-', 'e18d8d307ca3'), ('S3', 'Dario Amodei', '-', '6f4b57408eee'), ('S3', 'Dario Amodei', '-', 'f67aa9f3115a'), ('S4', 'Anthropic', '10', '50325c6f33e4'), ('S4', 'Anthropic', '10', 'f2a2f8be10fc'), ('S4', 'Anthropic', '11', 'd9d05981d6b3'), ('S4', 'Anthropic', '12', '4c587a07749f'), ('S4', 'Anthropic', '4', '1ee6d8f8423e'), ('S5', 'Fortune', '-', 'a6342570ac67'), ('S6', 'the list', '-', '00290655eb16'), ('S7', 'Zvi Mowshowitz', '-', '601eb3d4ac59'), ('S8', 'Shakeel Hashim', '-', 'dc3a647ca58b'), ('S8', 'Shakeel Hashim', '-', '3a942ba411ea'), ('S9', 'Neil Chilson', '-', 'c23aac4df194'), ('S10', 'Jack Clark', '-', 'f8ef9bab4de4'), ('S11', 'The Next Web on Jack Clark', '-', 'ac4607765620')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'his_list_and_what_anthropic_asks_for_now.tsv': [('a license to develop AI', 'needing a license to develop AI systems', 'June 3, 2024', "To implement (b), legislation could direct a qualified agency (such as CAISSI) to implement a set of capability thresholds and safety/security requirements, and block the training or deployment of models which don't meet these requirements.", 'November 2026', 'near, not the same', 'S3'), ('rules that make it harder and more expensive to deploy large open models', 'ones that seek to make it harder and more expensive for people to deploy large-scale open source AI models', 'June 3, 2024', 'nothing found', '-', 'nothing found', 'S2, S3, S4'), ('shutting down AI development worldwide for some time', 'shutting down AI development worldwide for some period of time', 'June 3, 2024', 'We believe it would be good for the world to have the option to slow or temporarily pause frontier AI development to enable societal structures and alignment research to keep up with the advance of the technology.', 'June 4, 2026', 'near, not the same', 'S2'), ('new government offices for compliance', 'the creation of net-new government or state-level bureaucracies to create compliance barriers to deployment', 'June 3, 2024', 'Empower an Agency to review the information available in system cards, risk reports, and reports from independent evaluations, discussed above, and identify cases where one of the following violations has occurred:', 'June 2026', 'near, not the same', 'S4'), ('the word safety as a catch-all', "the use of the term 'safety' as a catch-all term to enable oversight regimes which are not – yet – backed up by quantitative risks and well developed threatmodels", 'June 3, 2024', 'nothing found', '-', 'nothing found', 'S2, S3, S4')]}
SHOWN={'his_list_and_what_anthropic_asks_for_now.tsv': ['idea', 'his_words', 'date', 'what_anthropic_asks_for_now', 'how_near']}
# files with their hashes
DATA={}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(11)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(43)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/what_the_37_pages_of_anthropics_own_ai_bill_say']: bad('address '+a)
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
