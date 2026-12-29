"""Check the 24, the days, the page, the papers and all image pixels. With the state's file the 196 gifts are counted again by day."""
import argparse
import csv
import hashlib
import html
import io
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:120]} / {str(b)[:120]}')


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    people, days, reports, nation = [rows(ROOT/'tables'/(n+'.tsv')) for n in ('the_24_people', 'spilka_every_day_of_deposit_2026', 'the_reports', 'how_many_people_gave_to_the_three')]
    three = ('Wiener', 'Bores', 'Rutinel')
    equal([r['person'] for r in people], list('ABCDEFGHIJKLMNOPQRSTUVWX'), 'letters')
    for r in people:
        for k in three:
            equal(float(r[k+'_gave'])-float(r[k+'_paid_back']), float(r[k+'_kept']), r['person']+' '+k)
    had = [sum(float(r[k+'_gave']) > 0 for k in three) for r in people]
    equal(Counter(had), {3: 16, 2: 5, 0: 3}, 'how many of the three')
    equal([(sum(float(r[k+'_gave']) > 0 for r in people), sum(float(r[k+'_kept']) for r in people)) for k in three], [(19, 126980), (20, 70000), (19, 120574)], 'the three')
    equal(sum(r['Bores_paid_back'] == '3500' for r in people), 19, 'what Bores paid back')
    equal(max(r['last_gift_to_the_three'] for r in people) < '2026-12-16', True, 'before December 16')
    equal(Counter(r['how_matched'] for r in people), {'name and ZIP area': 19, 'name and employer, other address': 2, 'no gift to these found': 3}, 'how matched')
    equal((sum(r['employer_as_typed'] == 'Anthropic' for r in people), sum(r['employer_as_typed'] == 'Not Employed' for r in people)), (1, 7), 'employers')
    n = lambda r: (int(r['gifts_of_500_dollars_or_more']), int(r['from_people_who_had_given_500_dollars_or_more_to_wiener_bores_or_rutinel']))
    part = lambda a, b: tuple(map(sum, zip(*[n(r) for r in days if a <= r['day_of_deposit'] <= b])))
    equal((len(days), part('2026-01-01', '2026-12-31')[0]), (36, 196), 'days and gifts')
    equal([part(*z) for z in (('2026-01-06', '2026-07-29'), ('2026-08-12', '2026-08-12'), ('2026-08-19', '2026-11-25'), ('2026-12-16', '2026-12-16'), ('2026-12-23', '2026-12-23'))], [(119, 0), (11, 9), (40, 4), (24, 21), (2, 1)], 'the stretches')
    equal([(int(r['people_in_the_country']), int(r['of_the_24'])) for r in nation], [(5254, 0), (226, 5), (123, 16)], 'the country')
    equal(len(reports), 27, 'reports')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# 24 people, $1,000 each, one deposit. 21 had funded the same candidates.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000, '5,603' in page and 5254+226+123 == 5603), (True, True, True), 'limits, alt, sum')
    for r in rows(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/'tables'/r['file']), r['sha256'], r['file'])
        elif args.papers and r['sha256']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, words in {'co_sb24_205.html': ['Representative Manny Rutinel', '05/17/2024 Signed Act'], 'ca_sb53_wiener.html': ['Governor Newsom signed Senator Scott Wiener'], 'ny_assembly_A06453_summary_actions_memo.html': ['SPONSOR Bores', '12/19/2025 SIGNED CHAP.699'],
                         'c55_7a.html': ['shall not exceed the sum of $1,000 in a calendar year'], 'h5576_history_dec25.html': ['7/30/2026 House House NON-concurred in the Senate amendment', '7/30/2026 Senate Committee of conferenc'],
                         'lesswrong_dec25.html': ['in practice, Ron Mariano (Speaker of the House) and Karen Spilka (Senate President) heavily influence that decision.'], 's3228_text.txt': ['not less than once every 120 days']}.items():
            for w in words:
                equal(w in read(f), True, f+': '+w)
        print('Papers match.')
    if args.archive:
        with zipfile.ZipFile(args.archive) as z:
            get = lambda name: csv.DictReader(io.TextIOWrapper(z.open(name), encoding='utf-8', errors='replace'), delimiter='\t')
            hers = {r['Report_ID'] for r in get('reports.txt') if r['OCPF_Full_Name'] == 'Karen Spilka'}
            c = Counter()
            for x in get('report-items.txt'):
                if x['Record_Type_ID'] == '201' and x['Report_ID'] in hers and x['Date'].split(' ')[0].endswith('/2026') and float(re.sub(r'[^\d.-]', '', x['Amount']) or 0) >= 500:
                    m, d, y = x['Date'].split(' ')[0].split('/')
                    c[f'{y}-{int(m):02}-{int(d):02}'] += 1
        equal(c, {r['day_of_deposit']: n(r)[0] for r in days}, "the state's file")
        print("The state's file gives the same 196 gifts on 36 days.")
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        equal(link.startswith('../') or (ROOT/link).is_file(), True, 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            equal(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, True, 'image '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, f = line.split('  ', 1)
        equal(digest(ROOT/f), h, f)
    print('24 people, 21 with gifts to two or three of the three, 16 to all three.')
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    p.add_argument('--archive', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
