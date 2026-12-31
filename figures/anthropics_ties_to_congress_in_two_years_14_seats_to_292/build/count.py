"""count.py --check : counts every number of this page again from tables/, holds README.md against it, draws the card again and compares it, and checks MANIFEST.sha256.
--write puts the table of all seats into README.md. Needs Python 3; the card needs Pillow (build/requirements.txt)."""
import collections, csv, hashlib, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
T = lambda n: list(csv.DictReader(open(ROOT/'tables'/n, encoding='utf8'), delimiter='\t'))
BAD = []


def ok(what, got, want):
    print('ok  ' if got == want else 'BAD ', what, got, '' if got == want else f'wanted {want}')
    if got != want:
        BAD.append(what)


def tally(rows):
    return (len(rows), sum(r['party'] != 'R' for r in rows), sum(r['party'] == 'R' for r in rows),
            sum(r['chamber'] == 'House' for r in rows), sum(r['chamber'] == 'Senate' for r in rows))


def seats_table(seats):
    out = ['| Seat | Member | Party | Tie | Gift of its people, first day | Gift of its PAC | Former aide |', '| --- | --- | --- | --- | --- | --- | --- |']
    for r in seats:
        people = r['first_gift']+(' (one person only)' if r['only_through_one_person'] else '')
        out.append(f"| {r['seat']} | {r['member']} | {r['party']} | {r['tie']} | {people} | {r['gift_of_its_pac']} | {r['former_aide']} |")
    return '\n'.join(out)


def main():
    seats, old = T('all_535_seats.tsv'), T('the_congress_of_january_2025.tsv')
    ok('seats, each once', (len(seats), len({r['seat'] for r in seats})), (535, 535))
    ok('members in January 2025', tally(old), (534, 262, 272, 434, 100))
    # every kind of tie again from its own lines
    people, days, one = collections.Counter(), {}, collections.defaultdict(set)
    for g in T('gifts_of_people.tsv'):
        people[g['seat']] += round(float(g['dollars'])*100)
        if float(g['dollars']) > 0:
            days[g['seat']] = min(days.get(g['seat'], '9'), g['day'])
            one[g['seat']].add(g['the_one_person'])
    pac = collections.Counter()
    for g in T('gifts_of_the_pac.tsv'):
        pac[g['seat']] += round(float(g['dollars'])*100)
    people = {s for s, v in people.items() if v > 0}
    pac = {s for s, v in pac.items() if v > 0}
    aide = {r['seat'] for r in T('former_aides.tsv')}
    ties = people | pac | aide
    solo = {s for s in people if one[s] == {'yes'}}-pac-aide
    by = {r['seat']: r for r in seats}
    for col, s in (('gift_of_its_people', people), ('gift_of_its_pac', pac), ('former_aide', aide), ('only_through_one_person', solo)):
        ok('table against lines: '+col, {r['seat'] for r in seats if r[col]}, s) if {r['seat'] for r in seats if r[col]} != s else print('ok   table against lines:', col, len(s))
    ok('tie yes or no', {r['seat'] for r in seats if r['tie'] == 'yes'} == ties, True)
    ok('first days', all(by[s]['first_gift'] == days[s] for s in people), True)
    ok('by its people', tally([by[s] for s in people]), (275, 211, 64, 206, 69))
    ok('by its PAC', tally([by[s] for s in pac]), (81, 38, 43, 49, 32))
    ok('by a former aide', tally([by[s] for s in aide]), (15, 6, 9, 10, 5))
    ok('at least one', tally([by[s] for s in ties]), (292, 219, 73, 219, 73))
    ok('all seats', tally(seats), (535, 316, 219, 435, 100))
    ok('only through one person', len(solo), 26)
    ok('without that person', len(ties)-len(solo), 266)
    for name, s in (('districts with at least one of three', ties), ('the same without that person', ties-solo)):
        ok(name, sum(r['chamber'] == 'House' and any(t['seat'] in s for t in seats if t['seat'] == r['seat'] or (t['chamber'] == 'Senate' and t['seat'][:2] == r['seat'][:2])) for r in seats), 431)
    ok('seats with a gift of that person', sum('yes' in v for v in one.values()), 80)
    ok('the four leaders', [by[s]['tie'] for s in ('LA04', 'SD-S3', 'NY-S3', 'NY08')], ['yes']*4)
    ok('clock', [sum(d <= x for d in days.values()) for x in ('2025-12-31', '2026-06-30', '2026-11-03', '2026-11-23')], [62, 161, 246, 275])
    before = {g['member'] for g in T('gifts_of_people_2023_2024.tsv') if '2023' <= g['day'] < '2025'}
    ok('January 2025, with a tie', (tally([r for r in old if r['tie'] == 'yes']), before == {r['member'] for r in old if r['tie'] == 'yes'}), ((14, 14, 0, 10, 4), True))
    m = T('eight_companies_by_member.tsv')
    want = {'Anthropic': (9, 224), 'Google': (331, 321), 'Lockheed Martin': (357, 311), 'Microsoft': (272, 282), 'JPMorgan': (251, 231), 'Meta': (170, 200), 'Nvidia': (58, 123), 'OpenAI': (19, 99)}
    text = (ROOT/'README.md').read_text(encoding='utf8')
    for r in T('eight_companies.tsv'):
        c = r['company']
        got = tuple(sum(x[c] == 'yes' for x in m if x['election'] == y) for y in ('2023-24', '2025-26'))
        ok('company '+c, got, want[c])
        ok('  its row', (int(r['either_2023_24']), int(r['either_2025_26'])), got)
        row = f"| {c} | {r['people_2023_24']} | {r['pac_2023_24']} | **{got[0]}** | {r['people_2025_26']} | {r['pac_2025_26']} | **{got[1]}** |"
        ok('  in README', row in text, True)
    a, b = '<!-- seats -->\n', '\n<!-- end of seats -->'
    i, j = text.index(a)+len(a), text.index(b)
    if '--write' in sys.argv:
        (ROOT/'README.md').write_text(text[:i]+seats_table(seats)+text[j:], encoding='utf8')
        return
    ok('README has the districts', 'In 431 of the 435 districts at least one of the three has a tie, with or without that one person.' in text, True)
    ok('table of seats in README', text[i:j] == seats_table(seats), True)
    for s in ('| **At least one** | **292** | **219 of 316** | **73 of 219** | **219** | **73** |', '| Gift of people who list Anthropic | 275 | 211 | 64 | 206 | 69 |', '| Gift of its PAC | 81 | 38 | 43 | 49 | 32 |', '| Former aide | 15 | 6 | 9 | 10 | 5 |', '| December 31, 2025 | 62 |', '| June 30, 2026 | 161 |', '| Election Day, November 3, 2026 | 246 |', '| November 23, 2026 | 275 |'):
        ok('README has '+s[:40], s in text, True)
    from PIL import Image, ImageChops
    import tempfile
    sys.path.insert(0, str(ROOT/'build'))
    import draw_card
    with tempfile.TemporaryDirectory() as t:
        im = draw_card.main(Path(t)/'c.png')
    ok('card, every pixel', ImageChops.difference(im, Image.open(ROOT/'CARD.png').convert('RGB')).getbbox(), None)
    listed = {}
    for l in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = l.split('  ', 1)
        listed[n] = h
    files = {str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts}-{'MANIFEST.sha256'}
    ok('files listed', files == set(listed), True)
    ok('files unchanged', all(hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == h for n, h in listed.items() if (ROOT/n).exists()), True)
    print('count: PASS' if not BAD else 'count: FAIL '+', '.join(BAD))
    sys.exit(bool(BAD))


if __name__ == '__main__':
    main()
