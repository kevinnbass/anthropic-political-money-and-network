"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its paper and counts the gifts, the 973, the gifts to Mike Rounds and the Democratic money again."""
import argparse
import collections
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
import draw_grid
ROOT = Path(__file__).resolve().parent.parent
FIVE = ('Brett Guthrie', 'Shelley Moore Capito', 'Jay Obernolte', 'Pete Ricketts', 'Brian Mast')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9<>/]', '', html.unescape(t).lower())


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


# what the grid has to print: receiver, then day and dollars of A, B, C and W. Typed in after a look at the reports.
GRID = {
    'Brett Guthrie': (('05-03', 7000), ('05-01', 7000), ('05-01', 7000), ('04-13', 7231.40)),
    'Jay Obernolte': (('05-01', 7000), ('05-01', 7000), ('05-01', 7000), ('04-10', 7000)),
    'Brian Mast': (('05-04', 7000), ('05-01', 7000), ('05-01', 7000), ('04-16', 7000)),
    'Pete Ricketts': (('05-04', 7000), ('05-01', 7000), ('05-01', 7000), ('04-22', 7000)),
    'Shelley Moore Capito': (('05-02', 7000), ('05-11', 7000), ('05-02', 7000), ('04-12', 7000)),
    'Mike Rounds': (('06-01', 7000), ('05-19', 7000), ('05-18', 7000), ('05-18', 7000))}


def grid(page, limits, alt):
    """every field of the grid against both tables of the gifts, the list above and the picture in words"""
    N = draw_grid.numbers()
    need([r[0] for r in N['who']] == list(GRID) and len(N['field']) == 24, 'grid: the six rows')
    for table, to in ((ROOT/'map/tables/every_gift_on_the_map.tsv', 'receiver'), (ROOT/'tables/every_gift_to_the_six.tsv', 'to')):
        T = rows(table)
        for n, line in GRID.items():
            for p, (day, dollars) in zip('ABCW', line):
                g = [(r['day'], float(r['dollars'])) for r in T if r['person'] == p and r[to] == n]
                need(g == [('2026-'+day, dollars)] and N['field'][n, p] == g[0], f'grid: {p} to {n} in {table.name}')
                need({r['employer_as_printed'].lower() for r in T if r['person'] == p} == {'anrok' if p == 'W' else 'anthropic'}, 'grid: the employer of '+p)
    need(N['firm'] == {'A': 'Anthropic', 'B': 'Anthropic', 'C': 'Anthropic', 'W': 'Anrok'}, 'grid: the employers')
    for n, line in GRID.items():
        words = ', '.join(f"{p} {draw_grid.usd(m)} on {draw_grid.date('2026-'+d)}" for p, (d, m) in zip('ABCW', line))
        need(any(s.startswith(n+' (') and s.endswith(': '+words+'.') for s in alt.splitlines()), 'grid: ALT.txt, '+n)
    need(N['count'] == {'1': 1560, '2': 21, '3': 8, '4': 0, '5': 1, '6': 4, 'at least one': 1594}, 'grid: how many of the six')
    M = rows(ROOT/'map/tables/every_gift_on_the_map.tsv')
    for r in rows(ROOT/'map/tables/who_got_it.tsv'):
        g = [x for x in M if x['receiver'] == r['receiver']]
        need(len({x['person'] for x in g}) == int(r['people']) and (min(x['day'] for x in g), max(x['day'] for x in g)) == (r['first_day'], r['last_day']), 'grid: people or days of '+r['receiver'])
    need('1,594 people' in page and page.index('](CARD_2.png)') < page.index('](map/CARD.png)') < page.index('](CARD.png)'), 'the order of the pictures on the page')
    need((len(M), len({x['person'] for x in M})) == (53, 22) and '29 more gifts from 18 more people' in limits, 'what the grid leaves out')
    with Image.open(ROOT/'CARD_2.png') as saved:
        im = draw_grid.draw()
        need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: CARD_2.png')


def check(args):
    G, K, E, V, R, D, S6 = [draw_card.table(n) for n in ('every_gift_to_the_five', 'how_many_of_the_five_a_person_gave_to_in_may', 'the_acts_and_the_primaries', 'the_gavels', 'the_reports', 'democratic_committees_may_1_to_11', 'mike_rounds_by_june_1')]
    M = draw_card.money
    need((len(G), len({r['person'] for r in G}), M(G)) == (66, 25, 487170.40), '66 gifts, 25 people, $487,170')
    need([M(r for r in G if r['lawmaker'] == n) for n in FIVE] == [122913.22, 104000, 102757.18, 100500, 57000], 'the sums of the five')
    need((M(r for r in G if r['day'] < '2026-05'), M(r for r in G if r['day'][:7] == '2026-05'), M(r for r in G if r['day'] >= '2026-06')) == (59787.12, 150500, 276883.28), 'before, May, after')
    for p in 'ABC':
        g = [r for r in G if r['person'] == p and '2026-05-01' <= r['day'] <= '2026-05-11']
        need(sorted(r['lawmaker'] for r in g) == sorted(FIVE) and {float(r['dollars']) for r in g} == {7000}, 'person '+p)
    g = [r for r in G if r['person'] == 'D']
    need(len({r['lawmaker'] for r in g}) == 4 and {float(r['dollars']) for r in g} == {7000} and max(r['day'] for r in g) == '2026-05-31', 'person D')
    need([(r['people'], r['of_them_list_Anthropic']) for r in K] == [('3', '3'), ('1', '1'), ('0', '0'), ('13', '0'), ('956', '3')], 'the 973')
    need(len(D) == 17 and len(E) == 12 and len(V) == 5 and len(R) == 92, 'how many rows')
    first = [r for r in G if r['day'] == '2026-05-01' and r['person'] in 'ABC']
    need((len(first), M(first), len({r['lawmaker'] for r in first})) == (9, 63000, 4), 'the first of May')
    need(M(r for r in G if '2026-05-01' <= r['day'] <= '2026-05-11') == 136000, 'the five from May 1 to 11')
    need(sum(int(r['dollars_from_people_who_list_Anthropic']) for r in D) == 160000, 'the Democratic committees')
    need({r['person']: (r['day'], float(r['dollars'])) for r in S6 if r['person'] in 'ABCD'} == {'C': ('2026-05-18', 7000), 'B': ('2026-05-19', 7000), 'A': ('2026-06-01', 7000), 'D': ('2026-06-01', 1000)} and M(S6) == 61600, 'Mike Rounds')
    need(set(G[0]) == {'day', 'person', 'lawmaker', 'paid_to', 'dollars', 'already_taken_off_because_paid_back'}, 'a column too many in the gift table')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    grid(page, limits, alt)
    need(page.startswith('# Three people at Anthropic. The same five Republicans. $7,000 each time.\n') and len(alt.split('The first card (CARD.png). ')[1]) < 1000, 'headline or ALT')
    need('docquery' not in page+limits and not any(r['report'] in page+limits for r in R), 'a single report on the page')
    for s in ('$105,000', '$59,787', '$150,500', '$276,883', '$487,170', '973', '$63,000', '$136,000', '$160,000', '$54,600', '25 people', 'May 12', 'May 19', 'June 2', '17 Democratic', 'Mike Rounds, a Republican from South Dakota, $7,000')+tuple(f'${M(r for r in G if r["lawmaker"] == n):,.0f}' for n in FIVE):
        need(s in page, 'not on the page: '+s)
    need(all(r['address'] in page for r in E), 'an address is missing on the page')
    for r in rows(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        for r in E:
            need(flat(r['exact_words']) in flat((args.papers/r['saved_file']).read_text(encoding='utf-8', errors='replace')), r['saved_file']+': '+r['exact_words'])
        for r in V:
            t = (args.papers/r['saved_file']).read_text(encoding='utf-8', errors='replace')
            last = r['lawmaker'].split()[-1]
            if r['chamber'] == 'House':
                i = t.index(f'<lastname>{last}</lastname>')
                code = {'Guthrie': 'IF00', 'Obernolte': 'SY15', 'Mast': 'FA00'}[last]
                need(re.search(f'comcode="{code}" rank="1" leadership="Chair"', t[i:t.index('</member>', i)]), 'gavel of '+last)
                need(re.search(f'comcode="{code}".*?fullname>(Committee on )?'+r['chairs'].replace('Committee on ', '').replace('Sub', '').replace('subcommittee on ', '').split(' on ')[-1], t, re.S), 'name of the panel of '+last)
            else:
                i = t.index(r['chairs'])
                need(next(m for m in re.findall(r'<member>.*?</member>', t[i:], re.S) if '<position>Chairman</position>' in m).count(f'<last>{last}</last>') == 1, 'gavel of '+last)
        # the gifts once more, out of the single lines
        S = collections.Counter()
        for r in rows(args.papers/'fec_lines_without_names.tsv'):
            S[r['person'], r['lawmaker'], r['paid_to']] += round(float(r['dollars'])*100)
        need({r['report'] for r in rows(args.papers/'fec_lines_without_names.tsv')} <= {r['report'] for r in R}, 'a report is missing')
        T = collections.Counter()
        for r in G:
            T[r['person'], r['lawmaker'], r['paid_to']] += round(float(r['dollars'])*100)
        need(S == T, 'the lines of the reports give other sums')
        C, A = collections.Counter(), collections.Counter()
        for r in rows(args.papers/'the_people_of_may_without_names.tsv'):
            n = sum(float(r[x]) > 0 for x in FIVE)
            C[n] += 1
            A[n] += bool(r['letter_if_the_person_lists_Anthropic'])
        need(all((C[int(r[next(iter(r))])], A[int(r[next(iter(r))])]) == (int(r['people']), int(r['of_them_list_Anthropic'])) for r in K) and sum(C.values()) == 973, 'the 973 counted again')
        # Mike Rounds twice: the lines of the raw reports and the FEC's bulk file
        ways = []
        for n in ('rounds_lines_without_names.tsv', 'rounds_bulk_file_without_names.tsv'):
            c = collections.Counter()
            for r in rows(args.papers/n):
                c[r['day'], r['person']] += round(float(r['dollars'])*100)
            ways.append(c)
        need(ways[0] == ways[1] == {(r['day'], r['person']): round(float(r['dollars'])*100) for r in S6}, 'Mike Rounds counted twice')
        # the Democratic money: the bulk file (the table) and the lines of the 17 raw reports
        c, who = collections.Counter(), set()
        for r in rows(args.papers/'democratic_lines_without_names.tsv'):
            c[r['fec_number']] += float(r['dollars'])
            who.add(r['person'])
        need(c == {r['fec_number']: int(r['dollars_from_people_who_list_Anthropic']) for r in D} and len(who) == 12 and not who & set('ABCD'), 'the Democratic money counted twice')
        print(len(E), 'passages, 5 gavels,', sum(1 for _ in S), 'sums, 973 people, 19 lines to Mike Rounds and', '$160,000 to 17 committees found in the papers.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('24 fields of the grid, both cards, previews and manifest match.')
    import count_v2
    count_v2.check()
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
