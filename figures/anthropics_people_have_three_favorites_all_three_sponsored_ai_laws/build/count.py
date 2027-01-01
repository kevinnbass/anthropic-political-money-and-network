"""Check the ranking, the refunds, every gift to the three, the two days, the quotations, the page, the papers and all image pixels."""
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

# joint fundraisers by the FEC's committee master of Dec. 27, 2026, designation J
JOINT = {'C00616268', 'C00747840', 'C00817874', 'C00823930', 'C00888156', 'C00896746'}


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:160]} / {str(b)[:160]}')


def rows(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    A, B, G, Q, D = rows('every_campaign'), rows('money_back_top_16'), rows('gifts_to_the_three'), rows('the_people_who_gave_to_all_three'), rows('the_two_days')
    v = [float(r['dollars_from_people_at_Anthropic']) for r in A]
    equal((len(A), round(sum(v)), v == sorted(v, reverse=True)), (305, 6015907, True), 'the campaigns')
    joint = [r for r in A if r['number'] in JOINT]
    equal((len(joint), sum(float(r['dollars_from_people_at_Anthropic']) for r in joint), len(A)-len(joint)), (6, 209000, 299), 'six joint funds, 299 campaigns')
    equal([(r['number'], round(x)) for r, x in zip(A[:4], v)], [('C00923706', 263000), ('C00909283', 211199), ('C00896670', 205863), ('C00532465', 102600)], 'the first four')
    equal(round(sum(v[:3])), 680062, 'the three')
    left = {r['number']: int(r['left']) for r in B}
    equal(all(int(r['dollars'])-int(r['sent_back_to_these_people']) == int(r['left']) for r in B), True, 'the refunds')
    equal(sorted(left, key=left.get, reverse=True)[:4], ['C00909283', 'C00896670', 'C00923706', 'C00532465'], 'the order after refunds')
    s, w, a = defaultdict(float), defaultdict(set), defaultdict(float)
    for r in G:
        s[r['campaign']] += float(r['dollars'])
        w[r['person']].add(r['campaign'])
        a[r['day'], r['campaign'], r['person']] += float(r['dollars'])
    equal({k: round(x) for k, x in s.items()}, {'Alex Bores': 263000, 'Scott Wiener': 211199, 'Manny Rutinel': 205863}, 'every gift')
    equal((len(Q), sorted(p for p in w if len(w[p]) == 3) == sorted(r['person'] for r in Q), sum(int(r['together']) for r in Q)), (27, True, 483100), 'all three')
    for day, name, n, dollars, even in (('2025-10-20', 'Alex Bores', 20, 128000, 18), ('2025-10-22', 'Scott Wiener', 10, 51450, 6)):
        x = [r for r in D if r['day_and_campaign'].startswith(day)]
        y = sorted(z for (d, c, p), z in a.items() if (d, c) == (day, name))
        equal((len(x), sum(int(r['dollars']) for r in x), sum(r['dollars'] == '7000' for r in x), sorted(float(r['dollars']) for r in x)), (n, dollars, even, y), day)
    one, two = ({r['person'] for r in D if r['day_and_campaign'].startswith(z)} for z in ('2025-10-20', '2025-10-22'))
    equal((len(one & two), {r['person'] for r in D if r['gave_on_both_days'] == 'yes'} == one & two), (8, True), 'both days')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Anthropic’s people have three favorites. All three sponsored AI laws.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000), (True, True), 'limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('neyman_bores_20251020.html', 'that lets him know that the donation is from someone who cares about AI safety!)'), ('neyman_bores_20251020.html', 'My donation suggestion is $7,000 (the maximum), if you can afford it.'),
                     ('neyman_bores_20251020.html', 'My best guess is that a marginal $85,000 donated on Monday, October 20th raises his chances of winning by 1%'), ('neyman_bores_20251020.html', 'an AI alignment researcher at the Alignment Research Center in Berkeley'),
                     ('neyman_wiener_20251022.html', 'In general, I think that if advocates for an issue donate to a candidate, that creates stronger bonds between the advocates and the candidate, and makes the candidate more likely to prioritize the issue.'), ('neyman_wiener_20251022.html', 'today I’m doing the exact same thing for Scott Wiener'), ('neyman_wiener_20251022.html', 'that lets him know that the donation is from someone who cares about AI safety!)'),
                     ('ny_assembly_A06453_summary_actions_memo.html', 'SPONSOR Bores'), ('ny_assembly_A06453_summary_actions_memo.html', '12/19/2025 SIGNED CHAP.699'), ('ca_sb53_wiener.html', 'Senate Bill (SB) 53 into law'), ('co_sb24_205.html', 'Representative Manny Rutinel'), ('co_sb24_205.html', '05/17/2024 Governor Governor Signed'),
                     ('politico.txt', 'much of that was from the bundling efforts of Shooster and Neyman'), ('politico.txt', 'Shooster sought to help Rutinel in part via bundling'), ('co_sb26_189.txt', 'The act repeals and reenacts those provisions'),
                     ('tr_strongest.txt', 'Incoming Reps. Scott Wiener and Manny Rutinel announced federal legislation to limit compute used for advanced AI R&D and training.'), ('fec_limits.html', 'Individual $3,500* per election'), ('gizmodo_jun.html', 'Bores')):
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
    print('$680,062 of $5,806,907 to three of 299 campaigns.')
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
