"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its paper and searches the 736 ads again."""
import argparse
import csv
import gzip
import hashlib
import html
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
CST, CDT = timezone(timedelta(hours=-6)), timezone(timedelta(hours=-5))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = html.unescape(re.sub('<[^>]+>', ' ', html.unescape(html.unescape(s))))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'").strip()


def paper(p):
    if p.name.endswith('.json.gz'):
        return clean(json.loads(gzip.decompress(p.read_bytes()))['status']['text'])
    return clean(p.read_text(encoding='utf-8'))


def check(args):
    R, A, O = [draw_card.table(n) for n in ('the_words', 'all_736_ads', 'older_policy_ads')]
    K = {r['key']: r for r in R}
    d = [date.fromisoformat(K[k]['day']) for k in ('october', 'statement', 'ad')]
    need([(d[1]-d[0]).days, (d[2]-d[1]).days, (d[2]-d[0]).days] == [29, 16, 45], 'the days')
    need(len(A) == len({r['id'] for r in A}) == 736 and [r['id'] for r in A if r['critics'] == 'yes'] == ['5499471008'], '736 ads, one with critics')
    need(len(O) == 47 and all(r['names critics'] == 'no' for r in O), '47 older ads')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# Anthropic’s CEO thanked a critic. Critics on the right get "rapid-response".\n') and len(alt) < 1000, 'headline or ALT')
    P = clean(page)
    need(all(clean(r['exact words']) in P for r in R), 'every quotation on the page')
    need(all(k in P for k in ('45 days', '29 days', '16 days', '89 names', '736')), 'the numbers on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        for r in R:
            s = paper(args.papers/r['file'])
            need(clean(r['exact words']) in s and clean(r['exact words'])+'zz' not in s, 'not in its paper: '+r['exact words'][:60])
        post = json.loads(gzip.decompress((args.papers/K['october']['file']).read_bytes()))['status']
        need(datetime.fromtimestamp(post['created_timestamp'], CDT).date() == d[0] and post['author']['screen_name'] == 'DarioAmodei', 'day of the post')
        need('Encode AI' in post['quote']['author']['description'] and post['quote']['author']['name'] == 'Nathan Calvin', 'the critic')
        m = re.search(r'published_at":"([^"]+)"', (args.papers/'ad_5499471008.html').read_text(encoding='utf-8'))
        need(datetime.fromisoformat(m[1]).astimezone(CST).date() == d[2], 'day of the ad')
        ad = paper(args.papers/K['ad']['file'])
        need(len(re.findall(r'\bcritics?\b', ad, re.I)) == 2 and 'Amodei' not in ad, 'critics twice, Amodei not named')
        T = {str(j['id']): clean(j['content']) for j in json.loads((args.papers/'anthropic_board_736_ads.json').read_text(encoding='utf-8'))['jobs']}
        need(set(T) == {r['id'] for r in A} and [i for i, s in T.items() if re.search(r'\bcritics?\b', s, re.I)] == ['5499471008'], 'critics, searched again')
        need(sum('political' in s.lower() for s in T.values()) > 1, 'control word')
        print('736 ads searched again,', len(R), 'quotations found.')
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
