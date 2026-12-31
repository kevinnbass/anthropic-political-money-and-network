"""Checks the page.  Python standard library only, no network.
python3 -IB build/count.py --check                     tables, pages and the three laws in data/; last line PASS or FAIL
python3 -IB build/count.py --check --draft draft.pdf   the same, and finds every passage of the draft in your own download, on the page named
        (needs the program pdftotext for a PDF; a text made with "pdftotext -layout draft.pdf draft.txt" will do, too)
python3 -IB build/count.py --write                     writes README.md and LIMITS.md anew from the tables"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; BAD=[]
# the tables as they were when every passage had been found in its original, December 24, 2026
PINS={'tables/quotations.tsv':'ec745b5613bdf33bd4e13af766c11d359fbcf24d699728adbb3f348ef974a183',
      'tables/the_steps.tsv':'a283759a80883cb7a9b82f9217fceb0844ef93073f213cc37d4a1a67212f2019',
      'tables/other_laws.tsv':'f5cf05f514367d68617043ce2efd6ad242e3d7888b2482537faf8e69354842c1',
      'tables/reactions.tsv':'361c602d7049457d9c293a1c8900cb6f1ed439230c1aeb2d9922baf4d9f3c229',
      'sources.tsv':'fe0612708c6dde3236754871b9ae0782dcf22180913f6cca547f3ccb1811e8e4'}
def bad(t): BAD.append(t)
def must(c,t):
    if not c: bad(t)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def tsv(f):
    L=(O/f).read_text().rstrip('\n').split('\n'); h=L[0].split('\t'); R=[]
    for l in L[1:]:
        c=l.split('\t'); must(len(c)==len(h),f+': cells in "'+l[:40]+'"'); R.append(dict(zip(h,c+['']*len(h))))
    return R
Q={r['id']:r for r in tsv('tables/quotations.tsv')}; STEPS=tsv('tables/the_steps.tsv'); LAWS=tsv('tables/other_laws.tsv'); RE=tsv('tables/reactions.tsv'); SRC=tsv('sources.tsv')
MO='January February March April May June July August September October November December'.split()
def day(s): p=s.split('-'); return f'{MO[int(p[1])-1]} {int(p[2])}, {p[0]}' if len(p)==3 else f'{MO[int(p[1])-1]} {p[0]}'
def q(i): return Q[i]['exact_words']
def qq(i): return '"'+q(i)+'"'
def ref(i): return f"section {Q[i]['section']}, page {Q[i]['page']}"
def blk(*I): return '\n>\n'.join('> '+q(i) for i in I)
adr=lambda i:Q[i]['address']
N='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen'.split()
br=lambda i,n=0:int(re.findall(r'\[(\d+)\]',q(i))[n])              # the open numbers in brackets
dr=next(r for r in SRC if r['id']=='S1'); ZVI=next(r for r in SRC if r['id']=='S2')['address']; PAGES=int(re.search(r'(\d+) pages',dr['what'])[1])
ORD=br('D37'); FILE=br('D38'); ANS=br('D40',0); JUD=br('D40',1); SEV=int(re.search(r'(\d+) days',q('D36'))[1]); F1=int(re.search(r'(\d+) days',q('F08'))[1]); F2=int(re.search(r'(\d+) days',q('F09'))[1])
# ---- the tables among themselves
for r in STEPS:
    I=r['quotation_ids'].split(); must(r['exact_words']==' / '.join(q(i) for i in I),'the_steps.tsv, step '+r['step']+': words'); must(r['section']=='; '.join(dict.fromkeys(Q[i]['section'] for i in I)) and r['page']=='; '.join(dict.fromkeys(Q[i]['page'] for i in I)),'the_steps.tsv, step '+r['step']+': section or page')
for r in LAWS:
    I=[] if r['quotation_ids']=='-' else r['quotation_ids'].split(); must(r['exact_words']==(' / '.join(q(i) for i in I) or 'not found') and (bool(I) or r['in_plain_words']=='not found'),'other_laws.tsv, step '+r['step']+', '+r['law']+': words'); must(all(Q[i]['address']==r['address'] for i in I),'other_laws.tsv: address'); must(r['section']==('; '.join(('page '+Q[i]['page']) if 'June' in r['law'] else Q[i]['section'] for i in I) or '-'),'other_laws.tsv: section')
for r in RE:
    a=Q[r['quotation_id']]; must((r['day'],r['who'],r['exact_words'],r['address'])==(a['day'],a['who'],a['exact_words'],a['address']),'reactions.tsv: '+r['quotation_id'])
LN=list(dict.fromkeys(r['law'] for r in LAWS)); G={(r['step'],r['law']):r for r in LAWS}
must([r['step'] for r in STEPS]==[str(i) for i in range(1,len(STEPS)+1)] and len(G)==len(STEPS)*len(LN)==len(LAWS),'the steps')
AD={(r['address'],r['sha256_of_the_saved_original']) for r in SRC}
for i,r in Q.items(): must((r['address'],r['sha256']) in AD,f'quotations.tsv {i}: address or sum is not in sources.tsv')
# ---- the three laws in data/
st=lambda s:s.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u200b','').replace('\u2011','-')
sq=lambda s:re.sub(r'[\s\-]+','',st(s))
LAWTEXT={}
for r in SRC:
    f=r['file_here']
    if f=='-': continue
    must((O/f).exists(),'missing: '+f)
    if not (O/f).exists(): continue
    must(sha(O/f)==r['sha256_of_the_saved_original'] and str((O/f).stat().st_size)==r['bytes'],'sources.tsv: sum or bytes of '+f)
    t=(O/f).read_bytes(); t=t.decode('latin-1' if 'new_york' in f else 'utf-8','replace'); t=re.sub(r'(?s)<(script|style).*?</\1>',' ',t); t=re.sub(r'<br ?/?>|</p>','\n',t); t=html.unescape(re.sub(r'<[^>]+>','',t))
    if 'new_york' in f: t='\n'.join(re.sub(r'^\s*\d{1,2}\s+(?=\S)','',l) for l in t.split('\n'))
    LAWTEXT[f]=t; x=sq(t)
    for i,a in Q.items():
        if a['address']==r['address']: must(sq(a['exact_words']) in x,f'{i}: the words are not in {f}')
    if 'frontier' not in f:
        for w in ('suspend','halt','immun'): must(not re.search(w,t,re.I),f'{f} has the word {w}, so "not found" needs a second look')
must(len(LAWTEXT)==3,'three laws')
# ---- the draft in the reader's own download
def draft(f):
    f=Path(f); b=f.read_bytes(); isp=b[:5]==b'%PDF-'
    if isp:
        must(hashlib.sha256(b).hexdigest()==dr['sha256_of_the_saved_original'] and str(len(b))==dr['bytes'],'your PDF is not the file we read (sha256 or bytes)')
        try: t=subprocess.run(['pdftotext','-layout',str(f),'-'],capture_output=True,check=True).stdout.decode()
        except (OSError,subprocess.CalledProcessError): return bad('pdftotext is needed to read a PDF (package poppler-utils)')
    else: t=b.decode('utf-8','replace')
    P=t.split('\f'); P=P[:-1] if not P[-1].strip() else P
    must(len(P)==PAGES,f'{len(P)} pages and not {PAGES}'); C=[]
    for n,p in enumerate(P,1):
        must(sq(q('D48')) in sq(p) and sq('Last edited 9/29/26') in sq(p),f'page {n}: the head is not there'); m=re.search(r'\n\s*(\d+)\s*$',p); must(bool(m) and int(m[1])==n,f'page {n}: the number at the foot')
        p=re.sub(r'^\s*Discussion Draft.*\n\s*Last edited 9/29/26','',p); C.append(sq(re.sub(r'\n\s*\d+\s*$','',p)))
    k=0
    for i,r in Q.items():
        if r['address']!=dr['address'] or i=='D48': continue
        a=[int(x) for x in r['page'].split('-')]; must(sq(r['exact_words']) in ''.join(C[a[0]-1:a[-1]]),f'{i}: the words are not on page {r["page"]} of your draft'); k+=1
    must('Anthropic' not in t,'the word Anthropic is in your draft')
    print(f'draft: {len(P)} pages, {k} passages looked up'+('' if isp else ' (a text file, so its sha256 is not compared)'))
# ---- the pages
def cell(s): return s.replace('|','/')
T1='| | Step | Under this draft | Exact words | Section, page |\n|---|---|---|---|---|\n'+''.join(f"| {r['step']} | **{r['title']}** | {cell(r['what_it_means_in_plain_words'])} | "+'<br>'.join(qq(i) for i in r['quotation_ids'].split())+' | '+'<br>'.join(f"{Q[i]['section']}, p. {Q[i]['page']}" for i in r['quotation_ids'].split())+' |\n' for r in STEPS)
T2='| Step | '+' | '.join(LN)+' |\n|---|'+'---|'*len(LN)+'\n'+''.join(f"| **{r['title']}** | "+' | '.join(G[r['step'],l]['in_plain_words']+('' if G[r['step'],l]['section']=='-' else f" ({G[r['step'],l]['section']})") for l in LN)+' |\n' for r in STEPS)
FA,SB,RA,JU=[next(r for r in LAWS if r['law']==l)['address'] for l in LN]
README=f'''# In Anthropic's own draft for an AI law, the government has to ask a judge to stop a dangerous AI model, and it can't ask before an outside evaluator has written an assessment. The company may pay that evaluator, as long as the pay does not depend on the result

![Three steps to stop a dangerous AI in Anthropic's own bill, each over a line cut from the draft: first a private evaluator has to write a paper on it, the company may pay the evaluator, marked in yellow in the original, and then a judge may say stop, which ends by itself after 45 days unless it is renewed](CARD.png)

Anthropic makes the AI model Claude. It shared a draft for a law on the most powerful AI models with a small number of offices in Congress. Politico reported it on {day(Q['P01']['day'])}, and Anthropic confirmed that the bill stands for its proposals. The copy that is public has {PAGES} pages and says "Last edited 9/29/26" on each. We read all of them. It is a proposal and no law, and it leaves every other law as it is. "The Agency" in it is the Department of Commerce ({ref('D02')}).

**What happens under this draft if the government wants to stop a model:**

{T1}
The danger has to be "present or impending" ({ref('D05')}): {qq('D03')} ({Q['D03']['section']}, p. {Q['D03']['page']}). It has to come from one of four things: help with a biological weapon ({Q['D04']['section']}, p. {Q['D04']['page']}), a model that escapes control, a cyberattack, or AI that speeds up AI research and with it one of these three.

**The same steps in two laws, in another bill and in Anthropic's own paper of June 2026:**

{T2}
The [FRONTIER Act]({FA}), H.R. 9925, is a bill that was introduced in the House on July 23, 2026. [California's Senate Bill 53]({SB}) was signed on September 29, 2025. [New York's RAISE Act]({RA}) was signed in its amended form on March 27, 2026 and starts on January 1, 2027. Neither state law gives anybody the power to stop a model because it is dangerous, so most of the steps are not in them. [Anthropic's paper of June 2026]({JU}) lists options that can be mixed.

- **The tables:** [the steps](tables/the_steps.tsv), [the other laws](tables/other_laws.tsv), [what others wrote](tables/reactions.tsv), [every quotation](tables/quotations.tsv) with section and page.
- **The papers:** the FRONTIER Act and the two state laws are in [data](data). The draft itself is not here, because it is marked {qq('D48')} and is no government paper. It has been public since October 2026, [here]({dr['address']}), linked on [the page of Zvi Mowshowitz]({ZVI}). It has {int(dr['bytes']):,} bytes and the SHA-256 `{dr['sha256_of_the_saved_original']}`.
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What speaks against it, and what this page does not show:** [LIMITS.md](LIMITS.md). First of all: this is a draft, its numbers are open, and Anthropic has said it would change parts of it.

## What is not new here

Most of these steps have been reported. We took this from the pages that we read:

- **The court and the pay:** [Politico]({adr('P06')}), {day(Q['P06']['day'])}: {qq('P06')} And: {qq('P04')} [Interesting Engineering]({adr('R12')}) wrote the same about the pay.
- **The assessment that has to be filed, the 45 days, the seven days and the shield for evaluators:** [PPC Land]({adr('R09')}), {day(Q['R09']['day'])}, in the longest account of the draft that we found. The government has to give {qq('R09')}. {qq('R10')}
- **No license for evaluators:** Charlie Bullock of the Institute for Law & AI, [on October 17]({adr('R03')}): {qq('R03')}. Shakeel Hashim in [Transformer]({adr('R08')}), {day(Q['R08']['day'])}: {qq('R08')}.
- **The harm to the company:** Nathan Calvin of Encode, [on October 17]({adr('R04')}): {qq('R04')}.
- **The pay as a problem:** Nat Purser of AVERI, [on October 17]({adr('R07')}), asked to {qq('R07')}.
- **Weaker or stronger:** Zvi Mowshowitz, [on October 17]({adr('R01')}): {qq('R01')}

Three things aren't in these pages: the yellow mark on page {Q['D07']['page']}, that an order also ends while the judge is still deciding on the renewal (step 8), and that a breach of the draft's own rules is no ground to stop a model (step 10). Others may have written about them elsewhere.

## How it got out

Politico, [{day(Q['P01']['day'])}]({adr('P01')}): {qq('P01')}. A spokesperson of Anthropic told Politico:

{blk('P02','P03')}

The draft names no author, and the word "Anthropic" is not in it. That it is Anthropic's rests on Politico, on these two sentences and on the two people below.

Dario Amodei, the head of Anthropic, wrote about it [on X on {day(Q['M01']['day'])}]({adr('M01')}). We quote the text as fetched on December 8, 2026. One site, [Sulat.com]({next(r for r in SRC if r['id']=='S6')['address']}), says that the post has been deleted since.

{blk('M01','M02')}

On what comes next Amodei wrote: {qq('M03')}. And on why a court should decide:

{blk('M04')}

## The outside evaluator

- **The government may hire one itself:** {qq('D27')} ({ref('D27')}). That evaluator {qq('D30')} ({ref('D30')}).
- **The evaluator need not agree.** Enough to file is also {qq('D28')} ({ref('D28')}). The government then says {qq('D25')} ({ref('D25')}). What it can't do under this draft is go to the court with no assessment at all.
- **The company may pay:** {qq('D07')} ({ref('D07')}).
- **That sentence is marked in yellow** in the public copy. It is the only whole sentence marked in the {PAGES} pages. The other yellow marks are on open numbers: the blank sum for evaluators on page {Q['D46']['page']} ({qq('D46')}) and the sums and blank percentages of the fines on page {Q['D18']['page']} ({qq('D18')}, and {qq('D47')}). Who marked them is not known.
- **The evaluator certifies its own independence** and has to say who pays: {qq('D08')} ({ref('D08')}).
- **If the evaluator is wrong,** people who are hurt can't sue the evaluator for it, with this exception: {qq('D15')} And then {qq('D16')} ({ref('D16')}). {qq('D17')} ({ref('D17')}) Subsection (m) forbids knowing misstatements.

## The order and its clock

- **For the emergency** there is an order for up to {N[SEV]} days before the company is heard. {qq('D35')} ({ref('D35')}).
- **After {ORD} days the order ends,** if it is not renewed: {qq('D37')} ({ref('D37')}).
- **For the renewal** the government has to file {FILE} days before the end and prove each point again: {qq('D41')} ({ref('D41')}). {qq('D39')} ({ref('D39')}).
- **If the company asks to end the order,** the government has {N[ANS]} days to answer and the judge then has {N[JUD]}: {qq('D40')} ({ref('D40')}). For the government's application and for a renewal, the draft as we read it sets no day by which the judge has to decide.

The {ORD}, {FILE}, {ANS} and {JUD} stand in brackets in the draft, so they are open. The {N[SEV]} does not.

## If the company breaks the rules of the draft

The draft has duties: a safety plan, reports, an outside evaluation, and protection for people who speak up. For a breach there are fines, and {qq('D19')} ({ref('D19')}). The next sentence says: {qq('D20')}. And {qq('D21')}, where the danger is the only ground.

## What Anthropic answered

Anthony Cimino leads Anthropic's work with the federal government. Cimino answered the critics on X on {day(Q['A01']['day'])}. Zvi Mowshowitz [quotes the whole answer]({adr('A01')}). From it, word for word:

{blk('A01','A02')}

On stopping a model:

{blk('A03','A08','A04','A05')}

On state law, and on companies that look for the mildest evaluator:

{blk('A06','A07')}

On December 15, 2026, Anthropic published seven principles for laws on outside evaluators. We know them from [PPC Land]({adr('A09')}). Governments should {qq('A09')}. IVO is short for such an evaluator. Ideally evaluators would be paid and chosen {qq('A10')}. And where companies pay directly: {qq('A11')} The draft of September has no license, no pooled fund and no neutral way to assign evaluators.

## Check it

```sh
python3 -IB build/count.py --check
# then open the address of the draft above, save the file as draft.pdf, and:
python3 -IB build/count.py --check --draft draft.pdf
```

The first line checks the tables, both pages and the three laws in data. The last one takes your own download, compares its SHA-256 and looks for each of our {sum(1 for r in Q.values() if r['address']==dr['address'])-1} passages from the draft on the page we name. It needs the program `pdftotext`. Both end with `PASS`.

## Who read it

The draft was read by Claude, an AI model made by Anthropic, the company this page is about. Two further readings, also by Claude, looked for what speaks against this page. So please open the draft yourself. Section and page stand with every passage. Curly quotation marks are printed straight here.
'''
LIMITS=f'''# What speaks against a big reading, and what this page does not show

- **It is a draft and a proposal, no law.** Nothing here says that anybody in Congress has introduced it. The second section, for findings, is empty, and many numbers stand in brackets or are blank. Anthropic said two days after the report that {qq('A02')} Dario Amodei wrote on {day(Q['M03']['day'])}: {qq('M03')}.
- **It takes no power away from the government.** The limit is on stopping a model "under this Act", and the next sentence reads: "Nothing in this section affects authority under any provision of law other than this Act." ({ref('D23')}). Politico says that in the summer of 2026 {qq('P05')}. That way would stay open.
- **It adds a power.** California's and New York's laws have none to stop a dangerous model. The court could also stop the use inside the company. The FRONTIER Act would close other federal ways for this danger, also for the president ({Q['F10']['section']}). This draft does not.
- **The evaluator does not decide.** A statement that declines to judge is enough to file, the government may disagree with the assessment, and it may hire its own evaluator. The evaluator {qq('D11')} ({ref('D11')}). An assessment {qq('D09')} ({ref('D09')}), though {qq('D34')} ({ref('D34')}).
- **Much of this is ordinary in federal courts.** An order after a hearing, an emergency order for some days before the other side is heard, weighing the harm on both sides, the burden of proof on the side that asks: all of that is common. Three things here are not ordinary: an outside assessment as a condition for filing, an order after a full hearing that ends on a set day while the judge is still deciding, and full proof even for the emergency order. This point is general knowledge about courts. No paper for it is on this page.
- **The harm to the company is weighed on two points only:** whether something milder would do, and whether the order is narrow. It is not weighed on whether the danger is real ({ref('D33')}).
- **Evaluators can still be held to account.** Whoever knowingly misstates something has no shield: {qq('D17')} An evaluator {qq('D13')} ({ref('D13')}). The shield also falls if the evaluator was not independent and competent. So "willful misconduct" is not the only way.
- **People who are hurt can still sue the company.** The states keep the power to {qq('D44')} ({ref('D44')}). {qq('D45')} ({ref('D45')}) under state law that is left in place.
- **Pay by the checked company is not special to this draft.** The FRONTIER Act allows it for a yearly audit, in nearly the same words ({Q['F04']['section']}), and its shield for evaluators is much the same ({Q['F05']['section']}). It asks for a license, though ({Q['F12']['section']}). Under the draft the evaluator must also be independent: {qq('D06')} ({ref('D06')}). And the government may pay so that evaluators need no company's money ({ref('D12')}).
- **An order that ends by itself is not special, either.** The first order of the FRONTIER Act ends after {F1} days, too, and the final one after {F2}. There the Secretary of Commerce renews it, not a judge.
- **The paper of June 2026 had the court and the outside look already,** as options: {qq('J01')} And: {qq('J02')} It also had things that the draft does not have: {qq('J07')} And: {qq('J08')}
- **The draft does not forbid the states to stop a model.** It describes such orders as a fourth subject in 14(a)(4). But the ban itself names only three: {qq('D43')} ({ref('D43')}). The three are information for the public, outside evaluation and reports on incidents. The part on such orders adds: {qq('D42')} Some critics read the draft otherwise.
- **One passage in section 8 can be read another way.** It says of an officer of the government that {qq('D10')} ({ref('D10')}). Section 12 says that no officer may stop a model under the draft without the court, and 8(j)(4) says that this part gives no power to stop one. We follow these two.
- **The rule that no government employee may write the assessment** stands in the part on the evaluator whom the government engages. For the company's evaluator it asks for independence from the company.
- **The number of renewals has no limit in the text.** The government can also ask for a new order. The {N[SEV]}-day order without the company is possible once for the same model and the same danger.
- **The draft has parts that go further than the two state laws:** an outside evaluator for each large company, and court orders that can also stop the use inside the company. It protects people who speak up, as California's law does. Charlie Bullock wrote: {qq('R02')}
- **Dario Amodei gives a reason for the court.** It stands in the [README](README.md) in full: those who have to justify what they decide are stricter in the end. This page does not judge that.
- **The copy is the one linked on the page of Zvi Mowshowitz.** It may differ from Politico's own file. It fits what Politico describes. The draft names no author.
- **Some quotations come at second hand.** Anthony Cimino's answer is quoted from the page of Zvi Mowshowitz, Politico's article from Yahoo. The text of Dario Amodei's post is our saved text of December 8, 2026. California's law was read in a library's copy.
- **The words "not found" mean** that by our reading the law or the paper has no such rule. The two state laws don't have the words "suspend", "halt" or "immunity".
- **Read by Claude, a model made by Anthropic.** This page is about Anthropic. Every passage has its section and page so that anybody can check it.
- **This page says nothing** about why the draft was written so, what any office in Congress did with it, or whether any evaluator would judge differently for the pay.
'''
OUT={'README.md':README,'LIMITS.md':LIMITS}
if '--write' in sys.argv:
    if BAD: print(*BAD,sep='\n'); sys.exit(1)
    for f,t in OUT.items(): (O/f).write_text(t)
    print('written',len(OUT),'files')
    sys.exit()
allq='\n'.join([r['exact_words'] for r in Q.values()]+['Last edited 9/29/26','The Agency','Anthropic','immunity','suspend','halt','not found'])
for f,t in OUT.items():
    body=re.sub(r'```.*?```','',re.sub(r'(?m)^> .*$','',t),flags=re.S)
    for x in sorted((r['exact_words'] for r in Q.values()),key=len,reverse=True): body=body.replace('"'+x+'"','')
    for x in re.findall(r'"([^"\n]*)"',body): must(x in allq,f'{f}: a passage that is in no table: {x[:70]}')
    must(body.count('"')%2==0,f+': quotation marks')
    for l in re.findall(r'(?m)^> (.+)$',t): must(l in allq,f'{f}: a passage that is in no table: {l[:70]}')
    g=(O/f).read_text() if (O/f).exists() else ''
    if f=='README.md':
        g=re.split(r'\n## Draw the cards? again\n',g)[0].rstrip('\n')+'\n'            # the finished page has one more section at its end
        G1,T0=g.split('\n'),t.split('\n')
        if len(G1)>2:
            must(bool(re.fullmatch(r'!\[[^\]]{20,}\]\(CARD\.png\)',G1[2])),'README.md line 3: the picture line'); G1[2]=T0[2]; g='\n'.join(G1)
    if g!=t:
        A,B=g.split('\n'),t.split('\n')
        for i in range(max(len(A),len(B))):
            x,y=(A+['(nothing)']*len(B))[i],(B+['(nothing)']*len(A))[i]
            if x!=y:
                k=next((j for j in range(min(len(x),len(y))) if x[j]!=y[j]),0); bad(f'{f} line {i+1}: "{x[max(0,k-20):k+50]}" and not "{y[max(0,k-20):k+50]}"'); break
    for m in re.findall(r'\]\(((?!https:)[^)]+)\)',t): must((O/m).exists() or (m=='CARD.png' and (O/'SHA256SUMS').exists()),'a link to nothing: '+m)
used=set(re.findall(r"'([A-Z]\d\d)'",Path(__file__).read_text()))|{i for r in STEPS+LAWS for i in r['quotation_ids'].split()}|{r['quotation_id'] for r in RE}
must(not set(Q)-used,'passages that stand nowhere: '+' '.join(sorted(set(Q)-used)))
for f,p in PINS.items(): must(sha(O/f)==p,'PIN '+f+' is not the table that was compared with the originals')
must(len(PINS)==5,'PIN the pins')
if (O/'SHA256SUMS').exists():                      # the finished folder has MANIFEST.sha256 in its place
    S=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); H={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    must(set(S)==H,'SHA256SUMS and the files: '+', '.join(sorted(set(S)^H)))
    for f in S.keys()&H: must(sha(O/f)==S[f],'SHA256SUMS: '+f)
for p in [O/'README.md',O/'LIMITS.md',O/'sources.tsv',*O.glob('tables/*'),*O.glob('data/*')]: must(p.exists() and not re.search(rb'/(home|mnt|tmp)/',p.read_bytes()),'a path of a computer in '+p.name)
if '--draft' in sys.argv: draft(sys.argv[sys.argv.index('--draft')+1])
print('\n'.join('WRONG '+b[:300] for b in BAD) if BAD else f'{len(STEPS)} steps, {len(LAWS)} cells of {len(LN)} other papers, {len(Q)} quotations, {len(RE)} from others, {len(SRC)} sources, {len(LAWTEXT)} laws in data')
print('FAIL' if BAD else 'PASS'); sys.exit(bool(BAD))
