"""Reconcile the entries, map, accessible description, page and signed image."""
import argparse
from collections import Counter
import csv
from datetime import date
from decimal import Decimal as D
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'build'))
import draw

SIGNED = '18f284b44f0d4fe39f352827ebd860544544f1dc667c6dc1efd8c660899f57e9'
TITLE = "Anthropic's name came off $45,500 in gifts to Jim Banks"
NOTICE = ("Anthropic announced $20 million for Public First Action on Feb. 12, 2026, "
          "and another $20 million on July 21. It says that its money can't be used "
          "to influence elections. No filing says whose money paid for the ads.")


def require(ok, label):
    if not ok:
        raise SystemExit('count: FAIL — ' + label)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def table(name):
    path = ROOT / ('' if name == 'sources' else 'tables') / (name + '.tsv')
    with path.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream, delimiter='\t', quoting=csv.QUOTE_NONE))
    require(rows and all(None not in r and None not in r.values() for r in rows), name)
    return rows


def money(n):
    return f'${n:,}'


def total(rows, field='usd', **where):
    return sum(D(r[field]) for r in rows if all(r[k] == v for k, v in where.items()))


def distinct(rows, *keys):
    return {tuple(r[k] for k in keys) for r in rows}


page = read('README.md')
alt = read('ALT.txt')
fields = {x['field']: x['text'] for x in table('text')}
boxes = {r['id']: r['title'] + ' ' + r['body'] for r in table('boxes')}
links = table('links')
timeline = table('days')
sources = table('sources')
refs = {s['id']: s['address'] for s in sources}


def check_page():
    require(digest((ROOT / 'CARD.png').read_bytes()) == SIGNED, 'signed image SHA-256')
    require(len(boxes) == 25 and len(links) == 26, 'map dimensions')
    require(page.startswith('# ' + TITLE + '\n\n![') and '](CARD.png)' in page.splitlines()[2]
            and fields['title'].replace('’', "'") == TITLE and alt.startswith(TITLE), 'title or image')
    for phrase in (NOTICE, 'No paper here ties a gift to a bill or a vote.', 'Neither report says why it changed.'):
        require(phrase in page and phrase in alt and phrase in
                (boxes['say'] + fields['foot']).replace('’', "'"), 'qualification missing')
    require('Line 3 of the [July report]' in page and 'Line 3 in each file' in read('LIMITS.md'),
            'filing statement')
    require(len(refs) == len(sources), 'duplicate source')
    for s in sources:
        require(re.fullmatch('[a-f0-9]{64}', s['sha256']) and date.fromisoformat(s['saved_utc'])
                and s['address'] in page, 'source ' + s['id'])
    for x in table('boxes') + links:
        require(set(x['from'].split()) <= refs.keys(), 'unknown source on map')
    for addr in re.findall(r'\]\(([^)]+)\)', page + read('LIMITS.md')):
        if addr.startswith('https://'):
            require(addr in refs.values(), 'unlisted source address')
        elif not addr.startswith('../'):
            require((ROOT / addr).is_file(), 'missing local link ' + addr)


def check_comparison():
    rows = table('ricketts')
    require(len(rows) == 278 and all(len(distinct(rows, field)) == len(rows)
            for field in ('transaction', 'first_line', 'april_line')), 'Ricketts transaction pairs')
    union = [r for r in rows if r['first_employer'] == 'UNION PACIFIC']
    retired = [r for r in rows if r['first_employer'] == 'RETIRED']
    require(len(union) == 27 and {r['union_donor'] for r in union} == {str(i) for i in range(1, 28)}
            and total(union, 'union_usd') == 24750
            and all(r['april_employer'] == 'INFORMATION REQUESTED' for r in union),
            'Union Pacific donors or dollars')
    require(len(retired) == 251 and all(r['april_employer'] == 'PEARSON & ASSOCIATES'
            and not r['union_usd'] and not r['union_donor'] for r in retired), 'Ricketts retired entries')
    foot = 'The same happened to Union Pacific’s name at Senator Pete Ricketts’s campaign.'
    require(foot in fields['foot'] and foot in alt, 'Union Pacific footer')
    for section in (page.split('## What speaks against a big reading')[-1].split('## How')[0],
                    read('LIMITS.md').split('## People and accounts')[0]):
        section = section.replace('**', '')
        require(all(phrase in section for phrase in (
            'Pete Ricketts for Senate', 'July–September 2024', '27 donors', '$24,750',
            'UNION PACIFIC', 'INFORMATION REQUESTED', 'April 17, 2026', '27 entries',
            '251 other entries', 'RETIRED',
            'PEARSON & ASSOCIATES', 'Campaign Manager 360', 'No paper gives a reason',
            refs['1828329'], refs['1968453'], refs['Comparison'])), 'Ricketts comparison on page')
    print('27 Union Pacific donors, $24,750 and 251 other employer changes')


def check_gifts():
    entries = table('entries')
    gifts = table('gifts')
    require(len(entries) == len(distinct(entries, 'transaction')) ==
            len(distinct(entries, 'july_line')) == len(distinct(entries, 'september_line')) == 13
            and len(distinct(entries, 'person')) == 7, 'entry matching')
    require(Counter(a['july_employer'] for a in entries) == {'ANTHROPIC': 9, 'ANTHROPIC PBC': 4}
            and all(a['september_employer'] == 'INFORMATION REQUESTED' for a in entries), 'employers')
    require(total(entries, type='direct') == 31500 and total(entries, type='memo') == 14000
            and total(entries) == 45500 and '13 entries, $45,500' in boxes['swap'], '13 entries total')
    require(len(gifts) == len(distinct(gifts, 'filing', 'line')), 'repeated receipt')
    for a in entries:
        match = [r for r in gifts if r['filing'] == '1994865' and r['line'] == a['july_line']]
        require(len(match) == 1 and match[0]['employer'] == a['july_employer']
                and all(match[0][k] == a[k] for k in ('day','person','election','usd','type')), 'July receipt')
        before = '[' + a['july_line'] + '](' + refs['1994865'] + ')'
        after = '[' + a['september_line'] + '](' + refs['2011599'] + ')'
        cells = [a['person'],a['day'],a['election'],money(int(a['usd'])),before,a['july_employer'],
                 after,a['september_employer'],a['type']]
        require('| ' + ' | '.join(cells) + ' |' in page, 'report pair ' + a['july_line'])
    print('13 matches, $31,500 direct plus $14,000 in transfer shares')

    dots = Counter()
    bands = Counter()
    groups = Counter()
    for r in gifts:
        usd = int(r['usd'])
        key = r['box']
        require(r['filing'] in refs and r['account'] in ('campaign','leadership PAC'), 'gift source or account')
        dots[r['day'],dict(people='red',safety='green',lob='orange')[key]] += usd
        bands[key, 'camp' if r['account']=='campaign' else 'pac'] += usd
        if key == 'safety':
            groups[r['group'],r['account']] += usd
    for box, n, count in [('people',60500,8),('safety',48800,9),('lob',6500,3)]:
        rows = [r for r in gifts if r['box']==box]
        require(total(rows) == n and len(distinct(rows,'person'))==count and money(n) in page
                and money(n) in alt, box + ' amount or headcount')
        if box != 'lob':
            require(money(n) in boxes[box], box + ' map total')
    require(len(distinct(gifts,'person')) == 20, 'person overlap')
    direct = total(gifts, box='people', type='direct')
    require(direct == 38500 and total(gifts,box='people',type='memo') == 22000
            and direct-total(entries,type='direct') == 7000, 'direct and joint shares')
    require(len({k[0] for k in groups}) == 8 and total(gifts,box='safety') -
            groups['Horizon','campaign'] == 41800 and '$41,800' in page, 'Horizon exclusion')
    for group in {k[0] for k in groups}:
        cells = [group,money(groups[group,'campaign']),money(groups[group,'leadership PAC']),
                 money(groups[group,'campaign']+groups[group,'leadership PAC'])]
        require('| ' + ' | '.join(cells) + ' |' in page, 'group split ' + group)
    pacs = table('pacs')
    require(len(distinct(pacs,'campaign_filing','campaign_line')) == len(pacs) == 3, 'PAC receipt duplication')
    for key,color,amount in [('aipn','green',5000),('apac','red',2500)]:
        rows = [r for r in pacs if r['box']==key]
        require(len(distinct(rows,'filing','line','sent','usd'))==1 and
                total(rows,'credited')==int(rows[0]['usd'])==amount, key+' check versus credits')
        dots[rows[0]['sent'],color] += amount
        bands[key,'camp'] += amount
    flows = [r for r in links if r['kind']=='money']
    require(len(flows)==len(bands)==7, 'money band count')
    for r in flows:
        n = bands[r['a'],r['b']]
        require(n == int(r['usd']) and money(n)==r['label'] and money(n) in page
                and money(n) in alt, 'band ' + r['a'] + ' to ' + r['b'])
    plotted = [r for r in timeline if r['kind']=='gift']
    require(len(plotted)==len(dots) and dots=={(r['day'],r['color']):int(r['usd']) for r in plotted}
            and sum(dots.values())==sum(bands.values())==123300, 'daily dots')
    for (day,color),n in dots.items():
        require(any(l.startswith(day) and color+' '+money(n) in l for l in alt.splitlines()), 'dot '+day)
    print('Seven bands and 22 daily color totals agree')

    reports = table('campaign')
    gross, refunds = (total(reports,k) for k in ('contributions','refunds'))
    require(len(reports)==7 and gross==D('1729220.66') and refunds==D('33698.94')
            and gross-refunds==D('1695521.72'), 'campaign gross or refunds')
    require(all(money(n) in page for n in (gross,refunds,gross-refunds,direct)) and
            f'{100*direct/gross:.1f}%' in page and f'${gross/1000000:.2f} million' in boxes['camp'],
            'campaign comparison')
    for r in reports:
        require(refs[r['filing']] in page and money(D(r['contributions']))+' | '+money(D(r['refunds'])) in page,
                'quarter '+r['start'])


def check_tv():
    tv = table('stations')
    require(len(tv)==len(distinct(tv,'station'))==6 and len(distinct(tv,'number'))==6, 'station count')
    for r in tv:
        require(r['product'] == 'IN-Banks' and 'Public First Action' in r['advertiser']
                and r['address']==refs[r['station']] and any(
                all(t in line for t in (r['station'],r['number'],r['address'],r['advertiser'],
                    '| '+r['spots']+' | '+money(int(r['gross']))+' |')) for line in page.splitlines()),
                'station '+r['station'])
    for kind,n,cost in [('invoice',3,9450),('order',336,242035)]:
        require(total(tv,'spots',paper=kind)==n and total(tv,'gross',paper=kind)==cost and
                money(cost) in boxes['tv'] and money(cost) in page, kind+' totals')
    require(total(tv,'spots')==339 and '339 spots' in boxes['tv'] and '339 spots' in page
            and total(tv,'gross')==251485 and money(total(tv,'gross')) in fields['deck'], 'TV total')
    invoice = table('invoice')
    billed = total(invoice,'gross_usd')
    fee = sum(D(x['gross_usd'])*D(x['commission_percent'])/100 for x in invoice)
    require(len(invoice)==3 and billed==total(tv,'gross',paper='invoice') and fee==D('1417.50')
            and all(D(x['net_invoice_usd'])==billed-fee for x in invoice)
            and all(money(x) in page for x in (fee,billed-fee)), 'station commission')
    span = [x for x in timeline if x['kind']=='span']
    require(len(span)==1 and span[0]['day']==min(x['first'] for x in tv)
            and span[0]['end']==max(x['last'] for x in tv), 'TV period')
    print('339 spots, $9,450 billed and $242,035 ordered')


def check_office():
    travel = table('travel')
    trip = total(travel,'revised')
    require(len(travel)==4 and trip==D('4858.67') and trip-total(travel,'cover')==D('43.86')
            and money(trip) in page and money(round(trip)) in boxes['trip'] and
            all(money(D(x['revised'])) in page for x in travel), 'travel revisions')
    support = table('support')
    grant = total(support,giver='Good Ventures Foundation')
    require(grant==11837990 and money(grant) in page and 'general support' in boxes['good']
            and total(support,giver='Anthropic')==40000000 and
            [x['day'] for x in support if int(x['usd'])==20000000]==['2026-02-12','2026-07-21'],
            'general support or announcements')
    fixed = {r['a']:r['label'] for r in links if r['kind']=='grant'}
    require(fixed==dict(good=f'${grant/1000000:.1f} million',pfa=money(total(table('stations'),'gross')))
            and all(v in page and v in alt for v in fixed.values()), 'fixed width labels')
    roles = table('roles')
    require([x['start_or_year'] for x in roles if x['source']=='Roster']==['2025','2026']
            and roles[-1]['start_or_year']=='2026-08-03' and roles[-1]['role'] in page
            and 'Aug. 3, 2026' in boxes['adv'], 'office roles')
    bills = table('bills')
    events = {x['day'] for x in timeline if x['kind']=='event'}
    require(distinct(bills,'senate_bill','introduced')=={('3150','2025-11-06'),('4456','2026-04-30'),
            ('5953','2026-12-14')} and events == {x['introduced'] for x in bills} | {'2026-09-11'}
            and all(refs[x['source']] in page for x in bills), 'bill dates or sources')


def check_files():
    tested = set()
    for line in read('MANIFEST.sha256').splitlines():
        expected, name = line.split('  ',1)
        require(name not in tested and digest((ROOT/name).read_bytes()) == expected, 'manifest '+name)
        tested.add(name)
    needed = {'README.md','ALT.txt','LIMITS.md','CARD.png','sources.tsv'} | {
        p.relative_to(ROOT).as_posix() for sub in ('build','tables')
        for p in (ROOT/sub).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    require(tested==needed, 'manifest coverage')
    print('Signed image, page, map inputs and manifest agree')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='run all local checks (the default)')
    cli.add_argument('--render', action='store_true', help='require Chrome for a fresh raster comparison')
    args = cli.parse_args()
    check_page()
    check_comparison()
    check_gifts()
    check_tv()
    check_office()
    check_files()
    if args.render or os.getenv('CHROME') or shutil.which('chrome-headless-shell') or shutil.which('chromium'):
        require(digest(draw.draw())==SIGNED, 'browser redraw SHA-256')
        print('Fresh redraw matches signed bytes')
    else:
        print('No browser detected. Fresh draw skipped. Use --render to require it.')
    print('count: PASS')


if __name__ == '__main__':
    main()
