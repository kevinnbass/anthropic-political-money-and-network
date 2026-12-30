"""Check the tables, the page, the card and all pixels. --papers FOLDER counts the shared passages again and looks up every quotation."""
import argparse
import csv
import hashlib
import html
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
N = 6
OLD = ('ma_s2630', 'il_sb315_enrolled', 'ca_sb53_law', 'ne_lb1083', 'ut_hb286', 'anthropic_jul2025', 'la_sb474', 'tn_hb1898', 'il_hb4705', 'il_sb3312')
BILLS = ('ma_s2630', 'ma_h5527', 'ma_s3228', 'mo_hb539')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    t = html.unescape(t).replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return ' '.join(t.split())


def words(folder, name):
    """small words of a saved text; the Massachusetts prints lose their line and page numbers"""
    t = (folder/(name+'.txt')).read_text(encoding='utf-8', errors='ignore')
    if name == 'anthropic_jun2026':
        t = re.sub(r'Anthropic.s Advanced AI Framework\s+\S+\s+June 2026\s+\d+', ' ', t)
    if name.startswith('ma_'):
        t = re.sub(r'(?m)^\s*\d+ of \d+\s*$', ' ', t)
        t = re.sub(r'(?m)(^|\s)\d{1,4}(?=\s+[A-Za-z\u201c"(])', ' ', t)
    return re.findall(r'[a-z0-9]+', t.lower().replace('\u2019', "'").replace("'s", 's'))


def runs(folder, bill):
    grams = lambda n: {tuple(w[i:i+N]) for w in [words(folder, n)] for i in range(len(w)-N+1)}
    old = set().union(*(grams(n) for n in OLD if n != bill))
    a, b, i, out = words(folder, 'anthropic_jun2026'), grams(bill), 0, []
    while i <= len(a)-N:
        if tuple(a[i:i+N]) in b:
            j = i+N
            while j < len(a) and tuple(a[j-N+1:j+1]) in b:
                j += 1
            r = a[i:j]
            if not all(tuple(r[k:k+N]) in old for k in range(len(r)-N+1)):
                out.append(' '.join(r))
            i = j
        else:
            i += 1
    return out


def check(args):
    B, S, V, W = [draw_card.table(n) for n in ('shared_passages_by_bill', 'nine_steps_side_by_side', 'every_shared_passage', 'what_happened')]
    key = next(k for k in B[0] if k.startswith('passages'))
    need([int(r[key]) for r in B] == [0, 16, 7, 15] and len(S) == 9, 'the counts')
    need(all(sum(v['bill'] == r['bill'] for v in V) == int(r[key]) for r in B), 'every passage')
    store = draw_card.table('the_16_passages_in_13378_bills_and_papers')
    need({r['passage'] for r in store} == {v['passage, small letters, without punctuation'] for v in V if v['bill'].startswith('H.5527')}, 'the 16 passages')
    need(all(re.findall(r'\d{4}-\d\d-\d\d', r['every text of 13,378 that has it, by day'])[:2] == ['2026-06-10', '2026-06-22'] for r in store), 'Anthropic first, then the bill')
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# Anthropic’s words. A Massachusetts bill. 12 days apart.\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    for w in ('No paper found says who put the words into the bill', 'A third text is possible', 'It isn’t law'):
        need(w in page, w)
    for r in S:
        need(r['Anthropic, June 2026'] in page and r['Massachusetts H.5527, June 22, 2026'] in page, 'step '+r['step'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t'))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        for r, n in zip(B, BILLS):
            need(runs(args.papers, n) == [v['passage, small letters, without punctuation'] for v in V if v['bill'] == r['bill']], 'counted again: '+n)
        pdf = lambda n: flat(subprocess.run(['pdftotext', '-layout', str(args.papers/n), '-'], capture_output=True, text=True, check=True).stdout)
        bare = lambda t: flat(re.sub(r'\s\d{1,4}(?=\s)', ' ', flat(re.sub(r'\d+ of 150', ' ', t))))
        a, b = pdf('anthropic_framework_june2026.pdf'), bare(pdf('ma_h5527.pdf'))
        a = flat(re.sub(r'Anthropic\'s Advanced AI Framework \S June 2026 \d+', '', a)).replace('- off', '-off')
        for r in S:
            need(flat(r['Anthropic, June 2026']) in a, 'Anthropic, step '+r['step'])
            need(flat(r['Massachusetts H.5527, June 22, 2026']) in b, 'H.5527, step '+r['step'])
        for q in re.findall(r'^\| "([^"]+)" \| "([^"]+)" \|$', page, re.M):
            need(flat(q[0]) in a and flat(q[1]) in b, 'four steps: '+q[0][:40])
        plain = lambda n: flat((args.papers/n).read_text(encoding='utf-8', errors='replace'))
        need("We encourage policymakers to tailor them to their jurisdiction's capacity and authority." in a, 'the framework to policymakers')
        for w in ('announced on Friday that it', 'hired Tremont Strategies Group earlier this year', 'thanked Finegold and Representative Carole Fiola'):
            need(w in plain('globe_0626.txt'), 'Globe: '+w)
        need('Exploring a licensing system to qualify independent evaluators;' in plain('mo_hb539.txt'), 'Missouri')
        print('Papers match. Counted again: 0, 16, 7, 15.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need(link.startswith('../') or (ROOT/link).is_file(), 'local link '+link)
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
        sys.exit('count: FAIL — '+str(exc))
