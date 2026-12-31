"""Check the 16 gifts, the 4,222 people, the funds, the quotations, the page, the papers and all image pixels."""
import argparse
import csv
import hashlib
import html
import re
import sys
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
    G, N, F, Q = rows('the_16_gifts'), rows('how_many_gave_to_all_three'), rows('the_21_funds'), rows('van_hollens_joint_fund_by_quarter')
    equal((len(G), {r['dollars'] for r in G}, {r['employer_as_printed'] for r in G}, min(r['day'] for r in G), max(r['day'] for r in G)), (16, {'12000'}, {'Anthropic'}, '2026-08-24', '2026-09-30'), 'the 16 gifts')
    by = defaultdict(set)
    for r in G:
        by[r['person']].add(r['senator'])
    equal(sorted(k for k, v in by.items() if len(v) == 3), list('ABCD'), 'gave to all three')
    s = defaultdict(int)
    for r in G:
        s[r['senator']] += int(r['dollars'])
    equal(dict(s), {'Chris Van Hollen': 84000, 'Kirsten Gillibrand': 48000, 'Alex Padilla': 60000}, 'the three sums')
    four = [r for r in G if r['person'] in 'ABCD']
    equal((len(four), sum(r['day'] in ('2026-09-26', '2026-09-29') for r in four)), (12, 10), 'ten of twelve on two days')
    equal(sum(int(r['people']) for r in rows('people_by_number_of_senators')), 4222, 'everybody')
    equal([(r['at_least_dollars_to_each'], r['people'], r['of_them_list_Anthropic'], r['people_when_the_state_is_ignored']) for r in N], [('500', '5', '4', '6'), ('1000', '5', '4', '6'), ('3500', '4', '4', '4'), ('12000', '4', '4', '4')], 'all three')
    equal((sum(r['day'] == '2026-09-29' for r in G), sum('2026-09-26' <= r['day'] <= '2026-09-30' for r in G)), (9, 14), 'the last days of September')
    joint = {r['fund']: r for r in F}
    equal((len(F), [joint[n]['their_dollars'] for n in ('Van Hollen Victory Fund', 'Gillibrand Victory Fund', 'Adelante Fund')]), (21, ['84000', '48000', '60000']), 'the funds')
    equal((round(sum(float(r['from_people_in_all']) for r in Q)), [r['from_people_in_all'] for r in Q[3:6]]), (168783, ['0.00']*3), 'the quarters')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Three senators, $12,000 each, four people. All four list Anthropic.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000, 'nothing here ties a gift to a senator’s words' in page), (True,)*3, 'page, limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('nextgov_dec17.html', 'Van Hollen said an AI safety bill, which he is crafting, should be introduced within the first 100 days of the next Congress, when Democrats take control of both chambers in January.'), ('nextgov_dec17.html', 'mandatory evaluation process'),
                     ('vanhollen_letter_20260923.txt', 'a formal agreement that would slow down, and potentially enact a mutual pause in, frontier AI development'), ('vanhollen_letter_20260923.txt', 'Alex Padilla (D-Calif.)'), ('nextgov_dec17.html', 'Subcommittee ranking member Chris Van Hollen'),
                     ('two_posts_dec18.tsv', 'We need a pause on frontier AI to put safeguards in place.'), ('g38795.html', 'designation of Anthropic as a supply-chain risk is a dangerous misuse of a tool meant to address adversary-controlled technology.'),
                     ('padilla_eo.html', 'the Trump Administration is attacking state leadership and basic safeguards in one fell swoop.'), ('dscc_chair2028.html', 'will return as Chair of the Democratic Senatorial Campaign Committee (DSCC) for the 2028 cycle'),
                     ('class1.html', 'Gillibrand, Kirsten E. (D-NY)'), ('class1.html', 'Expire in 2031'), ('class3.html', 'Van Hollen, Chris (D-MD)'), ('class3.html', 'Padilla, Alex (D-CA)'), ('class3.html', 'Expire in 2029')):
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
    print('16 gifts of $12,000, 4,222 people, four at all three senators.')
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
