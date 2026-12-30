"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper."""
import argparse
import csv
import datetime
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
# the words of each answer that carry the time, and what they mean in months from the day of the answer
SPANS = {'1': ('next three years', 36, 36), '2': ('next couple decades', 240, 240), '3': ('next 20 or 30 years', 240, 360), '4': ('next 12 to 18 months', 12, 18), '5': ('in 10 years', 120, 120), '8': ('5+ years', 60, 60)}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9%]', '', html.unescape(t).lower())


def check(args):
    R, C, K = [draw_card.table(n) for n in ('the_eight_answers', 'two_older_forecasts', 'what_else_the_papers_say')]
    need([r['number'] for r in R] == list('12345678') and [r['day drawn'] for r in R] == sorted(r['day drawn'] for r in R), 'eight answers by day')
    need([r['number'] for r in R if r['whose forecast'] != 'Suleyman'] == ['5'], 'one answer is borrowed')
    need([r['about'] for r in R] == ['tasks', 'jobs', 'tasks', 'tasks', 'jobs', 'tasks', 'tasks', 'jobs'], 'tasks and jobs')
    day = datetime.date.fromisoformat
    for r in R:
        a, u, v = day(r['day drawn']), day(r['due from']), day(r['due to'])
        need(a < u <= v, 'order of days '+r['number'])
        if r['number'] in SPANS:
            words, lo, hi = SPANS[r['number']]
            need(words in r['the longer passage'], 'time words '+r['number'])
            m = [(z.year-a.year)*12+z.month-a.month for z in (u, v)]
            need(m == [lo, hi], 'span '+r['number']+': '+str(m))
        need(all(y in (str(u.year), str(v.year)) for y in re.findall(r'20\d\d', r['due in words'])), 'due in words '+r['number'])
        need(flat(r['words on the card']) in flat(r['the longer passage']), 'words '+r['number'])
    need((R[5]['due from'], R[5]['due to']) == ('2027-01-01', '2028-12-31') and "'27" in R[5]['the longer passage'] and "'28" in R[5]['the longer passage'], '2027 or 2028')
    need((R[6]['due from'], R[6]['due to']) == ('2027-08-01', '2027-08-31') and 'August 2027' in R[6]['the longer passage'], 'August 2027')
    need([(r['years from'], r['years to']) for r in C] == [('2', '3'), ('1', '1'), ('2', '3'), (str(round(60/365.25, 3)), str(round(60/365.25, 3)))], 'the two older forecasts')
    page, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'ALT.txt')]
    limits = (ROOT/'LIMITS.md').read_text(encoding='utf-8')
    need(page.startswith("# Microsoft's AI chief on your office work: the date keeps moving.\n") and len(alt) < 1000, 'headline or ALT')
    for r in R:
        line = [x for x in page.splitlines() if x.startswith('| '+r['day in words']+' | '+r['about']+' |')]
        need(len(line) == 1 and all(r[k] in line[0] for k in ('words on the card', 'due in words', 'address', 'whose forecast')), 'the row on the page '+r['number'])
        need(f"{r['day in words']}, {r['about']}: {r['due in words']}" in alt, 'the row in ALT '+r['number'])
    need(all(r['exact words'] in page and r['in words'] in page for r in C), 'an older forecast on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        n = 0
        for r in R+C+K:
            t = flat((args.papers/r['saved file']).read_text(encoding='utf-8', errors='replace'))
            for k in ('the longer passage', 'words on the card', 'exact words'):
                if k in r:
                    need(flat(r[k]) in t and flat(r[k])+'zz' not in t, r['saved file']+': '+r[k][:60])
                    n += 1
        print(n, 'quotations found in their papers.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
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
        sys.exit('count: FAIL — '+str(exc))
