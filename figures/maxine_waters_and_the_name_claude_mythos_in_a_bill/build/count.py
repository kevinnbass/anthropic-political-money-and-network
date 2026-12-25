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
README=['# Maxine Waters wanted the name of Anthropic\'s AI in a law. The lighter rules for AI tests at banks would have had to wait until somebody certified that they don\'t raise the risks from AI "similar to or more advanced than Claude Mythos"', '| Day | What | In the words of the paper |', '| April 7, 2026 | Anthropic warns what happens if AI like its own gets into the wrong hands | ["', '| May 13, 2026 | The vote on Waters\' amendment in the House committee for banks, 23 to 30 | ["similar to or more advanced than Claude Mythos"', '| June 8, 2026 | Waters writes to the heads of six banks | ["novel and existential AI risks"', '| June 9, 2026 | An AI of the same class goes on sale | ["a Mythos-class model that we\'ve made safe for general use"', '## The bill', 'H.R. 4801 wants the financial regulators to set up "AI Innovation Labs". From [the House\'s report', ', page 3:', "And if the regulator doesn't answer in time, that's a yes, page 6:", '## Her amendment', 'Maxine Waters is the top Democrat on the House committee for banks. For the vote on May 13, 2026 she offered [this amendment', ". It's one page, dated May 12, and the page is a scan without a text layer. So Claude typed it off by eye, and the scan lies [in this folder", '"Section 3" is the part of the bill with the labs.', '## The vote', '[Record Vote 280', ': not agreed to, 23 to 30. All 23 who said yes are Democrats, all 30 who said no are Republicans. One Democrat, Mr. Scott, has no mark. The names stand in [a table', 'The committee then sent the bill to the House with [33 to 19', '## What the report says about it', "The report's own summary of her amendment, page 10, doesn't have the name:", 'The reasons of the Democrats, page 22, do. They quote Anthropic:', 'And on her amendment, the same page:', 'Eight members signed it, Waters first.', '## What Anthropic wrote on April 7', "[Anthropic's page", 'on Claude Mythos Preview, five weeks and a day before the vote:', 'So the fallout is what comes if others get such an AI. The report has dots where the middle sentence stands. Behind that, on who gets it:', '## Her letter to the banks', 'On June 8, 2026 Waters [wrote to the heads', 'of JPMorgan Chase, Citigroup, Bank of America, Morgan Stanley, Wells Fargo and Goldman Sachs:', '## The sale', 'On June 9, the next day, Anthropic [put an AI of the same class on sale', 'for everybody:', "On June 12 it was off again. [Anthropic's prospectus", ', page 56:', 'By the same page of Anthropic it was back on July 1.', '## What speaks for her', '- **The bill does let banks out of rules,** and silence counts as a yes. By the report 90 groups were against it.', '- **The words are "similar to or more advanced than".** So AI from other companies counts, too. A law often names an example.', "- **The study would have been the Treasury's** and not Anthropic's.", '- **The government took Mythos seriously, too.** By her letter the Treasury Secretary and the head of the Fed had called in the bank bosses over it on April 7.', "- **Her side didn't hide the name.** It stands in the amendment and in their reasons in the report.", '- **The AI of June 9 had new safeguards.** Anthropic had said on April 7 that it needed them first.', '## What is in this folder', '- **The tables:** [the days', ', [the vote with all names', ', [every quotation', '- **The amendment:** [the scan', 'and [what we read there', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. It's about an AI with its own name in it. Please read them yourself.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources (it needs pdftotext). The second one takes the same folder and counts the vote again out of the paper, name by name. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That the name is in a law.** The amendment failed.', '- **That it was the first bill with the name of an AI in it.** Nobody has looked through all of them.', "- **That Anthropic asked for it, knew about it or gains from it.** We haven't found anything on that.", "- **That Waters or somebody who voted yes has money from Anthropic's people.** We didn't look.", '- **That the AI of June 9 is the same one as Claude Mythos Preview.** Anthropic calls it a "Mythos-class model".', "- **That Anthropic's warning was wrong.** It shows how fast it got into a vote.", "- **Why Mr. Scott has no mark.** The paper doesn't say.", "- **What a search finds everywhere.** The page with the amendment has no text layer in the committee's file. The Democrats' reasons in the report can be searched.", "- **That our reading of the scan is free of mistakes.** It's 16 lines, read by eye by two readers, both of them Claude. The scan is in this folder."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S4', 'the committee', '3', '4c0c5e53d6e8'), ('S4', 'the committee', '6', 'ca1b4199009f'), ('S1', 'Maxine Waters', '-', 'd2ca1e29d99c'), ('S1', 'Maxine Waters', '-', '1d645bc9c39f'), ('S4', 'the committee', '10', '4ae3f2678c0e'), ('S4', 'Democrats on the committee', '22', '4a688c344994'), ('S4', 'Democrats on the committee', '22', '8a5fe94d3792'), ('S4', 'Democrats on the committee', '22', '767b1fa3f52d'), ('S4', 'Democrats on the committee', '22', '4b492fcc7939'), ('S6', 'Anthropic', '-', '2900560b8eaf'), ('S6', 'Anthropic', '-', '9c54c326a2ee'), ('S6', 'Anthropic', '-', 'f5d230266dda'), ('S6', 'Anthropic', '-', '11c0762b757b'), ('S5', 'Maxine Waters', '2', 'eec4e9c7a4ac'), ('S5', 'Maxine Waters', '2', '7f58d0608b85'), ('S7', 'Anthropic', '-', 'dc0632cccc12'), ('S7', 'Anthropic', '-', '80b4173d1e30'), ('S8', 'Anthropic', '56', '0eaf0494625e')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_days.tsv': [('April 7, 2026', 'Anthropic warns what happens if AI like its own gets into the wrong hands', 'The fallout—for economies, public safety, and national security—could be severe.', 'S6'), ('May 13, 2026', "The vote on Waters' amendment in the House committee for banks, 23 to 30", 'similar to or more advanced than Claude Mythos', 'S1'), ('June 8, 2026', 'Waters writes to the heads of six banks', 'novel and existential AI risks', 'S5'), ('June 9, 2026', 'An AI of the same class goes on sale', "a Mythos-class model that we've made safe for general use", 'S7')], 'the_vote.tsv': [('Ranking Member Waters', 'Democrat', 'yes'), ('Ms. Velázquez', 'Democrat', 'yes'), ('Mr. Sherman', 'Democrat', 'yes'), ('Mr. Meeks', 'Democrat', 'yes'), ('Mr. Scott', 'Democrat', 'no mark'), ('Mr. Lynch', 'Democrat', 'yes'), ('Mr. Green (TX)', 'Democrat', 'yes'), ('Mr. Cleaver', 'Democrat', 'yes'), ('Mr. Himes', 'Democrat', 'yes'), ('Mr. Foster', 'Democrat', 'yes'), ('Mrs. Beatty', 'Democrat', 'yes'), ('Mr. Vargas', 'Democrat', 'yes'), ('Mr. Gottheimer', 'Democrat', 'yes'), ('Mr. Gonzalez', 'Democrat', 'yes'), ('Mr. Casten', 'Democrat', 'yes'), ('Ms. Pressley', 'Democrat', 'yes'), ('Ms. Tlaib', 'Democrat', 'yes'), ('Mr. Torres (NY)', 'Democrat', 'yes'), ('Ms. Garcia (TX)', 'Democrat', 'yes'), ('Ms. Williams of GA', 'Democrat', 'yes'), ('Ms. Pettersen', 'Democrat', 'yes'), ('Mr. Fields', 'Democrat', 'yes'), ('Ms. Bynum', 'Democrat', 'yes'), ('Mr. Liccardo', 'Democrat', 'yes'), ('Chairman Hill', 'Republican', 'no'), ('Mr. Lucas', 'Republican', 'no'), ('Mr. Sessions', 'Republican', 'no'), ('Mr. Huizenga', 'Republican', 'no'), ('Mrs. Wagner', 'Republican', 'no'), ('Mr. Barr', 'Republican', 'no'), ('Mr. Williams (TX)', 'Republican', 'no'), ('Mr. Emmer', 'Republican', 'no'), ('Mr. Loudermilk', 'Republican', 'no'), ('Mr. Davidson', 'Republican', 'no'), ('Mr. Rose', 'Republican', 'no'), ('Mr. Steil', 'Republican', 'no'), ('Mr. Timmons', 'Republican', 'no'), ('Mr. Stutzman', 'Republican', 'no'), ('Mr. Norman', 'Republican', 'no'), ('Mr. Meuser', 'Republican', 'no'), ('Mrs. Kim', 'Republican', 'no'), ('Mr. Donalds', 'Republican', 'no'), ('Mr. Garbarino', 'Republican', 'no'), ('Mr. Fitzgerald', 'Republican', 'no'), ('Mr. Flood', 'Republican', 'no'), ('Mr. Lawler', 'Republican', 'no'), ('Ms. De La Cruz', 'Republican', 'no'), ('Mr. Ogles', 'Republican', 'no'), ('Mr. Nunn', 'Republican', 'no'), ('Mrs. McClain', 'Republican', 'no'), ('Ms. Salazar', 'Republican', 'no'), ('Mr. Downing', 'Republican', 'no'), ('Mr. Haridopolos', 'Republican', 'no'), ('Mr. Moore (NC)', 'Republican', 'no')]}
SHOWN={'the_days.tsv': ['day', 'what', 'words'], 'the_vote.tsv': ['party', 'vote']}
# files with their hashes
DATA={'data/recount.py': 'ad14b346005086bbd295b16bbd2c7de297610b1f1d3e3bde0cd77f80b58ba4fc', 'data/the_amendment_read_by_eye.txt': 'dec9e07712e23679d466e70ad3a5d8dc5a5420c8b166fec4692e272882dfd552', 'data/the_amendment_scan.pdf': '83ac04aaae5cc3be879b0c898e216b63940219dd32e62decb3919a39ca56b546'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(9)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(18)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in []: bad('address '+a)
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
