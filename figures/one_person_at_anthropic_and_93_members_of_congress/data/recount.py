"""Counts again who gave how much to committees tied to how many of the 533 members, and compares 21 employers.
python3 recount.py FOLDER        FOLDER is a clone of https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts"""
import csv,sys,re,collections as C
from pathlib import Path
R=Path(sys.argv[1]); P=R/'figures/PN3-note-on-the-members-table-corrected-on-dec-18'; rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8'),delimiter='\t'))
M={r['member_key']:r for r in rd(R/'data/members/members.tsv')}; G=[r for r in rd(P/'employee_gifts.tsv') if r['date']>='2025']
cents=lambda v:round(float(v)*100)
def spread(rows,who,usd):                         # {person: {member: cents}}
    S=C.defaultdict(lambda:C.defaultdict(int))
    for r in rows: S[who(r)][r['member_key']]+=cents(r[usd])
    return S
A=spread(G,lambda r:r['name_on_cards'],'usd'); top=max(A,key=lambda k:len([1 for v in A[k].values() if v>0])); one=A[top]
kinds=C.defaultdict(lambda:[0,0]); mine=[r for r in G if r['name_on_cards']==top]
for r in mine: kinds[r['kind']][0]+=1; kinds[r['kind']][1]+=cents(r['usd'])
print(len(M),'members;',len(mine),'gifts,',sum(one.values())/100,'dollars,',len(one),'members,',C.Counter(M[k]['party'] for k in one),min(r['date'] for r in mine),max(r['date'] for r in mine),{k:(n,u/100) for k,(n,u) in kinds.items()})
only={k for k in one if all(r['allocation_type']=='share' for r in mine if r['member_key']==k)}; print('only by a share of a joint fund:',len(only),'; with at least $7,000:',sum(v>=700000 for v in one.values()))
four=sorted(A,key=lambda k:-len([1 for v in A[k].values() if v>0]))[:4]; u=set().union(*({m for m,v in A[k].items() if v>0} for k in four)); print('four with the most members:',[len([1 for v in A[k].values() if v>0]) for k in four],'together',len(u),f'{len(u)/len(M):.1%}')
ONE={('microsoft','SMITH,BRAD'):'SMITH,BRADFORD'}      # Microsoft's president stands in the reports under two spellings, with one city and one job
E=[r for i in '1234' for r in rd(R/f'data/controls/employee_lines/part-0{i}.tsv') if r['channel']=='employees' and r['date']>='2025']
out=[]; big=[]; NAME=dict(line.split('=') for line in 'anthropic=Anthropic|microsoft=Microsoft|google=Google|goldman_sachs=Goldman Sachs|comcast=Comcast|jpmorgan_chase=JPMorgan Chase|amazon=Amazon|att=AT&T|meta=Meta|apple=Apple|qualcomm=Qualcomm|amd=AMD|intel=Intel|nvidia=Nvidia|openai=OpenAI|broadcom=Broadcom|boeing=Boeing|lockheed_martin=Lockheed Martin|walmart=Walmart|pfizer=Pfizer|micron=Micron'.split('|'))
for way,who in (('the study\'s key',lambda r:(r['company'],ONE.get((r['company'],r['giver_id']),r['giver_id']))),('last name and first word of the first name',lambda r:(r['company'],re.sub(r'[^A-Z, ]','',r['giver'].upper()).split(',')[0].strip(),(re.sub(r'[^A-Z, ]','',r['giver'].upper()).split(',')+[''])[1].split()[:1] and (re.sub(r'[^A-Z, ]','',r['giver'].upper()).split(',')+[''])[1].split()[0]))):
    S=spread(E,who,'dollars'); T=[(sum(m.values()),len([1 for v in m.values() if v>0]),k) for k,m in S.items()]; W=C.defaultdict(list); [W[k[0]].append((s,n,k)) for s,n,k in T]
    print('---',way,':',len(T),'names at',len(W),'employers; the five largest sums:',[(k[0],s/100,n) for s,n,k in sorted(T,reverse=True)[:5]])
    if way.startswith('the'):
        for c,L in W.items():
            a=max(L); b=max(L,key=lambda x:(x[1],x[0])); big+=[(s,n,c) for s,n,k in L]; out.append((c,len(L),a[0],a[1],b[1],b[0]))
if len(sys.argv)>2:
    D=Path(sys.argv[2]); f=lambda c:f'{c/100:.2f}'.removesuffix('.00')
    (D/'the_93_members.tsv').write_text('member\tparty\tchamber\tusd\n'+''.join(f"{M[k]['name']}\t{M[k]['party']}\t{M[k]['chamber']}\t{f(v)}\n" for k,v in sorted(one.items(),key=lambda x:(-x[1],M[x[0]]['name']))),encoding='utf-8')
    (D/'where_the_money_went.tsv').write_text('kind\tgifts\tusd\n'+''.join(f'{n}\t{kinds[k][0]}\t{f(kinds[k][1])}\n' for n,k in (('campaigns','campaign committee'),('PACs on the side','leadership PAC'),('joint funds','joint fundraising committee'))),encoding='utf-8')
    (D/'the_21_employers.tsv').write_text('employer\tnames\tmost_usd_from_one_person\tmembers_of_that_person\tmost_members_of_one_person\tusd_of_that_person\n'+''.join(f'{NAME[c]}\t{n}\t{f(a)}\t{b}\t{d}\t{f(e)}\n' for c,n,a,b,d,e in sorted(out,key=lambda x:-x[2])),encoding='utf-8')
    (D/'the_ten_largest.tsv').write_text('place\temployer\tusd\tmembers\n'+''.join(f'{i+1}\t{NAME[c]}\t{f(s)}\t{n}\n' for i,(s,n,c) in enumerate(sorted(big,reverse=True)[:10])),encoding='utf-8')
    (D/'the_93_by_state.tsv').write_text('state\tmember\tparty\tchamber\tusd\n'+''.join(f"{M[k]['state']}\t{M[k]['name']}\t{M[k]['party']}\t{M[k]['chamber']}\t{f(v)}\n" for k,v in sorted(one.items(),key=lambda x:(M[x[0]]['state'],-x[1],M[x[0]]['name']))),encoding='utf-8')
