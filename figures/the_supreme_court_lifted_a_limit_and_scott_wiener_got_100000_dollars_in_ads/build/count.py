"""Check the ten gifts, the payments, the quotations, the page, the papers and all image pixels."""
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
    G, V, S, E = rows('the_ten_gifts'), rows('who_gave_before_the_ads'), rows('what_the_party_spent_on_federal_candidates'), rows('every_payment_for_a_federal_candidate')
    equal((len(G), sum(int(r['dollars']) for r in G), {r['employer_as_printed'] for r in G}, G[0]['day'], G[-1]['day']), (10, 91000, {'Anthropic'}, '2026-08-20', '2026-09-22'), 'the ten gifts')
    equal([r['person'] for r in G if r['gave_the_party_before_since_2024'] != '0'], ['J'], 'who had given before')
    equal({r['also_gave_to_scott_wiener_for_congress'] for r in G}, {'yes'}, 'all ten to Wiener')
    equal([(r['people'], r['from_san_francisco'], r['dollars']) for r in V], [('10', '6', '91000'), ('45', '37', '186610')], 'the eight weeks')
    s = defaultdict(int)
    for r in E:
        s[r['election'][1:], {'Tim Walz': 'Kamala Harris'}.get(r['candidate'], r['candidate']), r['schedule'][0]] += round(float(r['dollars'])*100)
    w = defaultdict(int)
    for r in S:
        n = 'Kamala Harris' if r['candidate'].startswith('Kamala') else r['candidate']
        w[r['year'], n, 'E'] += round(float(r['mailers_signs_and_doorhangers'])*100)
        if float(r['digital_ads_together_with_the_candidate']):
            w[r['year'], n, 'F'] += round(float(r['digital_ads_together_with_the_candidate'])*100)
    equal(dict(s), dict(w), 'the payments line by line')
    equal(max((float(r['dollars']), r['day']) for r in E), (100000.0, '2026-10-16'), 'the ads')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# The Supreme Court lifted a limit. Scott Wiener got $100,000 in ads.', 'headline')
    equal((all(f"| {r['person']} | {r['day']} | {r['state']} | ${int(r['dollars']):,} |" in page for r in G), limits.startswith('# What this page does not show\n'), len(alt) < 1000, 'none says whose money paid for the ads' in page), (True,)*4, 'page, limits, alt')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('nrsc_v_fec_opinion.txt', 'from $65,300 to $130,600 in coordination with an individual House candidate'), ('nrsc_v_fec_opinion.txt', '$65,300 for most House candidates'), ('fec_nrsc.html', 'violate the First Amendment'),
                     ('cfr110_1.html', 'The contributor does not give with the knowledge that a substantial portion will be contributed to, or expended on behalf of, that candidate for the same election'), ('anthropic_sb53.html', 'Anthropic is endorsing SB 53'), ('ca_sb53_wiener.html', 'Senate Bill (SB) 53 into law'),
                     ('cfr109_33.html', 'State committees and subordinate State committees and such district or local committees combined shall not exceed'), ('cfr109_32.html', 'including any subordinate committee of a State committee, may each make'), ('cfr114_2.html', 'Prohibitions on contributions'), ('sfdem_members.html', 'Scott Wiener CALIFORNIA STATE SENATOR'),
                     ('ballotpedia_ca11.html', 'Scott Wiener (D) defeated Connie Chan (D)'), ('ballotpedia_ca11.html', 'Pelosi, U.S. Sen. Adam Schiff (D-Calif.), and Saikat Chakrabarti (D) endorsed Chan'), ('ballotpedia_ca11.html', 'and the California Democratic Party endorsed Wiener')):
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
    print('Ten gifts of $91,000, one payment of $100,000 together with the candidate.')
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
