"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation in its saved paper, counts the 18 points and the words of the bill again, and looks for the points in the bill of 2024."""
import argparse
import collections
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
TITLE = 'Anthropic worked on a draft for the AI law that regulates it.'
MOVED = {'I.A': '2025-02-27', 'II.C.1': '2025-07-08'}  # the first version with the point at least in part, earlier than the first with what the law has
RANK = {'whole': 2, 'in part': 1, 'not in the law': 0}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).replace('\ufb01', 'fi').lower())


def words(t):
    t = re.sub(r'(?<=[a-z])-(?=[a-z])', '', t.lower().replace('’', "'").replace('\u200b', ''))
    return re.findall(r"[a-z0-9']+", t)


def bill_words(x):
    """The words of one version in the legislature's own file: paragraphs only, struck-out words, paragraph letters, section numbers and headings of under four words left out."""
    x = re.sub(r'<\?xm-.*?\?>', '', x[x.find('<caml:Bill '):], flags=re.S)
    n = 0
    for par in re.findall(r'<p>(.*?)</p>', x, re.S):
        line = html.unescape(re.sub(r'<[^>]+>', '', par.replace('<span class="EnSpace"/>', ' ')))
        line = re.sub(r'\((?:[A-Za-z]{1,4}|\d{1,3})\)|\b\d+\.\d+(\.\d+)?\b', ' ', line)
        k = len(words(re.sub(r'\s+', ' ', line)))
        n += k if k > 3 else 0
    return n


def check(args):
    P, V, Q, O = [draw_card.table(n) for n in ('the_18_points', 'ten_versions_of_the_bill', 'the_words', 'the_older_bill')]
    need(len(P) == len({r['point'] for r in P}) == 18, '18 points')
    for r in P:
        two = (r['first reader'], r['second reader'])
        need(r['in the law as signed'] == min(two, key=RANK.get), 'the weaker verdict: '+r['point'])
        need(r['first day in the bill'] == ('' if r['in the law as signed'] == 'not in the law' else MOVED.get(r['point']) or max(r['first reader, first day'], r['second reader, first day'])), 'the later day: '+r['point'])
    need(collections.Counter(r['in the law as signed'] for r in P) == {'whole': 8, 'in part': 7, 'not in the law': 3}, '8 whole, 7 in part, 3 not')
    need(collections.Counter(r['first day in the bill'] for r in P) == {'2025-02-27': 3, '2025-07-08': 8, '2025-07-17': 2, '2025-09-05': 2, '': 3}, 'the first days')
    old = [r for r in P if r[draw_card.REPORT] == 'yes']
    need(len(old) == 9 and all(r['first day in the bill'] for r in old) and sum(r['first day in the bill'] == '2025-07-08' for r in old) == 5, 'the report')
    has, since, passed, july, term = 'in SB 1047 as passed, at least in part', 'since', 'words of SB 1047 as passed', 'words in the version of July 3, 2024', 'search word, absent on July 3, there on Aug. 19, 2024'
    need([(r['point'], r['name on the card'], r['in the law as signed']) for r in P] == [(r['point'], r['name on the card'], r['in the law of 2025']) for r in O], 'the same 18 points in both tables')
    for r in O:
        need((r[has] == 'yes') == bool(r[passed]) and bool(r[term]) == (r[since] == 'after Anthropic’s letter'), 'the older bill: '+r['point'])
        need(r[since] == ('' if r[has] == 'no' else 'before Anthropic’s letter' if r[july] else 'after Anthropic’s letter'), 'before or after the letter: '+r['point'])
    law = {r['point'] for r in P if r['first day in the bill']}
    sb = {r['point'] for r in O if r[has] == 'yes'}
    late = {r['point'] for r in O if r[term]}
    need(len(sb & law) == 12 and sb-law == {'II.C.4'} and late == {'III.A.1', 'III.B', 'II.C.7'}, '12 of the 15 in the older bill, three of them late')
    need(law-sb-{r['point'] for r in old} == {'II.C.1'}, '14 of the 15 in one of the two older papers')
    need([int(r['words']) for r in V] == [58, 1538, 1581, 1743, 3910, 4990, 4714, 5509, 5509, 5509], 'the length')
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# '+TITLE+'\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    need(all(r['Anthropic’s words'] in page for r in P) and all(q['the words'] in page and q['address'] in page for q in Q), 'words on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {}

        def paper(f):
            if f not in text:
                text[f] = (args.papers/f).read_text(encoding='utf-8')
            return text[f]
        for q in Q:
            f = flat(paper(q['file']))
            need(flat(q['the words']) in f and flat(q['the words'])+'zz' not in f, q['file']+': '+q['the words'][:60])
        need(flat('Published Jul 7, 2025') in flat(paper('need_for_transparency.txt')), 'the day of the 18 points')
        # the second count: Anthropic's words in its paper, search words in every version of the bill
        frame = flat(paper('framework.txt'))
        bill = {r['day']: re.sub(r'\s+', ' ', paper('sb53_'+r['day']+'.txt').lower()) for r in V}
        for r in P:
            need(flat(r['Anthropic’s words']) in frame, 'framework: '+r['point'])
            if not r['words searched in every version']:
                continue
            marks = r['words searched in every version'].split(' && ')
            on = [k for k, b in bill.items() if all(re.search(m, b) for m in marks)]
            need(on and on[0] == r['first day in the bill'] and on == [k for k in bill if k >= on[0]], 'second count: '+r['point']+' '+str(on))
        need(sum(bool(r['words searched in every version']) for r in P) == 15, 'fifteen found by search')
        before, after, done = [paper('sb1047_'+k+'.txt') for k in ('2024-07-03', '2024-08-19', '2024-09-03')]
        for r in O:
            need(r[passed] in done and r[july] in before, 'SB 1047: '+r['point'])
            need(not r[term] or (r[term] not in before and r[term] in after and r[term] in done), 'before and after the letter: '+r['point'])
        need('safety and security protocol' in before and all('within 72 hours' in x for x in (before, after, done)) and '15 days' not in done, 'control on SB 1047')
        need('costs at least one hundred million dollars' in bill['2025-02-27'] and 'excludes certain foundation models from being covered' in bill['2025-07-08'], 'the two earlier days')
        need([k for k, b in bill.items() if '30-day period to cure' in b] == ['2025-07-17', '2025-09-02'], '30 days to cure')
        need(not any(re.search(r'responsible (corporate )?officer|designate an? (corporate )?officer|\bconfirm|\bcertif', b) for b in bill.values()), 'the two that never came')
        need(all(digest(args.papers/('sb53_'+r['day']+'.xml')) == r['official file, sha256'] for r in V), 'the official files')
        got = [bill_words(paper('sb53_'+r['day']+'.xml')) for r in V]
        need(all(g == int(r['words']) and abs(g-int(r['words on our older page, which shortens long names'])) <= 0.02*g for g, r in zip(got, V)), 'words counted again: '+str(got))
        need(got[4] > 2*got[3], 'more than doubled')
        a, b = words(paper('framework.txt')), words(paper('sb53_2025-09-29.txt'))
        runs = [len({tuple(a[i:i+n]) for i in range(len(a)-n+1)} & {tuple(b[i:i+n]) for i in range(len(b)-n+1)}) for n in (5, 6)]
        need(runs == [1, 0], 'shared runs of five and six words: '+str(runs))
        print(len(Q), 'quotations found in their papers. 15 of 18 found again by search, 12 of the 15 in SB 1047, words of the ten versions counted again:', *got)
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
