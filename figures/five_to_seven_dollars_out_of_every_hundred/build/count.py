"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,SH=(rows('tables/'+n+'.tsv') for n in('quotations','the_share')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
# the sentences of the page and of its limits, in their order
README=["# Out of every $100 of Anthropic's revenue this year, $5 to $7 came from customers who broke its rules. That's its own estimate, for its investors, and it covers January to September 2026", 'Anthropic, the company that makes the AI Claude, went public in November 2026. The estimate stands in its prospectus.', '## The sentences', '- **Page 150:** "', '" And then the share: "', '" ([prospectus', '- **When it finds out,** page 150: "', '- **It may be more or less,** page 150: "', '- **It may not find them,** page 69: "', '## In dollars', "Anthropic's revenue in these nine months was $33.2 billion (page 66).", '| Share | Out of $100 | Out of $33.2 billion |', '| 5 percent | $5 | $1.66 billion |', '| 7 percent | $7 | $2.32 billion |', 'The multiplication is ours. Anthropic only gives the share.', '## What the rules are', "The prospectus doesn't say which rules were broken. Today's [Usage Policy", ', in force since December 8, 2026, goes from weapons to spam. In the months of the estimate an earlier version was in force. The commercial terms forbid customers to "', '" ([Commercial Terms', '). So it can be a hacker, and it can be a small shop that sells access to Claude.', '## The check that its CEO asked for, on chips', 'Dario Amodei, the CEO of Anthropic, in November 2026: "', '" ([essay', ') Congress has put the text on chip security into the chip bill S. 6088, section 4. A big AI chip that is sold abroad would have to have "', '" ([the bill', 'That law would be about chips and not about AI models. For the customers of its AI, the prospectus speaks of "our detection and review process", so of Anthropic\'s own check. Whether somebody else looks, too, isn\'t in it.', '## What speaks for Anthropic', '- **It says so itself,** and it says: "', '- **It expects the share** "', '" (page 150).', '- **It bans accounts.** Its own count: "', '" ([Transparency Hub', '). In the same half-year some bans were taken back after an appeal: "', '". We have [a page on these counts', ", half-year by half-year. These are accounts and not customers, and the time is another one, so it can't be laid on top of the 5 to 7 percent.", "- **It's all the revenue from these customers,** not only what came from the forbidden use.", "## It isn't new", 'The share stood already in the first version of the filing. Fortune wrote in October that "', '" ([Fortune', '- **The tables:** [the share', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read the prospectus and wrote this page. Please read page 150 yourself, the address is here.', '## Check it', 'python3 -IB build/count.py --check', 'It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources, the prospectus by its page.']
LIMITS=['# What this page does not show', "- **Who these customers are,** where they are, or what they did. The prospectus doesn't say.", "- **That 5 to 7 percent of the customers broke the rules.** It's a share of the revenue, not of the customers.", '- **That Anthropic knew it at the time.** It says that it finds out afterward.', '- **What happened with the money.** The prospectus only says that it counts as revenue.', "- **How it is at other AI companies.** Anthropic says that it's common. We have no number of another company.", "- **That nobody else checks who uses Anthropic's AI.** The post asks a question. This page only shows what the prospectus says.", "- **The exact share.** It's a range, an estimate, and Anthropic's own."]
SHARE=[('revenue from customers in violation of the usage policy or commercial terms', '5', '7', 'January to September 2026', '150')]
PLACES=[('the prospectus', '150'), ('the prospectus', '150'), ('the prospectus', '150'), ('the prospectus', '150'), ('the prospectus', '69'), ('the prospectus', '150'), ('the prospectus', '150'), ('the Commercial Terms, section D.4', '-'), ('the Transparency Hub', '-'), ('the Transparency Hub', '-'), ('Dario Amodei', '-'), ('the chip bill, section 4', '-'), ('Fortune', '-')]
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(7)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(13)] or any(z['source_id'] not in AD for z in Q): bad('ids')
    if [(z['who'],z['page']) for z in Q]!=PLACES: bad('who, or the page')
    if [tuple(r.values()) for r in SH]!=SHARE or len(SH)!=1: bad('the share')
    lo,hi=int(SH[0]['low_out_of_100']),int(SH[0]['high_out_of_100'])
    for k in(lo,hi):
        if T.count(f"| {k} percent | ${k} | ${33.2*k/100:.2f} billion |\n")!=1: bad('the dollars')
    if f'approximately {lo}% to {hi}% of our revenue' not in ' '.join(z['words'] for z in Q) or T.count(f'${lo} to ${hi}')!=1 or 'page '+SH[0]['page'] not in T: bad('the share on the page')
    if len(re.findall(r'(?m)^\| .* \|$',T))!=3: bad('a row too many')
except (KeyError,ValueError,IndexError,TypeError,StopIteration) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if z['words'] not in T: bad(z['id']+' does not stand on the page')
for z in S:
    if z['address']!='-' and '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SF8-anthropics-own-count-of-banned-accounts']: bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        raw={i:p.read_text(encoding='utf-8',errors='replace') for i,p in G.items()}; m=0
        pro=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',raw['S1'])))); marks=[(x.start(),x[1]) for x in re.finditer(r'(\d{1,3}) Table of Contents',pro)]
        def page(n):
            i=[k for k,(p,q) in enumerate(marks) if q==str(n)]; return ''.join(norm(pro[marks[k][0]:marks[k+1][0] if k+1<len(marks) else None]) for k in i)
        for z in Q:
            w,i=norm(z['words']),z['source_id']; m+=1
            where=page(int(z['page'])) if i=='S1' else norm(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',raw[i]))))
            if w not in where and not (z['page']=='69' and w in norm(re.sub(r'\d{1,3} Table of Contents','',pro))): bad(z['id']+' is not in the copy of '+i+' as the table says')
        m+=2
        if norm('In the nine months ended September 30, 2026, our revenue was $33.2 billion') not in page(66): bad('page 66')
        up=norm(re.sub(r'<[^>]+>',' ',raw['S4'])); m+=1
        if 'spam' not in up or 'weapons' not in up or norm('Effective Dec 8, 2026') not in up: bad('the usage policy')
        if norm('Last updated July 23, 2026') not in norm(re.sub(r'<[^>]+>',' ',raw['S2'])): bad('the day of the count')
        print(len(Q),'quotations,',m,'look-ups in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(SH),'share,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
