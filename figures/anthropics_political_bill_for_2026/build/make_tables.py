"""Makes every table with numbers out of the raw papers.  tables(FOLDER) gives {name: (head, rows)}; python3 -IB build/make_tables.py FOLDER prints the sums."""
import collections,csv,html,json,re,sys
from pathlib import Path
STATE=dict(AR='Arkansas',AZ='Arizona',CA='California',CT='Connecticut',DE='Delaware',FL='Florida',GA='Georgia',IL='Illinois',IN='Indiana',MD='Maryland',MO='Missouri',NE='Nebraska',NV='Nevada',NY='New York',PA='Pennsylvania',SC='South Carolina',TN='Tennessee',WA='Washington State')
D,R,N='Democratic','Republican','not printed'
QN=dict(first_quarter=1,second_quarter=2,third_quarter=3,fourth_quarter=4)
tsv=lambda p:[dict(zip(l[0],x)) for l in [[y.split('\t') for y in p.read_text(encoding='utf-8').rstrip('\n').split('\n')]] for x in l[1:]]
usd=lambda v:f'{v:.2f}'
BALLOT=re.compile(r'Ballot Measure|Yes On Prop 1|Yes on RTM',re.I)
GROUP={'California Voter Education and Research Alliance':'a voter group','Copper State Values':'a political committee','Bay Area Legislative Leaders PAC':'a PAC that no officeholder controls, by its own reports','Courage PAC':'a PAC','Real Action PAC':'a PAC','AshPac':'a PAC'}
# receivers that the published list of the other states doesn't have: whose committee it is, by the register, and the paper on the party
MORE={'Friends of Jon Burns':'Jon Burns','James Burchett for House':'James Burchett','COMMITTEE TO ELECT BRUCE WILLIAMSON, INC':'Bruce Williamson','Friends of Todd Jones':'Todd Jones','Committee to Elect Jason Anavirtarte':'Jason Anavitarte','Brad for Georgia':'Brad Thomas','Sam for Georgia, Inc.':'Sam Park',
 'Kristine M. Reeves (Kristine Reeves)':'Kristine Reeves','Lauren Davis':'Lauren Davis','Jake Fey':'Jake Fey','Cindy Sinhi Kim Ryu (Cindy Ryu)':'Cindy Ryu','WATERS KEVIN R (Kevin Waters) - STATE REPRESENTATIVE LEG DISTRICT 17 - HOUSE 2026':'Kevin Waters','Paul Harris (Paul L Harris) - STATE SENATOR LEG DISTRICT 17 - SENATE 2028':'Paul Harris',
 'Friends of Barbara Hernandez':'Barbara Hernandez','Friends of Dave Koehler':'Dave Koehler','Committee to Elect Will Guzzardi':'Will Guzzardi','Friends of Robert "Bob" Rita':'Bob Rita','Friends of Nicole Poore':'Nicole Poore','Minor-Brown for 17th District':'Melissa Minor-Brown','Qi, Lily Friends of':'Lily Qi','Jackson, Carl Citizens for':'Carl Jackson',
 'Nicole Jeanette Cannizzaro \u00b7 Attorney General':'Nicole Cannizzaro','G. Murrell Smith Jr':'Murrell Smith','Micajah Caskey IV':'Micah Caskey','Brandon Guffey':'Brandon Guffey','Wm. Weston Newton':'Weston Newton'}
PARTY_NAME=re.compile(r'\b(Democratic|Democrats|Republican|Democrat)\b',re.I)


def printed(r,raw):
    """the giver and the giver's town as the line prints them; no street"""
    l=raw['line']; town='San Francisco, CA' if re.search('san francisco',l,re.I) else 'Pasadena, CA' if 'Pasadena' in l else '-'
    return r['donor'].split(' [filer')[0].replace(' (Tennessee PAC)',''),town


def gifts(P):
    raw={j['source_key']:j for j in map(json.loads,(P/'register_lines.jsonl').read_text(encoding='utf-8').strip().splitlines())}
    norm=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\[.*?(\]|$)|\(office as filed.*','',s).lower())
    known={(r['state'],norm(r['recipient_as_filed'])):r['party'] for r in tsv(P/'public_other_states.tsv') if r['party'] in (D,R)}
    os_={(r['state'],r['name']):(r['party'],r['address']) for r in tsv(P/'openstates_lines.tsv')}
    wa={r['filer']:(r['affiliation_as_printed'].split()[0],r['address']) for r in tsv(P/'washington_committees.tsv')}
    stumbo=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',html.unescape((P/'wikipedia_stumbo.html').read_text(encoding='utf-8'))))
    out,left=[],[]
    for r in tsv(P/'state_ledger_lines.tsv'):
        if r['channel']=='funding': continue
        st,to,v=r['state'],re.sub(r' \(office as filed.*| \[C?\d+\]','',r['recipient']).strip().replace('""','"').strip('"'),float(r['signed_usd'])
        assert raw[r['source_key']]['usd']==r['signed_usd']; who,town=printed(r,raw[r['source_key']])
        how='check returned' if r['flow']=='return' else "paid out by the company's own PAC there, which the company alone filled" if r['channel']=='pac' else "only in the company's own report" if r['side']=='payment' else "in the receiver's report"
        base=[r['date'],STATE[st],to]; tail=[usd(v),who,town,how,r['report_id'] or '-',r['url'].split(' (')[0]]
        if st=='CT': left.append(base+[usd(v),who,town,'paid for advertising in a program book, not a gift',tail[-1]]); continue
        if st=='PA': left.append(base+[usd(v),who,town,"the register prints no address of the giver, so it isn't certain that it's the company",tail[-1]]); continue
        if BALLOT.search(to): out.append(base+['ballot measure','-','-']+tail); continue
        if to in GROUP: out.append(base+['group','-',GROUP[to]]+tail); continue
        k=(STATE[st],norm(to if to!='Benjamin Watson' else 'Watson, Benjamin')); w=wa.get(to)
        if st=='CA': assert to.lower() in {x['campaign_or_committee_as_filed'].lower() for x in tsv(P/'public_california.tsv')} or to in ('Reyes for Attorney General 2030',),to; p=(D,"the published list of California's gifts, or the party's own name")
        elif st in ('TN','FL'): p=(R,"the published lists of Tennessee's and Florida's gifts")
        elif w: p=(w[0],"the state's register of committees")
        elif to in MORE: p=(os_[st,MORE[to]][0],'Open States, the list of lawmakers')
        elif to=='David Stumbo': assert 'become the Republican nominee for attorney general of South Carolina' in stumbo; p=(R,'Wikipedia, read Dec. 27, 2026')
        elif k in known: p=(known[k],'the published list of the other states')
        elif PARTY_NAME.search(to): p=({'d':D,'r':R}[PARTY_NAME.search(to)[0][0].lower()],'its own name')
        else: p=(N,'-')
        out.append(base+['party or candidate',*p]+tail)
    for r in tsv(P/'irs_checks_from_anthropic.tsv'):
        row=[r['day'],'Internal Revenue Service',r['group']]
        if r['group']=='GOPAC': left.append(row+[r['dollars'],r['giver_as_printed'],r['city'].title()+', '+r['state'],'the form prints an address in Florida, where all others print San Francisco; most likely the company','https://forms.irs.gov/app/pod/dataDownload/fullData']); continue
        assert r['city'].lower()=='san francisco'
        out.append(row+['party or candidate',r['side'],'the national group of that party for state elections',r['dollars'],r['giver_as_printed'],'San Francisco, CA',"in the receiver's report",'Form 8872, '+r['form'],'https://forms.irs.gov/app/pod/dataDownload/fullData'])
    left+=[list(r.values()) for r in tsv(P/'left_out_more.tsv')]
    return sorted(out,key=lambda x:(x[0],x[1],x[2],x[6])),sorted(left,key=lambda x:(x[0],x[1],x[2],float(x[3])))


GH=['day','register','given_to_as_printed','kind','party','party_by','dollars','giver_as_printed','town_of_the_giver_as_printed','how_it_stands_there','report','address']
def load(P,who):
    s={}
    for f in sorted(P.glob(who)):
        for r in json.loads(f.read_text(encoding='utf-8'))['results']: s[r['filing_uuid']]=r
    return s.values()
PRINT=lambda u:f'https://lda.gov/filings/public/filing/{u}/print/'


def tables(P):
    P=Path(P); G,L=gifts(P); T={'state_gifts.tsv':(GH,G),'left_out.tsv':(['day','register','given_to_as_printed','dollars','giver_as_printed','town_of_the_giver_as_printed','why','address'],L)}
    own={}
    for r in sorted(load(P,'lda_anthropic_*.json'),key=lambda r:r['dt_posted']):
        if r['registrant']['name']=='ANTHROPIC' and r['expenses']: own[r['filing_year'],QN[r['filing_period']]]=r        # an amended report takes the place of the first
    T['lobbying_washington.tsv']=(['year','quarter','dollars','report','filed','address'],[[str(y),str(q),usd(float(r['expenses'])),r['filing_type_display'],r['dt_posted'][:10],PRINT(r['filing_uuid'])] for (y,q),r in sorted(own.items())])
    names=collections.defaultdict(set)
    for r in load(P,'lda_anthropic_2026_*.json'):
        if r['filing_period']=='third_quarter':
            for a in r['lobbying_activities']:
                for l in a['lobbyists']: names[' '.join((l['lobbyist']['first_name']+' '+re.sub(r'\(.*?\)','',l['lobbyist']['last_name'])).split()).upper()].add(r['registrant']['name'])
    T['names_july_to_september_2026.tsv']=(['lobbyist','on_the_report_of'],[[n,'; '.join(sorted(f))] for n,f in sorted(names.items())])
    C=[]
    for c,g,reg in (('Meta','other_meta_2026_*.json','META PLATFORMS'),('Google','other_google_2026_*.json','GOOGLE CLIENT'),('Anthropic','lda_anthropic_2026_*.json','ANTHROPIC'),('OpenAI','other_openai_2026_*.json','OPENAI')):
        q={}
        for r in sorted(load(P,g),key=lambda r:r['dt_posted']):
            if r['registrant']['name'].startswith(reg) and r['expenses']: q[QN[r['filing_period']]]=float(r['expenses'])
        assert sorted(q)==[1,2,3],c; C.append([c]+[usd(q[i]) for i in (1,2,3)]+[usd(sum(q.values()))])
    T['four_companies_lobbying_2026.tsv']=(['company','january_to_march','april_to_june','july_to_september','together'],C)
    s=collections.defaultdict(float)
    for r in G:
        if r[3]=='party or candidate': s['The parties\u2019 national groups for state elections'.replace('\u2019',"'") if r[1].startswith('Internal') else r[1],r[4]]+=float(r[6])
    pl=sorted({a for a,_ in s},key=lambda a:(-sum(v for (b,_),v in s.items() if b==a),a))
    T['by_state_and_party.tsv']=(['place','democratic','republican','party_not_printed'],[[a]+[usd(s[a,p]) for p in (D,R,N)] for a in pl])
    z=collections.defaultdict(lambda:[0,0.0])
    for r in G: z[r[2],r[1],r[3],r[4]][0]+=1; z[r[2],r[1],r[3],r[4]][1]+=float(r[6])
    T['receivers.tsv']=(['receiver_as_printed','register','kind','party','lines','dollars'],[[*q,str(n),usd(v)] for q,(n,v) in sorted(z.items(),key=lambda x:(-x[1][1],x[0]))])
    first={}
    for r in G: first.setdefault(r[1],r[11])
    first['California']='https://campaignfinance.cdn.sos.ca.gov/dbwebexport.zip'
    T['registers.tsv']=(['register','lines','first_day','last_day','parties_candidates_party_groups','ballot_measures','other_groups','address_of_the_register_or_of_its_first_report_here'],[[g,str(sum(r[1]==g for r in G)),min(r[0] for r in G if r[1]==g),max(r[0] for r in G if r[1]==g)]+[usd(sum(float(r[6]) for r in G if r[1]==g and r[3]==x)) for x in ('party or candidate','ballot measure','group')]+[first[g]] for g in sorted(first)])
    k=lambda x:sum(float(r[6]) for r in G if r[3]==x); lob=sum(float(r[2]) for r in T['lobbying_washington.tsv'][1] if r[0]=='2026')
    B=[['Announced for Public First Action',40000000.0,'announced, February 12 and July 21, 2026'],['Parties, candidates and party groups in the states',k('party or candidate'),'in the registers'],['Lobbying Washington',lob,"in the company's reports, January to September 2026"],['Ballot measures in California',k('ballot measure'),'in the registers'],['Other groups in the states',k('group'),'in the registers']]
    T['the_bill.tsv']=(['what','dollars','how_we_know'],[[a,usd(b),c] for a,b,c in B]+[['Together',usd(sum(b for _,b,_ in B)),'-']])
    return T


if __name__=='__main__':
    T=tables(sys.argv[1])
    for n in ('the_bill.tsv','by_state_and_party.tsv','four_companies_lobbying_2026.tsv','left_out.tsv'): print(n); [print('  ',*r[:7],sep=' | ') for r in T[n][1]]
    tot=float(T['the_bill.tsv'][1][-1][1]); print('a day',tot/365,'| gifts',len(T['state_gifts.tsv'][1]),'| names',len(T['names_july_to_september_2026.tsv'][1]))
    for r in T['state_gifts.tsv'][1]:
        if r[4]==N or r[3]!='party or candidate' or r[8]=='-' and 'only in' not in r[9] and 'PAC' not in r[9]: print('LOOK',*r[:10],sep=' | ')
