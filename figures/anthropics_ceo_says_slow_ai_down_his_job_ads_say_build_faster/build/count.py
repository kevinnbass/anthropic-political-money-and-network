"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its document and counts all 735 ads again."""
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
need = draw_card.need


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = re.sub(r'(?s)<(script|style).*?</\1>', ' ', s)
    s = html.unescape(re.sub('<[^>]+>', ' ', html.unescape(html.unescape(s))))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'")


def check(args):
    A, C, Q, B = [draw_card.table(n) for n in ('all_735_ads', 'counted_in_all_735_ads', 'quotations', 'bars_on_the_card')]
    ads = {r['id']: r for r in A}
    need(len(A) == 735 and len(ads) == 735, '735 ads')
    need((sum(r['speed words'] == 'yes' for r in A), sum(r['town job'] == 'yes' for r in A)) == (9, 8), 'nine and eight ads')
    n = {r['exact words']: int(r['ads that have them']) for r in C}
    need((n['to achieve the speed and scale required for frontier AI development'], n['surface concerns before they escalate'], n['Pacing'], n['zebra quartz']) == (1, 8, 1, 0), 'the counts')
    for r in B:
        ids = r['ids'].split()
        need(len(ids) == int(r['ads']) and all(ads[i]['pay a year'] == f"${int(r['low']):,} to ${int(r['high']):,}" for i in ids), 'the pay: '+r['job'])
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith("# Anthropic's CEO says slow AI down. His job ads say build faster.\n\n![") and len(alt) < 1000, 'headline or ALT')
    for r in B:
        need(all(f'${int(r[k]):,}' in page and f'${int(r[k]):,}' in alt for k in ('low', 'high')), 'the pay on the page: '+r['job'])
    said = ' '.join(r['exact words'] for r in Q)
    body = page.split('## Check it')[0]
    for q in re.findall(r'"([^"]+)"', body)+re.findall(r'(?m)^> (.+)$', body):
        need(q in said, 'on the page and not in the table: '+q[:70])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        J = json.loads((args.papers/'anthropic_735_ads_20261230.json').read_text(encoding='utf-8'))['jobs']
        T = {str(j['id']): clean(j['content']) for j in J}
        name = {str(j['id']): j['title'].strip() for j in J}
        need(set(T) == set(ads), 'the board')
        for r in Q:
            s = clean((args.papers/r['file']).read_text(encoding='utf-8'))
            need(r['exact words'] in s and r['exact words']+'zz' not in s, 'not in its document: '+r['exact words'][:60])
        for r in C:
            where = name if r['rule'] == 'in the title' else T
            hits = [i for i in where if r['exact words'] in where[i]]
            need(len(hits) == int(r['ads that have them']) and '; '.join(sorted(name[i] for i in hits)) == r['which'], 'counted again: '+r['exact words'])
        for r in A:
            if r['pay a year'] and r['pay a year'] != 'none in the ad':
                need(all(v in T[r['id']] for v in re.findall(r'[\d,]{6,}', r['pay a year'])), 'the pay in the ad: '+r['title'])
        print('735 ads counted again,', len(Q), 'quotations found.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for f, im in draw_card.pictures():
        with Image.open(ROOT/f) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+f)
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
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL — '+str(exc))
