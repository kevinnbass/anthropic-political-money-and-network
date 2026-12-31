"""Adds up every table of this page and holds the page against the results.  python3 -IB build/count.py --check"""
import csv,hashlib,re,sys
from collections import Counter,defaultdict
from pathlib import Path
O=Path(__file__).resolve().parent.parent; bad=[]
def T(n): return list(csv.DictReader(open(O/n,encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE))
def ok(c,m):
    if not c: bad.append(m)
S=lambda r,k='dollars':sum(float(x[k]) for x in r); m=lambda v:f'{v:,.0f}'; norm=lambda s:re.sub(r'\s+',' ',s)
ca,tn,fl,tx,cg,ot=[T(f'tables/{n}.tsv') for n in('california','tennessee','florida','texas','congress_pac','other_states')]
ros={r['name']:r for r in T('tables/california_legislature_2026-08-28.tsv')}; law=[r for r in ca if r['kind']=='lawmaker']; pty=[r for r in ca if r['kind']=='party']; ag=[r for r in ca if r['kind']=='attorney general']
for r in law: ok(r['name'] in ros and (ros[r['name']]['party'],ros[r['name']]['chamber'],ros[r['name']]['district'])==(r['party'],r['chamber'],r['district']),f'roster {r["name"]}')
ok(all(r['party']=='Democratic' for r in ca) and len(law)+len(pty)+len(ag)==len(ca) and len(ag)==1,'party in California'); ok(all('Democrat' in r['campaign_or_committee_as_filed'].title() for r in pty),'party committees')
names={r['name'] for r in law}; state=[r for r in pty if 'California Democratic Party' in r['campaign_or_committee_as_filed']]; county=[r for r in pty if r not in state]
# the politicians' own filings
raw=T('data/california_politicians_filings.tsv'); have=defaultdict(float)
for x in raw: have[(x['filing'],x['date'],x['campaign_or_committee'])]+=max(float(x['dollars']),0)
for r in ca:
    if r['filing_of_the_receiver']: ok(abs(have.get((r['filing_of_the_receiver'],r['date'],r['campaign_or_committee_as_filed']),0)-float(r['dollars']))<.01,f'receiver {r["date"]} {r["campaign_or_committee_as_filed"]}')
back=[(x['date'],-float(x['dollars'])) for x in raw if float(x['dollars'])<0]; ok(sorted(back)==[('2026-08-09',9800.0),('2026-08-13',3000.0)],'returns'); ok(sorted((r['came_back_on'],float(r['dollars'])) for r in ca if r['came_back_on'])==sorted(back),'returns in the table')
# the company's own reports
f635,f461,f497=[T(f'data/anthropic_form_{n}.tsv') for n in('635','461','497')]; summer=[r for r in law if r['date']<'2026-09']
ok(S(f635)==180900 and len(f635)==50 and S(f461)==46500 and len(f461)==11 and S(summer)==S(f635)+S(f461),'the two sides')
own=Counter((x['form']+' '+x['filing'],x['date'],float(x['dollars'])) for x in f635+f461+f497); use=Counter((r['report_of_the_company'],r['date_in_the_companys_report'],float(r['dollars'])) for r in ca if r['report_of_the_company'])
ok(all(own[k]>=v for k,v in use.items()),'a line of the company is missing'); ok(sum(1 for r in ca if not r['filing_of_the_receiver'])==4 and sum(1 for r in ca if not r['report_of_the_company'])==3,'one side only')
oct_=[r for r in law if r['date']=='2026-10-30']; ok(len(oct_)==10 and {r['name'] for r in oct_}<=names,'October')
# Florida and Tennessee from the registers
reg=[l.split('\t') for l in (O/'data/florida_register_2026-12-23.txt').read_text(encoding='latin1').splitlines()[1:] if l.count('\t')>4]
ok(sorted((x[1][6:]+'-'+x[1][:2]+'-'+x[1][3:5],re.sub(r' \((PAC|PAP|PTY)\)$','',x[0]),float(x[2])) for x in reg)==sorted((r['date'],r['committee_as_printed'],float(r['dollars'])) for r in fl),'Florida register')
rep=[]; paid=0
for n in('129583','130882'):
    for l in (O/f'data/tennessee_report_{n}.txt').read_text().splitlines():
        k=re.search(r'\| (\d\d)/(\d\d)/(2026) \| \$([\d,]+\.\d\d)$',l)
        if k:
            a=float(k[4].replace(',',''))
            if l.startswith('ANTHROPIC PBC'): paid+=a
            else: rep.append((f'{k[3]}-{k[1]}-{k[2]}',a,n))
ok(sorted(rep)==sorted((r['date'],float(r['dollars']),r['report']) for r in tn) and paid==S(tn),'Tennessee reports'); ok(all(r['party']=='Republican' for r in tn+fl+tx),'party in Tennessee, Florida, Texas')
two=T('tables/florida_two_pairs.tsv'); ok(all(x['reported_total']==x['sum_of_the_entries_with_both'] for x in two) and len(two)==2,'two pairs')
# the card's table
W=T('tables/by_state.tsv'); ok([(r['state'],r['party'],float(r['dollars'])) for r in W]==[('California','Democrats',S(ca)),('California','Republicans',0.0),('Tennessee','Democrats',0.0),('Tennessee','Republicans',S(tn)),('Florida','Democrats',0.0),('Florida','Republicans',S(fl))],'by_state')
who=T('tables/who_runs_the_state.tsv'); ok([(r['state'],r['governor'],r['who_runs_it']) for r in who]==[('California','Democrat','Democrats'),('Tennessee','Republican','Republicans'),('Florida','Republican','Republicans')] and all((int(r['house_democrats'])>int(r['house_republicans']) and int(r['senate_democrats'])>int(r['senate_republicans']))==(r['who_runs_it']=='Democrats') for r in who),'who runs')
# other companies, votes, the rest
oc=defaultdict(lambda:defaultdict(set))
for x in T('tables/companies_california_2026.tsv'):
    if float(x['dollars'])>0: oc[x['company']][x['party']].add(x['lawmaker'])
cmp_=T('tables/companies_compared.tsv'); ok(all((int(r['democrats']),int(r['republicans']))==(len(oc[r['company']]['Democratic']),len(oc[r['company']]['Republican'])) for r in cmp_) and len(cmp_)==5 and oc['Anthropic']['Democratic']==names,'companies')
v=Counter((r['state'],r['chamber'],r['party'],r['vote']) for r in T('tables/two_votes.tsv')); a,s=v['California','Assembly','Republican','yes'],v['California','Senate','Republican','yes']
fy=sum(n for k,n in v.items() if k[0]=='Florida' and k[3]=='yes'); ok(fy==37 and v['Florida','Senate','Republican','no']==1 and not any(k[0]=='Florida' and k[2]=='Democratic' and k[3]!='yes' for k in v) and v['Florida','Senate','Democratic','yes']==12,'Florida vote')
o=defaultdict(float)
for r in ot: o[(r['state'],r['party'])]+=float(r['dollars'])
c=Counter(r['party'] for r in cg); R=Counter(r['party'] for r in ros.values()); t=norm((O/'README.md').read_text(encoding='utf8')); l=norm((O/'LIMITS.md').read_text(encoding='utf8'))
must=[f'# Anthropic gave ${m(S(ca))} to Democrats and nothing to Republicans in California. In Tennessee and Florida it gave ${m(S(tn)+S(fl))} to Republicans and nothing to Democrats',f'| California | Democrats | ${m(S(ca))} | $0 |',f'| Tennessee | Republicans | $0 | ${m(S(tn))} |',f'| Florida | Republicans | $0 | ${m(S(fl))} |',
f'| {len(names)} lawmakers, all Democrats, {len(law)} checks on June 2, July 23, August 4 and October 30 | ${m(S(law))} |','| Rob Bonta, the attorney general, July 23 | $9,800 |',f'| California Democratic Party, August 5, October 29 and November 2 | ${m(S(state))} |',f'| Five Democratic county parties, October 29 | ${m(S(county))} |',f'| **Together** | **${m(S(ca))}** |',
f'had {R["Democratic"]} Democrats and {R["Republican"]} Republicans, and one seat was empty',f'{len(names)} of the Democrats have a check from Anthropic, and none of the Republicans',f'both have the same ${m(S(summer))} for lawmakers: $46,500 in','$180,900 in its report as an employer of lobbyists',"$12,800 together: Rob Bonta's on August 9, and $3,000 from Senator Sasha Renée Pérez on August 13",
*[f'| {r["company"]} | {r["democrats"]} | {r["republicans"]} |' for r in cmp_],f'paid ${m(paid)} into it','all of it in twelve payments','$250,000 to the Tennessee Freedom Fund','$75,000 to the PAC of Speaker Cameron Sexton','$50,000 to each of the two Republican caucuses','$105,000 to other Republican lawmakers','Eleven checks between August 14 and September 22, all to Republicans: $100,000 each','$115,000 to committees of five Republican lawmakers',
'reported $72,500 for August 15 to 21, the sum of its five entries','reported $115,417,950.98 for August 14 to October 29, the sum of its 423 entries',f'**{a+s} Republicans voted for it,** {s} in the Senate and {a} in the Assembly. On October 30 the company wrote ten more checks','The Senate passed it 37 to 1. **Every Democrat voted for it,** and the one vote against it was a Republican',"The gifts to Florida's Republicans begin on August 14",
f'it paid out ${m(S(tx))}, all to Republicans, $200,000 of it to Governor Greg Abbott','Abbott lost the election of November 3 to Gina Hinojosa, a Democrat',f'gave to {c["Republican"]} Republicans and {c["Democratic"]} Democrats',f'Illinois (Democrats ${m(o["Illinois","Democratic"])}, Republicans ${m(o["Illinois","Republican"])}), Washington State (${m(o["Washington State","Democratic"])} and ${m(o["Washington State","Republican"])}), Georgia (${m(o["Georgia","Democratic"])} and ${m(o["Georgia","Republican"])}), Arkansas (${m(o["Arkansas","Democratic"])} and ${m(o["Arkansas","Republican"])}) and Indiana (${m(o["Indiana","Democratic"])} and ${m(o["Indiana","Republican"])})',f'Maryland, ${m(o["Maryland","Democratic"])} to Democrats, and Nebraska, ${m(o["Nebraska","Republican"])} to the attorney general, a Republican. None of these states has as much as Florida','**It is no rule for all states.** In Washington State, which Democrats run, it gave about the same to both parties, and in Illinois, Georgia and Arkansas both parties got money, too','as the three states had them in their public registers by December 21, 2026','politicians reported by December 21, 2026.](CARD.png)','The gifts are legal and stand in public filings.',
'These are gifts of the company','This money is not the company','Six people who work there filled']
np=[r for r in ot if r['party']=='not placed']; ok(not o['Maryland','Republican'] and not o['Nebraska','Democratic'] and max(sum(float(r['dollars']) for r in ot if r['state']==z) for z in {r['state'] for r in ot})<S(fl) and len(np)==4 and round(S(np))==16728,'the other states'); g=lambda f:sum(1 for _ in f); ok(len(tn)==12 and len(fl)==11 and min(r['date'] for r in fl)=='2026-08-14' and max(r['date'] for r in fl)=='2026-09-22','days'); ok(sum(float(r['dollars']) for r in fl if r['whose'].startswith(('Rep.','Sen.')))==115000 and len({r['whose'] for r in fl if r['whose'].startswith(('Rep.','Sen.'))})==5,'five lawmakers')
ok(sum(float(r['dollars']) for r in tn if r['payee_as_printed'] not in('TENNESSEE FREEDOM FUND','CAM PAC','HOUSE REPUBLICAN CAUCUS','TENNESSEE SENATE REPUBLICAN CAUCUS'))==105000,'105,000'); nc=T('tables/california_not_counted.tsv'); ok(sum(float(r['dollars']) for r in nc if 'ballot' in r['why'])==1250000,'ballot')
for x in must: ok(norm(x) in t,'README lacks: '+x[:90])
for x in('No page here says why anybody got a check','not those of its employees','ends on October 24','It is no rule for all states','Five other states have gifts to both parties','Four small gifts could not be placed with a party, $16,728 together','$12,500 to the Bay Area Legislative Leaders PAC','$150,000 to a voter group and $1,250,000 for three ballot measures','What Anthropic thought of the bill in Florida isn\'t on record here','is not counted as a Democrat','differ by up to three',"Four lawmakers' checks stand only in the company's report",'two of the ten checks of October 30'): ok(x in l,'LIMITS lacks: '+x)
for q in T('tables/quotations.tsv'):
    if q['on_the_page']=='yes': ok(norm(q['words']) in t,'quotation '+q['id'])
sids={x['source_id'] for x in T('sources.tsv')}; ok(all(q['source_id'] in sids for q in T('tables/quotations.tsv')),'a source is missing')
allowed=set(re.findall(r'\$[\d,]+(?:\.\d\d)?',' '.join(must)))|{'$9,800','$3,000'}; ok(set(re.findall(r'\$[\d,]+(?:\.\d\d)?(?<!,)',t))<=allowed|{x.rstrip(',') for x in allowed}|{'$25,000','$100,000'},'a sum on the page that is not counted: '+str(set(re.findall(r'\$[\d,]+(?:\.\d\d)?(?<!,)',t))-allowed))
if (O/'SHA256SUMS').exists():
    for line in (O/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ',1); p=O/n
        if n!='README.md' and p.exists(): ok(hashlib.sha256(p.read_bytes()).hexdigest()==h,'changed: '+n)
print(f'{len(names)} lawmakers, ${m(S(ca))} in California, ${m(S(tn))} in Tennessee, ${m(S(fl))} in Florida, {a+s} Republicans for SB 813, {len(T("tables/quotations.tsv"))} quotations')
if bad: sys.exit('count: FAIL '+' | '.join(bad[:6]))
print('count: PASS')
