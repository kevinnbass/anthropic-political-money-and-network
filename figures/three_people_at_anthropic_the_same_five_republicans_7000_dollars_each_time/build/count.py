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
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# Three people at Anthropic. The same five Republicans. $7,000 each time.\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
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
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
