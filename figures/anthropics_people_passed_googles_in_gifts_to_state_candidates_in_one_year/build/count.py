"""Adds up every gift again out of tables/every_gift.tsv and compares the tables, the page, the description and all pixels of the card. Looks for Virginia reports counted beside their amendment.
--papers FOLDER also holds every gift against the lines taken from the states' files, the sum against the neighboring page and the second count, and the election years against the saved pages. Last line: count: PASS."""
import argparse
import copy
import csv
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
table = draw_card.table
SEVEN = ['Anthropic', 'Google', 'Nvidia', 'Meta', 'Microsoft', 'OpenAI', 'Andreessen Horowitz']
STATES = ['CA', 'CO', 'IL', 'MA', 'MI', 'MN', 'NM', 'NY', 'TX', 'VA']
YEARS = draw_card.YEARS
TITLE = "Anthropic's people passed Google's in gifts to state candidates. In one year."


def need(ok, what):
    if not ok:
        raise ValueError(what)


def cents(s):
    return round(float(s)*100)


def virginia(gifts, old):
    """a report and its amendment count once, the newest: no counted line may come from a report that a newer version replaced"""
    lines, reports = {r['line in the old report'] for r in old}, {r['old report'] for r in old}
    for r in gifts:
        if r['state'] == 'VA':
            need(r['line'] not in lines and r['report'] not in reports, f"Virginia counts a replaced report: line {r['line']}, report {r['report']}")


def planted(gifts, old):
    """the test must catch the double of April 13, 2025, in both forms: under its old report and under the newer one"""
    new = [r for r in gifts if (r['state'], r['line'], r['report']) == ('VA', '11650787', '448375')]
    gone = [r for r in old if (r['line in the old report'], r['old report'], r['newer report that replaces it']) == ('11522708', '442017', '448375')]
    need(len(new) == 1 and len(gone) == 1 and new[0]['day'] == gone[0]['day'] == '2025-04-13' and new[0]['dollars'] == gone[0]['dollars'] == '2500.00', 'the example from Virginia')
    for report in ('442017', '448375'):
        twin = copy.deepcopy(new[0])
        twin.update(line='11522708', report=report)
        try:
            virginia(gifts+[twin], old)
        except ValueError:
            continue
        raise ValueError('the planted double from Virginia is not caught')


def papers(folder, gifts, money, by_state):
    def read(n):
        with (folder/n).open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    key = lambda r: tuple(r.values())
    raw, mine = [key(r) for r in read('gifts_with_codes.tsv')], [key(r) for r in gifts]
    need(not set(mine)-set(raw) and len(raw)-len(mine) == 8, 'the lines from the states, less eight parts of split gifts in Michigan')
    own = {(r['state'], r['line']) for r in read('giver_is_a_company.tsv')}
    need(len(own) == 4 and not own & {(r['state'], r['line']) for r in gifts}, 'a line whose giver is a company is counted')
    need([key(r) for r in read('virginia_replaced.tsv')] == [key(r) for r in table('virginia_replaced')], 'the replaced lines of Virginia')
    near = {r['state']: cents(r['2026']) for r in read('neighbor_by_state.tsv')}
    for s in STATES:
        need(near.get(s, 0) == by_state['Anthropic', s, '2026'], 'the neighboring page, 2026, '+s)
    second = defaultdict(float)
    for r in read('recount_table.tsv'):
        second[r['company'], r['year']] += float(r['net_to_state_candidates'])
    for y in ('2022', '2024', '2025', '2026'):
        need(abs(money['Google', y]/100-second['Google', y]) < .005*second['Google', y], 'the second count, Google '+y)
    for y in ('2022', '2024', '2025'):
        need(abs(money['Anthropic', y]/100-second['Anthropic', y]) < .01, 'the second count, Anthropic '+y)
    # the page: 1.1% lower
    need(round(100-money['Anthropic', '2026']/second['Anthropic', '2026'], 1) == 1.1, 'the second count, Anthropic 2026')
    for y in ('2022', '2026'):
        t = (folder/f'governors_{y}_wikipedia.html').read_text(encoding='utf-8')
        there = [n for n in ('California', 'Colorado', 'Illinois', 'Massachusetts', 'Michigan', 'Minnesota', 'New_Mexico', 'New_York', 'Texas', 'Virginia') if f'id="{n}"' in t and f'{y}_{n}_gubernatorial_election' in t]
        need(len(there) == 9 and 'Virginia' not in there and '36 states; 3 territories' in t, 'the elections for governor in '+y)
    print("papers: every gift, the neighboring page, the second count and the election years agree")


def check(folder=None):
    money, by_state, person, gave, cand, outside, seen = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(set), defaultdict(int), [], set()
    gifts = table('every_gift')
    for r in gifts:
        c, y = r['company'], r['day'][:4]
        need(c in SEVEN and r['state'] in STATES and '2021-01-01' <= r['day'] <= ('2026-12-28' if r['state'] == 'MA' else '2026-12-11'), 'a line outside the count')
        need(re.fullmatch(re.escape(c)+r' \d{3,4}', r['giver']), 'a giver without a code')
        need(0 <= cents(r['paid back']) <= max(0, cents(r['dollars'])), 'more paid back than given')
        k = (r['state'], r['committee'], r['report'], r['line'])
        need(k not in seen or r['line'] in ('', 'None'), 'a line stands twice: '+' '.join(k))
        seen.add(k)
        v = cents(r['dollars'])-cents(r['paid back'])
        if r['kind'] == 'outside group':
            outside.append((r['receiver as filed'], r['giver'], y, v))
            continue
        need(r['kind'] == 'candidate for state office', 'the kind of a receiver')
        money[c, y] += v
        by_state[c, r['state'], y] += v
        person[c, y, r['giver']] += v
        if cents(r['dollars']) > 0:
            gave[c, y].add(r['giver'])
        if y == '2026':
            cand[r['state'], r['committee'], c] += v
    old = table('virginia_replaced')
    virginia(gifts, old)
    planted(gifts, old)
    rows = table('by_company_and_year')
    need([(r['company'], r['year']) for r in rows] == [(c, y) for c in SEVEN for y in YEARS], 'the companies and years')
    b = {}
    for r in rows:
        k = r['company'], r['year']
        b[k] = r
        q = sorted((v for (c, y, g), v in person.items() if (c, y) == k and v > 0), reverse=True)
        need(cents(r['dollars to candidates for state office']) == money[k], 'the sum: '+' '.join(k))
        need([int(r['givers']), cents(r['largest giver']), cents(r['five largest givers']), int(r['givers of $10,000 or more'])] == [len(gave[k]), sum(q[:1]), sum(q[:5]), sum(v >= 1000000 for v in q)], 'the givers: '+' '.join(k))
    rows = table('by_state')
    need([(r['company'], r['state']) for r in rows] == [(c, s) for c in SEVEN for s in STATES], 'the states')
    for r in rows:
        for y in YEARS:
            need(cents(r[y]) == by_state[r['company'], r['state'], y], f"the state: {r['company']} {r['state']} {y}")
    rows = table('every_candidate_2026')
    need({(r['state'], r['committee']) for r in rows} == {k[:2] for k in cand}, 'the candidates')
    for r in rows:
        for c in SEVEN:
            need(cents(r[c]) == cand[r['state'], r['committee'], c], 'the candidate: '+r['receiver as filed'])
    need(len(outside) == 3 and len({o[1] for o in outside}) == 3 and sum(o[3] for o in outside) == 205000000 and all('MAHAN' in o[0].upper() and o[1].startswith('Google') and o[2] == '2026' for o in outside), 'the outside group')
    a, g = money['Anthropic', '2026'], money['Google', '2026']
    six = sum(round(money[c, '2026']/100) for c in SEVEN[1:])
    need(a > 200*six and money['Google', '2025'] > money['Anthropic', '2025'] and all(money['Anthropic', '2026'] > money[c, '2026'] for c in SEVEN[1:]), 'the title')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'\n'), 'the title of the page')
    usd = draw_card.usd
    for c in SEVEN:
        need(f"| {c} | {' | '.join(usd(money[c, y]/100) for y in YEARS)} | {len(gave[c, '2026'])} |" in page, 'the row on the page: '+c)
        need(usd(money[c, '2026']/100) in alt, 'the description: '+c)
    left = {r['company']: r for r in table('left_out_2026')}
    p = 'parties, PACs and outside groups'
    f = b['Anthropic', '2026'], b['Google', '2026']
    big = 'givers of $10,000 or more'
    five = 'five largest givers'
    for w in (f"gave **{usd(a/100)}** to the campaigns", f"gave **{usd(g/100)}**. In 2025 it was **{usd(money['Anthropic', '2025']/100)}** against **{usd(money['Google', '2025']/100)}**", f'**{usd(six)}** in 2026, less than half',
              f"gave those {usd(float(left['Google'][p]))}, Anthropic's people {usd(float(left['Anthropic'][p]))}",
              f'gave {usd(2050000)} to', f'with {usd((g+205000000)/100)}', f"five of {f[0]['givers']} givers gave {usd(float(f[0][five]))}, at Google five of {f[1]['givers']} gave {usd(float(f[1][five]))}",
              f'{f[0][big]} people at Anthropic gave $10,000 or more, {f[1][big]} at Google', f"{usd((a-cents(f[0]['largest giver']))/100)} against {usd((g-cents(f[1]['largest giver']))/100)}",
              f"{f[1]['givers']} against {f[0]['givers']}", f"{usd((a-by_state['Anthropic', 'CA', '2026'])/100)} against {usd((g-by_state['Google', 'CA', '2026'])/100)}", f"Anthropic {usd(money['Anthropic', '2022']/100)}, Google {usd(money['Google', '2022']/100)}",
              f'{len(gifts):,} lines', f'{len(old)} lines, not counted', "It is the employees' own money, and giving is legal"):
        need(w in page, 'the page lacks: '+w)
    need(usd(six) in alt and usd(money['Google', '2025']/100) in alt and usd(money['Anthropic', '2025']/100) in alt, 'the description: the six and 2025')
    need(6 < int(f[1]['givers'])/int(f[0]['givers']) < 7.5 and all(cents(q[five]) > cents(q['dollars to candidates for state office'])/2 for q in f), 'the words on the givers')
    need(all(by_state[c, 'NY', y] == 0 for c in SEVEN for y in ('2021', '2022')), 'New York in 2021 and 2022')
    if folder:
        papers(folder, gifts, money, by_state)
    for r in table('kept_apart_waymo_linkedin_github'):
        need(usd(float(r['2026'])) in page, 'kept apart: '+r['company'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as h:
        src = [r['newest gift counted here'] for r in csv.DictReader(h, delimiter='\t', quoting=csv.QUOTE_NONE)]
    need(src == [max(r['day'] for r in gifts if r['state'] == s and r['kind'] != 'outside group') for s in STATES]+['', ''], 'the sources and the newest gift of each state')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    print(f'{len(gifts):,} lines add up to every sum: Anthropic {usd(a/100)}, the six others {usd(six)} in 2026.')
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'the picture differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == h, 'the manifest: '+n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    q = p.parse_args()
    try:
        check(q.papers)
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f'count: FAIL: {exc}')
