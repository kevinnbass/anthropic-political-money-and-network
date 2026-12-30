"""Check the tables, the page, the card and all pixels. --papers FOLDER counts the words again in all 736 ads and looks up every quotation."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = html.unescape(re.sub('<[^>]+>', ' ', html.unescape(html.unescape(s))))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'")


def check(args):
    A, B, F = [draw_card.table(n) for n in ('all_736_ads', 'words_on_the_board', 'the_ads_read_together')]
    need(len(A) == 736 and len({r['id'] for r in A}) == 736, '736 ads')
    need([r['id'] for r in A if r['critics'] == 'yes'] == ['5499471008'], 'one ad with critics')
    n = {r['words']: int(r['ads that have them']) for r in B}
    need((n['critics'], n['right-of-center'], n['left-of-center'], n['White House']) == (1, 1, 0, 1), 'the words')
    page, limits = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md')]
    need(page.startswith('# Anthropic is hiring "rapid-response" for "right-of-center critics".\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    need(all(r['words of the ad'] in page for r in F), 'the eight ads')
    O = draw_card.table('older_policy_ads')
    need(len(O) == 47 and all(r['names critics'] == 'no' and r['address'].startswith('https://') for r in O) and '[47 older policy ads]' in page, '47 older ads')
    pay = {r['id']: [int(v.strip('$').replace(',', '')) for v in r['pay a year'].split(' to ')] for r in F}
    need(len(pay) == 8 and [sum(v[k] for v in pay.values()) for k in (0, 1)] == [1975000, 2240000] and '$1,975,000 to $2,240,000' in page, 'the pay together')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        J = json.loads((args.papers/'anthropic_board_736_ads.json').read_text(encoding='utf-8'))['jobs']
        T = {str(j['id']): clean(j['content']) for j in J}
        need(set(T) == {r['id'] for r in A}, 'the board')
        need([i for i, s in T.items() if 'critic ' in s.lower() or 'critics' in s.lower()] == ['5499471008'], 'critics, counted again')
        need(sum('right-of-center' in s.lower() for s in T.values()) == 1 and not sum('left-of-center' in s.lower() or 'left of center' in s.lower() for s in T.values()), 'right and left, counted again')
        for r in F:
            need(r['words of the ad'] in T[r['id']] and r['words of the ad']+'zz' not in T[r['id']], r['words of the ad'][:60])
        for i in pay:
            live = clean((args.papers/'live'/(i+'.html')).read_text(encoding='utf-8', errors='replace'))
            need(all(r['words of the ad'] in live for r in F if r['id'] == i), 'the live ad '+i)
        o = clean((args.papers/'openai_ad.txt').read_text(encoding='utf-8'))
        need('identifying credible third-party voices' in o, 'OpenAI')
        need('mobilize credible messengers and allies' in clean((args.papers/'google_ad.txt').read_text(encoding='utf-8')), 'Google')
        live = clean((args.papers/'ad_live_supervisor.html').read_text(encoding='utf-8', errors='replace'))
        need('right-of-center critics' in live and 'a responsibility to engage openly and credibly' in live, 'the ad at 6:44 PM')
        print('736 ads searched again,', len(F), 'quotations found.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(digest(ROOT/k) == a, k)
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
