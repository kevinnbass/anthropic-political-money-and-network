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
README=["# In April the White House pushed out the new head of the government's AI testing office over his ties to Anthropic, the press wrote. Now a Senate bill would let AI companies lend their own people to that agency to test AI, and keep paying them", 'The bill is [S. 5932', ", the NIST Nest of AI Expertise Act. Mike Rounds, a Republican, and Mark Warner, a Democrat, brought it in on December 11, 2026. NIST is the part of the Commerce Department that has the government's AI testing office, CAISSI, called CAISI until this year. The bill says NIST and doesn't name the office. If nobody passes it, it dies with this Congress on January 3, 2027.", '## What the bill allows', 'NIST could "', '" of a private company, a university or a nonprofit. That person, section 3(b):', '"Pre-deployment" means before the AI comes out.', "## What three older laws have, and this bill doesn't", "Congress has allowed loans like that before. In all of them the person can stay on the company's pay. These are the ones we read:", "| Year | For whom | On a rival's secrets | Longest loan |", '| [2002', '| computer experts at all agencies | "may not have access to any trade secrets" | 2 years |', '| [2016', '| the Pentagon | "shall not have access to any trade secrets" | 4 years |', '| [2019', '| the spy agencies | nothing on it | 3 years |', '| [2024', '| the spy agencies, the same law changed | "shall not have access to any trade secrets" | 5 years |', '| [2026', '| AI testers at NIST, the new bill | nothing on it | "temporary", no number |', '2002, [for computer experts', '2016, [for the Pentagon', 'In December 2019 Congress made such a law [for the spy agencies', ". It has six points for the people on loan, and trade secrets aren't one of them. Five years later Congress went back and [put it in", ', on December 23, 2024:', "The new bill has other sentences of these laws nearly word for word, on the pay and on the costs. It doesn't have this one.", '| Words in the bill | Times |', '| trade secret | 0 |', '| access | 0 |', '| covered information | 3 |', '| conflict of interest | 2 |', '| CAISSI or CAISI | 0 |', '| Anthropic | 0 |', 'What it says is that they may not use what they learn:', '"Covered information" is explained in section 2, and one kind is "', '". So the bill itself expects that they\'d see such things.', '## Mark Warner and point (7)', 'In 2024 Warner was the chairman of the Senate\'s intelligence committee, and Rounds was a member. On June 3, 2024 the committee brought in its yearly bill: "', '". Section 508 of [that bill', 'changed the same list of the same law, and it had another point (7):', 'In the law of December the free pass for the people on loan is gone, and under the number (7) stands the ban on trade secrets. The companies got a pass of their own: a company "', '", and the agencies have to look for conflicts. We found no paper that says who changed it between June and December. [The committee\'s report', 'shows both senators at work on that bill, for example "', '" on another subject.', '## How long a loan may last', '- **[2002', '- **2016:** "', '- **2019:** "', '" In 2024 Congress made it five years: "', '- **2026:** the bill only says "temporary".', '## What the bill has against abuse', '- **Conflicts of interest.** The person "', '- **A yearly report** on the web, with "', '", the post and the tasks. It "', "- **The company can't bill the government** for the pay under a federal contract.", '[The release on the bill', 'speaks of "', 'Two laws stand behind that. [Section 208', "keeps a federal employee out of matters in which his other employer has a financial interest, unless he gets a waiver in writing. Whether the test of a rival's AI is such a matter depends on the case. [Section 209", 'makes a private paycheck for government work a crime: "', '", from anybody but the government, breaks it. Congress has made exceptions, and one of them is for the loans of 2002: "', '## April 2026', '[MeriTalk', '[The Next Web', ', on July 21, 2026, writes that he "', '". The new bill is about testers and not about the head of the office. But he had left Anthropic, and the people on loan would still be paid by their company.', "These are press reports. One story, which we couldn't open, has the Commerce Department saying that he was still being taken on, by a search engine's summary.", '## A man who keeps out of all tests', 'Paul Christiano is a technical adviser at the testing office, "', '", [he writes', ". In September 2026 he joined the board of OpenAI's foundation. OpenAI said then:", "So he stays out of the tests of all companies, and not only of OpenAI's. The sentence is quoted from [our page on that office", ", because OpenAI's site doesn't let programs in.", '## Guests at NIST today', 'Companies can send people to NIST already. Its Engineering Laboratory [writes', '" And on its agreements for guests: "', '". [NIST\'s page on such posts', "So a guest on the company's pay isn't new. New is that they'd count as government employees for testing AI, before it comes out, too.", '## The two senators and people who list Anthropic as their employer', '| Senator | Together | Direct gifts | Shares of joint funds |', '| [Mike Rounds', '| $161,600 | $61,600 | $100,000 |', '| [Mark Warner', '| $96,000 | $61,000 | $35,000 |', 'Gifts to their campaigns and their own PACs since January 1, 2025, from reports that came in through December 9, 2026. They\'re from people who work at Anthropic by the reports, and not from the company. Joint funds collect for several committees, and these are the shares before costs. On Rounds: "', '## What speaks for the bill', '- **The government is short of people who know AI.** Rounds: "', '- **Universities and nonprofits could lend people, too.**', '- **It has rules on conflicts, on using what they learn, and a yearly report.**', '- **It gives nobody the power to block an AI model.** That idea is from Dario Amodei, who [wrote', 'in November 2026 that "', '- **NIST could still write its own rule on who sees what.**', '- **The tables:** [the laws', ', [the words', ', [the money', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read the bill and the laws and wrote this. Anthropic could send people under this bill. Please open section 3 yourself, it's two pages long.", '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder, looks up which of the laws has the ban, and counts the words in the bill. Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', "- **That Anthropic asked for this bill or wrote it.** We found no paper that says so. The bill doesn't name any company.", '- **That a gift has to do with the bill.** The page puts the two next to each other and no more.', "- **That companies would test their own AI.** The conflict rules speak against it. The bill doesn't say it in so many words.", "- **That somebody left the sentence out on purpose.** We only see that it isn't there.", '- **That these are all the laws of this kind.** We read these. There may be others, with or without the sentence.', '- **Who changed point (7) between June and December 2024,** or that Mark Warner was for or against the ban.', '- **That people on loan ever took a secret.** We looked for no such case.', "- **That Collin Burns did anything wrong.** He'd worked for a company, and the White House didn't want that, by the press.", '- **That Paul Christiano breaks a rule.** He keeps out of the tests, says OpenAI.', '- **What a judge would say** on sections 208 and 209 in a case like this. This page is no legal advice.', '- **Loans under the law of 2002 today.** By its own words no new one could begin five years after December 17, 2002.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'the bill of 2026', '-', '8ceddff498c3'), ('S1', 'the bill of 2026', '-', '5eb41ccf97d1'), ('S1', 'the bill of 2026', '-', 'd317b4bc67f9'), ('S1', 'the bill of 2026', '-', '3dd21592291c'), ('S1', 'the bill of 2026', '-', '165a71c1d096'), ('S1', 'the bill of 2026', '-', '1e4ba044fddf'), ('S1', 'the bill of 2026', '-', '5d18d9ce2efa'), ('S1', 'the bill of 2026', '-', 'f55d00ea0c19'), ('S2', 'Mike Rounds', '-', 'b9791941c913'), ('S2', 'the release', '-', 'c560aefa3373'), ('S3', 'the law of 2002', '-', 'ce9490846c0e'), ('S4', 'the law of 2002', '-', '66f5873d3a0b'), ('S5', 'the law of 2016', '-', '4b83c5449bc4'), ('S5', 'the law of 2016', '-', 'ed763987f3b6'), ('S6', 'the law of 2019', '-', '1cea95c7bee4'), ('S7', 'the law of 2024', '-', '5c5035c01c2f'), ('S7', 'the law of 2024', '-', 'd69985047ab6'), ('S7', 'the law of 2024', '-', 'd44ea305bf83'), ('S8', 'the bill of June 2024', '-', '938b5174404d'), ('S8', 'the bill of June 2024', '-', '24d2d5c64ac6'), ('S9', 'the report of June 2024', '-', 'ae6abb5d55cb'), ('S10', 'section 209', '-', '05913ec132bb'), ('S10', 'section 209', '-', 'c0c646562ccb'), ('S12', 'MeriTalk', '-', '697908e7367b'), ('S13', 'The Next Web', '-', '1a509879c6c9'), ('S14', 'OpenAI, September 9, 2026, quoted on our page', '-', '74c576736206'), ('S15', 'Paul Christiano', '-', 'edcdf25817c6'), ('S16', 'NIST', '-', '001f7dc5e045'), ('S17', 'NIST', '-', '3e16bfe16ec1'), ('S17', 'NIST', '-', '5f8cfdbef4c2'), ('S20', 'Dario Amodei', '-', '7d8ee1542e0d'), ('S18', 'our page', '-', '170f92827eac')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_laws.tsv': [('2002', 'computer experts at all agencies', 'S3', '"may not have access to any trade secrets"', '2 years'), ('2016', 'the Pentagon', 'S5', '"shall not have access to any trade secrets"', '4 years'), ('2019', 'the spy agencies', 'S6', 'nothing on it', '3 years'), ('2024', 'the spy agencies, the same law changed', 'S7', '"shall not have access to any trade secrets"', '5 years'), ('2026', 'AI testers at NIST, the new bill', 'S1', 'nothing on it', '"temporary", no number')], 'the_money.tsv': [('Mike Rounds', 'S18', '$161,600', '$61,600', '$100,000'), ('Mark Warner', 'S19', '$96,000', '$61,000', '$35,000')], 'words_in_the_bill.tsv': [('trade secret', '0'), ('access', '0'), ('covered information', '3'), ('conflict of interest', '2'), ('CAISSI or CAISI', '0'), ('Anthropic', '0')]}
SHOWN={'the_laws.tsv': ['year', 'for_whom', 'on_a_rivals_secrets', 'longest_loan'], 'the_money.tsv': ['senator', 'together', 'direct', 'shares_of_joint_funds'], 'words_in_the_bill.tsv': ['words', 'times']}
# files with their hashes
DATA={'data/recount.py': '9a975b9a12ecd7396d3edc70229eb67d875fd25774feb92c8c4b99f567ee1f5f'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(20)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(32)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
