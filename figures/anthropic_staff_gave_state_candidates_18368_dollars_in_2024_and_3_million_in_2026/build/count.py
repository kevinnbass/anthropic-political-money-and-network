"""Counts every number of the page and the card again from tables/every_gift.tsv, apart from the program that made the tables, and draws the card again. --papers FOLDER holds every gift against the state lines and finds every outcome and quotation in its paper."""
import csv
import hashlib
import html
import re
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


def table(n):
    return table_at(ROOT/'tables'/(n+'.tsv'))


def table_at(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def same(a, b, what):
    if a != b:
        raise SystemExit(f'count: FAIL {what}: {a} is not {b}')


def papers(folder, g, page):
    for r in table_at(ROOT/'sources.tsv'):
        if r['file']:
            same(hashlib.sha256((folder/r['file']).read_bytes()).hexdigest(), r['sha256'], 'paper '+r['file'])
    ours = sorted((r['state'], r['day'], r['dollars'], r['receiver as the report prints it'], r['number of the line in the state file']) for r in g)
    theirs = [(r['state'], r['day'], r['dollars'], r['receiver'], r['line']) for r in table_at(folder/'state_lines.tsv')]
    left = [r for r in theirs if r[4] == '6325237']
    same([r[2] for r in left], ['39200.00'], 'the gift that is left out')
    late = ('MA', '2026-12-16', '1000.00', 'Spilka Committee')
    same([r[:4] for r in ours if r not in theirs], [late], 'gifts that no state line has')
    same(sorted(r for r in ours if r[:4] != late), sorted(r for r in theirs if r not in left), 'the state lines')
    n = table_at(folder/'ca_becerra_notice_beside_full_report.tsv')
    k = list(n[0])
    same([len(n), [(r[k[0]], r[k[2]]) for r in n if r[k[3]] == 'no']], [46, [('6325237', '39200')]], 'the notice')
    for f, words in {
            'wiki_gov.html': ['Xavier Becerra (Democratic) 65.7%', 'Greg Abbott (Republican) 45.6%', 'Gina Hinojosa (Democratic) 52.8%', 'Josh Shapiro (Democratic) 60.5%', 'Marsha Blackburn (Republican) 45.5%', 'Jonathan Kreiss-Tomkins (Democratic) 51.1%', 'These elections took place in 36 states'],
            'wiki_ag.html': ['Rob Bonta (Democratic) 65.5%'],
            'ak_inaug.html': ['was sworn in as Alaska’s 13th governor Monday', 'Published December 7, 2026'],
            'wiki_2026_Texas_House_of_Representatives_election.html': ['Dustin Burrows (incumbent) 50,471 73.48%'],
            'wiki_Dustin_Burrows.html': ['Speaker of the Texas House of Representatives Incumbent Assumed office January 14, 2025'],
            'wiki_Chris_Welch.html': ['70th Speaker of the Illinois House of Representatives Incumbent Assumed office January 13, 2021', 'On November 5, 2026', 'would not seek another term as Speaker'],
            'wiki_Don_Harmon.html': ['39th President of the Illinois Senate Incumbent Assumed office January 19, 2020'],
            'wiki_Daniel_Didech.html': ['member of the Illinois House of Representatives for the 59th district since 2019', 'chairs the Illinois House Gaming Committee'],
            'ak_press.html': ["I think I'm going to avoid support from any other Anthropic employees."]}.items():
        t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', (folder/f).read_text(encoding='utf-8', errors='replace'))
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
        for w in words:
            same(w in t, True, f+': '+w)
    print(f'papers: {len(ours)} gifts and every outcome found')


def main():
    g = table('every_gift')
    money, people, states, who, other = defaultdict(Decimal), defaultdict(set), defaultdict(set), defaultdict(set), defaultdict(Decimal)
    n, one, giver, kinds, st = defaultdict(int), defaultdict(Decimal), defaultdict(set), defaultdict(Decimal), defaultdict(Decimal)
    for r in g:
        y, d = r['day'][:4], Decimal(r['dollars'])
        kinds[r['kind of receiver'], y] += d
        if r['candidate for state office'] == 'no':
            other[y] += d
            continue
        k = r['state'], r['receiver as the report prints it']
        money[y] += d
        n[y] += d > 0
        people[y].add(r['person'])
        states[y].add(k[0])
        who[y].add(k)
        st[k[0], y] += d
        one[k, y] += d
        giver[k, y].add(r['person'])
    for r in table('by_year'):
        y = r['year']
        same([r['dollars to candidates'], r['gifts'], r['people'], r['states'], r['receivers'], r['dollars to all others']],
             [f'{money[y]:.2f}', str(n[y]), str(len(people[y])), str(len(states[y])), str(len(who[y])), f'{other[y]:.2f}'], 'year '+y)
    for r in table('by_kind'):
        for y in map(str, range(2021, 2027)):
            same(r[y], f"{kinds[r['kind of receiver'], y]:.2f}", 'kind '+r['kind of receiver'])
    for r in table('by_state'):
        for y in map(str, range(2021, 2027)):
            same(r[y], f"{st[r['state'], y]:.2f}", 'state '+r['state'])
    top = sorted(((v, k[0]) for k, v in one.items() if k[1] == '2026'), key=lambda a: -a[0])[:10]
    ten = table('the_ten')
    same([(r['receiver as the report prints it'], r['dollars in 2026'], r['people in 2026']) for r in ten],
         [(k[1], f'{v:.2f}', str(len(giver[k, '2026']))) for v, k in top], 'the ten')
    page = (ROOT/'README.md').read_text(encoding='utf-8')
    same(f"for state office ${money['2024']:,.2f} in 2024 and ${money['2026']:,.2f} in 2026." in page, True, 'the first sentence of the page')
    alt = (ROOT/'ALT.txt').read_text(encoding='utf-8')

    def usd(x):
        return '$'+f'{Decimal(x):,.2f}'.removesuffix('.00')
    for y in sorted(money):
        same(f"| {y} | {usd(money[y])} | {n[y]} | {len(people[y])} | {len(states[y])} | {usd(other[y])} |" in page, True, 'year on the page '+y)
        same(f'{y} ${float(money[y]):,.0f}' in alt, True, 'year in ALT '+y)
    for r in ten:
        same(f"| {r['candidate']} | {r['party']} | {r['state']}, {r['office']} | {usd(r['dollars in 2026'])} | {r['people in 2026']} | {r['the whole fact']}" in page, True, 'on the page: '+r['candidate'])
        same(f"{r['candidate']}, {r['party']}, {r['state']}, ${float(r['dollars in 2026']):,.0f} from {r['people in 2026']}, {r['what became of the candidate']}" in alt, True, 'in ALT: '+r['candidate'])
    for r in table('by_kind'):
        same(f"| {r['kind of receiver']} | {r['candidate for state office']} | {usd(r['2024'])} | {usd(r['2025'])} | {usd(r['2026'])} |" in page, True, 'kind on the page')
    same('about %d times' % round(money['2026']/money['2024']) in page, True, 'times')
    same(f"{len(people['2026'])} people gave to {len(who['2026'])} candidates in {len(states['2026'])} states" in page, True, 'people')
    cover = table('what_is_missing_by_state')
    same(f"missing in {sum(r['records'].startswith('open') for r in cover)} states" in page, True, 'missing states')
    lim = (ROOT/'LIMITS.md').read_text(encoding='utf-8')
    u = 'candidate, other state office'
    small = {(r['state'], r['receiver as the report prints it']) for r in g if r['kind of receiver'] == u}
    same(f'{len(small)} candidates stand' in lim and f"${kinds[u, '2026']:,.0f} of the 2026 sum" in lim, True, 'offices not checked')
    same(f"In {sum(r['cells searched for the name'].startswith('employer and job') for r in cover)} states the name" in lim, True, 'both cells')
    each = defaultdict(Decimal)
    for r in g:
        if r['candidate for state office'] == 'yes' and r['day'][:4] == '2026':
            each[r['person']] += Decimal(r['dollars'])
    order = sorted(each.values(), reverse=True)
    same([r['dollars in 2026'] for r in table('by_person_2026')], [f'{x:.2f}' for x in order], 'person by person')
    part = [round(100*sum(order[:k])/sum(order)) for k in (10, 5)]
    same(f'Ten people gave {part[0]} percent of the 2026 money, five gave {part[1]} percent' in page, True, 'the ten and the five')
    one_day = {r['receiver as the report prints it']: (r['person'], r['day'], r['dollars']) for r in g if r['number of the line in the state file'] in ('155560102', '155541786')}
    a, b = one_day['Texans for Greg Abbott'], one_day['Burrows, Dustin R. (The Honorable)']
    same((a[0], a[1], a[2], b[1], b[2]), (b[0], '2026-10-06', '300000.00', '2026-10-06', '100000.00'), 'the day in Texas')
    same(max(r['day'] for r in g if r['candidate for state office'] == 'yes' and r['state'] != 'MA'), '2026-10-26', 'the newest gift')
    same('6325237' in {r['number of the line in the state file'] for r in g}, False, 'the gift that is left out')
    of = sum(money for (s, y), money in st.items() if y == '2026' and s in 'CA CO IL MA MI MN NM NY TX VA'.split())
    same(f'${of:,.2f}' in page, True, 'the ten states')
    same(all(r['the whole fact'] in page for r in ten), True, 'what became of the ten')
    for p in re.findall(r'\]\((?!http)([^)#]+)\)', page):
        same((ROOT/p).is_file(), True, 'link '+p)
    if '--tables' not in sys.argv:
        for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
            h, p = line.split('  ')
            same(hashlib.sha256((ROOT/p).read_bytes()).hexdigest(), h, 'file '+p)
    if '--check' in sys.argv:
        sys.path.insert(0, str(ROOT/'build'))
        from PIL import Image, ImageChops
        import draw_card
        for name, im in draw_card.pictures():
            old = Image.open(ROOT/name).convert('RGB')
            same((old.size, ImageChops.difference(im, old).getbbox()), (im.size, None), name)
    if '--papers' in sys.argv:
        papers(Path(sys.argv[sys.argv.index('--papers')+1]), g, page)
    print('count: PASS')


main()
