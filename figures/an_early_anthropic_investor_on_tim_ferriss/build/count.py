"""holds README.md and LIMITS.md against the tables.  python3 -IB build/count.py --check"""
import csv,datetime as dt,re,sys
from pathlib import Path
O=Path(__file__).resolve().parents[1]; F=[]; bad=F.append
rows=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
Q=rows('tables/quotations.tsv'); W=rows('tables/words_in_the_talk.tsv'); T=rows('tables/days.tsv'); S=rows('sources.tsv'); R=(O/'README.md').read_text(); X=(O/'LIMITS.md').read_text(); A=R+X; q={x['id']:x for x in Q}
def need(w,t=R):
    if w not in t: bad('not on the page: '+w[:110])
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,11)]: bad('the sources')
if any(not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']) or not s['address'].startswith('https://') for s in S): bad('a source without its hash or address')
if [x['id'] for x in Q]!=[f'Q{i}' for i in range(1,26)] or [x['source_id'] for x in Q]!='S1 S1 S1 S1 S1 S1 S1 S1 S2 S3 S3 S3 S4 S5 S6 S6 S7 S8 S8 S9 S10 S1 S6 S5 S6'.split(): bad('the passages')
for i in 'Q1 Q2 Q3 Q4 Q5 Q6 Q7 Q8 Q9 Q10 Q11 Q13 Q14 Q15 Q16 Q17 Q18 Q19 Q20 Q22 Q23 Q24 Q25'.split(): need(q[i]['words'])
for i,m,on in (('Q4','61:51','Burgers'),('Q22','75:26','ChatGPT and Claude'),('Q1','76:16','The labs'),('Q2','77:58','OpenAI'),('Q3','78:05','Anthropic'),('Q5','78:53','Others')):
    if q[i]['minute']!=m: bad('a minute of '+i)
    need(f"| {m} | {on} | \"{q[i]['words']}\" |")
s=lambda m:int(m.split(':')[0])*60+int(m.split(':')[1])
if [s(q[i]['minute']) for i in ('Q4','Q22','Q1','Q2','Q3','Q5')]!=sorted(s(q[i]['minute']) for i in ('Q4','Q22','Q1','Q2','Q3','Q5')): bad('the order of the minutes')
v={x['word']:int(x['times']) for x in W}
if [int(x['times']) for x in W]!=[1,1,3,1,4,0,0,3,2,2,4,0,0]: bad('the counted words')
for x in W: need(f"| {x['word']} | {x['times']} | {x['what_it_is_about']} |")
need('In this one, of 19,659 words,')
d={x['source_id']:x['day'] for x in T}; day=lambda x:dt.date.fromisoformat(d[x])
if [x['day'] for x in T]!=sorted(x['day'] for x in T) or len(T)!=9: bad('the days')
if (d['S2'],d['S9'],d['S5'],d['S3'],d['S1'],d['S8'])!=('2021-05-28','2023-04-13','2023-06-24','2023-07-17','2023-08-10','2026-11-19'): bad('a day')
n=(day('S1')-day('S5')).days; need(f'{n} days before the show'); need(f'{n} days before the show',X)
for w in ('on August 10, 2023','in May 2021, is not in it','On April 13, 2023, about four months before','Anthropic, May 28, 2021','Vox, July 17, 2023','CNBC, June 24, 2023','The New York Times, November 19, 2026','The years are not given.','That one was a gift and no share.',"The gift isn't mentioned in the talk either.",'nobody says there that Moskovitz has money in Anthropic','were read by Claude, an AI model made by Anthropic.','told Tim Ferriss\'s listeners that OpenAI and Anthropic are "doing responsible things"',"didn't come up, the one in meatless burgers did",'Tallinn was asked about Anthropic itself, Moskovitz about AI safety in general.'): need(w)
for w in ('**It was no secret.**','is a hint.**','**It does not show why it was left out.**','nobody was asked for this page','**The praise is for two companies.**','neither the couple nor their foundation owns a part of OpenAI','**The new labs have no name.**',"**Muehlhauser was not Moskovitz's employee.**",'**When Moskovitz was a board observer is not known.**'): need(w,X)
B=A
for x in sorted(Q,key=lambda x:-len(x['words'])): B=B.replace(x['words'],'@').replace(x['words'].rstrip('.'),'@')
for x in re.findall(r'"([^"\n]*)"',re.sub(r'\]\([^)]*\)',']',B)):
    if x.strip('@. ') and not any(x.strip('.,').lower() in y['words'].lower() for y in Q) and x not in ('invest','Anthropic','very serious',"Anthropic's Claude") and not any('"'+x+'"' in y['what_it_is_about'] for y in W): bad('a passage that is in no table: '+x[:80])
ad={x['address'] for x in S}
for u in re.findall(r'\]\((\S+?)\)(?=[\s,.:;"|)]|$)',A,re.M):
    if u.startswith('http') and u not in ad: bad('a link that is no source: '+u)
    elif not u.startswith('http') and u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
pic=[l for l in R.split('\n') if l.startswith('![')]
if len(pic)!=1 or not pic[0].endswith('](CARD.png)'): bad('the picture line')
need('The recording is 117 minutes and 50 seconds long.')
for w in ('Three companies in a table.','the box for what he left out is empty','$30 million','his own money since May 2021','a ruler of 118 minutes'): need(w,' '.join(pic))
if s(q['Q5']['minute'])>117*60+50 or round((117*60+50)/60)!=118: bad('the length of the recording')
print(f"{len(Q)} passages, {len(W)} counted words, {len(T)} days, {len(S)} sources"); [print(x) for x in F]; print('count:','FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
