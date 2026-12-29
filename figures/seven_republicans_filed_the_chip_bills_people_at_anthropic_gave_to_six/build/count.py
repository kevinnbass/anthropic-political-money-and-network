"""Check the 53 gift rows, the bills, the country, the page, the papers and all image pixels."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:160]} / {str(b)[:160]}')


def rows(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    G, bills, reach, others, june, reports = [rows(n) for n in ('every_gift_2026', 'the_eight_bills', 'how_many_sponsors_a_person_gave_to', 'other_republicans_2026', 'june_21_to_23', 'the_reports')]
    total = lambda f: sum(float(r['dollars']) for r in G if f(r))
    by = defaultdict(float)
    who = defaultdict(set)
    for r in G:
        by[r['sponsor']] += float(r['dollars'])
        who[r['person']].add(r['sponsor'])
    equal((len(G), len(who), total(lambda r: True)), (53, 21, 342250), 'gifts')
    equal(dict(by), {'Pete Ricketts': 84000, 'Tom Cotton': 83500, 'Jim Banks': 58000, 'Brian Mast': 52000, 'Bill Huizenga': 37000, 'John Moolenaar': 27750}, 'sponsors')
    equal((min(r['day'] for r in G), max(r['day'] for r in G)), ('2026-04-09', '2026-10-28'), 'days')
    equal(sorted(who, key=lambda p: (-len(who[p]), p))[:2], ['A', 'B'], 'A and B')
    equal((len(who['A']), len(who['B']), len(who['C'])), (6, 6, 4), 'reach')
    for p in 'ABG':
        may = {r['sponsor']: float(r['dollars']) for r in G if r['person'] == p and '2026-05-13' <= r['day'] <= '2026-05-27'}
        equal(may, {'Bill Huizenga': 7000, 'John Moolenaar': 7000, 'Tom Cotton': 3500}, 'May, '+p)
    three = ('Pete Ricketts', 'Tom Cotton', 'Jim Banks')
    equal((total(lambda r: '2026-06-21' <= r['day'] <= '2026-06-23'), {r['sponsor'] for r in G if '2026-06-21' <= r['day'] <= '2026-06-23'}), (57500, set(three)), 'June')
    own = ('Pete Ricketts Victory Fund', 'Banks Victory Fund', 'Cotton for Senate')
    money = 'dollars_from_people_who_list_Anthropic'
    equal((sum(float(r[money]) for r in june if r['committee'] in own), sum(float(r[money]) for r in june if r['committee'] not in own), len(june)-3), (57500, 116663, 15), 'the three days')
    equal(total(lambda r: r['paid_to'] == 'joint fund'), 179500, 'joint funds')
    equal(sum(r['employer_printed'] != 'Anthropic' for r in G), 12, 'other employers printed')
    equal(len({r['report'] for r in G}-{r['report'] for r in reports}), 0, 'every gift has its report')
    n = {int(r['sponsors_a_person_gave_500_dollars_or_more_in_2026']): (int(r['people']), int(r['of_them_list_Anthropic'])) for r in reach}
    equal((sum(v[0] for v in n.values()), sum(v[1] for v in n.values()), n[6]), (4807, 21, (2, 2)), 'the country')
    equal((sum(n[k][0] for k in (3, 4, 5, 6)), sum(n[k][1] for k in (3, 4, 5, 6))), (42, 8), 'three or more')
    first = [r['first_gift_in_2026'] for r in others]
    equal((sum(x < '2026-04-09' for x in first), sum(x <= '2026-06-15' for x in first), len(first)), (11, 27, 72), 'other Republicans')
    equal(sorted(r['member'] for r in others if float(r['dollars_january_1_to_june_15']) >= 50000), ['Kevin Cramer', 'Mike Rounds', 'Shelley Moore Capito', 'Tom Emmer'], 'the biggest others')
    equal((len(bills), {r['sponsor'] for r in bills}-set(by), {r['party'] for r in bills}), (8, {'Michael Baumgartner'}, {'Republican'}), 'bills')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Seven Republicans filed the chip bills. Anthropic’s people gave to six.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000, '$179,500 of the $342,250' in limits, '$116,663' in page), (True, True, True, True), 'limits, alt, sums')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        for r in bills:
            k = r['bill'].replace('.', '').replace(' ', '').lower()
            b = ET.parse(args.papers/f'BILLSTATUS-119{k}.xml').getroot().find('bill')
            s = b.find('sponsors/item')
            equal((b.findtext('introducedDate'), s.findtext('party'), s.findtext('lastName').upper()), (r['introduced'], 'R', r['sponsor'].split()[-1].upper()), r['bill'])
            f = 'lda_'+('anthropic' if r['named_in_the_lobbying_report_of'].startswith('Anthropic') else 'fierce')+('_q4_2025' if '2025' in r['named_in_the_lobbying_report_of'] else '_q2_2026')+'.json'
            j = json.loads((args.papers/f).read_text(encoding='utf-8'))
            words = re.sub(r'[\s.]', '', json.dumps(j['lobbying_activities'])).upper()
            equal((r['bill'].replace('.', '').replace(' ', '') in words, j['client']['name'], j['filing_uuid'] in r['lobbying_report']), (True, 'ANTHROPIC', True), r['bill']+' in '+f)
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', '', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('BILLSTATUS-119hr8170.xml', 'Yeas and Nays: 36 - 8'), ('BILLSTATUS-119s6088.xml', '331 - 0'), ('CREC-2026-06-24-pt1-PgS3312-2.htm', 'SA 6105. Mr. COTTON'), ('CREC-2026-06-24-pt1-PgS3527.htm', 'SA 6398. Mr. RICKETTS'), ('CREC-2026-06-24-pt1-PgS3576-3.htm', 'SA 6451. Mr. BANKS'), ('record_20261221_house.txt', 'Section 3 is the MATCH Act'),
                     ('amodei-essay.html', 'I urge Congress to pass the bipartisan MATCH, AI OVERWATCH, and Chip Security acts as part of the National Defense Authorization Act, which would strengthen chip and semiconductor equipment controls.')):
            equal(w in read(f), True, f+': '+w)
        print('Papers match.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        equal((ROOT/link).is_file(), True, 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            equal(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, True, 'image '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, f = line.split('  ', 1)
        equal(digest(ROOT/f), h, f)
    print('53 rows, 21 people, $342,250. 4,807 people gave to at least one of the seven, two gave to six.')
    print('Card, previews and manifest match.')
    print('count: PASS')


def rows_of(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, AttributeError) as exc:
        sys.exit('count: FAIL — '+str(exc))
