"""Check the seven, their 22 gift rows, the country, the page, the papers and all image pixels."""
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
    G, P, N, A = [rows(n) for n in ('every_gift_of_the_seven_2026', 'the_seven_people', 'how_many_people_gave_to_the_three', 'the_ads')]
    by, who, first = defaultdict(float), defaultdict(float), {}
    for r in G:
        by[r['politician']] += float(r['dollars'])
        who[r['person'], r['politician']] += float(r['dollars'])
        first.setdefault((r['person'], r['politician']), r['day'])
    equal((len(G), sum(by.values()), dict(by)), (22, 117300, {'Marsha Blackburn': 63300, 'Tom Cotton': 29500, 'Celeste Maloy': 24500}), 'gifts')
    equal([r['person'] for r in P], list('ABCDEFG'), 'letters')
    for r in P:
        for n in ('Tom Cotton', 'Celeste Maloy', 'Marsha Blackburn'):
            s = n.split()[-1]
            equal((float(r['to_'+s]), r['first_gift_to_'+s]), (who[r['person'], n], first[r['person'], n]), r['person']+' '+s)
        order = ', '.join(sorted(('Cotton', 'Maloy', 'Blackburn'), key=lambda s: r['first_gift_to_'+s]))
        equal(order, r['order'], 'order '+r['person'])
        equal(order == 'Cotton, Maloy, Blackburn', r['employer'] == 'Anthropic', 'the order of the five, '+r['person'])
    equal(([r['employer'] for r in P], sorted(r['state'] for r in P)), (['Anthropic']*5+['Redwood Research', 'AI Futures Project'], ['California']*6+['New Hampshire']), 'employers and states')
    n = {r['gave_500_dollars_or_more_in_2026_to']: int(r['people']) for r in N}
    equal((sum(n.values()), n['all three'], sum(v for k, v in n.items() if ' and ' in k), sum(v for k, v in n.items() if 'only' in k)), (3143, 7, 38, 3098), 'the country')
    equal([r['politician'] for r in A], ['Marsha Blackburn', 'Celeste Maloy', 'Tom Cotton'], 'ads')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Seven people funded Cotton, Maloy and Blackburn. All seven work in AI.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000, "No filing says whose money paid for the ads." in page), (True, True, True), 'limits, alt, sums')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', '', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('BILLSTATUS-119s1705.xml', 'Cotton'), ('pr_20260422.html', 'the discussion draft she released last month of her TRUMP AMERICA AI Act'), ('beyer_9319.html', 'Celeste Maloy (UT-02)'), ('pfa_firstads.html', 'The first ad, launched by Public First Action, is running in Tennessee and highlights the work of Senator Marsha Blackburn'), ('anthropic_0212.html', '$20 million'),
                     ('anthropic_0721.html', 'cannot be used to influence the election of any candidate'), ('nga_election_results.html', 'Marsha Blackburn (R)** Jerri Green (D) * Term Limited ** Winner'), ('redwood_home.html', 'a nonprofit AI safety and security research organization'), ('ai2027_about.html', 'the first major release from the AI Futures Project')):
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
    print('Seven people, 22 gift rows, 3,143 people gave to at least one of the three.')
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
