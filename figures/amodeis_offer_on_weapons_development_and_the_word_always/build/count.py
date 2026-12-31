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
README=['# In February 2026 Anthropic\'s CEO offered the Pentagon the use of his AI for developing weapons. In October his company wrote that its usage policy has "always" prohibited that', '| Day | What | In the words of the paper |', '| January 29, 2026 | E-mail of Dario Amodei to the Pentagon | ["Our proposal would newly enable Anthropic\'s support to a broad range of mission activity - including combat operations, weapons development, and offensive cyber operations"', '| February 9, 2026 | E-mail of Dario Amodei to the Pentagon | ["', '| February 15, 2026 | E-mail of Dario Amodei to the Pentagon | ["', '| February 20, 2026 | E-mail of Dario Amodei to the Pentagon | ["', '| February 26, 2026 | No deal, and a public statement by him | ["', '| September 25, 2026 | The appeals court in Washington, two to one | ["came to permit the Department to use Claude to design more effective weapon systems"', '| October 8, 2026 | Anthropic explains its new Usage Policy | ["', '## His four e-mails', "Dario Amodei wrote them to Emil Michael, the Under Secretary of War for Research and Engineering. They're in [the government's record of the case", 'in San Francisco, 346 pages, filed on June 30, 2026. The page numbers are those of the file. January 29, 2026, page 9:', 'February 9, 2026, page 5:', 'February 15, 2026, page 2:', 'February 20, 2026, page 23, in a list of what his new draft makes clear:', "On February 12 the Pentagon had read his draft the other way, as if it couldn't use the AI for developing weapons. So the e-mail of February 15 is an answer to that.", 'On January 29 he also wrote that the terms focus on "', '". Those are mass surveillance of Americans and weapons without a human who can stop them. No deal came of it. On February 26, page 29:', '## The research he offered', 'On the same day he explained in public why he said no. In [that statement', 'And then:', 'The offer was already in his e-mail of February 3, page 7: "', '" The next day, February 27, [Anthropic wrote', 'that it had made clear "', '" So it was no secret that Anthropic would go far for the Pentagon. The word "weapons development" isn\'t in either statement.', '## The sentence of October 8', 'Anthropic updated its Usage Policy and [explained the changes', 'Counted in the whole post:', '| Word | Times in the post |', '| weapon | 6 |', '| Pentagon | 0 |', '| military | 0 |', '| contract | 0 |', '| exception | 0 |', '| government | 1 |', 'The post links to [the policy itself', ', and there it says in another place:', '## What Anthropic told the courts', 'One of its founders, Jared Kaplan, [in a declaration', 'of June 10, 2026, paragraph 28:', 'So the ban in the policy for everybody and the offer to one customer can both be true.', 'Its head of public sector, Thiyagu Ramasamy, wrote [on the same day', ', paragraph 26, what the terms for the government had allowed until then. The first ones, from June 2024, were "', '". And then came', "Developing weapons isn't on that list.", 'The appeals court in Washington read it differently. In [its opinion', 'of September 25, 2026, page 9, two judges against one:', 'For that it cites papers of Anthropic, among them a declaration of Kaplan\'s. The one quoted here says "', '", and that\'s less than a permission. Anthropic [has asked for a rehearing', ', and a ruling on that isn\'t on record here.', '## The page for governments', 'Anthropic has [a page on exceptions', 'to its Usage Policy, dated March 16, 2026, opened again on December 25:', 'The four sentences stand in [the copy of June 2024', ", too. So the page says that a government can get its own terms, and that the ban on designing weapons stays. It's only for models at a lower safety level.", '## Who has written about the e-mails', 'The press had them in July 2026. We read five pieces and looked for two phrases from them:', '| Who | "weapons development" | "combat operations" | "Amodei" |', '| [Gizmodo', '| 0 | 0 | 12 |', '| [The Next Web', '| 0 | 0 | 9 |', '| [Gigazine', '| 0 | 0 | 3 |', '| [AI Weekly', '| 0 | 0 | 4 |', '| [Runtime Wire', '| 0 | 0 | 6 |', '## What speaks for him', '- **It was an offer,** for one customer, and nothing here says that it ever took effect.', '- **A human was to supervise it.**', "- **The sentence of October may be right as it stands.** It's about the Usage Policy, and the policy says that a government can get its own terms.", '- **Anthropic told the court itself** that it was ready to go that far, and that regular users have never been allowed to.', '- **It helps the military of its own country,** and he said so in public many times.', '- **He said no to two things** and lost the Pentagon over it.', '## What is in this folder', '- **The tables:** [the days', ', [the four e-mails', ', [the words counted', ', [the press', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read these papers and wrote this. It's about Anthropic's CEO. Please read the e-mails yourself.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, finds the four sentences on their pages of the record again, with the day of each e-mail, and counts the words in the post and in the press. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That Claude designed or developed a weapon.** No paper here says so.', '- **That the Pentagon ever got this permission.** The appeals court writes that Anthropic "came to permit" it. Anthropic\'s own papers say that it was prepared to.', '- **That the sentence of October 8 is false,** or that anybody lied or hid something.', '- **That a rule was broken.**', "- **What stands in Anthropic's contracts.** We only have what the papers of the court say about them.", '- **What Anthropic offered to other governments or companies.**', '- **What Amodei thinks about it today.** A word of his on the sentence of October isn\'t on record here.', '- **That nobody has written about the offer.** This page rests on five pieces about the e-mails, and the large newspapers aren\'t among them.', '- **Whether the court has ruled on the rehearing.** That isn\'t on record here.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Dario Amodei', '9', '39b50b829a95'), ('S1', 'Dario Amodei', '5', '05b0de616380'), ('S1', 'Dario Amodei', '5', '3d7762a8bece'), ('S1', 'Dario Amodei', '2', '6c65a4984d6b'), ('S1', 'Dario Amodei', '2', 'c9df66a388c8'), ('S1', 'Dario Amodei', '23', '4022b70e2404'), ('S1', 'Dario Amodei', '9', '89b0a86d8d22'), ('S1', 'Dario Amodei', '29', '140ea526f798'), ('S1', 'Dario Amodei', '7', '63f29250a496'), ('S9', 'Dario Amodei', '-', 'bae0c399781c'), ('S9', 'Dario Amodei', '-', 'bd2810e1a723'), ('S9', 'Dario Amodei', '-', '3f4b15530bef'), ('S10', 'Anthropic', '-', 'a540d8fe017b'), ('S2', 'Anthropic', '-', '1efdc1e392ce'), ('S2', 'Anthropic', '-', 'cfd328f5355a'), ('S2', 'Anthropic', '-', '8093e3490cb5'), ('S8', 'Anthropic', '-', '7bf7d3ac3b60'), ('S11', 'Jared Kaplan', '8', '228d03e1a371'), ('S11', 'Jared Kaplan', '8', '2036789c87b2'), ('S12', 'Thiyagu Ramasamy', '9', 'dc168727ae1a'), ('S12', 'Thiyagu Ramasamy', '9', '971561ee24cb'), ('S13', 'D.C. Circuit', '9', '310c715ae9ba'), ('S13', 'D.C. Circuit', '9', 'fd45966d926c'), ('S15', 'Anthropic, help page', '-', '2ff2225e08a6'), ('S15', 'Anthropic, help page', '-', '262eb950ae3c'), ('S15', 'Anthropic, help page', '-', '56bad616b15f'), ('S15', 'Anthropic, help page', '-', '7e0a9583aedb')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_days.tsv': [('January 29, 2026', 'E-mail of Dario Amodei to the Pentagon', "Our proposal would newly enable Anthropic's support to a broad range of mission activity - including combat operations, weapons development, and offensive cyber operations", 'S1'), ('February 9, 2026', 'E-mail of Dario Amodei to the Pentagon', 'We would enable support for weapons development, offensive cyber operations, and many other applications.', 'S1'), ('February 15, 2026', 'E-mail of Dario Amodei to the Pentagon', 'Second, our proposal would authorize weapons development.', 'S1'), ('February 20, 2026', 'E-mail of Dario Amodei to the Pentagon', 'We are not trying to prohibit the use of our model for weapons development.', 'S1'), ('February 26, 2026', 'No deal, and a public statement by him', 'We have offered to work directly with the Department of War on R&D to improve the reliability of these systems, but they have not accepted this offer.', 'S9'), ('September 25, 2026', 'The appeals court in Washington, two to one', 'came to permit the Department to use Claude to design more effective weapon systems', 'S13'), ('October 8, 2026', 'Anthropic explains its new Usage Policy', 'Our Usage Policy has always prohibited using Claude to develop weapons.', 'S2')], 'the_four_emails.tsv': [('January 29, 2026', '9', "Our proposal would newly enable Anthropic's support to a broad range of mission activity - including combat operations, weapons development, and offensive cyber operations - that was previously not supported by our usage policy."), ('February 9, 2026', '5', 'We would enable support for weapons development, offensive cyber operations, and many other applications.'), ('February 15, 2026', '2', 'Second, our proposal would authorize weapons development.'), ('February 20, 2026', '23', 'We are not trying to prohibit the use of our model for weapons development.')], 'the_press.tsv': [('Gizmodo', 'S3', '0', '0', '12'), ('The Next Web', 'S4', '0', '0', '9'), ('Gigazine', 'S5', '0', '0', '3'), ('AI Weekly', 'S6', '0', '0', '4'), ('Runtime Wire', 'S7', '0', '0', '6')], 'the_words.tsv': [('weapon', '6'), ('Pentagon', '0'), ('military', '0'), ('contract', '0'), ('exception', '0'), ('government', '1')]}
SHOWN={'the_days.tsv': ['day', 'what', 'words'], 'the_four_emails.tsv': ['day', 'page_of_the_file', 'words'], 'the_press.tsv': ['who', 'weapons_development', 'combat_operations', 'amodei'], 'the_words.tsv': ['word', 'times_in_the_post']}
# files with their hashes
DATA={'data/recount.py': 'a2cc484f60b608e79a7e7fc8dfea16f0f0c17d89ffe0764f5dafd17a3abe6c2b'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(16)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(27)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
