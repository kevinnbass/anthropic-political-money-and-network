"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and counts the lists again."""
import argparse
import collections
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


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9]', '', html.unescape(t).lower())


def check(args):
    P, D, T, Q, F, K = [draw_card.table(n) for n in ('the_papers', 'the_days', 'the_21_who_quit_openai', 'the_11_with_unclear_reasons', 'the_5_who_quit_anthropic', 'the_essay_in_the_news')]
    day = datetime.date.fromisoformat
    what = {(r['part'], r['day']) for r in P}
    need(what == {('headline', '2026-02-11'), ('warning', '2026-02-11'), ('on ads as such', '2026-02-11'), ('on OpenAI', '2026-02-11'), ('headline', '2026-03-11'), ('the hire', '2026-03-11'), ('promise', '2026-02-04'), ('door', '2026-02-04')}, 'a day of the papers')
    need([r['day'] for r in D] == ['2026-02-04', '2026-02-08', '2026-02-09', '2026-02-11', '2026-03-11'], 'the five days')
    need([r['whose day'] for r in D] == ['Anthropic', 'Anthropic', 'OpenAI', 'OpenAI', 'Anthropic'], 'the colors of the days')
    need((day(D[4]['day'])-day(D[3]['day'])).days == 28 and (day(D[4]['day'])-day(D[0]['day'])).days+1 == 36, '28 days, 36 squares')
    c = collections.Counter(r['group'] for r in T)
    need(dict(c) == {'Anthropic': 5, 'elsewhere': 9, 'no next job found': 6, 'died in 2024': 1} and len({r['name'] for r in T}) == 21, '21: 5, 9, 6 and 1')
    near = sum(r['found at Anthropic'] == 'yes' for r in Q)
    need((len(Q), near) == (11, 3) and len(F) == 5 and all(r['found to have gone to OpenAI afterwards'] == 'no' for r in F), 'the 11 and the 5')
    need(all(bool(r['next job']) == (r['group'] in ('Anthropic', 'elsewhere')) and bool(r['saved file of the paper']) == (r['group'] != 'no next job found') for r in T), 'a next job without a paper')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# She quit OpenAI in the Times. 28 days later Anthropic announced her.\n') and len(alt) < 1000, 'headline or ALT')
    need(all(r['its words'] in page for r in P) and P[-1]['its words'] in alt and all(r['name'] in page and r['address in the register'] in page for r in T), 'a passage or a person is missing on the page')
    s = f"at least {c['Anthropic']} of {len(T)}"
    need(s in page.lower(), 'the sum of 21')
    s = f"at least {near} of {len(Q)}"
    need(s in page.lower(), 'the sum of 11')
    need(all(x in page for x in ('at least nine.** For six no next job stands here, and one died in 2024.', '28 days after the essay', '27%, against 24%')) and (round(100*near/len(Q)), round(100*c['Anthropic']/len(T))) == (27, 24), 'a number on the page')
    mine = ''.join(f.read_text(encoding='utf-8') for f in ROOT.rglob('*') if f.suffix in ('.md', '.txt', '.tsv') and 'fonts' not in f.parts)
    need(not re.search(r'blog'+'spot|never run'+' ads on Claude|not to'+' Claude', mine), 'words that have no news paper')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        seen = {}

        def text(name):
            if name not in seen:
                seen[name] = (args.papers/name).read_text(encoding='utf-8', errors='replace')
            return seen[name]
        pairs = [(r['its words'], r['saved file']) for r in P+D]
        pairs += [(r['words of the paper'], r['saved file of the paper']) for r in T if r['saved file of the paper']]
        pairs += [(r['words of the essay'], r['saved file']) for r in K]
        three = list(csv.DictReader((args.papers/'the_three_NOT_PUBLIC.tsv').open(encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
        need(len(three) == near and not any(r['address'] in mine for r in three), 'the three are given away')
        pairs += [(r['words'], r['saved file']) for r in three]
        for q, f in pairs:
            need(flat(q) in flat(text(f)) and flat(q)+'zz' not in flat(text(f)), f+': '+q[:60])
        for f, x in (('gizmodo_on_the_essay.txt', 'Published February 11, 2026'), ('anthropic_announcement_march_11_2026.txt', 'Published Mar 11, 2026'), ('anthropic_no_ads_february_4_2026.txt', 'Feb 4, 2026'), ('gizmodo_on_the_super_bowl.txt', 'Published February 9, 2026'), ('super_bowl_2026_wikipedia.txt', 'Date: February 8, 2026')):
            need(flat(x) in flat(text(f)), 'the day in '+f)
        # the register, counted again from all its saved profiles
        who = collections.defaultdict(set)
        for f in sorted((args.papers/'register').glob('*.txt')):
            m = re.search(r'· (OpenAI|Anthropic) · (\d{4})\nResignedExplicitly stated', text('register/'+f.name))
            if m and int(m[2]) >= 2024:
                who[m[1]].add((f.name, m[2]))
        need(who['OpenAI'] == {(r['saved file of the register'].split('/')[1], r['left OpenAI']) for r in T}, 'the register and the 21')
        need({n for n, _ in who['Anthropic']} == {r['saved file'].split('/')[1] for r in F}, 'the register and the 5')
        need('no longer affiliated with METR' in text('metr_page_william_saunders.txt') and 'citing severe burnout' in text('register/hieu-pham.txt'), 'the notes under the 21')
        # the list of those with unclear reasons, counted again: 14 names, less the three who are among the 21
        a = text('list_of_2024_leavers.txt').split('Safety people who left for ambiguous reasons in 2024\n')[1].split('The above lists')[0].splitlines()
        names = [x for x in a if re.match(r'[A-Z][\w.-]+( [A-Z][\w.-]+)+ \(', x)]
        both = [x for x in names if any(y in x for y in ('Jeff Wu', 'Miles Brundage', 'Steven Adler'))]
        need((len(names), len(both)) == (14, 3) and len(names)-len(both) == len(Q), 'the list of 14')
        new = flat(text('anthropic_announcement_march_11_2026.txt'))
        need('foundinghires' in new and not any(x in new for x in ('newyorktimes', 'advertis', 'resign')), 'the announcement mentions the essay or the ads')
        print(len(pairs), 'quotations found in their papers, three lists counted again.')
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
