"""Offline audit of the ledger, map, Markdown and manifest."""
from pathlib import Path
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
import argparse
import re
import sys
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root/'build'), str(root/'data')]
import draw_map as art
from page import page, rows, table, total, usd, stamp

def check(test, message):
    if not test:
        raise ValueError(message)

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def source_checks():
    index = rows('sources')
    docs = {s['id']:s for s in index}
    check(len(index)==len(docs)==72, 'source count')
    for k,s in docs.items():
        check(s['day']=='2026-12-28' and re.fullmatch('[0-9a-f]{64}',s['sha256'])
              and s['address'].startswith('https://') and '/' not in s['file'], 'source '+k)
    for name in ('days','campaign','tv','excluded','airings','copy','quotes','nodes','links'):
        for r in table(name):
            ids=r['ids'].split()
            check(all(k in docs for k in ids),'unknown source in '+name)
            if r.get('address'):
                check(r['address']==docs[ids[0]]['address'],'source address in '+name)
    grants=table('announcements')
    check([(r['day'],int(r['dollars']),r['address']) for r in grants]==[
        ('2026-02-12',20000000,docs['P1']['address']),('2026-07-21',20000000,docs['P2']['address'])]
        and total(grants)==40000000,'announcement amounts or dates')
    check([r['report'] for r in table('who_lobbied_on_the_bill')]==
          [docs['B'+str(j)]['address'] for j in range(1,6)],'LD-2 references')
    cos=table('cosponsors')
    check(len(cos)==len({r['bioguide'] for r in cos})==22 and {r['party'] for r in cos}=={'R','D'},'cosponsors')
    return docs

def television():
    tv,days,extra=map(table,('tv','airings','excluded'))
    check(len(tv)==len({r['ids'] for r in tv})==9,'invoice count')
    check(len(days)==len({(r['ids'],r['date']) for r in days}) and
          {r['ids'] for r in days}=={r['ids'] for r in tv},'daily billing rows')
    for t in tv:
        billed=[d for d in days if d['ids']==t['ids']]
        dates=[d['date'] for d in billed]
        check((min(dates),max(dates))==(t['first'],t['last']),t['station']+' air dates')
        for key in ('spots','gross'):
            check(total(billed,key)==int(t[key]),t['station']+' '+key)
    coverage=Counter()
    for r in days:
        coverage[r['date']]+=int(r['spots'])
    check(coverage=={f'2026-07-{j}':n for j,n in enumerate(
        (41,48,75,79,81,84,82,38,54,80,81,78,80,78),11)},'daily spots')
    check((total(tv,'spots'),total(tv,'gross'))==(979,431035),'TV sums')
    check(len(extra)==2 and (total(extra,'spots'),total(extra,'gross'))==(82,121500)
          and (total(tv+extra,'spots'),total(tv+extra,'gross'))==(1061,552535),'KATV difference')
    print('TV',len(tv),'invoices',total(tv,'spots'),'spots',usd(total(tv,'gross')),'gross')

def finance(docs):
    events=table('days')
    gifts={r['locator']:r for r in events if r['dollars']}
    check(len(gifts)==26 and len(events)==29,'event or receipt count')
    check([(r['date'],r['label']) for r in events if not r['dollars']]==[
        ('2025-05-08','Cotton introduces S. 1705'),('2026-07-11','TV ads run, July 11-24'),
        ('2026-12-21','House passes revised text in S. 6088')],'timeline labels')
    daily=Counter()
    committees={'joint':'Cotton Majority Committee','direct':'Cotton for Senate'}
    for ref,r in gifts.items():
        check(r['date']==r['day'], 'receipt day '+ref)
        check(r['committee']==committees[r['route']], 'committee '+ref)
        check('F'+ref.split(':')[0]==r['ids'].split()[0] and re.fullmatch(r'\d+:\d+',ref), 'receipt '+ref)
        check((r['giver']=='one of 16')==(r['link'] in ('personal','joint')), 'giver type '+ref)
        daily[r['date']]+=int(r['dollars'])
    direct=[r for r in gifts.values() if r['link']=='personal']
    check(len(daily)==25 and sum(daily.values())==126500 and daily['2026-05-18']==7000,'dot totals')
    check(sum('2026-05-12'<=r['date']<='2026-05-20' for r in direct)==6,'nine days')
    reports=table('campaign')
    start=date(2025,1,1)
    for r in reports:
        check(date.fromisoformat(r['start'])==start,'campaign period')
        start=date.fromisoformat(r['end'])+timedelta(days=1)
    raised=sum(Decimal(r['receipts']) for r in reports)
    share=Decimal(total(direct))/raised
    check(len(reports)==10 and start==date(2026,11,24) and raised==Decimal('7495513.60')
          and f'{share:.2%}'=='0.51%', 'campaign share')
    print('Campaign receipts',raised,'direct gifts',total(direct),f'{share:.2%}')
    totals=Counter()
    for r in table('shares'):
        ref=r['gift']
        for field in ['share_ref','parent_transfer_ref']:
            check('F'+r[field].split(':')[0] in docs and re.fullmatch(r'\d+:\d+',r[field]),'share filing')
        check(r['share_ref'].split(':')[0]==r['parent_transfer_ref'].split(':')[0],'parent filing')
        totals[r['group'],r['shares_to']]+=int(r['gross_share_usd'])
        check(ref in gifts and gifts[ref]['date']==r['day'],'allocation date '+ref)
    check(totals=={('staff','campaign'):21000,('staff','leadership'):22000,
                   ('staff','America One'):16000,('staff','NRSC'):8500,
                   ('lobby','campaign'):6500,('lobby','leadership'):1500,
                   ('ari','campaign'):1500} and sum(totals.values())==77000,'joint totals')
    check(total([r for r in gifts.values() if r['route']=='direct'])==49500,'all direct gifts')
    for r in table('pacs'):
        g=gifts[r['receipt']]
        check((g['giver'],g['dollars'],g['date'])==(r['pac'],r['dollars'],r['received'])
              and r['sent']<r['received'] and 'F'+r['disbursement'].split(':')[0]==g['ids'].split()[1],
              'PAC pair '+r['receipt'])
    check(len(table('pacs'))==3 and total(table('pacs'))==9000,'PAC totals')
    lob=table('lobbyists')
    check(len(lob)==len({r['receipt'] for r in lob})==5 and total(lob)==11500
          and table('people')[0]['lobbyists']=='3','lobbyist totals')
    for r in lob:
        g=gifts[r['receipt']]
        check((r['day'],r['dollars'])==(g['date'],g['dollars']) and
              [r['LD2'],r['LD203']]==[docs[i]['address'] for i in g['ids'].split()[1:]],'lobbyist pair')
    omitted,=table('review')
    check(omitted['receipt'] not in gifts and omitted['dollars']=='10000','later receipt')
    check(len(table('shares'))==22,'number of shares')
    print('Joint gifts',sum(totals.values()),'including',total([r for r in gifts.values() if r['link']=='joint']),'from people listing Anthropic')

def compare(docs):
    readme=(root/'README.md').read_text(encoding='utf8')
    alt=(root/'ALT.txt').read_text(encoding='utf8')
    check(readme==page(), 'page differs from tables or text')
    check(readme.startswith('# '+art.copy['title']+'\n\n![') and '](CARD.png)' in readme, 'title or image')
    for k in ('title','deck','context','foot1','foot2'):
        check(art.copy[k] in alt,'description '+k)
    note=art.copy['context'].replace('can’t',"can't").replace('No paper','No filing')
    check(note in readme,'funding disclosure')
    for p in ('README.md','LIMITS.md'):
        for link in re.findall(r'\]\(([^)]+)\)',(root/p).read_text(encoding='utf8')):
            check(link in {d['address'] for d in docs.values()} or
                  (not link.startswith(('/','..')) and (root/link).is_file()),'unindexed link in '+p)
    generated=art.draw()
    with Image.open(root/'CARD.png') as card:
        check(card.size==generated.size==(4400,3700) and card.mode==generated.mode=='RGB','image format')
        check(ImageChops.difference(card,generated).getbbox() is None,'pixel mismatch')
    check(digest(root/'CARD.png')=='4e82f7d2b6b30436668e3b4b428eddb941c0eaf92406c8fdba016ca274e58be0','final PNG bytes')
    print('Page and map match. All 16,280,000 pixels match.')

def manifest():
    expected=set()
    for line in (root/'MANIFEST.sha256').read_text().splitlines():
        h,n=line.split('  ',1)
        check(n not in expected and not Path(n).is_absolute() and '..' not in Path(n).parts,'manifest path')
        expected.add(n)
        check(digest(root/n)==h,'digest '+n)
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()
            and '__pycache__' not in p.parts and p.name!='MANIFEST.sha256'}
    check(actual==expected,'manifest coverage')
    print('Manifest verified',len(expected),'files')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='run the default offline check')
    args=parser.parse_args()
    docs=source_checks()
    television()
    finance(docs)
    compare(docs)
    manifest()
    print('count: PASS')

if __name__=='__main__':
    try:
        main()
    except (AssertionError,ValueError,KeyError,IndexError,TypeError,OSError) as error:
        sys.exit('count: FAIL — '+(str(error) or 'inconsistent input'))
