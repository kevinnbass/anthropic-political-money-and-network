"""Check the tables, the page, the card and all pixels. --papers FOLDER counts the words again in the saved ad and looks up every quotation."""
import argparse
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


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    return re.sub(r'\s+', ' ', s)


def words_of(page):
    """the visible words of a saved web page, tags out"""
    page = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', page)
    return flat(html.unescape(re.sub(r'<[^>]+>', ' ', page)))


def check(args):
    Q, C, N, A = [draw_card.table(n) for n in ('quotations', 'word_counts', 'word_hits', 'the_ads')]
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# Anthropic is hiring its own pollster, for up to $265,000 a year\n') and len(alt) < 1000, 'headline or ALT')
    for r in C:
        need(sum(h['words'] == r['words'] for h in N) == int(r['in the ad']), 'hits of '+r['words'])
        need(f"| {r['words']} | {r['in the ad']} | {r['on the whole page']} |" in page, 'page: '+r['words'])
    for r in Q:
        need('"'+r['exact words']+'"' in page and r['address'] in page, 'page: '+r['exact words'][:60])
    for r in A:
        need(r['pay a year'] in page and r['address'] in page, 'page: '+r['job'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {r['file']: flat((args.papers/r['file']).read_text(encoding='utf-8')) for r in Q}
        for r in Q:
            need(r['exact words'] in T[r['file']] and r['exact words']+'zz' not in T[r['file']], 'quotation: '+r['exact words'][:60])
        text = T['anthropic_5435471008_20261230.txt']
        web = words_of((args.papers/'anthropic_5435471008_20261230.html').read_text(encoding='utf-8'))
        for name, s in (('text', text), ('web page', web)):
            a, b = s.index('About Anthropic'), s.index('The annual compensation range')
            for r in C:
                need(len(re.findall(r['rule'], s[a:b], re.I)) == int(r['in the ad']), f"{r['words']} in the {name}, counted again")
        for r in C:
            need(len(re.findall(r['rule'], text, re.I)) == int(r['on the whole page']), r['words']+' on the whole page, counted again')
        need(all(h['where it stands'] in text for h in N), 'a hit')
        old = (args.papers/'anthropic_4974603008_20251106.html').read_text(encoding='utf-8').replace('\\"', '"')
        pay = [r['pay a year'].split(' to ') for r in A]
        need('Annual Salary: '+' - '.join(pay[0])+' USD' in T['anthropic_4974603008_20251106.txt'], 'pay of the first ad')
        need('"published_at":"2025-11-04' in old, 'day of the first ad')
        need('$230,000 - $265,000 USD' in text and pay[1] == ['$230,000', '$265,000'], 'pay of the ad')
        need('-'.join(pay[2]) in T['google_pac.txt'] and 'Date Posted: 02/12/2025' in T['google_pac.txt'], 'Google')
        need('$190K' in T['openai_khosla.txt'] and '"datePosted":"2025-07-28' in (args.papers/'openai_khosla.html').read_text(encoding='utf-8').replace('\\"', '"'), 'OpenAI')
        ad = (args.papers/'anthropic_5435471008_20261230.html').read_text(encoding='utf-8').replace('\\"', '"')
        need('"published_at":"2026-09-29' in ad, 'day of the ad')
        print(len(Q), 'quotations found,', sum(int(r['in the ad']) for r in C), 'words counted again.')
    for link in re.findall(r'\]\((?!https:|\.\./)([^)#]+)[^)]*\)', page+limits):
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
