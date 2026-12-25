"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
DA,Q,EL=(rows('tables/'+n+'.tsv') for n in('the_days','quotations','the_eleven')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-','\ufb01':'fi','\ufb02':'fl','\ufb00':'ff','\u00fa':'u','\u00f9':'u'}); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower()
# the sentences of the page and of its limits, in their order
README=["# Tech companies asked the U.S. Catholic bishops to support rules for AI. Five of the eleven people on the bishops' AI task force had visited Anthropic before they were named", 'In September 2026 the Catholic bishops of the United States set up a task force on artificial intelligence. This page has its eleven members, who of them had already visited Anthropic or talked with another AI company, and what both sides said about it.', '## The eleven', '| Who | From | Anthropic, before October 16, 2026 | Other AI companies in 2026 | Source |', 'The names were announced on [October 16, 2026', '. Eight are bishops, three are scholars who advise them ([the list', '). "Nothing found" means that one search each came up empty. It doesn\'t mean that there was no contact.', '## The days', '| Day | What happened | Source |', '## September 16', '- **The meeting.** "', '" Bishop Cantú, who leads the task force, "', '" ([Religion News Service', ") These are the reporter's words after the bishop. The report doesn't name the companies.", '- **The same day at the Capitol.** The bishops\' release says that "', '" ([release', ') Archbishop Alexander Sample of Portland, Oregon, said near the Capitol: "', '" They asked for one bill by name: "', '" ([OSV News', '- **The brakes.** Bishop Cantú said on the phone that day: "', '" ([OSV News', '- **Why the companies come to the Church.** In the same talk: "', '## The visits and the talks', '- **August.** Archbishop Etienne wrote on his own site: "', '" ([his blog', ') And on Microsoft: "', '- **The cardinal.** Chris Olah of Anthropic also had private talks with religious leaders, among them "', '" ([The New York Times', '- **The philosopher.** "', '" ([National Catholic Reporter', ') Her meetings with AI companies, "', '" ([Religion News Service', '- **The theologian.** On Olah\'s search in the summer of 2025: "', '" ([The New York Times', ') That was Charles Camosy.', '- **The brief.** In March 2026 fourteen Catholic scholars told a court that Anthropic "', '" ([National Catholic Reporter', ') when it said no to the Pentagon. Camosy: "', '" ([Catholic University', ') Later he said to one of the others who wrote it: "', '" ([OSV News', '- **The bishops and the labs.** On October 7 the National Catholic Register printed this sentence of his: "', '" ([interview', ') He gives no day for the event.', '## What speaks against a simple story', '- **They talk with the others, too.** Google and Meta were on the same trip in August. Camosy: "', '" ([interview', ') Bishop Cantú told the bishops in November about the big companies: "', '" ([The Boston Pilot', '- **The bishops back no company.** Bishop Cantú: "', '" ([AgenSIR', '- **Camosy doesn\'t agree with Anthropic on everything.** On AI models: "', '" On the meetings: "', '" He says that "', '" ([interview', '- **A critic was in the room.** Brian Boyd wrote the brief with him, for himself and not for the Future of Life Institute, where he works. He said of the people at Anthropic that they follow their conscience, and then: "', '" ([OSV News', '- **It can be read in the papers.** Anthropic had many of its religious guests sign nondisclosure agreements. "', '" ([The New York Times', '## What comes next', 'In November the bishops were reported to be "', '", in Washington and in the state capitals. Bishop Cantú: "', '" ([Archynewsy', ', after an interview by POLITICO, whose own page is closed to programs like us)', 'Anthropic has a bill of its own for rules on AI, a draft of 37 pages. We have [a page of its own', 'on it. We found no word of the bishops about that bill.', '- **The tables:** [the eleven', ', [the days', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read the pages and wrote this one. Anthropic is one of the companies here. Please read the pages yourself, every address is here.', '## Check it', 'python3 -IB build/count.py --check', 'It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation and all eleven names in your own copies of the sources (it needs `pdftotext`).']
LIMITS=['# What this page does not show', "- **Which four companies came on September 16.** Religion News Service doesn't name them, and no other page that we could open does. So we don't say that Anthropic was one of them. One bishop's column may name some of them. The site is closed to programs like us, so we haven't read it, and nothing here rests on it.", "- **That the event Camosy helped plan was the meeting of September 16.** The guests, the bishops and the time fit. No page says that it's the same one.", '- **That a visit led to a seat.** Archbishop Etienne writes that the task force came shortly after the visit. Nobody says why these eleven were picked.', '- **That anybody was paid, pushed or used.** We found nothing of the kind.', '- **That a company asked for a certain law.** The report only says "support for regulation".', "- **That the bishops back Anthropic's bill.** No page says so.", "- **Why the bishops act.** That's theirs to say. Pope Leo had called for rules on AI in his letter of May 2026, and [the release of September 16", 'gives that letter as the reason for the meeting. This page is about what the companies asked for and who met whom.', "- **What was said behind closed doors.** We only have what people told reporters. Bishop Cantú doesn't say when or where he was told to pump the brakes.", '- **All contacts.** For six of the eleven we found nothing, after one search each.', '- **That this is all new.** The New York Times wrote about the August visit and the task force on November 18, 2026. That story is closed to us, we know it from [a newsletter', 'that retells it.']
DAYS=[('Summer 2025', 'Chris Olah, a co-founder of Anthropic, looks for a Catholic to talk with about AI and consciousness, and picks Charles Camosy', '-', '-'), ('March 13, 2026', 'Fourteen Catholic scholars, Camosy among the four who wrote it, back Anthropic in court against the Pentagon', '-', '-'), ('March 2026', "About 15 Christian leaders meet at Anthropic's headquarters, Meghan Sullivan among them", '-', '-'), ('August 2026', 'Six cardinals and bishops visit Anthropic, Meta and Google, Cantú, Cupich and Etienne among them', '-', '-'), ('September 16, 2026', 'About 30 bishops meet with seven people from four technology companies for two and a half hours', '-', '-'), ('September 16, 2026', 'More than a dozen bishops go to Capitol Hill, and the bishops announce the task force', 'Sept. 16', 'The same day more than a dozen bishops went to Capitol Hill and asked for AI rules.'), ('October 16, 2026', 'The eleven names are announced', '-', '-'), ('November 2026', 'The bishops are reported to plan a lobbying campaign in Washington and in the state capitals', '-', '-')]
ELEVEN=[('Meghan Sullivan', 'Meghan / Sullivan', 'March 2026', 'University of Notre Dame', 'scholar', 'March 2026, a meeting at its headquarters', 'Google, Microsoft and Meta'), ('Charles Camosy', 'Charles / Camosy', 'by May 2026', 'Catholic University of America', 'scholar', 'by May 2026, a gathering of faith leaders, one of two meetings he was invited to', 'Google DeepMind and OpenAI, invited to give talks'), ('Bishop Oscar Cantú', 'Bishop / Cantú', 'August 2026', 'San Jose, chairs the task force', 'bishop', 'August 2026, with five other cardinals and bishops', 'Google and Meta on the same trip'), ('Cardinal Blase Cupich', 'Cardinal / Cupich', 'August 2026', 'Chicago', 'bishop', 'August 2026, on the same trip. Also private talks with Chris Olah of Anthropic', 'Google and Meta on the same trip'), ('Archbishop Paul Etienne', 'Archbishop / Etienne', 'August 2026', 'Seattle', 'bishop', 'August 2026, on the same trip', 'Google and Meta on the same trip, Microsoft twice since spring'), ('Archbishop Shelton Fabre', 'Archbishop / Fabre', '-', 'Louisville', 'bishop', 'nothing found', 'nothing found'), ('Bishop Barry Knestout', 'Bishop / Knestout', '-', 'Richmond', 'bishop', 'nothing found', 'nothing found'), ('Bishop James Massa', 'Bishop / Massa', '-', 'Brooklyn', 'bishop', 'nothing found', 'nothing found'), ('Bishop Michael Olson', 'Bishop / Olson', '-', 'Fort Worth', 'bishop', 'nothing found', 'nothing found'), ('Bishop Slawomir Szkredka', 'Bishop / Szkredka', '-', 'Los Angeles', 'bishop', 'nothing found', 'nothing found'), ('Kim Daniels', 'Kim / Daniels', '-', 'Georgetown University', 'scholar', 'nothing found', 'nothing found')]
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(18)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(27)] or any(z['source_id'] not in AD for z in Q+DA): bad('ids')
    if [tuple(r[k] for k in('day','what_happened','day_on_the_card','words_on_the_card')) for r in DA]!=DAYS: bad('the days')
    for r in DA:
        if T.count(f"| {r['day']} | {r['what_happened']} | [{r['source_id']}]({AD[r['source_id']]}) |\n")!=1: bad('a day on the page: '+r['day'])
    if [tuple(r[k] for k in('name','name_on_the_card','visited_anthropic','place','bishop_or_scholar','when_and_how','other_ai_companies_in_2026')) for r in EL]!=ELEVEN: bad('the eleven')
    for r in EL:
        n=r['when_and_how']; b='**' if n!='nothing found' else ''
        if (r['visited_anthropic']=='-')!=(b=='') or (b and not n.startswith(r['visited_anthropic'])) or r['name_on_the_card'].split(' / ')[-1]!=r['name'].split()[-1]: bad('the card and the page: '+r['name'])
        if T.count(f"| {b}{r['name']}{b} | {r['place']} | {n} | {r['other_ai_companies_in_2026']} | {', '.join(f'[{x}]({AD[x]})' for x in r['source_ids'].split())} |\n")!=1: bad('a name on the page: '+r['name'])
    if (len(EL),len({r['name'] for r in EL}),sum(r['bishop_or_scholar']=='bishop' for r in EL),sum(r['bishop_or_scholar']=='scholar' for r in EL),sum(r['visited_anthropic']!='-' for r in EL))!=(11,11,8,3,5): bad('eleven, eight and three, five')
    if len(re.findall(r'(?m)^\| .* \|$',T))!=11+len(DA)+2: bad('a row too many')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count('"'+z['words']+'"')!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
bare=re.sub(r'\]\([^)]*\)',']',Y); D='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
if set(re.findall(D+r' \d\d?(?!\d)(?:, 20\d\d)?\b',bare))!=set(['March 13, 2026', 'November 18, 2026', 'October 16, 2026', 'October 7', 'September 16', 'September 16, 2026']): bad('a day on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a!='https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/what_the_37_pages_of_anthropics_own_ai_bill_say': bad('address '+a)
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
                p=G[i]; C[i]=norm(subprocess.run(['pdftotext',str(p),'-'],capture_output=True,text=True).stdout if p.suffix=='.pdf' else html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace')))))
            return C[i]
        at=lambda w:next(i for i,a in AD.items() if w in a)
        def eq(what,i,*W):
            global m
            for w in W:
                m+=1
                if norm(w) not in text(i): bad(f'{what}: "{w}" is not in the copy of {i}')
        k=0
        for z in Q:
            if norm(z['words']) in text(z['source_id']): k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        print(k,'of',len(Q),'quotations found in the papers')
        for r in EL:
            n=r['name'].split()[-1]; eq('the list',at('ncregister.com/cna'),n); eq('the list',at('catholic.edu/all-stories/usccb'),n)
            eq('the place',at('ncregister.com/cna'),r['place'].split(',')[0].replace('San Jose','San Jos') if r['bishop_or_scholar']=='bishop' else r['place'].replace('Catholic University of America','The Catholic University of America'))
            for x in r['source_ids'].split(): eq('the source of '+n,x,'Cantu' if n=='Cantú' else n)
        c=at('catholic.edu/all-stories/usccb'); eq('the day of the names',c,'Friday, Oct. 16, 2026','11-member body','one of three lay members'); eq('the scholars',c,'Georgetown University','University of Notre Dame')
        eq('September 16',at('usccb.org'),'at the conclusion of the Administrative Committee'); eq('September 16',at('ncronline.org/print'),'On Sept. 16'); eq('September 16',at('osvnews.com/we-all'),'During a Sept. 16 phone call with OSV News')
        eq('the brief',at('catholic-moral-theologians'),'March 13','Fourteen experts and scholars','The substance of the brief was written by four scholars: Charles Camosy' if norm('The substance of the brief was written by four scholars') in text(at('catholic-moral-theologians')) else 'four scholars: Charles Camosy','Brian J.A. Boyd')
        eq('the meeting in March',at('why-ai-company'),'15 Christian leaders'); eq('Olah and Camosy',at('inquirer.com'),'Late last summer, he looked for a bridge','Charles Camosy, a bioethics professor','papering them with nondisclosure agreements')
        eq('the retold story',at('substack'),'The task force grew out of an August visit','to Anthropic, Google and Meta'); eq('Microsoft',at('wordandway'),'Sullivan took at least two dozen trips'); eq('where they lobby',at('archynewsy'),'in Washington and state capitols')
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(EL),'names,',len(Q),'quotations,',len(S),'sources,',len(DA),'days')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
