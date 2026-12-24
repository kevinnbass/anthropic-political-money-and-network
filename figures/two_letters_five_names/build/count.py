"""Reads both letters, the money lines and the lobbying reports in data/ again and holds the page and its tables against them.
python3 -IB build/count.py --check     the last line is PASS or FAIL
python3 -IB build/count.py --write     builds the tables five_names and signers, README.md and LIMITS.md again"""
import hashlib,html,json,re,sys
from datetime import date
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
PIN={"data/center_for_responsible_innovation_990_2025.xml": "450eab5c6130c8ce2a2bfd0d2a02f3769adb53e97348f21268ef716ddd237da5",
 "data/lda_skyline_ai_policy_network.json": "d0a760910f9019681d56eeae9a88c5f494ab285ac85410f4d70f11805c535a7d",
 "data/letter_20260305.txt": "8da7d8e14a2e4a5b26f3d20ab7b01f4014c8112d422b31cb6d90b8ee06a2d9eb",
 "data/letter_20260305_page.html": "831bb37ef4d29a7e59d6fa440628c19a46aff7f1641c7dcab2763a0b2a770b5e",
 "data/letter_20261118.pdf": "cd75139f3fba59e34cc7d38472ee5ceb8c5f440d901dd165e6056ef2dd54c010",
 "data/letter_20261118.txt": "8bfde174a682718ecc7e242a996f9f7abfee236900320147f84ad9539d14c490",
 "data/money_lines.tsv": "c5a61c154109e62a6a898f5ae0b8d8898e06ad10a36ff8d464f992248200dabb",
 "data/roles.tsv": "1a498ba0c95a0db18cd8cc8bc9e0363d9a726ac4d47edc562cb7ef60462672f0"}  # filled when the page was built: the files that were read
def flat(t): return re.sub(r'\s+',' ',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"').replace('\u200b','').replace('\xa0',' ')).strip()
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); L=[(r+['']*99)[:len(L[0])] for r in L]
    return [dict(zip(L[0],r)) for r in L[1:]]
MO='January February March April May June July August September October November December'.split(); SH='Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()
def day(s): return f'{SH[int(s[5:7])-1]} {int(s[8:10])}, {s[:4]}'
usd=lambda n:f'${n:,}'
MAR,NOV='2026-03-05','2026-11-18'; FIVE='Brad Carson|Chris Stewart|Samuel Hammond|Randy Manner|Morgan Plummer'.split('|')
S={s['source_id']:s for s in rows('sources.tsv')}; Q={q['id']:q for q in rows('tables/quotations.tsv')}; M=rows('data/money_lines.tsv'); RO=rows('data/roles.tsv'); D=rows('tables/days.tsv')
# the letters
mt=(O/'data/letter_20260305.txt').read_text(); nt=(O/'data/letter_20261118.txt').read_text(); lda=json.loads((O/'data/lda_skyline_ai_policy_network.json').read_text())['results']
page=flat(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',(O/'data/letter_20260305_page.html').read_text(),flags=re.S))))
for l in mt.splitlines():
    if flat(l) and re.sub(r'\s','',flat(l)) not in re.sub(r'\s','',page): bad('the March text and the saved page differ: '+l[:80])
def sign(letter):
    if letter==MAR: L=[l for l in mt.split('Sincerely,\n')[1].split('*Signing')[0].split('\n') if l.strip()]
    else:                                                       # the footnotes at the end of page 2 stand between the names
        L=[]; foot=False
        for l in nt.split('Sincerely,')[1].replace('\f','').replace('\u200b','').split('\n'):
            if l.strip()=='4': foot=True
            if l.strip() and not foot:
                if re.match(r'\w+ \w+, ',l) or not L: L.append(l.strip())
                else: L[-1]+=' '+l.strip()
            if l.rstrip().endswith('artificial-intelligence.'): foot=False
    out=[]
    for l in L:
        n,w=l.strip().split(', ',1); out.append(dict(letter=letter,name=n.strip(),words=w.replace('*','').strip(),star='yes' if '*' in w else 'no'))
    return out
ALL=sign(MAR)+sign(NOV); by={(s['letter'],s['name']):s for s in ALL}
BODY=list(dict.fromkeys(m['body'] for m in M))
for s in ALL:
    s['role']='; '.join(r['role']+', '+r['group'] for r in RO if r['letter']==s['letter'] and r['name']==s['name'])
    s['body']=next((b for b in BODY if b in s['words']),''); f={}
    for m in M:
        if m['body']==s['body']: f.setdefault(m['paid_by'],[]).append(m)
    p=[]
    for k,v in f.items():
        y=sorted({m['year'] for m in v}); y=y[0] if len(y)==1 else f'{y[0]} to {y[-1]}'
        p.append(f"{k}: an investment, {y}, no sum given" if v[0]['amount_usd']=='' else f"{k}: {usd(sum(int(m['amount_usd']) for m in v))}, {y}"+(', announced' if v[0]['purpose'].startswith('announced') else ''))
    s['money']='; '.join(p); s['tie']='yes' if s['role'] or p else 'none found'
for r in RO:
    if (r['letter'],r['name']) not in by: bad('a role without a signature: '+r['name'])
g=lambda l,c:[s for s in ALL if s['letter']==l and c(s)]
# the charity's tax return: every name in Part VII is held against all signatures
CC='Center for Responsible Innovation'; tr=(O/'data/center_for_responsible_innovation_990_2025.xml').read_text(); P7=re.findall(r'<PersonNm>([^<]*)</PersonNm>\s*<TitleTxt>([^<]*)</TitleTxt>',tr)
if len(P7)<5 or '<TaxPeriodEndDt>2025-12-31<' not in tr: bad('the tax return of the charity')
if {s['name'] for s in ALL if s['name'].upper() in {n for n,_ in P7}}!={r['name'] for r in RO if r['group']==CC}: bad('the names in the tax return of the charity')
if dict(P7).get('DIANA BANKS THOMPSON')!=Q.get('E1',{}).get('words') or 'PRESIDENT' not in dict(P7).get('BRAD CARSON',''): bad('the titles in the tax return of the charity')
both=[n for n in dict.fromkeys(s['name'] for s in ALL) if (MAR,n) in by and (NOV,n) in by]
if set(both)!=set(FIVE): bad('the names on both letters: '+', '.join(both))
if not set(FIVE)<=set(both): print(*F,sep='\n'); print('FAIL'); sys.exit(1)   # the rest needs the five
# the lobbying reports
lda.sort(key=lambda x:x['dt_posted'])
for x in lda:
    if x['registrant']['name']!='SKYLINE CAPITOL LLC' or x['client']['name']!='AI POLICY NETWORK INC.' or not any((z['lobbyist']['first_name'],z['lobbyist']['last_name'])==('CHRIS','STEWART') for a in x['lobbying_activities'] for z in a['lobbyists']): bad('a lobbying report without Chris Stewart')
    if 'L1' in Q and not any(Q['L1']['words']==a['description'] for a in x['lobbying_activities']): bad('the sentence of the lobbying reports')
q1=[x for x in lda if (x['filing_year'],x['filing_period'],x['filing_type'])==(2026,'first_quarter','Q1')]
if len(q1)!=1 or q1[0]['income']!='45000.00' or q1[0]['dt_posted'][:10]!='2026-04-13' or q1[0]['filing_uuid'] not in S.get('L2',{'address':''})['address'] or len(q1[0]['lobbying_activities'])!=1 or q1[0]['lobbying_activities'][0]['description']!=Q.get('L4',{}).get('words') or len(q1[0]['lobbying_activities'][0]['lobbyists'])!=3 or Q.get('L3',{}).get('words') not in [z['lobbyist']['first_name'].title()+' '+z['lobbyist']['last_name'].title()+' '+(z['covered_position'] or '') for z in q1[0]['lobbying_activities'][0]['lobbyists']]: bad('the lobbying report of the first quarter of 2026')
if Q.get('L2',{}).get('words')!='18. Name of each individual who acted as a lobbyist in this issue area': bad('line 18 of the form')
if not any((x['filing_year'],x['filing_period'])==(2026,'first_quarter') for x in lda) or (lda[-1]['filing_year'],lda[-1]['filing_period'])!=(2026,'third_quarter'): bad('the quarters of the lobbying reports')
# the two tables that are computed
five=[['name','march_words','november_words']]+[[n,by[MAR,n]['words'],by[NOV,n]['words']] for n in FIVE]
HEAD='letter number name words_behind_the_name star_in_the_letter tie role body_with_money money'.split(); sg=[HEAD]
for l in (MAR,NOV):
    for i,s in enumerate(g(l,lambda s:1),1): sg.append([l,str(i),s['name'],s['words'],s['star'],s['tie'],s['role'],s['body'],s['money']])
TAB={'tables/five_names.tsv':five,'tables/signers.tsv':sg}
# the page
W={2:'Two',3:'Three',4:'Four',5:'Five',8:'eight'}; o=lambda s:day(s['letter'])[:-6]
cell=lambda t:t.replace('|','/').replace('*','\\*') or '\u2013'
def star(s): return s['words']+(' (with a star)' if s['star']=='yes' else '')
OUT={'Brad Carson':'Co-founder of Public First Action (both letters)','Chris Stewart':'Co-founder of Public First Action (both letters). Lobbyist for AI Policy Network, through Skyline Capitol (both letters)','Samuel Hammond':'Adviser of Americans for Responsible Innovation (November)','Randy Manner':'','Morgan Plummer':'Vice President of Policy, Americans for Responsible Innovation (March; the November letter prints it)'}
for s in ALL:                                                   # what the letters print of these roles
    if s['name'] in FIVE and ('Public First' in s['words'] or 'AI Policy Network' in s['words'] or 'dvis' in s['words'] or ('Responsible Innovation' in s['words'])!=(s['name']=='Brad Carson' or (s['letter'],s['name'])==(NOV,'Morgan Plummer'))): bad('the letters print another role: '+s['name'])
none,tied=lambda s:s['tie']!='yes',lambda s:s['tie']=='yes'
cnt=lambda t,c:f"| {t} | {len(g(MAR,c))} | {len(g(NOV,c))} |"
V=dict(n_mar=len(g(MAR,lambda s:1)),n_nov=len(g(NOV,lambda s:1)),n_all=len(ALL),n_both=W.get(len(both)),gap=(date.fromisoformat(MAR)-date.fromisoformat(D[0]['day'])).days,
 five_rows='\n'.join(f"| **{n}** | {cell(a)} | {cell(b)} | {OUT[n] or chr(8211)} |" for n,a,b in five[1:]),
 day_rows='\n'.join(f"| {day(d['day'])} | {d['what']} |" for d in D),
 count_rows='\n'.join([cnt('**No tie found**',none),cnt('A tie found',tied),cnt('of these, a role',lambda s:s['role']),cnt('of these, money to the body named',lambda s:s['money']),cnt('of these, both',lambda s:s['role'] and s['money']),cnt('**Signatures**',lambda s:1)]),
 none_rows='\n'.join(f"| {o(s)} | {s['name']} | {cell(star(s))} |" for s in ALL if none(s)),
 tie_rows='\n'.join(f"| {o(s)} | {s['name']} | {cell(star(s))} | {cell(s['role'])} | {cell(s['money'])} |" for s in ALL if tied(s)),
 none_mar=len(g(MAR,none)),none_nov=len(g(NOV,none)),any_mar=len(g(MAR,tied)),any_nov=len(g(NOV,tied)),
 any_mar_strict=len(g(MAR,lambda s:tied(s) and (s['role'] or s['body'] not in ('Public Citizen','Inflection AI')))),any_nov_strict=len(g(NOV,lambda s:tied(s) and (s['role'] or s['body']!='Hudson Institute'))),
 officers=W.get(len(g(MAR,lambda s:'(Ret.)' in s['words']))),stars=' and '.join(', '.join(s['name'] for s in g(MAR,lambda s:s['star']=='yes')).rsplit(', ',1)),
 n_lda=len(lda),lda_first=day(lda[0]['dt_posted']),lda_last=day(lda[-1]['dt_posted']))
def fill(n):
    def f(m):
        k=m.group(1)
        try: return Q[k[2:]]['words'] if k[:2]=='q:' else S[k[2:]]['address'] if k[:2]=='a:' else str(V[k])
        except KeyError: bad('a gap in the text: '+k); return '?'
    return re.sub(r'\{([^{}\n]+)\}',f,(O/'build'/n).read_text())
R,X=fill('README.template.md'),fill('LIMITS.template.md')
if '--write' in sys.argv:
    for n,t in TAB.items(): (O/n).write_text(''.join('\t'.join(r)+'\n' for r in t))
    (O/'README.md').write_text(R); (O/'LIMITS.md').write_text(X); print('written'); sys.exit(bool(F and print(*F,sep='\n')))
for n,t in TAB.items():
    got=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if len(got)!=len(t): bad(f'{n}: {len(got)-1} rows and not {len(t)-1}')
    for a,b in zip(got,t):
        if a!=b: bad(f'{n}: {a} and not {b}'[:300])
have=re.split(r'\n## Draw the cards? again\n',(O/'README.md').read_text())[0].rstrip().split('\n'); want=R.rstrip().split('\n')
if len(have)<3 or not (have[2]=='PICTURE_LINE_HERE' or re.fullmatch(r'!\[[^\]]{10,}\]\(CARD\.png\)',have[2])): bad('the picture line')
else: have[2]=want[2]
for n,a,b in (('README.md',have,want),('LIMITS.md',(O/'LIMITS.md').read_text().rstrip().split('\n'),X.rstrip().split('\n'))):
    if len(a)!=len(b): bad(f'{n}: {len(a)} lines and not {len(b)}')
    for i,(p,q) in enumerate(zip(a,b),1):
        if p!=q: bad(f'{n} line {i}: {p[:120]} ... and not ... {q[:120]}')
# passages
MT,NT=flat(mt),re.sub(r'(?<=[.])\d(?= )','',re.sub(r'(?<=China\.)3(?= )','',flat(nt)))
for k,q in Q.items():
    s=S.get(q['source_id'])
    if not s or q['address']!=s['address'] or q['sha256_of_the_saved_file']!=s['sha256_of_the_saved_file']: bad('address or sha256 of passage '+k); continue
    if day(q['day']) not in s['what'] and q['source_id'] not in ('L1','T1','I5'): bad('day of passage '+k)
    if q['who'] not in s['what'] and q['who'] not in q['where']: bad('who said passage '+k)
    if q['source_id']=='M1' and q['words'] not in MT or q['source_id']=='J1' and q['words'] not in NT: bad('not in the letter: '+k)
    if '{q:'+k+'}' not in ''.join((O/'build'/n).read_text() for n in ('README.template.md','LIMITS.template.md')): bad('a passage that no text uses: '+k)
words=[q['words'] for q in Q.values()]
for t in (R,X):
    for l in t.split('\n'):
        if l.startswith('> '):
            if l[2:] not in words: bad('a passage that is in no table: '+l[:80])
        elif not l.startswith('| '):
            for x in re.findall(r'"([^"]+)"',l):
                if x not in ('Public First','None found','none found','SI') and not any(x in w for w in words): bad('a passage that is in no table: '+x[:80])
for a in ('Public First','$20 million'):
    if a in MT or a in NT: bad('a letter does say '+a)
if 'Americans for Responsible Innovation' not in MT or 'Americans for Responsible Innovation' not in NT: bad('the control words')
if not (MT.count('Navy')>1 and 'Former Secretary of the Air Force' in MT and len(re.findall('Former Secretary of the Navy',MT))==2 and 'Former Director, CIA' in MT): bad('the former secretaries')
i,j=NT.find(Q['J1']['words']),NT.find(Q['J3']['words'])
if not 0<=i<NT.find(Q['J2']['words'])<j or MT.find(Q['M2']['words'])!=MT.find(Q['M1']['words'])+len(Q['M1']['words'])+1 or MT.find(Q['M3']['words'])!=MT.find(Q['M2']['words'])+len(Q['M2']['words'])+1: bad('the sentence before and after')
if [d['day'] for d in D]!=['2026-02-12',MAR,'2026-07-21',NOV] or R.count('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.')!=1 or '40 million' in R+X: bad('the four days')
for d in D:
    if day(d['day']) not in S.get(d['source_id'],{'what':''})['what']: bad('day and source: '+d['day'])
if R.count('](CARD_CLAIM.png)')!=1: bad('the line of the second card')
if 'November 18, 2026' not in NT or 'March 5, 2026' not in page: bad('the days of the letters')
if len(have[0])>232: bad('the first line is too long')
# a number typed in a text has to stand in a table, too
corpus=' '.join((O/n).read_text() for n in ('sources.tsv','tables/quotations.tsv','tables/days.tsv'))+' '.join(day(s['letter']) for s in ALL)
for n in ('README.template.md','LIMITS.template.md'):
    t=re.sub(r'\]\([^)]*\)|\{[^}]*\}|`[^`]*`|SHA-256','',(O/'build'/n).read_text())
    for x in re.findall(r'(?:%s) \d\d?(?!\d)'%'|'.join(map(re.escape,SH+MO)),t)+re.findall(r'\$\d[\d,]*',t):
        if x not in corpus and x!='Nov. 17': bad(f'{n}: a number that is in no table: {x}')
# files, sources, sums
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in PIN.items():
    if not (O/n).exists() or sha(O/n)!=h: bad('not the file that was read: '+n)
if len(PIN)!=8: bad('the list of the files that were read')
for k,s in S.items():
    if s['file_in_data'] and sha(O/s['file_in_data'])!=s['sha256_of_the_saved_file']: bad('sha256 of '+k)
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']) or not s['address'].startswith('https://') or not re.fullmatch(r'2026-1[12]-\d\d',s['day_read']): bad('source '+k)
for m in M+RO:
    if m['source_id'] not in S: bad('a line without a source: '+str(m)[:90])
for m in re.findall(r'\]\(((?!https:|#)[^)]+)\)',R+X):
    if m!='CARD_CLAIM.png' and not (O/m).exists(): bad('a link to nothing: '+m)     # the second card comes when the folder is finished
for p in O.rglob('*'):
    if p.is_file() and p.suffix in ('.md','.tsv','.txt','.html','.json') and re.search('/(home|mnt|tmp)/',p.read_text()): bad('a path of a computer in '+p.name)
if (O/'SHA256SUMS').exists():                                   # the finished folder has MANIFEST.sha256 in its place
    U=dict(reversed(l.split('  ',1)) for l in (O/'SHA256SUMS').read_text().splitlines()); fs={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}-{'SHA256SUMS'}
    if set(U)!=fs: bad('SHA256SUMS and the files: '+', '.join(sorted(set(U)^fs)))
    for f in fs&set(U):
        if sha(O/f)!=U[f]: bad('SHA256SUMS: '+f)
print('\n'.join('WRONG '+f for f in F) if F else f"{V['n_mar']} and {V['n_nov']} signatures, {len(both)} names on both letters, no tie found for {V['none_mar']} and {V['none_nov']}, {len(M)} money lines, {len(lda)} lobbying reports, {len(Q)} passages, {len(S)} sources"); print('FAIL' if F else 'PASS'); sys.exit(bool(F))
