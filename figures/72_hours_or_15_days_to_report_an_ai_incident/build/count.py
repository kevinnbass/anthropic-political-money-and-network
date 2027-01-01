"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,D=(rows('tables/'+n+'.tsv') for n in('quotations','the_deadlines')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
# the sentences of the page and of its limits, in their order
README=["# New York and Illinois want to hear about a serious AI incident within 72 hours. Anthropic's own draft of a bill for Congress says 15 days, and it would end such state rules", '**A second card: six deadlines, drawn to one scale.**', "New York, Illinois and the House bill have 72 hours. California, the House draft of June 2026 and Anthropic's draft have 15 days. If lives are at risk, it's 24 hours in all six. [That card in words", ' · [the six deadlines as a table, with the words of each paper', ' · [what this page does not show', 'Anthropic makes the AI Claude. It says that it "', '" ([its report for 2026, PDF page 9', ") Its draft for Congress has 37 pages and was last edited on September 29, 2026. It's a draft and no bill in Congress. We have [a page on the whole draft", '## Three laws, a bill and the draft', "California has 15 days, too. And the draft's clock starts only after the company's own inquiry.", '## The sentences', '- **[New York', ',** section 1422, page 6: "', '" With danger to life: "', '- **[Illinois', ',** section 15(c), pages 12 and 13: "', '- **[California', ',** section 22757.13(c): "', '- **[H.R. 9925', ',** section 4(h)(1): "', "- **[Anthropic's draft", ',** section 7(c), page 11: "', '" With danger to life, section 7(d): "', '## What has to be reported', 'Not every bug. All five call it a "critical safety incident". In New York that is, for example, "', '" (page 3). The draft counts more cases than New York does: "', '" (page 3), also when nobody is hurt, and an AI that breaks out of its limits and into somebody else\'s computer. For such a breakout the 15 days hold "', '" (page 11)', '## What would happen to the state laws', '- **They would end on this point.** The draft, page 35: "', '". One of these functions, page 34: "', '- **The states wouldn\'t get the reports.** The draft, page 11: "', '", and only if they need it for their work. When lives are at risk, the police hear it, too. And once a year there would be a public report, page 12: "', '- **The House bill stops new state rules, too,** section 9(b): "', '" But section 4(i) says: "', '- **Both states leave a door open for one federal rule.** It has to be "', '" ([New York', ', page 7), "', '" ([Illinois', ', page 15).', '## What Anthropic has said about it', '- **June 13, 2025,** the day after New York\'s lawmakers passed their law. Jack Clark, a co-founder, on X: "', '" ([thread', ') And: "', '" We have [a page on that law', '- **September 8, 2025.** Anthropic backs California\'s bill and lists what is in it: "', '" ([its page', '- **October 18, 2026.** Anthony Cimino, who leads its work with the federal government, on the draft: "', '" And: "', '" ([the whole answer', '- **December 7, 2026.** Dario Amodei, its CEO, on the draft: "', '" In the same post Amodei says what Anthropic will support, with "', '" ([post', ', online on December 25, 2026). Preemption is when a federal law overrides the states. A floor means that a state may ask for more.', '## What speaks for Anthropic', '- **The 15 days aren\'t its invention.** California has them. And a House draft of June 2, 2026 had them, too, by the same two members who then brought in the bill, Jay Obernolte, a Republican, and Lori Trahan, a Democrat: "', '" ([page 36', '). In July their bill had 72 hours.', "- **With danger to life it's 24 hours,** as in the laws.", "- **Its draft counts more cases** than New York's law.", '- **Jack Clark gave a reason in public:** too many reports can hide the big ones.', '- **It has said that it will change the part on the states.**', '## Others have written about this', '- **Zvi Mowshowitz,** October 17, 2026, on the draft: "', '" ([newsletter', '- **PPC Land,** October 20, 2026, after a line on New York\'s 72 hours: "', '" ([article', '- **Future of Privacy Forum,** June 9, 2026, on the 15 days in the House draft: "', '" ([comparison', '- **Dan Parshall,** July 24, 2026, on the House bill: "', '" ([LessWrong', '). GAAIA is the House draft of June.', '- **The tables:** [the deadlines', ', [the six deadlines of the second card', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256. The draft itself isn\'t here, because it\'s marked "Privileged & Confidential". It has been public since October 2026.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read the laws, the bill and the draft and wrote this page. Please read page 11 of the draft yourself, the address is here.', '## Check it', 'python3 -IB build/count.py --check', 'It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources, the PDFs by their page. That needs the program `pdftotext`.', 'The second card has its own program, which reads ', ': `python3 -IB build/draw_card__v2.py OUT.png`. Its last line is `card v2: PASS, the same pixels`.']
LIMITS=['# What this page does not show', '- **That Anthropic wants to keep incidents quiet.** Nothing here says so.', '- **Which time is better.** A short one is faster. A long one can mean fewer false alarms.', '- **That one law for the whole country is wrong.** Many people want one. This page only compares the deadlines and who gets the reports.', "- **An exact comparison of 72 hours and 15 days.** The clocks start at different moments, and the five don't count exactly the same cases.", '- **That the draft will ever be a bill.** It was shared with a small number of offices in Congress. Anthropic has said that it will change parts of it.', "- **What Anthropic told New York's lawmakers about the 72 hours.** This page has only what Jack Clark wrote in public.", "- **What has been reported so far** under California's law.", '- **That nobody else has put the two times side by side.** The page names those on record here, and there may be others.', "- **That the 15 days are only in Anthropic's draft.** California's law and the House draft of June 2026 have them, too. Both have a bar on the second card.", "- **That the bars of the second card start at the same moment.** In New York the 72 hours run from the company's finding, or from the moment it knows enough to believe it. In Anthropic's draft the 15 days run only after the company's own inquiry.", '- **Every law and bill on the subject.** The second card has six.']
# the five deadlines, cell by cell
COLUMNS=['law', 'hours', 'words', 'section', 'source_id', 'shown', 'the_clock_starts', 'hours_when_lives_are_at_risk', 'who_gets_the_report', 'where_it_stands']
DEADLINES=[('New York', '72', 'within seventy-two hours', '1422, 3(a)', 'S1', '72 hours', 'when the company has determined that it happened, or knows enough to believe it', '24', 'a new office in the Department of Financial Services', 'law, from January 1, 2027'), ('Illinois', '72', 'within 72 hours', '15(c)', 'S2', '72 hours', 'when the company knows enough to believe that it happened', '24', 'the emergency agency and the attorney general', 'law, from January 1, 2027'), ('California', '360', 'within 15 days', '22757.13(c)', 'S3', '15 days', 'when the company discovers it', '24', 'the Office of Emergency Services', 'law, signed in September 2025'), ('H.R. 9925', '72', 'not later than 72 hours', '4(h)(1)', 'S4', '72 hours', 'when the company knows enough to believe that it happened', '24', 'the Commerce Department, and each state whose attorney general signs up', 'a House bill of July 2026, not passed'), ('the draft', '360', 'no later than 15 days', '7(c)', 'S5', '15 days', 'when the company has determined, after an inquiry of its own, that it happened', '24', 'the Commerce Department', 'a draft of September 2026, no bill in Congress')]
PLACES=[('S1', 'New York, 1422, 3(a)', '6'), ('S1', 'New York, 1422, 3(b)', '6'), ('S1', 'New York, 1420, 4(c)', '3'), ('S1', 'New York, 1422, 8(a)(i)', '7'), ('S2', 'Illinois, section 15(c)', '12-13'), ('S2', 'Illinois, section 17(a)(1)', '15'), ('S3', 'California, 22757.13(c)(1)', '-'), ('S4', 'H.R. 9925, section 4(h)(1)', '-'), ('S4', 'H.R. 9925, section 4(i)', '-'), ('S4', 'H.R. 9925, section 9(b)', '-'), ('S5', 'the draft, section 7(c)', '11'), ('S5', 'the draft, section 7(d)', '11'), ('S5', 'the draft, section 14(b)(1)', '35'), ('S5', 'the draft, section 14(a)(3)', '34'), ('S5', 'the draft, section 7(h)', '11'), ('S5', 'the draft, section 7(j)', '12'), ('S5', 'the draft, section 3(6)(A)', '3'), ('S5', 'the draft, section 7(c)', '11'), ('S6', 'the House draft of June 2, 2026, section 111(g)(1)', '36'), ('S7', 'Jack Clark', '-'), ('S7', 'Jack Clark', '-'), ('S8', "Anthropic's report", '9'), ('S9', 'Anthropic', '-'), ('S10', 'Anthony Cimino', '-'), ('S10', 'Anthony Cimino', '-'), ('S11', 'Dario Amodei', '-'), ('S11', 'Dario Amodei', '-'), ('S12', 'Zvi Mowshowitz', '-'), ('S13', 'Future of Privacy Forum', '-'), ('S14', 'PPC Land', '-'), ('S15', 'Dan Parshall', '-')]
HEAD={'H.R. 9925': 'H.R. 9925, a House bill', 'the draft': "Anthropic's draft"}
ROW=[('How long the company has', 'shown'), ('The clock starts', 'the_clock_starts'), ('When lives are at risk', 'hours_when_lives_are_at_risk'), ('Who gets the report', 'who_gets_the_report'), ('Where it stands', 'where_it_stands')]
def table(R):
    f=lambda r,c:('**'+r[c]+'**' if c=='shown' else r[c]+' hours' if c.startswith('hours_') else r[c])
    return '\n'.join(['| | '+' | '.join(HEAD.get(r['law'],r['law']) for r in R)+' |','|---|'+'---|'*len(R)]+['| **'+t+'** | '+' | '.join(f(r,c) for r in R)+' |' for t,c in ROW])
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
WORD={'seventy-two':72}
def hours(words):
    m=re.search(r'(seventy-two|\d+) (hours|days)',words); n=WORD.get(m[1]) or int(m[1]); return n*(24 if m[2]=='days' else 1)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(15)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(31)] or any(z['source_id'] not in AD for z in Q): bad('ids')
    if [(z['source_id'],z['who'],z['page']) for z in Q]!=PLACES: bad('who, or the page')
    if list(D[0])!=COLUMNS or [tuple(r.values()) for r in D]!=DEADLINES: bad('the deadlines')
    for r in D:
        if hours(r['words'])!=int(r['hours']) or hours(r['shown'])!=int(r['hours']): bad('the hours of '+r['law'])
        if not any(z['source_id']==r['source_id'] and r['words'] in z['words'] for z in Q): bad('no quotation for '+r['law'])
    if T.count(table(D))!=1 or len(re.findall(r'(?m)^\|.*\|$',T))!=len(ROW)+2: bad('the table on the page')
except (KeyError,ValueError,IndexError,TypeError,StopIteration) as x: bad('a cell: '+repr(x)[:90])
# the second card: its table, its words, its bars
V=rows('tables/six_deadlines.tsv'); ALT2=(O/'ALT__v2.txt').read_text(encoding='utf-8'); SIX=[('S1','3'),('S2','3'),('S6','15'),('S4','3'),('S3','15'),('S5','15')]
try:
    if [(r['source_id'],r['days']) for r in V]!=SIX: bad('the six deadlines')
    for r in V:
        h=int(r['days'])*24; i=r['source_id']
        if hours(r['words_of_the_paper'])!=h or hours(r['shown_on_the_card'].split('(')[-1])!=h or hours(r['shown_on_the_card'])!=h: bad('the days of '+r['label_on_the_card'])
        if not any(z['source_id']==i and r['words_of_the_paper'] in z['words'] for z in Q): bad('no quotation for '+r['label_on_the_card'])
        if any(int(x['hours'])!=h or x['hours_when_lives_are_at_risk']!=r['hours_when_lives_are_at_risk'] for x in D if x['source_id']==i): bad('the two tables differ on '+r['label_on_the_card'])
        if r['hours_when_lives_are_at_risk']!='24' or not re.search('(twenty-four|24) hours',r['words_when_lives_are_at_risk']): bad('lives at risk: '+r['label_on_the_card'])
        if r['label_on_the_card']+': '+r['shown_on_the_card'] not in ALT2: bad('the card in words: '+r['label_on_the_card'])
    if T.count('!['+ALT2.strip()+'](CARD__v2.png)')!=1: bad('the second card on the page')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell of the six: '+repr(x)[:90])
for z in Q:
    if z['words'] not in T: bad(z['id']+' does not stand on the page')
for z in S:
    if z['address']!='-' and '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/what_the_37_pages_of_anthropics_own_ai_bill_say', 'https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/what_anthropic_said_about_new_yorks_ai_law_before_and_after_it_was_changed']: bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        def read(i):  # one text a page; the numbers in front of the lines of two bills are left out
            p=G[i]; b=p.read_bytes()
            if b[:4]==b'%PDF':
                r=subprocess.run(['pdftotext','-raw',str(p),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
                return [norm(re.sub(r'(?m)^\d{1,2} ','',x) if i in('S1','S6') else re.sub(r'Public Act 104-0538|SB0315 Enrolled.*','',x)) for x in r]
            t=b.decode('utf-8','replace')
            if b[:1]==b'{':
                out=[]
                def walk(o):
                    if isinstance(o,dict): [out.append(v) if k=='text' and isinstance(v,str) else walk(v) for k,v in o.items()]
                    elif isinstance(o,list): [walk(v) for v in o]
                walk(json.loads(t)); return [norm(' '.join(out))]
            return [norm(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t))))]
        R={i:read(i) for i in G}; m=0
        for z in Q:
            w,pg=norm(z['words']),R[z['source_id']]; m+=1
            if z['page']=='-': where=''.join(pg)
            else: a=[int(x) for x in z['page'].split('-')]; where=''.join(pg[a[0]-1:a[-1]])
            if w not in where: bad(z['id']+' is not in the copy of '+z['source_id']+' as the table says')
            if '-' in z['page'][1:] and any(w in x for x in pg): bad(z['id']+' stands on one page')
        # when lives are at risk, in all five; the first days; the names
        for i,w in(('S1','within twenty-four hours to an authority'),('S2','within 24 hours to an authority'),('S3','within 24 hours to an authority'),('S4','Not later than 24 hours after a frontier developer discovers a critical safety incident that poses an imminent risk of death'),('S5','not later than 24 hours after the discovery'),
         ('S1','have become a law January 1, 2027'.replace('have become a law ','')),('S2','This Act takes effect January 1, 2027'),('S1','an office within the department of financial services'),('S2','"Agency" means the Illinois Emergency Management Agency'),('S5','The term "Agency" means the Department of Commerce'),('S4','"Under Secretary" means the Under Secretary of Commerce'),
         ('S4','Mr. Obernolte (for himself, Mrs. Trahan'),('S4','July 23, 2026'),('S6','June 2, 2026'),('S6','Mr. OBERNOLTE (for himself, Mrs. TRAHAN)'),('S5','Last edited 9/29/26'),('S5','circumvents, defeats, or evades a technical or administrative control'),('S9','Sep 8, 2025'),('S12','Oct 17, 2026'),('S13','June 9, 2026')):
            m+=1
            if norm(w) not in ''.join(R[i]): bad(i+' does not say: '+w)
        for r in V:
            for k in('words_of_the_paper','words_when_lives_are_at_risk'):
                m+=1; pg=R[r['source_id']]; where=''.join(pg) if r['page']=='-' else pg[int(r['page'])-1]
                if norm(r[k]) not in where: bad(r['source_id']+' does not say: '+r[k][:80])
        if len(R['S5'])-1!=37: bad('the pages of the draft')
        print(len(Q),'quotations,',m,'look-ups in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration,OSError,subprocess.SubprocessError) as x: bad('a paper: '+repr(x)[:120])
print(len(D),'deadlines,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
