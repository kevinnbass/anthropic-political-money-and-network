"""Check the gifts of the nine, the calendar, the count of everybody, the page, the paper and all image pixels."""
import argparse
import csv
import hashlib
import html
import re
import sys
from collections import defaultdict
from datetime import date, datetime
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
    A, P, N, C, F = [rows(n) for n in ('every_gift_of_the_nine', 'the_nine_people', 'how_many_of_the_41', 'the_41_campaigns', 'first_gifts_to_the_22')]
    G = [r for r in A if r['running_for'] != 'other']
    who, days = defaultdict(set), defaultdict(list)
    for r in G:
        who[r['campaign']].add(r['person'])
        days[r['campaign']].append(r['day'])
    equal((len(A), len(G), len(who), sum(int(r['dollars']) for r in G)), (173, 149, 22, 507500), 'gifts')
    equal(min(len(v) for v in who.values()), 3, 'at least three of the nine')
    equal((min(r['day'] for r in A) >= '2026-07-20', max(r['day'] for r in A) <= '2026-10-05'), (True, True), 'days')
    for r in P:
        own = defaultdict(int)
        for g in A:
            if g['person'] == r['person']:
                own[g['campaign']] += int(g['dollars'])
        equal((str(sum(v >= 3500 for v in own.values())), str(len(own)), str(sum(own.values()))), (r['campaigns_with_3500_dollars_or_more'], r['campaigns_in_all'], r['dollars']), 'person '+r['person'])
    equal([r['employer_as_printed'] for r in P], ['Anthropic', 'no job listed']+['Anthropic']*4+['Trajectory Labs', 'Anthropic', 'Rethink Priorities'], 'employers')
    n = {int(r['campaigns_with_3500_dollars_or_more_from_one_person']): (int(r['people']), int(r['of_them_list_Anthropic'])) for r in N}
    part = lambda a, b: tuple(sum(v[k] for x, v in n.items() if a <= x <= b) for k in (0, 1))
    equal([part(*x) for x in ((18, 20), (14, 15), (13, 13), (11, 12), (8, 10), (1, 7), (0, 0), (0, 41))], [(5, 4), (4, 2), (3, 0), (11, 2), (30, 3), (3046, 38), (161183, 7), (164282, 56)], 'everybody')
    equal(sorted(x for x, v in n.items() if x >= 14 for _ in range(v[0])), sorted(int(r['campaigns_with_3500_dollars_or_more']) for r in P), 'the nine are the top nine')
    equal((len(C), sum(r['party'] == 'Republican' for r in C), min(int(r['people_who_list_Anthropic_with_500_dollars_or_more']) for r in C), len({x for r in C for x in r['reports'].split()})), (41, 4, 4, 82), 'the 41')
    week = lambda d: (date.fromisoformat(d)-date(2026, 7, 20)).days//7
    fresh = {r['campaign'] for r in F if r['earlier_from_and_dollars'] == 'none'}
    equal((len(fresh), {week(min(days[x])) for x in fresh}), (15, set(range(7))), 'first gifts, seven weeks in a row')
    equal(all(r['first_gift_of_the_nine_since_July_20_2026'] == min(days[r['campaign']]) for r in F), True, 'first days')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    for line in page.split('## The calendar')[1].split('**A first gift')[0].splitlines():
        if line.startswith('| ') and line[2:].split(' ')[0] in ('July', 'August', 'September'):
            w = week(datetime.strptime(line.split('|')[1].strip()+' 2026', '%B %d %Y').date().isoformat())
            for x in line.split('|')[2].strip().split(', '):
                c = [sum(week(d) == k for d in days[x]) for k in range(11)]
                equal((c[w], c.count(c[w]) == 1 or (x in ('Darren Soto', 'Manny Rutinel') and c.index(max(c)) == w)), (max(c), True), 'the week of '+x)
    equal({(r['campaign'], r['election']) for r in G if r['campaign'] in ('Mark Kelly', 'Adam Schiff')}, {('Mark Kelly', 'primary 2028'), ('Adam Schiff', 'primary 2030')}, 'elections')
    equal((sum(r['came_as'] == 'tech help' for r in G), sum(int(r['dollars']) for r in G if r['came_as'] == 'tech help'), all((r['came_as'] == 'tech help') == (r['service'] == 'Zinc Collective') for r in G)), (74, 248500, True), 'tech help')
    one = defaultdict(set)
    for r in G:
        one[r['person'], r['day']].add(r['campaign'])
    equal((len(one['E', '2026-09-11']), len(one['A', '2026-09-03'])), (11, 10), 'one day')
    equal(page.splitlines()[0], '# New week, new Democrats, the same nine people. Six list Anthropic.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000, 'No paper found says who picked the names, or if anybody did.' in page), (True, True, True), 'limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('fec_limits.html', '$3,500* per election'),):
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
    print('Nine people, 22 Democrats, 149 gifts, 164,282 givers to 41 campaigns.')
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
