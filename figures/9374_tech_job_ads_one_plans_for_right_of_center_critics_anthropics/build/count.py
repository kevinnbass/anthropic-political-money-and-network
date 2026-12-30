"""Checks the tables, the page, the card and all pixels. --papers FOLDER searches all 9,374 ads again and finds every quotation in its document."""
import argparse
import csv
import gzip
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
RULES = {'critics': r'\bcritics\b', 'critic': r'\bcritic\b', 'opposition': r'\bopposition\b', 'detractors, opponents, naysayers': r'\b(?:detractor|opponent|naysayer)s?\b',
         'skeptical of OpenAI': 'skeptical of OpenAI', 'right-of-center': r'\bright[- ]of[- ]cent(?:er|re)\b', 'left-of-center': r'\bleft[- ]of[- ]cent(?:er|re)\b', 'customer, customers': r'\bcustomers?\b'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    s = re.sub(r'\\+u([0-9a-fA-F]{4})', lambda m: chr(int(m[1], 16)), s).replace('\\"', '"').replace('\\n', ' ')
    for _ in range(3):
        s = html.unescape(s)
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', s)).replace('\u2019', "'")


def check(args):
    B, A, C, Q, S = [draw_card.table(n) for n in ('boards', 'all_9374_ads', 'what_was_counted', 'quotations', 'searched_by_their_own_search')]
    N = {r['words']: int(r['ads that have them']) for r in C}
    ads, hits, own = [{r['company']: int(r[k]) for r in B} for k in ('ads', 'ads with the word critics', 'ads in which critics are people who criticize the company')]
    need(len(B) == 22 and sum(ads.values()) == len(A) == len({r['address'] for r in A}) == 9374, '9,374 ads of 22 companies')
    need(all(sum(r['company'] == c for r in A) == n for c, n in ads.items()), 'the ads of each company')
    need(all(sum(r['company'] == c and r['has the word critics'] == 'yes' for r in A) == n for c, n in hits.items()), 'the word, by company')
    need({c: n for c, n in hits.items() if n} == {'Anthropic': 1, 'Waymo': 2} and {c: n for c, n in own.items() if n} == {'Anthropic': 1}, 'critics')
    need(ads['OpenAI'] == 875 and ads['Meta'] == 1524 and N['critics'] == 3, 'OpenAI and Meta')
    need([r['ads found'] for r in S] == ['2', '1', '', ''], 'Google and Amazon')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    lines = page.splitlines()
    need(lines[0] == '# 9,374 tech job ads. One plans for "right-of-center critics": Anthropic\'s.' and len(alt) < 1000, 'headline or ALT')
    need(all(f'| {c} | {ads[c]:,} | {hits[c]} | {own[c]} |' in lines for c in ads) and '| All | 9,374 | 3 | 1 |' in lines, 'the boards on the page')
    need(all(f"| {r['words']} | {int(r['ads that have them']):,} | {r['which']} | {r['rule']} |" in lines for r in C), 'the counts on the page')
    need(all(any(r['address'] in x and f"| \"{r['exact words']}\" | {r['day']} |" in x for x in lines) for r in Q), 'the quotations on the page')
    files = {}
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            files.setdefault(r['address'], []).append((r['file'], r['sha256']))
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
    if args.papers:
        for k, v in {x for y in files.values() for x in y}:
            if not (ROOT/'tables'/k).exists():
                need(digest(args.papers/k) == v, k)
        with gzip.open(args.papers/'all_9374_ads_text.jsonl.gz', 'rt', encoding='utf-8') as f:
            raw = [json.loads(x) for x in f]
        need({r['u'] for r in raw} == {r['address'] for r in A}, 'the ads, one by one')
        for k, rule in RULES.items():
            need(sum(bool(re.search(rule, r['t'], re.I)) for r in raw) == N[k], 'counted again: '+k)
        need({r['u'] for r in raw if 'critics' in r['t'].lower()} == {r['address'] for r in A if r['has the word critics'] == 'yes'}, 'critics, by plain letters')
        for r in Q:
            for k, _ in files[r['address']]:
                s = flat((args.papers/k).read_text(encoding='utf-8'))
                need(r['exact words'] in s and r['exact words']+'zz' not in s, 'quotation: '+r['exact words'][:60])
        ad = flat((args.papers/'ad_live_20261230.html').read_text(encoding='utf-8'))
        need(re.search(r'\$265,000 \S+ \$295,000 USD', ad), 'the pay')
        s = flat((args.papers/'q6.html').read_text(encoding='utf-8'))
        need('2 jobs matched' in s and 'automated critics' in s and 'multimodal visual critics' in s, 'Google')
        j = json.loads((args.papers/'q2.json').read_text(encoding='utf-8'))
        need(j['hits'] == 1 and 'entertainment journalists, critics, festival programmers' in j['jobs'][0]['basic_qualifications'], 'Amazon')
        print(f'{len(raw):,} ads searched again,', len(Q), 'quotations found.')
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
        sys.exit('count: FAIL: '+str(exc))
