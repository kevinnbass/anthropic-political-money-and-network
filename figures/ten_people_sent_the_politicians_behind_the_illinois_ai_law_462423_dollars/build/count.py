"""Check the ten, the nine, every table, the page and all image pixels. With the state's files the whole count runs again."""
import argparse
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
T = ROOT/'tables'
SPONSORS = ('Daniel Didech', 'Jennifer Gong-Gershowitz')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def equal(a, b, what):
    need(a == b, f'{what} differs: {str(a)[:90]} / {str(b)[:90]}')


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def table(n):
    return rows(T/(n+'.tsv'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def letters(s):
    return re.sub('[^a-z]', '', s.lower())


def again(receipts, docs, summer, fall, pairs):
    """the ten out of the two reports, their gifts to anybody in 2026, and all pairs of campaigns; no name leaves this program"""
    kind = {}
    with docs.open(encoding='cp1252', errors='replace') as f:
        for line in f:
            c = line.split('\t', 4)
            if len(c) > 3:
                kind[c[0]] = c[3]
    year = []
    with receipts.open('rb') as f:
        for raw in f:
            if b'\t2026-' in raw:
                c = [x.decode('cp1252', 'replace') for x in raw.rstrip(b'\r\n').split(b'\t')]
                if len(c) > 26 and c[17] == '1A' and c[26] != 'True' and c[5].strip():
                    year.append(c)
    both = [{(letters(c[4]), letters(c[5]), c[15].strip()) for c in year if c[2] == doc and '2026-07-01' <= c[6][:10] <= '2026-09-30'} for doc in ('1025269', '1024240')]
    ten = both[0] & both[1]
    equal(len(ten), 10, 'the ten')
    short = {(a, b[:3]) for a, b, _ in ten}
    found = Counter((c[6][:10], c[2], str(D(c[7]).quantize(D('.01')))) for c in year if (letters(c[4]), letters(c[5])[:3]) in short)
    want = Counter((r['day'], r['report'], r['dollars']) for r in summer)+Counter((r['day'], r['report'], r['dollars']) for r in fall)
    equal(found, want, 'every gift of the ten in 2026')
    by = defaultdict(set)
    for c in year:
        if '2026-07-01' <= c[6][:10] <= '2026-09-30' and kind.get(c[2]) == 'Quarterly' and float(c[7]) >= 1000:
            by[c[1]].add((letters(c[4]), letters(c[5]), c[15].strip()))
    equal(Counter(len(by[a] & by[b]) for a, b in combinations(sorted(by), 2)), pairs, 'pairs')
    every, both = defaultdict(lambda: defaultdict(float)), Counter()
    for c in year:
        if '2026-07-01' <= c[6][:10] <= '2026-09-30' and kind.get(c[2]) == 'Quarterly':
            giver = every[letters(c[4]), letters(c[5]), c[15].strip()]
            giver[c[1]] = max(giver[c[1]], float(c[7]))
    large = Counter()
    for v in every.values():
        for p in combinations(sorted(v), 2):
            both[p] += 1
            large[p] += min(v[p[0]], v[p[1]]) >= 1000
    equal([(n, large[p]) for p, n in both.most_common(2)], [(12, 1), (10, 10)], 'the first two pairs with every gift counted')
    print(f"The state's files give the same ten, their {sum(found.values())} gifts and the same {sum(pairs.values()):,} pairs of {len(by)} campaigns.")


def check(args):
    gifts, ten, fall, work, share, quarters, five = [table(n) for n in ('gifts_july_to_december_2026', 'the_ten_people', 'the_ten_in_the_fall', 'the_groups_fundraising_entries',
                                                                       'shared_givers_of_every_pair', 'gifts_of_people_by_quarter', 'the_ten_in_two_states')]
    with (T/'the_ten_people.tsv').open(encoding='utf-8', newline='') as f:
        plain = list(csv.reader(f, delimiter='\t'))[1:]
    summer = [r for r in gifts if r['code']]
    equal((len(summer), len({r['code'] for r in summer}), {m: sum(D(r['dollars']) for r in summer if r['to'] == m) for m in SPONSORS}), (20, 10, {m: D(68800) for m in SPONSORS}), 'summer')
    equal({(r[0], r[3], r[4], r[5], r[6]) for r in plain}, {(c, *[z for m in SPONSORS for r in summer if r['code'] == c and r['to'] == m for z in (r['dollars'], r['day'])]) for c in {r['code'] for r in summer}}, 'the ten people')
    need(all(r[3] == r[5] for r in plain) and Counter(r[3] for r in plain) == {'7300.00': 9, '3100.00': 1} and 'IL' not in {r[2] for r in plain}, 'the same sum, no address in Illinois')
    equal(sum('Anthropic' in r[1] for r in plain), 7, 'seven')
    to = Counter()
    for r in fall:
        to[r['to']] += D(r['dollars'])
    equal(dict(to), {'Emanuel "Chris" Welch': 125123, 'Don Harmon': 119000, 'Kwame Raoul': 30000, 'Tony McCombie': 16500, 'Mary Edly-Allen': 14600, 'Cristina Castro': 14600, 'Sue Rezin': 5000}, 'fall')
    equal((len(fall), {r['person'] for r in fall}), (14, {'P01', 'P04', 'P05', 'P06'}), 'four of the ten')
    need(all(D(r['dollars']) <= 7300 or r['limits for the race'] == 'off' for r in fall), 'larger gifts only without a limit')
    total = sum(to.values())+2*68800
    equal(total, D(462423), 'total')
    need(min(r['day'] for r in summer+fall) == '2026-07-10' and max(r['day'] for r in fall) == '2026-11-07', 'days')
    equal([(len(v), sum(D(r['dollars']) for r in v)) for v in ([r for r in work if r['in the report of'] == m] for m in SPONSORS)], [(31, D('2693.56')), (19, D('993.49'))], 'fundraising')
    first = min(r['day'] for r in work)
    equal((first, sum(r['day'] < first for r in summer if r['to'] == SPONSORS[0])), ('2026-07-14', 5), 'five before the first entry')
    pairs = Counter({int(list(r.values())[0]): int(list(r.values())[1]) for r in share})
    equal([r[0] for r in plain], [f'P{i:02}' for i in range(1, 11)], 'letters A to J are P01 to P10')
    equal([sum(r[4] <= d for r in plain) for d in ('2026-07-10', '2026-07-13', '2026-07-15')]+[max(r[6] for r in plain[:7])], [3, 5, 7, '2026-07-26'], 'three, five, seven')
    equal((sum(pairs.values()), pairs[10], pairs[4]), (577*576//2, 1, 3), 'pairs')
    for m, best, before in ((SPONSORS[0], 78000, 19150), (SPONSORS[1], 68800, 49175)):
        v = sorted((D(r['dollars']) for r in quarters if r['campaign'] == m), reverse=True)
        equal(v[:2], [best, before], 'quarters')
    q3 = [r for r in gifts if r['day'] < '2026-10-01']
    equal([sum(D(r['dollars']) for r in q3 if r['to'] == m and r['from'] != 'a person') for m in SPONSORS], [64300, 1550], 'companies and groups')
    equal([sum(D(r['dollars']) for r in q3 if r['to'] == m and r['from'] == 'a person' and not r['code']) for m in SPONSORS], [9200, 0], 'other people')
    equal([sum(D(r['dollars']) for r in gifts if r['to'] == m and r['employer or organization'].startswith('Anthropic PBC')) for m in SPONSORS], [14600, 10000], 'the company')
    equal((len(five), sum(D(r['dollars in Illinois in 2026']) for r in five), sum(D(r['dollars in Massachusetts in 2026']) for r in five)), (10, total, D(175000)), 'two states')
    equal(sum(D(r['dollars in Illinois in 2026']) for r in five if r['employer as printed in Illinois'] == 'Anthropic'), D(273023), 'by dollars')
    congress = table('the_ten_and_congress')
    given = [r for r in congress if D(r['dollars']) > 0]
    equal((len(given), sum(D(r['dollars']) for r in given), len(congress)-len(given), len({r['to'] for r in given}), min(r['day'] for r in given)), (29, D(86500), 2, 7, '2026-03-11'), 'Congress')
    equal((len({r['person'] for r in given if r['how we know the person'] == 'name, state and ZIP code'}), len({r['person'] for r in given})), (7, 8), 'seven of the ten')
    register = table('the_lobbyist_register')
    equal((sum(r['year'] == '2026' and r['for whom'] == 'Anthropic, PBC' for r in register), [r['lobbyists on the list'] for r in register if r['registered'] == 'Anthropic, PBC'], sum(r['the client on that day'] == 'ended' for r in register)), (4, ['2'], 2), 'register')
    print('Ten people, 34 gifts, nine campaigns, $462,423.')
    listed = rows(ROOT/'sources.tsv')
    equal({r['file'] for r in listed if r['address'].startswith('tables/')}, {p.name for p in T.glob('*.tsv')}, 'table list')
    for r in listed:
        if r['address'].startswith('tables/'):
            equal(digest(T/r['file']), r['sha256'], r['file'])
        elif args.papers:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        status = ' '.join(re.sub('<[^>]*>', ' ', (args.papers/'ilga_sb315_status.html').read_text(encoding='utf-8', errors='replace')).split())
        a = status.index('Senate Sponsors Sen.')
        b = status.index('House Sponsors (', a)
        c = status.index(')', b)
        count = lambda s: len([x for x in re.split(r' - |,(?! (?:Jr|II))| and ', s) if x.strip()])
        equal((count(status[a+20:b]), count(status[b+16:c])), (32, 59), 'sponsors')
        for name in ('Mary Edly-Allen', 'Sue Rezin', 'Cristina Castro'):
            need(name in status[a:b], name)
        for name in ('Daniel Didech', 'Welch', 'McCombie', 'Jennifer Gong-Gershowitz'):
            need(name in status[b:c], name)
        for w in ('5/30/2026 Senate Added as Co-Sponsor Sen. Cristina Castro', 'Filed with Secretary by Sen. Don Harmon', 'Passed; 052-005-000', 'Passed 110-000-000'):
            need(w in status, w)
        slips = (args.papers/'il_sb315_slips_export_210927.dat').read_text(encoding='utf-8', errors='replace')
        for w in ('Office of the Illinois Attorney General|Proponent', 'Secure AI Project|Proponent', 'Anthropic|Proponent', 'OpenAI|Proponent'):
            need(w in slips, w)
        for name, words in (('suntimes_20261211.txt', 'Our campaign did not solicit those contributions and we do not believe they constitute a conflict of interest with the office'), ('suntimes_20261211.txt', 'the political support of people who value AI safety is a really important thing ... I think that counterweight is really important.'),
                            ('sfstandard_20260924.txt', 'Groups like Encode, the Safe AI Project, and Americans for Responsible Innovation all consult on AI policy, but they also offer advice to donors looking for pro-safety candidates to support and occasionally reach out to their networks proactively about candidates they strongly endorse.'),
                            ('cni_20260514.txt', "the leader of the House Democrats' AI working group"), ('il_sb315_slips_export_211128.dat', 'Secure AI Project|No Position On Merits')):
            need(words in (args.papers/name).read_text(encoding='utf-8', errors='replace').replace('\u2019', "'"), words)
        off = ' '.join(re.sub('<[^>]*>', ' ', (args.papers/'isbe_limits_off_list_2026_general_election.html').read_text(encoding='utf-8', errors='replace')).replace('&quot;', '"').split())
        for w in ('Don Harmon Senate State Senator 39 Limits Off for Race', 'Welch Representative State Representative 7 Limits Off for Race', 'McCombie Representative State Representative 89 Limits Off for Race', 'Kwame Raoul Statewide Attorney General Illinois IE Committee Disclosure'):
            need(w in off, w)
        print('Papers match.')
    if args.receipts and args.docs:
        again(args.receipts, args.docs, summer, fall, pairs)
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    equal(page.splitlines()[0], '# The AI bill became law. Then ten people gave $462,423.', 'headline')
    need(limits.startswith('# What this page does not show\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'LIMITS or ALT')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need(link.startswith('../') or (ROOT/link).is_file(), 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        equal(digest(ROOT/n), h, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    for n in ('papers', 'receipts', 'docs'):
        p.add_argument('--'+n, type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, ArithmeticError) as exc:
        sys.exit('count: FAIL — '+str(exc))
