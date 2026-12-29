"""Check the two lists, all gifts of the 15, the 95 givers, the sums, the page, the papers and all image pixels."""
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
    G, N, S, A, R = [rows(n) for n in ('the_two_lists', 'how_many_of_the_seven_names', 'technology_services_paid_with_gifts_from_Anthropics_people', 'every_gift_of_the_15', 'the_reports')]
    by, days = defaultdict(float), defaultdict(set)
    for r in G:
        by[r['list'], r['candidate']] += float(r['dollars'])
        days[r['list'], r['person']].add(r['day'])
    equal((len(G), len(by), len({r['person'] for r in G})), (87, 9, 15), 'gifts, names, people')
    for (k, n), v in by.items():
        equal(round(v), {'1': 41167, '2': 30000}[k], n)
    equal(all(len(v) == 1 for v in days.values()), True, 'one day each')
    equal({(r['candidate'] == 'Mark Kelly', r['booked_for']) for r in G}, {(True, 'primary 2028'), (False, 'general election 2026')}, 'elections')
    who = {k: {p for q, p in days if q == k} for k in '12'}
    equal((len(who['1']), len(who['2']), len(who['1'] & who['2'])), (12, 9, 6), 'the lists')
    em = {r['person']: r['employer_as_printed'] for r in G}
    equal([sum(em[p] == 'Anthropic' for p in x) for x in (who['1'], who['2'], em)], [7, 5, 8], 'Anthropic')
    names = {k: {r['candidate'] for r in G if r['list'] == k} for k in '12'}
    # the list of all gifts of the 15 holds the same 87
    row = lambda r, n: (r['day'], r['person'], r['employer_as_printed'], r[n], float(r['dollars']), r['report_of_the_pac'])
    equal(sorted(row(r, 'candidate') for r in G), sorted(row(r, 'for') for r in A if r['for'] in names['1'] | names['2']), 'both gift tables')
    for (k, p), d in days.items():
        that = {r['for'] for r in A if r['person'] == p and r['day'] in d}
        equal(names[k] <= that, True, 'all names on the day, '+p)
        if k == '2':
            equal({x for x in that-names['2'] if 'Committee' not in x and x != 'the PAC itself'}, set(), 'no other candidate that day, '+p)
    equal([len({r['person'] for r in A if r['for'] == n}) for n in ('Manny Rutinel', 'Jon Ossoff')], [3, 5], 'Rutinel and Ossoff')
    n = {int(r['of_the_seven_names']): (int(r['people']), int(r['of_them_list_Anthropic'])) for r in N}
    equal((n, sum(v[0] for v in n.values())), ({7: (9, 5), 4: (2, 0), 2: (3, 0), 1: (5, 0), 0: (76, 6)}, 95), 'the 95')
    s = {r['for']: [int(r[x]) for x in ('dollars_marked_by_people_who_list_Anthropic', 'people_who_list_Anthropic', 'all_dollars_since_May_2026')] for r in S}
    equal((sum(v[0] for v in s.values()), len(s), sum('Committee' in k for k in s)), (320500, 15, 3), 'technology services')
    for k, x in by.items():
        own = sum(float(r['dollars']) for r in G if r['candidate'] == k[1] and r['employer_as_printed'] == 'Anthropic')
        equal(s[k[1]][0], round(own), 'Anthropic at '+k[1])
    equal([s[x][2] for x in ('Mark Kelly', 'Annie Andrews', 'Maxwell Frost', 'Steven Horsford', 'Roy Cooper', 'James Talarico')], [30000]*4+[41167]*2, 'nobody else since May')
    equal((len(R), min(r['from'] for r in R), max(r['through'] for r in R)), (27, '2025-01-01', '2026-11-23'), 'reports')
    self = lambda p: float(next(r['dollars'] for r in A if r['person'] == p and r['for'] == 'the PAC itself'))
    fits = {r['day']: (r['paid_to_Oath'], round(sum(self(p)*.037+.01 for p in r['the_fee_fits_gifts_to_the_PAC_itself_from'].split(' and ')), 2)) for r in rows('oath_in_the_reports') if r['the_fee_fits_gifts_to_the_PAC_itself_from']}
    equal(fits, {'2026-08-07': ('185.01', 185.01), '2026-08-17': ('370.02', 370.02), '2026-09-25': ('185.01', 185.01), '2026-10-02': ('74.01', 74.01)}, 'the fees of Oath')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Anthropic’s people paid $320,500 for tech help for Democrats.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000, 'It can be the PAC, and it can be Oath.' in page), (True, True, True), 'limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('zinc_home.html', 'deliver persistent Democratic majorities'), ('zinc_digidems.html', 'We recruit, train, and embed social & digital communications experts directly onto campaigns'), ('zinc_digidems.html', 'closely with Democratic Party leadership and operatives to identify key races'),
                     ('zinc_our-team.html', 'Allen Blue Co-Founder and Chairman'), ('influencewatch.html', 'co-founder of LinkedIn, Allen Blue'), ('fec_c00679191.html', 'C00679191'), ('fec_limits.html', '$3,500* per election'), ('hgl_oath.html', 'Oath is a political advising platform that empowers Democratic donors to maximize their impact'), ('gc_oath.html', 'recommends the best candidates to support at any given time')):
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
    print('Two lists, 15 people, 87 gifts, 95 givers in 27 reports, $320,500 of technology services.')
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
