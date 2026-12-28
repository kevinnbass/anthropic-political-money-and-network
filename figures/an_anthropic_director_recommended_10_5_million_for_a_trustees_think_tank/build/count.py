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
README=["# An Anthropic director recommended $10.5 million for a trustee's think tank.", 'On October 2, 2023 Open Philanthropy, a donor that is called Coefficient Giving today, gave RAND $10,500,000. [Its page on the gift', 'says that the money was "', '". It also says: "', "At that time Luke Muehlhauser sat on [Anthropic's board", ", and Jason Matheny was one of the first five members of [Anthropic's Long-Term Benefit Trust", '. Vox had printed the five names on July 17, 2023, and Anthropic\'s own page came on September 19. The board had chosen them: "', '" The trust, on its side, "', 'The same article of Vox says whom Muehlhauser stood for on the board: Muehlhauser "', '". It also says that the trust was to fill that seat: "', '" So the board picked the trustee, the trust was to fill the director\'s seat, and the director recommended millions for the trustee\'s think tank.', "The money wasn't Anthropic's. Dustin Moskovitz, a main funder of [Coefficient Giving", ', was [an investor in Anthropic', 'in 2021.', '## The five gifts that Muehlhauser recommended', "| Day | Dollars | The page | Recommended by | At Matheny's discretion | Muehlhauser and Anthropic's board |", '| 2023-04-06 | $5,500,000 | Emerging Technology Fellowships and Research | Luke Muehlhauser | yes | no paper for that day |', '| 2023-10-02 | $10,500,000 | Emerging Technology Initiatives | Luke Muehlhauser | yes | on the board |', '| 2024-04-05 | $2,500,000 | Emerging Technology Fellowships and Research (2024) | Luke Muehlhauser | yes | on the board |', '| 2024-07-01 | $5,000,000 | Emerging Technology Initiatives (2024) | Luke Muehlhauser | yes | after it |', '| 2025-05-31 | $2,500,000 | Emerging Technology Initiatives (2025) | Luke Muehlhauser | yes | after it |', "Together that's $26,000,000. At least $13,000,000 of it came while Muehlhauser was on Anthropic's board: the gifts of October 2, 2023 and April 5, 2024. The first paper that we have with the seat is of [April 17, 2023", ", eleven days after the first gift, and it doesn't say since when. Muehlhauser [resigned on May 28, 2024", "The days are out of [the donor's list", ', the words and the names out of its archive of award pages. For October 2023 the page names what the money was for: "', '" The donor files it under "', 'RAND got more from this donor, and other people recommended it: $16,500,000 for biosecurity in May 2023, by Andrew Snyder-Beattie, and more in 2024 and 2025. None of that is in the sums here.', "## RAND and President Biden's order on AI", 'On October 30, 2023, four weeks after the gift, President Biden signed [Executive Order 14110', '. On September 13, 2024 Senator Ted Cruz wrote to Matheny: "', '" And: "', '" The letter also names Anthropic\'s trust. The $16 million are the gifts of April and October 2023. [The letter', "doesn't say who had recommended them.", '## How it ended', 'Matheny left the trust in December 2023. The page of Anthropic as we saved it on [September 16, 2026', 'says that it was "', '" with RAND\'s work on policy. By [the version of October', 'the page names only the month, for Matheny and for the others who had left. Muehlhauser gave the reason for leaving the board: "', '" for one person to be a grantmaker at Open Philanthropy and a board member at an AI company.', '## What speaks against a big reading', '- **The board chose the trustees, not one person.** Anthropic\'s lawyer told Vox that it was "', '". No paper that we have says how Luke Muehlhauser voted, or whether Muehlhauser stepped aside.', "- **RAND got the money, not Matheny.** At somebody's discretion means that this person decides within RAND what it is spent on.", '- **The first gift came before the first paper that we have with the trustees,** April 6 against July 17, 2023, and Anthropic says that it had searched for a year. So nobody can say from these papers what stood fixed when.', '- **Muehlhauser says that the seat brought no money:** "', '" The trustees got "', '", by Vox.', '- **Everything here was public.** The donor printed the gift and the name, and Muehlhauser named the board seat in a note.', '- **RAND is big.** It took in [$467,202,380', 'in the year to September 30, 2023, $438,159,245 of it in contributions and grants.', '- **RAND says that its part in the order was small.** By the senator\'s letter its spokesperson spoke of initial recommendations for some provisions. The letter goes on with its own account of Politico: "', "- **No paper joins the gift to the order.** Four weeks lie between them, and that's all we say. President Trump [ended the order", 'on January 20, 2025.', '## The tables and the sources', '- **The tables:** [the five gifts', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '## How to check it', 'python3 -m pip install -r build/requirements.txt', 'python3 -IB build/count.py --check', 'It draws the card again and compares every pixel, and holds the page against its tables. The last line is `count: PASS`. With copies of the sources in a folder, `python3 -IB build/count.py --papers FOLDER` looks up every quotation and makes the table again with [this program', '. The photographs of the letter on the card are cut by [this one', ', which adds the marker and leaves out the lines above and below.']
LIMITS=['# What this page does not show', '- **That anything was given in return.** Not the seat for the money, and not the money for the seat.', '- **How Luke Muehlhauser voted on the trustees.** We found no paper on it.', '- **On which day the board chose the trustees, and whether Muehlhauser had the seat on that day.** Vox printed the names on July 17, 2023.', '- **That Muehlhauser chose Matheny, or that the trust filled that seat because of the money.** No paper says so.', "- **Since when Muehlhauser was on the board.** The first paper that we have is of April 17, 2023. So we don't count the gift of April 6, 2023 as one from that time.", "- **That the money paid for President Biden's order.** No paper says so.", '- **That Matheny or Muehlhauser had shares in Anthropic.** Both seats came without, by our sources.', '- **That a rule was broken.** Nothing here says so. "Conflicts of interest" is Anthropic\'s word, for the time to come.', "- **Why the reason is gone from Anthropic's page.** The whole note on the trustees was written anew by October 2026, and no reason stands there for anybody but one.", "- **An answer to the senator.** We found none. That doesn't mean that there is none.", '- **All money from this donor to RAND.** Only the five gifts that name Luke Muehlhauser are counted.', '- **On which day of December 2023 Matheny left the trust.** The bar on the card ends in the middle of the month.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Open Philanthropy', '-', 'fe86ecc9c6ea'), ('S1', 'Open Philanthropy', '-', 'f2aa70eac1fd'), ('S1', 'Open Philanthropy', '-', '169fa910d905'), ('S1', 'Open Philanthropy', '-', '02760ae0b13c'), ('S1', 'Open Philanthropy', '-', 'f0a483fb324b'), ('S1', 'Open Philanthropy', '-', 'c2e4a3866eaa'), ('S1', 'Open Philanthropy', '-', 'de6af478a336'), ('S4', 'Anthropic', '-', 'cbd524ec7904'), ('S4', 'Anthropic', '-', 'e38b58581f93'), ('S5', 'Anthropic', '-', '75685526de48'), ('S3', 'Brian Israel, Anthropic', '-', '79353c049ba0'), ('S3', 'Vox', '-', '7663c92b47b9'), ('S3', 'Vox', '-', 'dce22d082e72'), ('S3', 'Vox', '-', 'a995e7762e26'), ('S10', 'Senator Ted Cruz', '3', '24aadf72131d'), ('S10', 'Senator Ted Cruz', '3', '6a33ae477dd1'), ('S10', 'Senator Ted Cruz', '3', '524441b1e0b7'), ('S7', 'Luke Muehlhauser', '-', '7bdb74edb146'), ('S6', 'Luke Muehlhauser', '-', 'acab9bfd80b1')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_gifts.tsv': [('2023-04-06', '$5,500,000', 'Emerging Technology Fellowships and Research', 'Luke Muehlhauser', 'yes', 'no paper for that day'), ('2023-10-02', '$10,500,000', 'Emerging Technology Initiatives', 'Luke Muehlhauser', 'yes', 'on the board'), ('2024-04-05', '$2,500,000', 'Emerging Technology Fellowships and Research (2024)', 'Luke Muehlhauser', 'yes', 'on the board'), ('2024-07-01', '$5,000,000', 'Emerging Technology Initiatives (2024)', 'Luke Muehlhauser', 'yes', 'after it'), ('2025-05-31', '$2,500,000', 'Emerging Technology Initiatives (2025)', 'Luke Muehlhauser', 'yes', 'after it')]}
SHOWN={'the_gifts.tsv': ['day', 'dollars', 'title', 'recommended_by', 'to_be_spent_at_mathenys_discretion', 'muehlhauser_and_anthropic']}
# files with their hashes
DATA={'data/count_gifts.py': '3b2000545d97a3879aa3817e1f7ebad8d1e540635989743b9aa3541d40c9f5ae'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(13)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(19)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
    # ---- the numbers of the page and of the card, worked out again
    ok=lambda x,w: None if x else bad(w); sys.path.insert(0,str(O/'build')); sys.path.insert(0,str(O/'data')); import draw_card,count_gifts as c
    AL=(O/'ALT.txt').read_text(encoding='utf-8').strip(); v=lambda t:int(t.strip('$').replace(',','')); FT=draw_card.FOOT.translate(fix)
    ok(T.split('\n')[0]=='# '+"An Anthropic director recommended $10.5 million for a trustee's think tank." and T.split('\n')[2]=='!['+AL+'](CARD.png)' and AL.startswith('Three panels under the title: '+"An Anthropic director recommended $10.5 million for a trustee's think tank."+' ') and ' '.join(draw_card.HEAD)=="An Anthropic director recommended $10.5 million for a trustee's think tank.",'the title, the picture line or the words under the picture')
    ok(AL.endswith('At the foot: '+FT),'the foot of the card stands in other words under the picture')
    for n,x in {'CARD.png': '3e92d595eb3d4a919241088a59f571b19e6fc8ad10b36ebdbac779d421f5e275', 'build/crops/cruz_order.png': 'c755ce6f1cd5cf30d94e446c01f0176bb76865c3f2436047e6e94bdb66abf58e', 'build/crops/cruz_money.png': '367eec55307fdad57777b3502047c05f0a1399a37099027d462ed8ac5e271f62', 'build/crop_pdf.py': '79e40a9038d10de4295eded4864a770948f9f856b6a2f1952be2cc74297607f2', 'sources.tsv': '437280d68a10773f47249a437bbf9955866b1d2f68083cfe8c123f13e441934e', 'ALT.txt': '5a040b6d71566ea82ff93cd94a70c6d38bc6b4e20dc7e22b2094da1038bcc52a', 'build/draw_card.py': '2b2f65ed0ec2c7da7fff588735d55ae8d8eb675731a00e6a4d8ab26c76721ddf', 'build/requirements.txt': 'daa2f5551b1576335b6af9b067b957bbcc40c53e08c01447b4ebc19a0141db37'}.items(): ok(hashlib.sha256((O/n).read_bytes()).hexdigest()==x,'changed: '+n)
    G5=rows('tables/the_gifts.tsv'); draw_card.numbers()
    ok([(r['day'],r['dollars'],r['muehlhauser_and_anthropic']) for r in G5]==[('2023-04-06','$5,500,000','no paper for that day'),('2023-10-02','$10,500,000','on the board'),('2024-04-05','$2,500,000','on the board'),('2024-07-01','$5,000,000','after it'),('2025-05-31','$2,500,000','after it')] and {r['recommended_by'] for r in G5}=={'Luke Muehlhauser'} and sum(v(r['dollars']) for r in G5)==26000000 and sum(v(r['dollars']) for r in G5 if r['muehlhauser_and_anthropic']=='on the board')==13000000,'the five gifts')
    ok(all(x in T for x in ("Together that's $26,000,000. At least $13,000,000 of it came while Muehlhauser was on Anthropic's board: the gifts of October 2, 2023 and April 5, 2024.",'gave RAND $10,500,000','Vox had printed the five names on July 17, 2023','April 6 against July 17, 2023','four weeks after the gift','The $16 million are the gifts of April and October 2023.')),'a number in the text')
    # ---- the sentences of fairness
    for x in ('The money wasn\'t Anthropic\'s.','**The board chose the trustees, not one person.**','No paper that we have says how Luke Muehlhauser voted, or whether Muehlhauser stepped aside.','**RAND got the money, not Matheny.**','**The first gift came before the first paper that we have with the trustees,**','So the board picked the trustee, the trust was to fill the director\'s seat, and the director recommended millions for the trustee\'s think tank.','**Muehlhauser says that the seat brought no money:**','**Everything here was public.**','**RAND is big.**','**RAND says that its part in the order was small.**','**No paper joins the gift to the order.**','eleven days after the first gift, and it doesn\'t say since when','Matheny left the trust in December 2023.','the page names only the month, for Matheny and for the others who had left','$16,500,000 for biosecurity in May 2023, by Andrew Snyder-Beattie'): ok(x in T,'a sentence of fairness: '+x[:60])
    for x in ('That anything was given in return.','How Luke Muehlhauser voted on the trustees.','On which day the board chose the trustees, and whether Muehlhauser had the seat on that day.','That Muehlhauser chose Matheny, or that the trust filled that seat because of the money.','Since when Muehlhauser was on the board.','That the money paid for President Biden\'s order.','That Matheny or Muehlhauser had shares in Anthropic.','That a rule was broken.','Why the reason is gone from Anthropic\'s page.','An answer to the senator.','All money from this donor to RAND.','On which day of December 2023 Matheny left the trust.'): ok('**'+x+'**' in LI,'a limit: '+x)
    for x in ("The money went to RAND, and it wasn't Anthropic's.",'no paper that we have says how Luke Muehlhauser voted','The first papers that we have are of April 17, 2023 for the seat and of July 17, 2023 for the trustee.','unpaid and came without shares','initial recommendations for some provisions','We found no answer to the senator.','President Trump ended the order on January 20, 2025.'): ok(x in FT,'the foot of the card: '+x[:60])
    for z,n in zip(Q,[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1, 1, 1, 1],strict=True): ok((Y+AL).count(z['words'])==n,'a quotation stands on the page less or more often than it was set: '+z['id'])
    # ---- words that must not stand
    ow=re.sub(r'\]\(http[^)]*\)',']',Y+AL)
    for z in sorted(Q,key=lambda z:-len(z['words'])): ow=ow.replace(z['words'],' ')
    m=re.search(r'\bbought\b|\bcoordinat|\bcorrupt|\bkickback|\bquid\b|\bsecret|\billegal|\b(he|him|his|she|her|hers)\b',ow,re.I)
    if m: bad('a word that must not stand: '+m[0])
    for p in O.rglob('*'):
        if p.is_file() and p.suffix in ('.md','.tsv','.txt') and re.search(r'[\w.]+@[\w-]+\.\w{2,}|\(?\b\d{3}\)?[ -]\d{3}-\d{4}\b',p.read_text(encoding='utf-8')): bad('a telephone number or an e-mail in '+p.name)
    n=draw_card.difference(draw_card.draw()); ok(n==0,f'the card: {n} pixels differ'); print(n,'pixels of the card differ')
    if '--papers' in sys.argv:
        PP=Path(sys.argv[sys.argv.index('--papers')+1]); have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in PP.rglob('*') if p.is_file()}; X=have[next(z['sha256_of_the_saved_file'] for z in S if z['file']=='cg_grants_archive.csv')].parent
        for n,(h,L) in c.tables(X).items(): ok([tuple(map(str,r)) for r in L]==[tuple(r.values()) for r in rows('tables/'+n)] and list(rows('tables/'+n)[0])==h,'made again: '+n)
        ALL=c.rand(X); ok([(r[4],r[2],r[5]) for r in ALL if r[3]=='Biosecurity Policy']==[('2023-05-09',16500000.0,'Andrew Snyder-Beattie')],'the biosecurity gift')
        rd=lambda f:norm(html.unescape(re.sub(r'<[^>]+>',' ',(X/f).read_text(encoding='utf-8',errors='replace'))))
        for f,W in (('op_12_ideas_20230417.html',('Published: April 17, 2023','I am also a Board member at Anthropic')),('muehlhauser_20240612.html',('On May 28th, I resigned','June 12, 2024')),('vox_20230717.html',('Luke Muehlhauser','represents Series A shareholders','The initial five trustees are: Jason Matheny')),('anthropic_trust_20261227.html',('Jason Matheny (December 2023)','Sep 19, 2023')),('anthropic_trust_20260916.html',('In December 2023, Jason Matheny stepped down from the Trust to preempt any potential conflicts of interest that might arise with RAND',)),('anthropic_series_a_20210528.html',('Dustin Moskovitz','May 28, 2021')),('moskovitz_team_page.txt',('main funders',)),('rand_990_2023.xml',('467202380','438159245','2023-09-30'))):
            for x in W: ok(norm(x) in rd(f),'not in its paper: '+f+': '+x)
        pdf=lambda f:norm(subprocess.run(['pdftotext','-raw',str(X/f),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace'))
        ok('muehlhauser' not in pdf('cruz_letter.pdf') and norm('Long-Term Benefit Trust') in pdf('cruz_letter.pdf') and norm('September 13, 2024') in pdf('cruz_letter.pdf') and '14110' in pdf('eo14148.pdf'),'the letter or the order')
        ok('preempt' not in rd('anthropic_trust_20261227.html') and norm('As of October 2026, the current Trustees are') in rd('anthropic_trust_20261227.html'),'the new version of the page')
        print('the papers read and the table made again')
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
            if b[:2]==b'PK': return {'-':''}  # a zip, read by the page's own program
            if b[:4]==b'%PDF':
                r=subprocess.run(['pdftotext','-raw',str(G[i]),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
                d={str(k+1):norm(x) for k,x in enumerate(r)}; d['-']=norm(''.join(r)); return d
            t=b.decode('utf-8','replace')
            if b[:1]==b'{' and b[:5]!=b'{"y" ':
                out=[]
                def walk(o):
                    if isinstance(o,dict): [out.append(v) if k in('text','description','bio','action') and isinstance(v,str) else walk(v) for k,v in o.items()]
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
