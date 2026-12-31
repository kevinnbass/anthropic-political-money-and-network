"""count.py --check: counts every number of this page again from tables/, holds README.md and ALT.txt against it, draws the card again and compares it, checks MANIFEST.sha256.
--papers FOLDER also finds the quotations and the lobbying dollars in the saved papers. The last line is "count: PASS"."""
import collections, csv, hashlib, html, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BAD = []


def T(n):
    how = csv.QUOTE_NONE if n in ('quotations.tsv', 'the_seven_finds.tsv') else csv.QUOTE_MINIMAL
    with open(ROOT/'tables'/n, encoding='utf8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=how))


def ok(what, got, want):
    print('ok  ' if got == want else 'BAD ', what, got if got == want else f'{got}, wanted {want}')
    if got != want:
        BAD.append(what)


def main():
    s = T('the_535_seats.tsv')
    ties = {r['seat'] for r in s if r['tie'] == 'yes'}
    ok('a tie is one of the three kinds', ties == {r['seat'] for r in s if r['first_gift_of_its_people'] or r['gift_of_its_pac'] or r['former_aide']}, True)
    ok('seats, ties, only through one person', (len(s), len(ties), sum(r['only_through_one_person'] == 'yes' for r in s)), (535, 292, 26))
    ok('the three kinds', [sum(bool(r[k]) for r in s) for k in ('first_gift_of_its_people', 'gift_of_its_pac', 'former_aide')], [275, 81, 15])
    senate = collections.defaultdict(set)
    for r in s:
        if r['chamber'] == 'Senate':
            senate[r['seat'][:2]].add(r['seat'])
    house = [r['seat'] for r in s if r['chamber'] == 'House']
    ok('districts with a tie', (len(house), sum(bool(({h} | senate[h[:2]]) & ties) for h in house)), (435, 431))
    first = [r['first_gift_of_its_people'] for r in s if r['first_gift_of_its_people']]
    ok('the curve of the seats', [sum(x <= d for x in first) for d in ('2025-12-31', '2026-06-30', '2026-11-03', '2026-11-23')], [62, 161, 246, 275])
    lead = {'Mike Johnson': 'R', 'John Thune': 'R', 'Chuck Schumer': 'D', 'Hakeem S. Jeffries': 'D'}
    ok('the leaders of 2026, two from each party', {r['member']: r['party'] for r in s if r['member'] in lead and r['tie'] == 'yes'} == lead, True)
    ok('members of January 2025', len(T('members_of_january_2025_with_a_tie.tsv')), 14)
    q = T('lobbyists_and_lobbying_dollars_by_quarter.tsv')
    ok('lobbyists', [int(r['lobbyists_named_on_the_reports']) for r in q], [5, 5, 5, 5, 7, 11, 11, 22, 37, 40, 42])
    ok('lobbying, nine months of 2024 and 2026', [sum(int(r['dollars_on_its_own_report']) for r in q if r['year'] == y and r['quarter'] < '4') for y in ('2024', '2026')], [470000, 5640000])
    c = T('the_20_senate_committees.tsv')
    ok('Senate committees', (sum(float(r['from_people_at_anthropic']) > float(r['from_people_at_google_microsoft_amazon_and_meta']) for r in c), len(c)), (20, 20))
    who = collections.defaultdict(lambda: [set(), False])
    for r in T('the_141_appearances_of_2023.tsv'):
        if r['group'] != 'government':
            who[r['person']][0].add(r['group'])
            who[r['person']][1] |= r['mark'] == 'A'
    n = collections.Counter(('tie' if 'tie' in g else 'unclear' if 'unclear' in g else 'no', a) for g, a in who.values())
    ok('witnesses with the tie, and those who warned', (n['tie', True]+n['tie', False], n['tie', True]), (16, 9))
    ok('witnesses without it, and those who warned', (n['no', True]+n['no', False], n['no', True]), (100, 6))
    p = {r['place']: [float(r[k]) for k in ('to_democrats', 'to_republicans', 'party_not_printed')] for r in T('state_money_by_place.tsv')}
    ok('state money', round(sum(map(sum, p.values())), 2), 6484975.27)
    ok('three states', [p[x] for x in ('California', 'Tennessee', 'Florida')], [[1963200, 0, 0], [0, 530000, 0], [0, 415000, 0]])
    text = (ROOT/'README.md').read_text(encoding='utf8')
    for x in ('292 of 535', '431 of 435', '$470,000', '$5,640,000', '$6,484,975', '20 of 20', '9 of 16', '6 of 100', '$13,267,251', '62 by', '161 by', '246 by', '275 by'):
        ok(f'README has {x}', x in text, True)
    for r in q:
        ok(f"README row {r['year']} Q{r['quarter']}", f"| {r['year']} Q{r['quarter']} | {r['lobbyists_named_on_the_reports']} | [${int(r['dollars_on_its_own_report']):,}]({r['report']}) |" in text, True)
    ok('the seven finds stand in README', all(r[k] in text for r in T('the_seven_finds.tsv') for k in ('what_was_counted', 'what_speaks_against_it', 'own_page')), True)
    ok('ALT in README', (ROOT/'ALT.txt').read_text(encoding='utf8').strip() in text, True)
    sys.path.insert(0, str(ROOT/'build'))
    import draw_card
    from PIL import Image, ImageChops
    ok('card, every pixel', ImageChops.difference(draw_card.draw(), Image.open(ROOT/'CARD.png').convert('RGB')).getbbox(), None)
    if '--papers' in sys.argv:
        d = Path(sys.argv[sys.argv.index('--papers')+1])

        def flat(x):
            return re.sub(r'\s+', ' ', re.sub('[\u200b\u202a-\u202e]', '', x).replace('\u2019', "'")).strip()
        for r in T('quotations.tsv'):
            raw = (d/r['file']).read_text(encoding='utf8', errors='replace')
            ok(f"words of {r['who']}, {r['day']}", any(flat(r['words']) in flat(x) for x in (raw, html.unescape(re.sub(r'<[^>]*>', '', raw)))), True)
        got = {}
        for f in d.glob('lda_anthropic_*.json'):
            for x in json.loads(f.read_text())['results']:
                if x['expenses']:
                    got[x['filing_uuid']] = int(float(x['expenses']))
        ok('lobbying dollars in the register', [got.get(r['report'].split('/')[-3]) for r in q], [int(r['dollars_on_its_own_report']) for r in q])
    lines = [x.split('  ', 1) for x in (ROOT/'MANIFEST.sha256').read_text().splitlines()]
    here = {str(f.relative_to(ROOT)) for f in ROOT.rglob('*') if f.is_file() and '__pycache__' not in f.parts}-{'MANIFEST.sha256'}
    ok('files in MANIFEST.sha256', sorted({n for _, n in lines} ^ here), [])
    ok('checksums', [n for h, n in lines if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest() != h], [])
    print('count: FAIL '+', '.join(BAD) if BAD else 'count: PASS')
    return bool(BAD)


sys.exit(main())
