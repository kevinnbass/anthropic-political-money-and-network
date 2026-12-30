"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and counts again."""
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
TITLE = '# One interview: an AI jobs warning and a 3% AI tax idea.\n'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9]', '', html.unescape(t).lower())


def moved(s):
    """what moved, read out of the exact words alone"""
    out = [] if re.search(r'\b(could|may|if)\b', s) else ['no "could"']
    if 'decade' in s:
        out.append('more years')
    if 'Great Depression' in s:
        out.append('the Great Depression for the 10 to 20 percent')
    return ', and '.join(out)


HALF = 'McClellan Crane Hawley Crane Murphy Sanders Sanders Sanders Sanders Sanders Ocasio-Cortez Warren'.split()   # read by eye, in the order of days
ONLY = 'Hawley Casar Casar'.split()


def check(args):
    U, Q, O, F = [draw_card.table(n) for n in ('the_15_uses', 'the_words', 'musk_and_gates_in_hearings_speeches_and_bills', 'unemployment_forecast_and_now')]
    party = {r['member']: r['party'] for r in U}
    need(len(U) == 15 and len({(r['day'], r['saved file']) for r in U}) == 15 and [r['day'] for r in U] == sorted(r['day'] for r in U), 'the 15 uses')
    need(collections.Counter(party.values()) == {'D': 5, 'R': 2, 'I': 1}, 'the eight members')
    need([sum(r['member'] == 'Bernie Sanders' for r in U), 'Sam Liccardo' in party] == [5, False], 'Sanders and Liccardo')
    for what, names in (('the half', HALF), ('only the unemployment', ONLY)):
        need([r['member'].split()[-1] for r in U if r['what it uses'] == what] == names, 'what they use: '+what)
    need((U[0]['day'], U[-1]['day']) == ('2025-06-04', '2026-08-07'), 'the days')
    for r in U:
        need((r['what it uses'] == 'the half') == bool(re.search(r'\b(half|50 percent)\b', r['the exact words'])), 'half or not: '+r['day'])
        need(r['words on the card'] in r['the exact words'] and moved(r['the exact words']) == r['what moved'], 'what moved: '+r['day'])
    need(sum('govinfo.gov' in r['address'] for r in U) == 6, 'hearings, speeches and bills')
    need(collections.Counter(r['whose forecast'] for r in O) == {'Elon Musk': 6, 'Bill Gates': 6}, 'Musk and Gates')
    need([(r['from percent'], r['to percent']) for r in F] == [('10', '20'), ('4.0', '4.0')], 'unemployment')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith(TITLE) and alt.startswith('Title: '+TITLE[2:-1]) and len(alt) < 1000, 'headline or ALT')
    for r in U:
        need(r['address'] in page and r['words on the card'] in page, 'the page lacks '+r['day'])
    for t in page, alt:
        for s in '15 times', '12 times the half', '3 times only the unemployment':
            need(s in t.replace('**', ''), 'the numbers: '+s)
    need('15 is a floor' in limits, 'LIMITS.md')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t'))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text, n = {}, 0

        def paper(f):
            if f not in text:
                text[f] = flat((args.papers/f).read_text(encoding='utf-8', errors='replace'))
            return text[f]
        for r in U+Q+O+F:
            for part in (r.get('the exact words') or r['words']).split('[...]'):
                q = flat(part)
                need(len(q) > 5 and q in paper(r['saved file']) and q+'zz' not in paper(r['saved file']), r['saved file']+': '+part[:60])
                n += 1
        for r in Q:
            if r['key'].startswith('interview'):
                need(flat(r['words']) in paper('axios_20250530_archive.txt'), 'the web print of Axios: '+r['key'])
        bill = (args.papers/'hr10044.txt').read_text(encoding='utf-8')
        rates = re.findall(r'does not exceed 5 percent, (\d+) percent', bill)
        need(rates == ['2', '3'] and 'Amodei' not in bill and 'Anthropic' not in bill, 'the rates of H.R. 10044')
        for r in U:   # the second count: the half beside entry-level jobs, or its absence, in the whole paper
            body = paper(r['saved file'])
            found = re.search(r'(half|50percent)(of)?(all)?(ofthe|ofall|of|the)*(whitecollarentryleveljobs|entrylevelwhitecollarjobs)', body)
            need(bool(found) == (r['what it uses'] == 'the half'), 'half in the paper: '+r['day'])
        need('doomsdayprognosticators' in paper('20260624_liccardo_liccardo_skill.txt'), 'Liccardo')
        for r in U[10], U[12]:
            need('likelynot' not in paper(r['saved file']) and 'realconcerns' not in paper(r['saved file']) and paper(r['saved file']).index('congressfinds') < paper(r['saved file']).index('darioamodei'), 'the two bills')
        need('gates' in paper('fortune_20260901.txt'), 'Gates')
        print(n, 'quotations found in their papers.')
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
        sys.exit('count: FAIL: '+str(exc))
