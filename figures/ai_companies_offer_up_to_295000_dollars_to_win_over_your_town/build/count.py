"""Check the tables, the page, the card and all pixels. --papers FOLDER counts again in the saved job boards and looks up every quotation."""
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
PHRASE = 'surface concerns before they escalate'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s):
    s = html.unescape(re.sub('<[^>]+>', ' ', html.unescape(html.unescape(s))))
    return re.sub(r'\s+', ' ', s).replace('\u2019', "'")


def app(p):
    s = p.read_text(encoding='utf-8', errors='replace')
    return json.JSONDecoder().raw_decode(s[s.index('{', s.index('window.__appData')):])[0]


def text(p):
    return clean(app(p)['posting']['descriptionHtml'] if p.name.startswith('oa_') else p.read_text(encoding='utf-8', errors='replace'))


def papers(folder, Q, F, B, A, O):
    for r in Q:
        s = text(folder/r['saved file'])
        need(r['exact words'] in s and r['exact words']+'zz' not in s, 'quotation: '+r['exact words'][:60])
    for r in F:
        s = text(folder/('ad_'+r['address'].rsplit('/', 1)[1]+'.html'))
        need(all(k in s for k in r['officials named, word for word'].split(' … ')), 'officials: '+r['place'])
        low, high = re.findall(r'\$[\d,]+', r['pay a year'])
        need(low+' - '+high+' USD' in re.sub('[—–]', '-', s), 'pay: '+r['place'])
    for r in Q:
        if r['company'] == 'OpenAI':
            low, high = re.findall(r'\$(\d+),000', r['pay a year'])
            need(app(folder/r['saved file'])['posting']['compensationTierSummary'].startswith(f'${low}K – ${high}K'), 'pay: OpenAI')
    jobs = json.loads((folder/'anthropic_735_ads_20261230.json').read_text(encoding='utf-8'))['jobs']
    ads = {str(j['id']): (j['title'].strip(), clean(j['content']).lower(), j['first_published'][:10]) for j in jobs}
    need({k: (v[0], v[2]) for k, v in ads.items()} == {r['id']: (r['title'], r['first published']) for r in A}, 'the 735 ads')
    board = app(folder/'openai_ashby.html')['jobBoard']['jobPostings']
    need({p['id'] for p in board} == {r['address'].rsplit('/', 1)[1] for r in O} and len(board) == 875, 'the 875 titles')
    two = [text(folder/('oa_'+p['id']+'.html')).lower() for p in board if 'Community Engagement' in p['title']]
    for r in B:
        w = r['words'].lower()
        if 'title' in r['what was searched']:
            n = sum(w in s.lower() for s in ([v[0] for v in ads.values()] if r['what was searched'].startswith('Anthropic') else [p['title'] for p in board]))
        else:
            n = sum(w in s for s in (two if r['what was searched'].startswith('OpenAI') else [v[1] for v in ads.values()]))
        need(n == int(r['ads that have them']), 'counted again: '+r['words'])
    need({k for k, v in ads.items() if PHRASE in v[1]} == {r['id'] for r in A if r['community engagement job'] == 'yes'}, 'the eight, by a second rule')
    need(not any('surface zebras before they escalate' in v[1] for v in ads.values()), 'control')
    print(len(ads), 'ads and', len(board), 'titles searched again,', len(Q), 'quotations found.')


def check(args):
    Q, F, B, A, O = [draw_card.table(n) for n in ('quotations', 'five_american_jobs', 'whole_set', 'all_735_anthropic_ads', 'all_875_openai_titles')]
    need(len(A) == 735 and len({r['id'] for r in A}) == 735 and len(O) == 875, 'the two boards')
    need([sum(r['community engagement job'] == 'yes' for r in s) for s in (A, O)] == [8, 2], 'eight and two')
    need(len(F) == 5 and {r['pay a year'] for r in F} == {'$265,000 to $295,000'}, 'five American jobs')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# AI companies offer up to $295,000 to win over your town\n') and len(alt) < 1000, 'headline or ALT')
    need(all(k in page for r in F for k in r['officials named, word for word'].split(' … ')), 'the officials on the page')
    # every quotation on the page is in the table of quotations
    for q in re.findall(r'^> (.+)$', page, re.M):
        need(any(q in r['exact words'] for r in Q), 'quoted on the page only: '+q[:60])
    for r in B:
        need('| '+' | '.join((r['what was searched'], r['words'], r['ads that have them']))+' |' in page, 'count on the page: '+r['words'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        papers(args.papers, Q, F, B, A, O)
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
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL: '+str(exc))
