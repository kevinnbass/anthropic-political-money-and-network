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
README=['# "We must slow the pace", Dario Amodei wrote to everybody in September 2026. Two months later Anthropic\'s prospectus says that this call "does not describe our own model development or release timelines"', '| Day | What | In the words of the paper |', '| September 12, 2026 | The essay, for everybody | ["We must slow the pace at which we improve the capabilities of AI models."', '| November 18, 2026 | The prospectus, for the investors, page 241 | ["does not describe our own model development or release timelines"', '| November 18, 2026 | The prospectus, page 101, on the lawsuit | ["agreed to restrain competition by slowing the pace at which we develop and improve our respective AI models"', '| November 18, 2026 | The prospectus, page 192 | ["continuously accelerating our pace of development and further strengthening our leadership position"', '| November 30, 2026 | Part 2 of the essay | ["We therefore delayed the pretraining of our next model by at least six weeks"', '## The essay, for everybody', "On September 12, 2026 Dario Amodei, Anthropic's CEO, put [an essay", 'on his website. From it:', 'The first of two reasons:', "And what he doesn't mean:", '## The prospectus, for the investors', "A prospectus tells the people who may buy a stock what they're buying. [Anthropic's", 'is from November 18, 2026. On page 241 it comes to the call to slow down. There it\'s called "pacing the frontier":', "On page 192 it's about Claude helping to build the next Claude:", 'The next paragraph:', "So the essay and page 192 speak of the same thing, AI that helps to build the next AI. In the essay it's the first reason for slowing down. In the prospectus it's what keeps the company in front, and the risk comes behind it.", '## Every version of the prospectus', "Anthropic sent the first draft to the SEC in confidence in June 2026. [The SEC's list", 'has eleven versions up to the one that was sold from, and we looked for four passages in each of them:', '| Day | Version | "accelerating our pace of development" | "does not describe our own model development or release timelines" | "could also pose a considerable safety risk" | "a putative class action was filed against us" |', '| June 1, 2026 | draft | yes | no | no | no |', '| July 10, 2026 | draft | yes | no | no | no |', '| August 10, 2026 | draft | yes | no | no | no |', '| September 3, 2026 | draft | yes | no | no | no |', '| September 12, 2026 | "We must slow the pace", the essay | - | - | - | - |', '| September 30, 2026 | draft | yes | yes | no | yes |', '| October 9, 2026 | draft | yes | yes | no | yes |', '| October 26, 2026 | first version for the public | yes | yes | yes | yes |', '| November 2, 2026 | changed version | yes | yes | yes | yes |', '| November 10, 2026 | changed version | yes | yes | yes | yes |', '| November 17, 2026 | changed version | yes | yes | yes | yes |', '| November 18, 2026 | the prospectus | yes | yes | yes | yes |', "So the passage on the faster pace was there before the essay and stayed. The one on his call came in after the essay, in the draft of September 30, and so did the one on a lawsuit. The one on the risk right behind page 192's sentence came in on October 26. The sentence on his call read a little differently at first:", 'The other versions are from [August 10', ', [September 3', ', [September 30', ', [October 9', ', [October 26', ', [November 2', ', [November 10', 'and [November 17', '. The words changed a little. In the drafts of [June 1', 'and [July 10', 'it says:', '## The lawsuit that came in between', 'Between the fourth version and the fifth Anthropic was sued. On September 18, 2026, six days after the essay, four customers went to court against Anthropic and three other AI companies. They say that the companies agreed in public to slow down together, and that this is against the antitrust law. The second paragraph of [their complaint', 'quotes the essay:', 'The prospectus tells the investors about it on page 101:', 'And right behind the next sentence:', "So the lawsuit and the sentence on page 241 came into the prospectus with the same draft, twelve days after the complaint. It was also the first draft after the essay, so the sentence couldn't stand in an older one. A company that is being sued over a deal to slow down has a reason to write that its call isn't about its own plans. The prospectus doesn't say that this is why the sentence is there. What the companies answer, and where the case stands: [a bill to let AI companies agree to slow down", '## What Anthropic did put off', 'In [part 2 of the essay', ', November 30, 2026, he writes:', 'Smaller work inside the company went on, he adds, and it will make up for some of the delay, "but far from all". The investors were told, too. Page 55 of the prospectus:', 'And in [a letter of the founders', ', which was on the page for the stock sale:', '## What speaks for him', "- **In the essay he didn't say that Anthropic would slow down alone.** The essay is about the whole industry.", '- **Customers were suing Anthropic over an alleged deal to slow down** when the line on page 241 came in.', '- **One step of his plan Anthropic takes alone,** outside evaluators who sit in the company with access like employees:', '- **People were moved from making the models better to safety work.** [Part 2', '- **He wants a law for all of them,** and his own company would have to follow it. [Part 2', '- **The prospectus says what that could cost.** Page 73:', '- **Anthropic put off the training of its next big model,** by at least six weeks.', '- **A prospectus has to warn and to limit,** and the one of any other company does it, too.', '- **It names the risk itself,** one paragraph behind the sentence on page 192.', '- **The prospectus says how the company weighs the two.** Page 188:', 'Others have written about the sentence on page 241 before. Zvi Mowshowitz quoted it on October 28, 2026, two days after the first public version. Anthropic, he wrote, is "reassuring the investors that they didn\'t mean they would actually stop on their own" ([LessWrong', '## What is in this folder', '- **The tables:** [the days', ', [every version', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. It's about Anthropic's own CEO and its own prospectus. Please read them yourself.", "Corrected on Dec. 26, 2026: the lawsuit of September 2026 stands on page 101 of the prospectus, and this page didn't tell it. It had seven versions of the prospectus, now it has all eleven, and the card is drawn again. A sentence that page 241 says the same as the essay in a lawyer's words is out, the papers don't show that. And Zvi Mowshowitz, who quoted the sentence before us, is named.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and looks for the four passages in all eleven versions again. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', "- **That the essay and the prospectus contradict each other.** They're written for different people, and the page lays them side by side.", "- **That Anthropic isn't slowing anything down.** It put off the training of its next big model.", '- **That anybody was told something false.**', "- **Why the sentence on page 241 was written.** The prospectus doesn't say. That it came in with the same draft as the lawsuit is all that the papers show. That draft was the first one after the essay, and that would explain it, too.", '- **Who wrote page 241 or page 192.** A prospectus is written by many people, and he signed the registration behind it as the CEO.', "- **What Anthropic and the SEC wrote to each other about the drafts.** There are letters, and they aren't part of this page.", '- **That the four passages are the only ones on speed or on risk.** The prospectus has a whole chapter on risks.', '- **How fast Anthropic is.** "Accelerating" is the company\'s own word, and the page doesn\'t measure it.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Dario Amodei', '-', '503591332989'), ('S1', 'Dario Amodei', '-', '79e75fb788a5'), ('S1', 'Dario Amodei', '-', '2cf57fe78ce2'), ('S1', 'Dario Amodei', '-', '0816841ea2cd'), ('S9', 'Anthropic', '241', 'c1c453e00f99'), ('S9', 'Anthropic', '241', 'c84a8db974d9'), ('S9', 'Anthropic', '241', 'd60a2a23aa67'), ('S9', 'Anthropic', '192', '941e0315a5cf'), ('S9', 'Anthropic', '192', 'a3f453573ec9'), ('S3', 'Anthropic', '-', 'e4b2f93a4cc6'), ('S2', 'Dario Amodei', '-', '54ae364b546c'), ('S9', 'Anthropic', '55', '805ddc28b1a2'), ('S10', "Anthropic's seven founders", '-', 'bbbf65dcdeb2'), ('S2', 'Dario Amodei', '-', 'e18d8d307ca3'), ('S1', 'Dario Amodei', '-', '841a2bd85449'), ('S2', 'Dario Amodei', '-', '2ecccbb24517'), ('S9', 'Anthropic', '188', 'ea121a1370a7'), ('S9', 'Anthropic', '73', '8b3dbbd65956'), ('S11', 'The four customers, quoting Dario Amodei', '2', '2c74cd71afef'), ('S9', 'Anthropic', '101', 'd0938cee3d7c'), ('S9', 'Anthropic', '101', 'a14e195eb059'), ('S12', 'Zvi Mowshowitz', '-', '35aeeda5a056'), ('S13', 'Anthropic', '-', '36793a5224e9')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'seven_versions.tsv': [('June 1, 2026', 'draft', 'yes', 'no', 'no', 'no'), ('July 10, 2026', 'draft', 'yes', 'no', 'no', 'no'), ('August 10, 2026', 'draft', 'yes', 'no', 'no', 'no'), ('September 3, 2026', 'draft', 'yes', 'no', 'no', 'no'), ('September 12, 2026', '"We must slow the pace", the essay', '-', '-', '-', '-'), ('September 30, 2026', 'draft', 'yes', 'yes', 'no', 'yes'), ('October 9, 2026', 'draft', 'yes', 'yes', 'no', 'yes'), ('October 26, 2026', 'first version for the public', 'yes', 'yes', 'yes', 'yes'), ('November 2, 2026', 'changed version', 'yes', 'yes', 'yes', 'yes'), ('November 10, 2026', 'changed version', 'yes', 'yes', 'yes', 'yes'), ('November 17, 2026', 'changed version', 'yes', 'yes', 'yes', 'yes'), ('November 18, 2026', 'the prospectus', 'yes', 'yes', 'yes', 'yes')], 'the_days.tsv': [('September 12, 2026', 'The essay, for everybody', 'We must slow the pace at which we improve the capabilities of AI models.', 'S1'), ('November 18, 2026', 'The prospectus, for the investors, page 241', 'does not describe our own model development or release timelines', 'S9'), ('November 18, 2026', 'The prospectus, page 101, on the lawsuit', 'agreed to restrain competition by slowing the pace at which we develop and improve our respective AI models', 'S9'), ('November 18, 2026', 'The prospectus, page 192', 'continuously accelerating our pace of development and further strengthening our leadership position', 'S9'), ('November 30, 2026', 'Part 2 of the essay', 'We therefore delayed the pretraining of our next model by at least six weeks', 'S2')]}
SHOWN={'seven_versions.tsv': ['day', 'version'], 'the_days.tsv': ['day', 'what', 'words']}
# files with their hashes
DATA={'data/recount.py': '17f1ea9a1b014fda55aa1c93600b99ed7fa431a5d64f87d3efae85dbd97a9937'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(17)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(23)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/a_bill_to_let_ai_companies_agree_to_slow_down']: bad('address '+a)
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
