"""Holds every line of this page against its tables.  python3 -IB build/count.py --check   (--web also asks Anthropic's pages)"""
import html,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
E=rows('tables/the_exchange.tsv'); Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); W=rows('tables/word_counts.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text(); A=R+X
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
q={x['id']:x for x in Q}
SAID=[('158','Mike Kuiken','Q9'),('158','Mike Kuiken','Q10'),('158','Soumya Bhowmick, Observer Research Foundation','Q11'),('159','Tarun Chhabra','Q12'),('159','Tarun Chhabra','Q13'),('159','Tarun Chhabra','Q14'),('159','Tarun Chhabra','Q15'),('159','Tarun Chhabra','Q16'),('160','Tarun Chhabra','Q17')]
if [(e['page_of_the_transcript'],e['speaker'],e['words']) for e in E]!=[(a,b,q.get(c,{}).get('words')) for a,b,c in SAID]: bad('the exchange')
for a,b in {(a,b) for a,b,_ in SAID}: need(f'**{b}, page {a}:**')
i=[R.find(f'**{b}, page {a}:**') for a,b in (('158','Mike Kuiken'),('158','Soumya Bhowmick, Observer Research Foundation'),('159','Tarun Chhabra'),('160','Tarun Chhabra'))]
if i!=sorted(i): bad('the order of the exchange')
if [(w['source_id'],w['word'],w['times']) for w in W]!=[('S2','Anthropic','0'),('S2','Claude','0'),('S2','OpenAI','1'),('S2','Google','2'),('S2','Hoover','2'),('S3','Anthropic','0')]: bad('the word counts')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,len(S)+1)] or len(S)<11 or [x['id'] for x in Q]!=[f'Q{i}' for i in range(1,28)]: bad('ids of the sources or passages')
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
if [x['source_id'] for x in Q]!='S1 S1 S1 S1 S1 S1 S1 S2 S2 S2 S2 S2 S2 S2 S2 S2 S2 S3 S4 S5 S6 S6 S8 S9 S9 S10 S11'.split(): bad('a passage with another source')
if [x['page_of_the_file'] for x in Q]!='697 697 697 5 682 531 531 97 160 160 160 161 161 161 161 161 162 1 1 1 - - - - - - -'.split() or [x['place'] for x in Q][:17]!=['page 685']*3+['page iii','page 670','page 519','page 519','page 95','page 158','page 158','page 158']+['page 159']*5+['page 160']: bad('the page of a passage')
for x in Q: need('"'+x['words'] if x['id'] not in('Q16',) else x['words'],A)
B=A
for x in sorted(Q,key=lambda x:-len(x['words'])): B=B.replace(x['words'],'@')
B=re.sub(r'"[@:. ]+"','',B)
for x in re.findall(r'"([^"\n]*)"',B):
    if x not in ('who believe they have',): bad('a passage that is in no table: '+x[:80])
for w in ('# An adviser of Anthropic asked a U.S. commission\'s witness','does not have the company\'s name\n','On February 17, 2026 the U.S.-China','Its vice chair, Mike Kuiken, asked','who was Anthropic\'s head of national security then','says the word Anthropic. In November','it writes that no member stepped aside','(page 95 of the transcript)','the 173 pages of the transcript','since the first list of August 27, 2025','(page 670)','on December 2, 2025, as','put online on February 13, 2026','of January 14, 2024. Chhabra named no study.','One day before the hearing','On November 18, 2026 the commission sent','(page iii)','(page 519)','Appendix V is one page, page 685.','wrote on July 27, 2026','](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/anthropic_advisers_on_the_us_china_commission)'): need(w)
need('Chhabra had the job on the day of the hearing and gave it up six months later.')
for w in ('**It was not hidden.**','four days before the hearing','**We have no copy of Kuiken\'s biography from February.**','**The rule leaves it to the members.**','does not say that Kuiken or anybody else broke it','**It was ten to nothing.**','**The commission only gives advice.**','It wants no ban on every open model from China','**Nothing here says that Anthropic asked for','against a ban on open models','**Chinese models can have real risks.**'): need(w,X)
if re.search(r'(?i)admitted|secret(?!ary)|\blied\b|caught|brib|planted|bought|broke the law|paid by Anthropic|puppet|staged',A+PIC+(O/'tables/quotations.tsv').read_text()): bad('a word that does not belong here')
for x in re.findall(r'"([^"\n]+)"',PIC):
    if not any(x.rstrip('.,') in y['words'] for y in Q): bad('a passage under the picture that is in no table: '+x[:80])
if not PIC or not all(w in PIC for w in ('Kuiken','Chhabra',"on Anthropic's advisory council, not in the record","then Anthropic's head of national security, not in the record",'lines 9 to 11 of page 158','lines 5 to 7 of page 159','page 685','nobody did.](CARD.png)')): bad('the two names under the picture')
for d in re.findall(r'(?:'+'|'.join(MON:=['January','February','March','April','May','June','July','August','September','October','November','December'])+r') \d+, 20\d\d',PIC):
    if d not in ('February 17, 2026','November 18, 2026','August 27, 2025','December 2, 2025','February 13, 2026'): bad('a day under the picture: '+d)
if '--web' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor
    ad={s['source_id']:s['address'] for s in S}; nm=lambda t:re.sub(r' ([,.;:)])',r'\1',re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',t,flags=re.S)))).replace('’',"'").replace('“','"').replace('”','"').replace('\xa0',' '))
    get=lambda k:nm(urllib.request.urlopen(urllib.request.Request(ad[k],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace'))
    K=['S6','S7','S8','S9','S10']
    with ThreadPoolExecutor(5) as ex: T=dict(zip(K,ex.map(get,K)))
    for x in Q:
        if x['source_id'] in T and x['words'] not in T[x['source_id']]: bad('not on the page today: '+x['id'])
    if 'Mike Kuiken' not in T['S7']: bad('Kuiken is not on the council today')
    print("asked Anthropic's five pages, Kuiken is on the council today")
print('\n'.join('WRONG '+f for f in F) if F else f'{len(E)} lines of the exchange, {len(Q)} passages, {len(S)} sources'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
