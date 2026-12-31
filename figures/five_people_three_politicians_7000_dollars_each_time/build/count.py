"""Check tables, page, card and all pixels. --papers FOLDER finds every quotation, --reports FOLDER counts the gifts again out of the campaigns' own reports."""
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
TITLE = 'Five people. Three politicians. $7,000 each time.'
REPORTS = {'Frank Pallone': '1940119', 'Alex Bores': '1958064', 'Scott Wiener': '2045906'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def again(folder, G, quarter, pacs, crowd):
    def lines(n):
        return [x.rstrip('\r').split('\x1c') for x in (folder/(n+'.fec')).read_bytes().decode('latin1').split('\n')]

    def key(f):
        return f[7].upper().strip(), f[8].upper().strip()[:3]

    def gifts(n):
        return [f for f in lines(n) if f[0].startswith('SA11AI') and len(f) > 42 and f[5] == 'IND' and f[42] != 'X']
    q, first = collections.Counter(), {}
    for f in gifts(REPORTS['Frank Pallone']):
        q[key(f)] += float(f[20])
        first[key(f)] = min(first.get(key(f), '9'), f[19])
    need(sorted(q.values(), reverse=True) == [float(r['dollars, October to December 2025']) for r in quarter], 'the 50 people')
    gave = collections.Counter()
    for f in lines(REPORTS['Frank Pallone']):
        if f[0].startswith('SA11C') and f[42] != 'X':
            gave[f[6].strip()] += float(f[20])
    need({k: round(v, 2) for k, v in gave.items()} == {r['committee']: float(r['dollars, October to December 2025']) for r in pacs}, 'the PACs')
    five = {k: 'ABCDE'[i] for i, k in enumerate(sorted((k for k in q if q[k] == 7000), key=first.get))}
    need(len(five) == 5, 'five people')
    got = collections.Counter()
    for who, n in REPORTS.items():
        t = collections.Counter()
        for f in gifts(n):
            if key(f) in five:
                got[who, f'{f[19][:4]}-{f[19][4:6]}-{f[19][6:]}', five[key(f)]] += float(f[20])
            if '20251008' <= f[19] <= '20251023':
                t[key(f)] += float(f[20])
        row = next(r for r in crowd if r['to'] == who)
        need((len(t), sum(v == 7000 for v in t.values())) == (int(row['people named']), int(row['of them with exactly $7,000'])), 'everybody at '+who)
    need(got == {(g['to'], g['day'], g['person']): float(g['dollars']) for g in G}, 'the 15 gifts in the reports')
    back = collections.Counter()
    for f in lines('2024825'):
        if f[0].startswith('SB20A') and key(f) in five:
            back[five[key(f)], f[19]] += float(f[20])
    need(back == {(p, '20260806'): 3500 for p in 'ABCDE'}, 'refunds')
    print('The four reports give the same five people, 15 gifts and five refunds.')


def check(args):
    G, five, quarter, pacs, reports, crowd, words = [draw_card.table(n) for n in ('the_15_gifts', 'the_five_people', 'pallones_50_people_that_quarter', 'pallones_pacs_that_quarter', 'pallones_reports_2025_and_2026', 'everybody_october_8_to_23', 'the_dates_and_the_words')]
    need(collections.Counter((g['person'], g['to']) for g in G) == {(p, w): 1 for p in 'ABCDE' for w in REPORTS}, 'five times three')
    need({g['dollars'] for g in G} == {'7000'} and sum(int(g['dollars']) for g in G) == 105000, '15 gifts of $7,000')
    span = {w: (min(g['day'] for g in G if g['to'] == w), max(g['day'] for g in G if g['to'] == w)) for w in REPORTS}
    need(span == {'Frank Pallone': ('2025-10-08', '2025-10-13'), 'Alex Bores': ('2025-10-20', '2025-10-20'), 'Scott Wiener': ('2025-10-21', '2025-10-23')}, 'the days')
    need(collections.Counter(p['lists as employer'] for p in five) == {'Anthropic': 3, 'Academia.edu': 1, 'self-employed': 1}, 'employers')
    ant = {p['person'] for p in five if p['lists as employer'] == 'Anthropic'}
    need(all((g['person'] in ant) == ('ANTHROPIC' in g['employer as printed'].upper()) for g in G), 'employers gift by gift')
    need(all(int(p['together']) == 21000 and p['sent back by Bores'] == '3500' for p in five), 'together and back')
    v = [int(r['dollars, October to December 2025']) for r in quarter]
    need((len(v), sum(v), v.count(7000), max(v[5:])) == (50, 85850, 5, 5000), 'the quarter')
    need([(r['people who list Anthropic'], r['their dollars']) for r in reports[:4]] == [('0', '0')]*3+[('3', '21000')], 'reports')
    need([r['of them with $7,000 or more'] for r in reports[2:5]] == ['2', '5', '8'], '$7,000 in other quarters')
    pv = [float(r['dollars, October to December 2025']) for r in pacs]
    need((len(pv), round(sum(pv), 2), max(pv)) == (80, 192356.68, 5000), 'PACs')
    need([(r['to'], r['people named'], r['of them with exactly $7,000']) for r in crowd] == [('Frank Pallone', '26', '5'), ('Alex Bores', '467', '197'), ('Scott Wiener', '320', '78')], 'everybody')
    need([w['day'] for w in words if w['who'] == 'Pallone' and w['day'] < min(g['day'] for g in G)] == ['2025-06-04'], 'before the gifts')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# '+TITLE+'\n') and len(alt) < 1000, 'headline or ALT')
    for n in ('README.md', 'LIMITS.md', 'ALT.txt', 'sources.tsv', *('tables/'+p.name for p in (ROOT/'tables').iterdir())):
        need('docquery' not in (ROOT/n).read_text(encoding='utf-8'), 'a link to a raw report in '+n)
    need('With 61 days other groups are complete on October 20' in limits and '14 days' in page, 'the 61 days')
    for w in words:
        need(w['address'] in page, 'address of '+w['day'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t'))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif r['file'].endswith('.fec'):
            need(not args.reports or digest(args.reports/r['file']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        n, text = 0, {}

        def find(f, s):
            if f not in text:
                text[f] = flat(re.sub(r'<[^>]+>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace')))
            need(flat(s) in text[f] and flat(s)+'zz' not in text[f], f+': '+s[:60])
            return 1
        for w in words:
            n += find(w['saved file'], w['the words'])
        for f, s in (('ec_20250604_bigtech.html', 'is nothing more than a giant gift to Big Tech.'), ('ec_20250604_bigtech.html', 'passed a 10-year ban on a states’ ability to enforce their own laws'),
                     ('ec_ai_ceos_feb9.html', 'Dario Amodei, CEO, Anthropic'), ('ny_assembly_A06453_summary_actions_memo.html', '12/09/2025DELIVERED TO GOVERNOR'), ('ny_assembly_A06453_summary_actions_memo.html', '06/12/2025passed assembly'),
                     ('neyman_wiener_20251022.html', 'My donation suggestion is $7,000 (the maximum), if you can afford it.'), ('politico.txt', 'were all disappointed when Bores lost his race'), ('fec_limits.html', '$3,500* per election'), ('fec_limits.html', 'must refund, redesignate or reattribute the general election contributions within 60 days of the primary'),
                     ('politico.txt', 'Bores reported raising over $1.2 million on his first day in the race; much of that was from the bundling efforts of'), ('politico.txt', 'started to bundle hard-dollar donations'), ('politico.txt', 'a much broader network of people in Silicon Valley worried about risks from AI development'),
                     ('neyman_bores_20251020.html', 'But note: before deciding to donate, please be aware that political donations are a matter of public record!'), ('neyman_wiener_20251022.html', 'please be aware that political donations are a matter of public record!'),
                     ('neyman_bores_20251020.html', 'it has been reported that Scott Wiener will run for Congress. I’m super excited about this'), ('neyman_bores_20251020.html', 'good political donation opportunities')):
            n += find(f, s)
        for f in ('neyman_bores_20251020.html', 'neyman_wiener_20251022.html'):
            find(f, 'Bores')
            need('pallone' not in text[f], 'Pallone in '+f)
        need('pallone' not in text['politico.txt'], 'Pallone in Politico')
        print(n, 'passages found in their papers.')
    if args.reports:
        again(args.reports, G, quarter, pacs, crowd)
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Card, previews and manifest match.')
    import count_v2
    count_v2.check()
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    p.add_argument('--reports', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
