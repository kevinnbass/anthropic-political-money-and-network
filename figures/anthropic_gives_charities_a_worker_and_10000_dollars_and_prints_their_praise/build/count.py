"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its paper and counts the words again, twice."""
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
PRAISE, APPLY = 'times on the page with the praise', 'times on the page for charities that apply'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'")


def visible(s):
    s = re.sub(r'<(script|style|head)\b.*?</\1>', ' ', s, flags=re.S)
    return flat(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<!--.*?-->', '', s, flags=re.S))))


def check(args):
    Q, R, C = [draw_card.table(n) for n in ('the_16_charities', 'quotations', 'words_counted')]
    need(len(Q) == 16 and len({r['charity'] for r in Q}) == 16, '16 charities')
    n = {r['words']: (int(r[PRAISE]), int(r[APPLY])) for r in C}
    need(n['$85,000'][0] == 1 and n['$10,000'][0] == n['customer'][0] == n['grant'][0] == 0 and n['$10,000'][1] and n['customer'][1], 'the words')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    title = page.splitlines()[0].removeprefix('# ')
    need(title.startswith('Anthropic gives charities a worker and $10,000, ') and title.endswith(' their praise') and 'Title: '+title+'.' in alt, 'headline or ALT')
    need(all('| "'+r['exact words']+'" |' in page for r in Q+R), 'a quotation of the tables is not on the page')
    need(all(f"| {r['words']} | {r[PRAISE]} | {r[APPLY]} |" in page for r in C), 'the counts on the page')
    need(4*85000 == 340000 and '$340,000' in page, 'four salaries')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        S = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in S:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        T = {r['address']: flat((args.papers/r['file']).read_text(encoding='utf-8')) for r in S if r['file'].endswith('.txt')}
        for r in Q+R:
            s = flat(r['exact words'])
            need(s in T[r['address']] and s+'zz' not in T[r['address']], 'not in its paper: '+r['exact words'][:70])
        news, host = 'news__claude-corps', 'claude-corps__host'
        for r in C:
            w = r['words'].lower()
            for col, f in ((PRAISE, news), (APPLY, host)):
                a = flat((args.papers/(f+'.txt')).read_text(encoding='utf-8')).lower().count(w)
                b = visible((args.papers/(f+'.html')).read_text(encoding='utf-8')).lower().count(w)
                need(a == b == int(r[col]), f'counted again: {w} in {f}: {a}, {b}, table {r[col]}')
        saved = (args.papers/(news+'.html')).read_text(encoding='utf-8')
        need(len(re.findall('<blockquote', saved)) == 16 and len(re.findall(r'\\"_type\\":\\"carouselQuote\\"', saved)) == 16, '16 quotations, counted again')
        print(len(Q)+len(R), 'quotations found, words and the 16 counted again.')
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
