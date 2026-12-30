"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts the words again."""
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
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'")


def check(args):
    M, C, Q = [draw_card.table(n) for n in ('the_money', 'what_was_counted', 'quotations')]
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# Anthropic pledged Weingarten\'s academy $500,000. It got "a seal of excellence".\n') and len(alt) < 1000, 'headline or ALT')
    q = {r['id']: r['exact words'] for r in Q}
    need(len(q) == len(Q) == 18, '18 quotations')
    for r in M:
        need(r['words of the report'] in q['money'] and r['sum'] in r['words of the report'], 'the money: '+r['company'])
        need(f'| {r["company"]} | {r["sum"]} | "{r["words of the report"]}" |' in page and r['sum'] in alt, 'the money on the page: '+r['company'])
    parts = [float(r['sum'].strip('$').split()[0].replace(',', ''))*(1e6 if 'million' in r['sum'] else 1) for r in M]
    need(sum(parts) == 23e6 and '$23 million' in q['pledge'], 'three sums make $23 million')
    for r in C:
        need(f'| {r["where"]} | {r["what"]} | {r["letters searched"]} | {r["times"]} |' in page, 'count on the page: '+r['letters searched'])
    for k in ('praise', 'seal', 'research_oct', 'no_role', 'partner', 'thanks', 'any', 'pledge'):
        need(q[k] in page, 'quotation on the page: '+k)
    need(q['research_may'][3:] in page, 'quotation on the page: speech')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], 'changed document: '+r['file'])
    if args.papers:
        T = {f: flat((args.papers/f).read_text(encoding='utf-8')) for f in {r['saved file'] for r in Q+C}}
        for r in Q:
            need(r['exact words'] in T[r['saved file']] and r['exact words']+'zz' not in T[r['saved file']], 'not in its document: '+r['id'])
            if r['saved file'] != 'agreement_anthropic.txt':
                raw = (args.papers/r['saved file'].replace('.txt', '.html')).read_text(encoding='utf-8', errors='replace')
                need(r['exact words'] in flat(html.unescape(re.sub('<[^>]+>', '', raw))), 'not in the page as saved: '+r['id'])
        for r in C:
            again = len(re.findall(re.escape(r['letters searched']), T[r['saved file']], re.I))
            need(again == int(r['times']), 'counted again: '+r['letters searched'])
            need('control' not in r['what'] or again > 0, 'control not found')
        print(len(Q), 'quotations found,', len(C), 'counts made again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    listed = set()
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        listed.add(k)
        need(digest(ROOT/k) == a, 'changed file: '+k)
    need(listed == {str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name != 'MANIFEST.sha256'}, 'files of the manifest')
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError) as exc:
        print('count: FAIL,', exc)
        sys.exit(1)
