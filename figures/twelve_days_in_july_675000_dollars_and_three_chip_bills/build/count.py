"""Check the coded extracts, cited documents, geometry, pixels and file inventory offline."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
import re
from statistics import median
import sys
import xml.etree.ElementTree as ET
from PIL import ImageColor

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT, T, digest, require, render, rows, sources, table

DAY='2026-07-23'
START='2026-07-13'
END='2026-07-24'
W='Roger F. Wicker'
S='Tim Scott'
FUND='ONE TEAM SENATE MAJORITY'
def money(group):
    return sum(Decimal(r['dollars']) for r in group)

def receipts():
    g=table('the_12')
    require(list(g[0])==['day','giver','first_receiver','committee_id','dollars','report'],'receipt columns')
    require(money(g)==Decimal('674892.55') and len(g)==49,'49 July receipts must sum to $674,892.55')
    require(round(money(g))==674893 and round(money(g),-3)==675000,'rounding')
    require(all(re.fullmatch(r'G\d{3}( or G\d{3})?',r['giver']) for r in g),'giver codes')
    codes=lambda group:{v for r in group for v in r['giver'].split(' or ')}
    pairs=Counter((r['giver'],r['day'],r['dollars']) for r in g if ' or ' in r['giver'])
    require(len(codes(g))==20 and len(pairs)==3 and set(pairs.values())=={2},'coded pairs')
    require((min(r['day'] for r in g),max(r['day'] for r in g))==(START,END),'receipt dates')
    opening=[r for r in g if r['day']==START]
    require(money(opening)==156500 and money(r for r in opening if r['first_receiver']==FUND)==114000
            and money(r for r in opening if r['first_receiver']=='TIM SCOTT VICTORY FUND')==42500,'July 13 split')
    reports={
        'C00897918':(2024256,FUND,'One Team',Decimal('470392.55'),24),
        'C00776526':(2026545,'TIM SCOTT VICTORY FUND',S,59500,7),
        'C00609255':(2023863,'SULLIVAN VICTORY','Dan Sullivan',51000,3),
        'C00774703':(2022366,'COTTON MAJORITY COMMITTEE','Tom Cotton',50000,4),
        'C00492785':(2025655,'TED CRUZ FOR SENATE','Ted Cruz',7000,1),
        'C00443218':(2025759,'WICKER FOR SENATE',W,22000,7),
        'C00368696':(2025716,'RESPONSIBILITY AND FREEDOM WORK PAC (RFWPAC)',W,15000,3)}
    groups=defaultdict(list)
    for key,(no,first,receiver,dollars,count) in reports.items():
        group=[r for r in g if r['committee_id']==key]
        require(len(group)==count and money(group)==dollars and all(r['first_receiver']==first and
            r['report']==f'https://docquery.fec.gov/dcdev/posted/{no}.fec' for r in group),'first receipt '+key)
        groups[receiver].extend(group)
    joint=sum(money(groups[k]) for k in ('One Team',S,'Dan Sullivan','Tom Cotton'))
    require(joint==Decimal('630892.55') and round(joint)==630893 and money(g)-joint==44000,'joint and direct')
    senators=table('senators')
    name,before,during,n,after=senators[0]
    require(name=='by_the_fund_that_took_the_gift_in','senator columns')
    people={r[name]:r for r in senators}
    require(sum(int(r[before]) for r in senators)==735000 and sum(int(r[during]) for r in senators)==674893,'periods')
    for r in senators:
        group=groups['One Team' if r[name].startswith('One Team') else r[name]]
        require(round(money(group))==int(r[during]) and len(codes(group))==int(r[n]),'first receiver '+r[name])
    require(all(people[k][before]=='0' for k in (S,W)) and int(people[S][after])+59500==75000
            and int(people[W][after])==75000,'before and after')
    nrsc=next(row for k,row in people.items() if 'given directly' in k)
    require((int(nrsc[before]),int(nrsc[during]))==(147900,0),'direct NRSC receipts')
    landed=table('where_it')
    totals={r['receiver']:int(r['dollars']) for r in landed}
    require(len(landed)==len(totals)==13 and totals.pop('together')==sum(totals.values())==674893,'allocations')
    party=next(r for r in landed if '(NRSC)' in r['receiver'])
    require([int(v.replace(',','')) for v in re.findall(r'\$([0-9,]+)',party['what'])]==[194893,8500,7000,93712]
            and totals.pop(party['receiver'])==210393==194893+8500+7000,'party destinations')
    require(totals.pop('America One, a PAC')==16000 and totals.pop('Last Frontier PAC')==15000 and
            16000+15000==31000 and round(100*31000/674893)==5,'other PACs')
    five={'Dan Sullivan':89000,'Ashley Moody':72000,'Jon Husted':59500,'Mike Rounds':58500,'Pete Ricketts':25500}
    require(totals=={**five,S:59500,W:37000,'Tom Cotton':25500,'Ted Cruz':7000},'nine recipients')
    require(sum(five.values())==304500 and sum(totals.values())+31000+210393==674893,'five and total')
    require(money(groups['Tom Cotton'])==25500+8500+16000 and
            round(money(groups['One Team']))-194893+money(groups['Dan Sullivan'])-7000-15000==304500,'joint shares')
    sul=next(x for x in landed if x['receiver']=='Dan Sullivan')
    require('$12,000 of it booked in October' in sul['what'] and all(str(n) in sul['reports'] for n in
            (2004604,2025647,2023010,2044451,2053194)),'Sullivan reports')
    require({r['day'] for r in groups[W]}=={DAY},'Wicker dates')
    print('49 receipts, $674,892.55. July 13 $156,500. Joint funds $630,893. Direct $44,000. All allocations agree.')
    return [r for r in groups[W] if r['first_receiver']=='WICKER FOR SENATE'],totals

def quarter(camp):
    all_rows=table('wickers')
    red=[r for r in all_rows if r['day']==DAY]
    require(len(all_rows)==18 and all(re.fullmatch(r'W\d{2}',r['giver']) and
            r['election_as_printed'] in ('P2030','G2030') for r in all_rows),'quarter codes or election')
    require(len(red)==11 and money(red)==36000 and money(all_rows)-money(red)==15250,'direct campaign gifts')
    require(money(r for r in all_rows if r['day']=='2026-07-16')==14000,'July 16')
    require(Counter(r['employer_as_printed'] for r in red)=={'Anthropic':7,'Adobe':2,'Myelin Strategy':2},'employers')
    by_person=defaultdict(list)
    for r in red:
        by_person[r['giver']].append(r)
    require(len(by_person)==6 and sum({r['election_as_printed'] for r in v}=={'P2030','G2030'}
            for v in by_person.values())==5,'six people and paired gifts')
    require(sorted((v[0]['employer_as_printed'],money(v)) for v in by_person.values())==
            sorted((r['employer_on_july_23'],Decimal(r['dollars_to_the_campaign'])) for r in table('july_23')),'role summary')
    require(Counter(r['dollars'] for r in red if r['employer_as_printed']=='Anthropic')==
            Counter(r['dollars'] for r in camp),'campaign overlap')
    require([int(r['dollars_to_republican_senators']) for r in table('other_')]==[7000,0,3500,0,0],'comparison employers')
    q=table('report_totals')
    require([(int(r['report']),r['day'],Decimal(r['dollars'])) for r in q]==[
        (2025759,'20260716',14000),(2025759,'20260928',9500),(2025759,'2026 Q3',22000),
        (2039608,'20260929',75000),(2038496,'20260717',12000),(2026647,'20260727',12000)],'additional FEC totals')
    require(len({r['giver'] for r in all_rows if r['day']=='2026-07-16'})==2 and
            money(r for r in all_rows if r['day']=='2026-07-16')==Decimal(q[0]['dollars']),'two traders')
    require(q[4]['day']<END.replace('-','')<q[5]['day'] and q[4]['dollars']==q[5]['dollars'],'Moody date conflict')
    require(Counter(r['employer_on_july_23'] for r in table('july_23'))=={'Anthropic':4,'Adobe':1,'Myelin Strategy':1},'six people')
    require(sum(int(r['dollars_to_republican_senators']) for r in table('other_')[:4])==10500,'four employers')
    print('18 direct gifts, 11 on July 23, $36,000. The seven others total $15,250.')

def windows():
    r=table('every_')
    f,l,total,n,net,dem=r[0]
    blocks=table('12_day')
    require(net=='of_it_straight_to_a_senators_campaign_or_pac' and total=='republican_senators_and_the_partys_senate_funds','rolling columns')
    require(r[0][total]=='0' and len(r)==681 and len(blocks)==57,'window counts')
    for i,row in enumerate(r):
        d=date(2025,1,1)+timedelta(days=i)
        require((row[f],row[l])==(str(d),str(d+timedelta(days=11))),'window '+str(i))
    for i,row in enumerate(blocks):
        require(all(v==r[6+12*i][k] for k,v in row.items()),'block '+str(i))
    require(sum(int(x[total])==0 for x in blocks)==24 and
            sum(int(x[total]) for x in blocks if x[l]<START)==735000,'blocks before July')
    require(sum(int(x[total]) for x in blocks if x[l]<'2026-07-01')==670700 and
            next(x[total] for x in blocks if x[f]=='2026-07-01')=='64300','18 calendar months')
    rank=lambda pool,key:sorted(pool,key=lambda row:-int(row[key]))
    require([int(x[total]) for x in rank(blocks,total)[:5]]==[674893,341600,302323,108500,102500],'five labels')
    peak,second=rank(r,total)[:2]
    require((peak[f],peak[l],peak[total],peak[n],peak[net],peak[dem])==(START,END,'674893','20','44000','361000'),'peak')
    require((second[f],second[total])==('2026-07-12','665393'),'overlapping second')
    other=rank([x for x in r if x[l]<START or x[f]>END],total)[0]
    require((other[f],other[l],other[total])==('2026-09-18','2026-09-29','463623') and
            round(100*(1-int(other[total])/int(peak[total])))==31,'separate peak')
    # Choose the largest remaining nonoverlapping window each time.
    def separate(key):
        chosen=[]
        for x in rank(r,key):
            if all(x[l]<y[f] or y[l]<x[f] for y in chosen):chosen.append(x)
        return chosen
    require(separate(total)[:2]==[peak,other],'nonoverlapping comparison')
    direct=separate(net)
    require([(x[f],x[l],int(x[net])) for x in direct[:2]]==[
            ('2026-05-09','2026-05-20',71100),('2026-04-09','2026-04-20',59500)] and
            int(direct[2][net])==int(peak[net])==44000,'direct peaks')
    require(rank(r,dem).index(peak)==69 and max(int(x[dem]) for x in r if x[f]<START)<361000,'Democratic rank')
    summer=[x for x in r if x[f]>='2026-04-01' and x[l]<='2026-09-30']
    require(len(summer)==172,'summer dates')
    require([row['times'] for row in table('the_usual')]==['9.1','2.7','1.6'],'multiples')
    for row,key,expected in zip(table('the_usual'),[total,None,dem],[(74500,674893),(64350,172000),(226432,361000)],strict=True):
        side,m,v,ratio=row.values()
        require((int(m),int(v))==expected and f'{int(v)/int(m):.1f}'==ratio,side+' ratio')
        if key:require(median(int(x[key]) for x in summer)==int(m) and peak[key]==v,side+' median')
    daily=table('democratic_senate')
    require([r['day'] for r in daily]==[str(date(2026,4,1)+timedelta(days=i)) for i in range(183)],'Democratic dates')
    ds=[round(money(daily[i:i+12])) for i in range(172)]
    require(median(ds)==64350 and ds[next(i for i,x in enumerate(summer) if x[f]==START)]==172000,'Democratic Senate comparison')
    print('57 blocks, 681 rolling spans, 172 summer spans. All three medians checked.')

def documents(papers,expected):
    for name,r in sources().items():
        if name in DERIVED:continue
        require(digest(papers/name)==r['sha256'],'source changed '+name)
    def bill(n):
        return ET.parse(papers/f'BILLSTATUS-119s{n}.xml').getroot().find('bill')
    signed=set()
    for r in table('the_three'):
        b=bill(r['bill'].split()[-1])
        sponsor=b.find('sponsors/item')
        require(sponsor.findtext('firstName')+' '+sponsor.findtext('lastName')==r['sponsor'] and
                b.findtext('introducedDate')==r['first_day'] and
                any('referred to the Committee on '+r['committee'] in x.text for x in b.findall('actions/item/text')),r['bill'])
        for x in [sponsor]+b.findall('cosponsors/item'):
            if x.findtext('party')=='R' and x.findtext('sponsorshipDate','')<=START:
                signed.add(x.findtext('firstName')+' '+x.findtext('lastName'))
    require(len(signed)==15 and signed.intersection(expected)=={'Tom Cotton','Pete Ricketts','Ashley Moody'},'bill overlap')
    defense=bill(4784)
    am={a.findtext('number'):a for a in defense.findall('amendments/amendment')}
    require(any(x.findtext('actionDate')=='2026-06-15' and 'Armed Services. Original measure reported to Senate by Senator Wicker' in x.findtext('text','') for x in defense.findall('actions/item')),'reported bill')
    require([x.findtext('type') for x in am['6691'].findall('actions/actions/item')]==['IntroReferral','Floor'] and
            am['6691'].findall('actions/actions/item')[-1].findtext('text')=='Senate amendment submitted','submission only')
    require([len(am[x['amendment_to_s_4784']].findall('cosponsors/item')) for x in table('the_chip')]==[20,1,6,1,1,0,0,0],'cosponsors')
    for num,who,when in [('6575','Banks',START),('6691','Wicker','2026-07-14')]:
        a=am[num]
        require(a.findtext('sponsors/item/lastName')==who and a.findtext('submittedDate').startswith(when),num)
    for row in table('the_chip'):
        num=row['amendment_to_s_4784']
        a=am[num]
        require(a.findtext('submittedDate').startswith(row['day']) and
                a.findtext('sponsors/item/lastName') in row['who_filed_it'],'amendment '+num)
        if num=='6691':
            continue
        source='record_20260714_wicker_text.txt' if num=='6683' else row['record'].split('/')[-1]
        text=' '.join((papers/source).read_text().split())
        excerpt=text.split('SA '+num+'. ',1)[1].split('SA '+str(int(num)+1)+'. ',1)[0]
        topic={'6598':'REPORT ON ARTIFICIAL INTELLIGENCE POWER','6683':'Chip Security Act','6105':'Chip Security Act','6398':'MULTILATERAL ALIGNMENT','6451':'LICENSE REQUIREMENT FOR EXPORTS',
               '6575':'LICENSE REQUIREMENT FOR EXPORTS','6585':'MULTILATERAL ALIGNMENT'}[num]
        require(topic in excerpt and 'S. 4784' in excerpt,'earlier amendment '+num)
    require(am['6575'].findtext('cosponsors/item/lastName')=='Warren','cosponsor')
    require(any(x.findtext('actionDate')=='2026-07-14' and 'not invoked' in x.findtext('text','')
                for x in defense.findall('actions/item')),'cloture')
    july=(papers/'record_20260714_wicker_text.txt').read_text().split('SA 6691. Mr. WICKER')[1].split('SA 6692.')[0]
    require(all(k in july for k in ['S. 4784','SEC. 6040.','Subtitle K--Chip Security Act','SEC. 6081.','SEC. 6086.','SEC. 6243.']),'July provisions')
    filing=json.loads((papers/'lda_anthropic_q2_2026.json').read_text())
    require(filing['client']['name']=='ANTHROPIC' and filing['dt_posted'].startswith('2026-07-20')
            and all(t in str(filing['lobbying_activities']) for t in ['H.R.8170 - MATCH Act','H.R.6875 - AI OVERWATCH Act','S.1705 - Chip Security Act']),'lobbying')
    actions=[(x.findtext('actionDate'),x.findtext('text','')) for x in bill(6088).findall('actions/item')]
    for chamber,d in [('Senate','2026-12-20'),('House','2026-12-21')]:
        require(any(day==d and 'Passed '+chamber in t for day,t in actions),chamber+' passage')
    require(all(t in (papers/'BILLS-119s6088enr.htm').read_text() for t in
                ('SEC. 2. LICENSE REQUIREMENT','SEC. 3. MULTILATERAL ALIGNMENT','SEC. 4. CHIP SECURITY.')),'enrolled provisions')
    five=rows(papers/'the_five_and_chips.tsv')
    require(sum(expected[x['senator']] for x in five)==304500 and sum(x['day']<START for x in five)==4,'five senators')
    import html
    def plain(filename):
        raw=(papers/filename).read_text()
        return ' '.join(html.unescape(re.sub('<[^>]*>',' ',raw)).split())
    def contains(filename,*strings):
        t=plain(filename)
        for phrase in strings:require(phrase in t,'missing passage in '+filename+' '+phrase)
    contains('ari_20260714.html','July 14, 2026','AI OVERWATCH Act, Chip Security Act, and MATCH Act')
    contains('banking_membership.html','Chairman Tim Scott')
    contains('nrsc-congratulates-cotton-on-arkansas-senate-win-2026-11-04.html','November 4, 2026','NRSC Chairman Tim Scott')
    contains('horizon_programs.html','congressional offices')
    contains('anthropic_0212.html','Feb 12, 2026','$20 million to Public First Action')
    contains('anthropic_0721.html','Jul 21, 2026','additional $20 million','Both of our donations','cannot be used to influence the election')
    release=plain('pfa_release_20260717.html')
    lead,more=release.split('Over the next month',1)
    require(all(t in lead for t in ('Jul 17','more than $7 million','four Republican members of Congress','Tom Cotton','Ashley Moody')) and
            all(r['short_name'] in more for r in table('the_three')),'ad announcement and later passage')
    house=(papers/'record_20261221_house.txt').read_text().split('H8129',1)[1].split('H8130',1)[0]
    require(all(t in house for t in ('This package includes the AI','OVERWATCH Act, the Chip Security','Act, the MATCH Act')),'House debate')
    render(papers)
    print(len(sources())-len(DERIVED),'paper hashes checked. Senate referrals, amendment dates, lobbying and December passage checked.')

DERIVED={'report_totals.tsv','democratic_senate_daily.tsv','public_record.tsv'}
def copy_check(page,limits,alt,words):
    record=table('public_record')
    require(len(record)==12 and all(r['address'] in page and re.fullmatch('[a-f0-9]{64}',r['saved_sha256']) for r in record),'public record addresses')
    for i,token in enumerate(['Chairman Roger Wicker','five AI export control','S.4456','S.1705','S.4281',
                              'SA 6105','SA 6398','SA 6400','SA 6451','July 14, 2026','Motion to Proceed Rejected','NRSC Chairman Tim Scott']):
        require(token in record[i]['words'],'passage '+token)
    require(record[9]['day']=='2026-06-24' and record[-1]['day']=='2026-11-04','Digest and release dates')
    required=[
        "July 13 to 24, 2026. In those weeks senators were trying to put three chip control bills into the Senate's defense bill.",
        'The 12 days, gift by gift', '$674,893 from 20 people',
        'One rust dot per gift from a person at Anthropic. Area shows dollars.',
        'July 13 Two chip bills filed again as amendments July 14 Wicker files one amendment with all three',
        'Joint funds took in $630,893 The first $156,500 came in on July 13.',
        'Cotton Majority Committee Tom Cotton’s joint fund $50,000',
        'The biggest 12 days since January 2025', 'One bar is 12 days, 57 bars in a row',
        'Where the gifts of July 13 to 24 landed',
        'Before · January 2025 to July 12, 2026',
        "Tim Scott's fund Banking chairman $0 before $59,500",
        'Roger Wicker Armed Services chairman $0 before $37,000',
        "Wicker's came all on July 23. Not on the ballot until 2030.",
        'Nine times the usual', 'Median of 172 spans of 12 days, April to September 2026',
        'Congressional Record · July 14, 2026 · S3961, S3994',
        "Jan 13, 2025 – Jul 12, 2026",
        "These are gifts of people who list Anthropic as their employer, their own money, and legal.",
        "The 12 days were picked after the gifts had been counted.",
        "$31,000 at two other PACs in senators' joint funds. Every dollar is in the table.",
        "Straight to a senator's campaign or PAC came only $44,000.",
        "Nothing here says who asked for the money or links it to the bills."]
    require(all(x in limits for x in ('January 13, 2025','October 29','$5,000 July 15','$7,000 on October','entries totaling $8,500')),'limits evidence')
    require('$670,700' in limits and '$64,300' in limits,'date definitions')
    for line in required:require(line in words,'card wording '+line[:30])
    require('All of the 18 months before: $735,000' in words and 'Jul 13–24 $674,893' in words,'period and group')
    require('Public First Action' not in words and not any(t in words for t in
            ['July 13 in '+'the table','Un'+'traced','$463,623','1.6 times','marked for the election']),'card exclusions')
    copy=' '.join([page,limits,alt,words])
    for v in [666_393,121_000,292_500,77_000,468_000,666_000,198_393,656_893]:
        require(not re.search(r'(?<![0-9])'+str(v)+r'(?![0-9])',copy.replace(',','')),'retired amount '+str(v))
    for old in ('nothing '+'unusual','a new '+'text for the','Anthropic '+'gave','unpublished','draft',
                '8.'+'9 times','un'+'traced','gross receipts differ','not found |'):
        require(old.lower() not in copy.lower(),'retired wording')
    require(words.count('$50,000')==1 and alt.count('$50,000')==1 and "Cotton’s $50,000" in alt and
            '$50,000' not in page+limits,'Cotton joint fund only')
    require(not re.search(r'\b[GW]\d{2,3}\b',words+alt),'giver code')
    for v in (675000,674893,735000,59500,37000,22000,15000,156500,210393,
              31000,630893,44000,25500,89000,74500,64350,172000,361000,226432):
        require(f'${v:,}' in words and f'${v:,}' in page,'missing amount '+str(v))
    for v in (36000,15250,147900,14000,93712,194893,304500,470393,71100,463623,9500,12000,10500,665393,75000):
        require(f'${v:,}' in page,'page amount '+str(v))
    for v in (674893,630893,44000,156500,210393,31000):
        require(f'${v:,}' in alt,'alt amount '+str(v))
    require('9.1×' in words and '2.7×' in words and '1.6×' in words and '9.1 times' in alt and '2.7 for Democrats' in alt,'comparisons')
    require(page.index('$156,500')<page.index('July 14'),'date sequence')
    for text in ('$674,892.55','$156,500','$114,000','$42,500','Where the money landed','by where it landed','by the fund that took the gift in',
        '5 percent','all other people gave it $15,250 directly','Two traders accounted for $14,000 on July 16',
        'The fund itself booked the gift on July 27','another $12,000 dated July 17','all marked 2030',
        'The wave went through joint funds','May 9–20, 2026 ($71,100)','April 9–20, 2026 ($59,500)',
        'July 13–24 ($44,000)','on the day the first fund took the money in','31 percent','9.1 times',
        'What was public before July 14','June 17 letter','FDD Action','June 24 Daily Digest','procedural vote',
        'NRSC Chairman Tim Scott','Nov. 4, 2026','49 receipts','July 12–23 ranks second','entirely outside',
        'None of these papers from before July 14','§6040','Subtitle K, §6081 and following','§6243',
        'all Democrats that was 1.6 times','no link beyond chance','the highest to that date',
        'Six of the nine senators','Twelve other Republican senators','No vote','September 29'):
        require(text.lower() in page.lower(),'page wording '+text)
    paragraph=next(x for x in page.split('\n\n') if 'Public First Action' in x)
    require(paragraph=="On July 17, Public First Action announced more than $7 million in ads featuring four Republicans in Congress, including Cotton and Moody. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections. No filing says whose money paid for the ads." and copy.count('Public First Action')==2,'announcement safeguards')
    for r in table('where_it'):
        k=r['receiver'] if r['receiver']!='together' else '**Total**'
        line=next(t for t in page.splitlines() if t.startswith('| '+k+' |'))
        if r['receiver']!='together':require(f"${int(r['dollars']):,}" in words,'card allocation '+k)
        require(f"| ${int(r['dollars']):,} |" in line and all(a in line for a in r['reports'].split()),'destination '+k)
    for r in table('the_chip'):
        day=date.fromisoformat(r['day']).strftime('%B %-d')
        require(f"| {day} | [{r['amendment_to_s_4784']}]({r['record']}) | {r['who_filed_it']} |" in page,'amendment table')

def pictures(page,limits,alt):
    import draw_card as art
    im=art.draw()
    art.check_layout()
    require(im.size==(3000,3750) and art.end-art.start>im.height/2,'chart height')
    words=' '.join(' '.join(art.labels).split())
    require(words.startswith(art.headline+' '+art.subtitle) and page.startswith('# '+art.headline+'\n') and art.subtitle in page,'headings')
    copy_check(page,limits,alt,words)
    require(len(art.bars)==57 and len(art.dots)==49 and len(words.split())<528,'mark or word count')
    require(min(s for box,t,s in art.boxes)>=42,'type size')
    rgb=ImageColor.getrgb
    require(art.RUST!=art.GRAY,'peak color')
    for i,(x,y,c) in enumerate(art.bars):
        r=art.blocks[i]
        v=int(r[art.total])
        h=max(1,round(280*v/674893)) if v else 0
        require(c==(art.RUST if r['first_day']==START else art.GRAY)
                and x==114+i*42 and y==2620-h,'block scale')
        require(all(im.getpixel((x,k))==rgb(c) for k in range(y,2620))
                and im.getpixel((x,y-1))!=rgb(c),'bar pixels')
    for v in sorted((int(r[art.total]) for r in art.blocks),reverse=True)[:5]:
        require(f'${v:,}' in words,'top five amounts')
    # Reconcile by filing line, not unique public fields. Some receipts have identical fields.
    g=table('the_12')
    require(sorted(i for i,*_ in art.dots)==list(range(len(g))),'missing or doubled dot')
    committees=['C00897918','C00776526','C00774703','C00609255','C00443218','C00492785']
    row_totals=[Decimal(0)]*len(committees)
    for i,row,x,y,r in art.dots:
        gift=g[i]
        cid=gift['committee_id']
        expected=4 if cid=='C00368696' else committees.index(cid)
        day=(date.fromisoformat(gift['day'])-date.fromisoformat(START)).days
        left=870+138*day
        top=904+sum(art.HEIGHTS[:expected])
        require(row==expected and left<x-r<x+r<left+138 and top<y-r<y+r<top+art.HEIGHTS[row],
                'date or fund on receipt '+str(i+1))
        value=Decimal(gift['dollars'])
        row_totals[row]+=value
        require(abs(r*r-49*float(value)/1000)<1e-8,'dot area')
        for dx,dy in ((0,1),(1,0),(0,-1),(-1,0)):
            inner,outer=int(r)-4,round(r)+3
            require(im.getpixel((x+inner*dx,y+inner*dy))==rgb(art.RUST)
                    and im.getpixel((x+outer*dx,y+outer*dy))!=rgb(art.RUST),'dot pixels')
    require(row_totals==art.totals and sum(row_totals)==Decimal('674892.55'),'six exact totals')
    for value in row_totals:
        require(f'${round(value):,}' in art.labels,'missing row label')
    for r in table('the_usual'):
        _,normal,observed,ratio=r.values()
        require(f'${int(normal):,} ${int(observed):,} {ratio}×' in words,'comparison line')
    art.compare(im)
    print('Checked 49 dated dots, six sums, 57 bars, three comparisons, wording, layout and all three images.')

def check(args):
    camp,expected=receipts()
    quarter(camp)
    windows()
    require(all('/twelve_days_in_july_675000_dollars_and_three_chip_bills/tables/' in r['address']
                for r in sources().values() if r['paper'].startswith('FEC tabulation')),'entry name')
    require(digest(ROOT/'sources.tsv')==INDEX,'source index changed')
    for p in T.glob('*.tsv'):
        if p.name not in ('record.tsv','the_five_from_elsewhere.tsv','the_18_and_the_senators_they_picked.tsv'):
            require(digest(p)==sources()[p.name]['sha256'],'table changed '+p.name)
    if args.papers:
        documents(args.papers,expected)
    page,limits,alt=[(ROOT/p).read_text() for p in ('README.md','LIMITS.md','ALT.txt')]
    require(len(alt)<1000 and limits.startswith('# What this page does not show\n'),'limits or alt')
    require('](CARD.png)' in page.split('\n\n')[6] and '](LIMITS.md)' in page.split('\n\n')[7],'page order')
    require(len(re.findall(r'^\d+\. \*\*',page,re.M))==10 and '## How to check it' in page,'page sections')
    require(all('(tables/'+p.name+')' in page for p in T.glob('*.tsv')),'table links')
    require(all((ROOT/p).is_file() for p in re.findall(r'\]\((?!https:)([^)]+)\)',page+limits)),'local links')
    if args.post:
        require(digest(args.post)==POST and args.post.read_text().splitlines()[0]==page.splitlines()[0][2:],'post changed')
        post=args.post.read_text()
        links=re.findall(r'https://[^\s]+',post)
        require(len(links)==22 and all(link in {r['address'] for r in sources().values()} or
            link.endswith('/tables/wickers_campaign_july_to_september_2026.tsv') or
            link=='https://lda.gov/filings/public/filing/812e5787-90df-48ef-a801-500468d63047/print/' for link in links),'post sources')
        print('Post matches reviewed text and 22 references.')
    pictures(page,limits,alt)
    for path,h in REVIEW.items():
        require(digest(ROOT/path)==h,'reviewed text changed '+path)
    files={p.relative_to(ROOT).as_posix():digest(p) for p in ROOT.rglob('*')
           if p.is_file() and '__pycache__' not in p.parts and p!=ROOT/'MANIFEST.sha256'}
    lines=(ROOT/'MANIFEST.sha256').read_text().splitlines()
    require(len(lines)==len(files) and {s[66:]:s[:64] for s in lines}==files,'manifest')
    print(len(files),'manifest entries verified.')


INDEX='8b26d522029d776395cecdc95a80ee053901855620094cad7327cba2be00448a'
POST='f00ddcc4aa30e536b0ddf7adac816ffee3e8dd5e99cbd01bfe1aeb473c291141'
REVIEW={'README.md': 'a500b644f170a76ea034c87d134a56bd36b28177abcbec80f9068954caefa058', 'LIMITS.md': 'ecb3924dd33f6c0d074e6f5b9c4c5311f3bba6d3597590141e764df5dd61836a', 'ALT.txt': '85248d4a1baff73d59f42552186a4597d81ed3cfb0d71ee0a889848339b26dd4', 'tables/record.tsv': '88c14674c876630c3e10155a9f2cda0080291732af18799d1c3007dff40d759b'}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--papers',type=Path)
    parser.add_argument('--post',type=Path)
    try:
        check(parser.parse_args())
    except Exception as exc:
        print('FAULT',exc)
        print('count: FAIL')
        sys.exit(1)
    print('count: PASS')
