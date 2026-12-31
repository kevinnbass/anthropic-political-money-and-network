"""Check every gift, the three sums, the days, the quotations, the page, the papers and all image pixels."""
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
    G, T, B, P, F = rows('every_gift'), {r['politician']: r for r in rows('the_three')}, rows('who_gave_to_both_republicans'), rows('anthropics_own_pac'), rows('first_five_of_433_house_members')
    s, w = defaultdict(float), defaultdict(set)
    for r in G:
        s[r['politician']] += float(r['dollars'])
        w[r['politician']].add(r['person_key'])
    equal({k: (round(v, 2), len(w[k])) for k, v in s.items()}, {'Brett Guthrie': (147913.22, 15), 'Jay Obernolte': (102757.18, 20), 'Lori Trahan': (38500.0, 7)}, 'the three sums')
    equal({k: (float(T[k]['dollars']), int(T[k]['people_who_list_Anthropic'])) for k in T}, {k: (round(v, 2), len(w[k])) for k, v in s.items()}, 'the table of the three')
    equal((round(sum(s.values()), 2), len(set.union(*w.values())), len(w['Brett Guthrie'] & w['Jay Obernolte'])), (289170.4, 28, 13), 'together')

    def part(n, a, b):
        x = [r for r in G if r['politician'] == n and a <= r['day'] <= b and r['kind'] == 'gift']
        return len({r['person_key'] for r in x}), round(sum(float(r['dollars']) for r in x), 2)
    equal((part('Brett Guthrie', '2026-06-23', '2026-06-30'), part('Jay Obernolte', '2026-07-16', '2026-07-23'), part('Lori Trahan', '2026-08-26', '2026-09-03'), part('Brett Guthrie', '2026-09-10', '2026-12-31')), ((4, 62913.22), (5, 30500.0), (6, 30000.0), (0, 0)), 'the stretches')
    last = {r['person_key'] for r in G if r['politician'] == 'Jay Obernolte' and r['day'] in ('2026-07-22', '2026-07-23')}
    equal((len(last), sum(float(r['dollars']) for r in G if r['politician'] == 'Brett Guthrie' and r['person_key'] in last)), (2, 37500.0), 'the two of July 22 and 23')
    equal(round(sum(float(r['dollars']) for r in G if r['day'] < '2026-06-04')), 88287, 'before the draft')
    equal([(r['at_least_dollars_to_each'], r['people'], r['of_them_list_Anthropic']) for r in B], [('1', '68', '13'), ('1000', '51', '12'), ('3500', '30', '12'), ('7000', '12', '6')], 'both')
    equal((sum(int(r['dollars']) for r in P), [r['member'] for r in F[:2]], [(r['gifts_from_people'], round(float(r['dollars'])), r['of_them_from_people_who_list_Anthropic']) for r in rows('guthries_gifts_from_everybody')]), (10500, ['Brett Guthrie', 'Jay Obernolte'], [('266', 486075, '0'), ('32', 159280, '4'), ('51', 121117, '0')]), 'PAC, House, three stretches')
    equal([round(100*float(T[k]['dollars'])/float(T[k]['dollars_from_all_named_people'])) for k in ('Jay Obernolte', 'Brett Guthrie', 'Lori Trahan')], [11, 5, 3], 'the shares')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Anthropic’s people gave $289,170 to three who steer the AI inspection bill.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000, 'Nothing here ties a gift to the bill.' in alt), (True,)*3, 'page, limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('hr9925.htm', 'shall retain a third party to perform an independent audit'), ('hr9925.htm', 'shall retain an independent verification organization'), ('hr9925.htm', 'no State or political subdivision of a State may adopt or enforce any law, regulation, order, or other requirement that imposes new substantive obligations on artificial intelligence developers with respect to any Covered Subject Area.'), ('trahan_20261119.txt', 'State laws more protective than the legislation are preserved.'), ('BILLSTATUS-119hr9925.xml', 'and in addition to the Committee on Science, Space, and Technology'), ('hr9925.htm', 'ongoing assessment'), ('BILLSTATUS-119hr9925.xml', 'Referred to the Committee on Energy and Commerce'),
                     ('therecord_guthrie_20260916.txt', 'has garnered support from OpenAI, Anthropic'), ('therecord_guthrie_20260916.txt', 'I\'m not going to say that the bill is going to move,'), ('therecord_guthrie_20260916.txt', 'It\'s really complicated, and I wouldn\'t want to do something in a lame duck session to do it quickly and not get it right.'),
                     ('obernolte_draft_20260604.txt', 'June 4, 2026'), ('obernolte_draft_20260604.txt', 'released a discussion draft of the Great American AI Act'), ('trahan_20260723.txt', 'July 23, 2026'), ('trahan_20261119.txt', 'released a section-by-section summary of her updated')):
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
    print('$289,170 from 28 people to three members of the House.')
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
