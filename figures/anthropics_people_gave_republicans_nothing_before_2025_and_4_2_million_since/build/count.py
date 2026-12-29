"""Holds this page against its tables.  python3 -IB build/count.py --check"""
import hashlib, re, sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import draw_card as c
F = []
TITLE = "Anthropic's people gave Republicans $0 before 2025. Since then: $4.2 million."
fix = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'})
PAPER = re.compile(r'https://(docquery\.fec\.gov/(dcdev/posted/\d+\.fec|cgi-bin/(fecimg/\?\d+|forms/C\d{8}/\d+/))|www\.fec\.gov/data/committee/C\d{8}/|api\.open\.fec\.gov/v1/schedules/schedule_a/\?committee_id=\S+)')


def ok(x, what):
    if not x:
        F.append(what)


def republican_before(rows):
    """the lines before 2025 that would break the zero: the side, or a gift passed on to a committee that is Republican"""
    return [r for r in rows if r['side'] == 'Republican' or 'WINRED' in r['committee'].upper()]


def main():
    before, since, sides, jobs = (c.table(n) for n in ('gifts_before_2025.tsv', 'gifts_since_2025.tsv', 'which_side_each_committee_is_on.tsv', 'same_people_from_earlier_jobs.tsv'))
    page, limits, alt = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    alt = alt.strip()
    usd = lambda R: sum((Decimal(r['dollars']) for r in R), Decimal(0))
    d0 = lambda x: f'${x:,.0f}'

    # the zero, and that this check can see a gift that breaks it
    ok(len(before) == 333 and all('2021-01-01' <= r['day'] <= '2024-12-31' for r in before), 'the lines before 2025')
    ok(not republican_before(before), 'a Republican line before 2025')
    ok(len(republican_before(before + [dict(before[0], side='Republican')])) == 1, 'the control of the zero')
    ok(all('ANTHROPIC' in r['employer_as_filed'].upper() for r in before), 'an employer before 2025')
    ok({r['side'] for r in before} == {'Democratic', 'independent', 'other', 'pass-through'}, 'the sides before 2025')
    direct = usd([r for r in before if not r['copy_or_passed_through']])
    ok(117500 < direct < 118500 and 'come to about $118,000' in page, 'the sum before 2025')
    both = usd([r for r in before if 'both parties' in r['why']])
    ok(both == 11000 and '**$11,000 before 2025 went to two PACs that gave to both parties:**' in page, 'the two PACs')

    # since 2025
    S = {r['committee_id']: r['side'] for r in sides}
    ok(len(S) == len(sides) and all(r['why'] and r['side'] in ('Republican', 'Democratic', 'independent', 'other') for r in sides), 'the sides')
    ok(all(S.get(r['committee_id'], 'other') == r['side'] for r in since), 'a line with another side than its committee')
    ok(all('2025-01-01' <= r['day'] <= '2026-11-23' for r in since), 'the days since 2025')
    R, D = ([r for r in since if r['side'] == s] for s in ('Republican', 'Democratic'))
    byc = defaultdict(Decimal)
    for r in since:
        byc[r['committee_id']] += Decimal(r['dollars'])
    ok(all(byc[r['committee_id']] == Decimal(r['dollars']) for r in sides), 'the sums of the committees')
    ok(usd([r for r in sides if r['side'] == 'Republican']) == usd(R), 'the Republican sum by committee')
    r_, d_ = usd(R), usd(D)
    ok(d0(r_) == '$4,173,601' and d0(d_) == '$7,053,350', f'the sums {r_} {d_}')
    for y in ('2025', '2026'):
        ok(f"| {y} | {d0(usd([r for r in R if r['day'][:4] == y]))} | {d0(usd([r for r in D if r['day'][:4] == y]))} |" in page, 'the table of years ' + y)
    ok(f'| Both | {d0(r_)} | {d0(d_)} |' in page and f'By November 22, 2026 it was {d0(r_)}. In the same time Democrats got {d0(d_)}' in page, 'the sums on the page')
    ok(max(r['day'] for r in R) == '2026-11-22', 'the last day')
    ok(round(100 * r_ / (r_ + d_)) == 37 and '37 cents of every dollar' in page, 'the share')
    first = min(R, key=lambda r: r['day'])
    ok((first['day'], first['dollars'], first['committee_id'], first['paper']) == ('2025-03-09', '7000.00', 'C00779223', 'https://docquery.fec.gov/dcdev/posted/1886539.fec') and 'of March 9, 2025: [$7,000 to the Josh Hawley Victory Committee]' in page, 'the first gift')
    g = defaultdict(Decimal)
    for r in R:
        g[r['giver']] += Decimal(r['dollars'])
    top = sorted((v for v in g.values() if v > 0), reverse=True)
    ok(len(top) == 44 and '**44 givers**' in page and f'ten of them for {d0(sum(top[:10]))}' in page, 'the givers')
    ok(len({r['member_of_congress'] for r in R if r['member_of_congress']}) == 88 and '**88 Republicans in Congress**' in page, 'the members')
    ok(len({r['committee_id'] for r in R}) == 141 and '141 committees' in page, 'the committees')
    ok(d0(byc['C00027466']) == '$167,900' and '$167,900' in page and d0(byc['C00897918']) == '$208,393' and '$208,393' in page, 'the NRSC and the joint fund')
    ok(byc['C00571703'] == 250000 and byc['C00928390'] == 105000 and S['C00571703'] == S['C00928390'] == 'other' and '$250,000 went to SLF PAC' in page and '$105,000 to Defending Our Values PAC' in page, 'the super PACs')
    mr, md = (usd([r for r in X if r['member_of_congress'].strip()]) for X in (R, D))
    ok(d0(mr) == '$3,729,492' and d0(md) == '$3,696,928' and d0(mr) in page and d0(md) in page, f'the members of Congress {mr} {md}')
    kind = lambda T, k: d0(usd([r for r in T if r['member_of_congress'].strip() and r['kind'] == k]))
    ok([kind(X, k) for k in ('campaign', 'joint fund') for X in (D, R)] == ['$1,720,619', '$857,524', '$1,265,309', '$2,579,635'] and "Of the members' money, Democrats got $1,720,619 and Republicans $857,524 straight to their campaigns. Through joint funds it was $1,265,309 and $2,579,635." in page, 'campaigns and joint funds')
    ok('$118,000' in c.LEFT[1] and '$118,000 to all others' in alt, 'the small sum on the card')
    j = defaultdict(Decimal)
    for r in jobs:
        j[r['person'][:1]] += Decimal(r['dollars'])
    ok(j['A'] + j['B'] + j['C'] == 13000 and j['D'] == 2000 and 'had given Republicans $13,000' in page and 'gave $2,000 while at Uber' in page, 'the earlier jobs')
    ok(all('(' + r['paper'] + ')' in page for r in jobs), 'a paper of the earlier jobs')
    for n, T in (('before', before), ('since', since), ('sides', sides), ('jobs', jobs)):
        ok(all(PAPER.fullmatch(r['paper']) for r in T), n + ': a row without the address of its paper')

    # title, card and picture line
    zero, up, dem = c.numbers()
    ok((zero, up, dem) == ('$0', '$4.2 million', '$7.1 million'), 'the numbers of the card')
    ok(' '.join(c.HEAD).format(up).translate(fix) == TITLE and page.startswith('# ' + TITLE + '\n') and f'![{alt}](CARD.png)' in page, 'the title or the picture line')
    for x in (TITLE, c.FOOT.translate(fix), c.MORE.format(dem), c.SOURCES, c.LEFT[0], c.RIGHT[0], c.RIGHT[1]):
        ok(x in alt, 'not in the words under the picture: ' + x[:50])
    words = ' '.join((*c.HEAD, *c.LEFT, *c.RIGHT, zero, up, c.FOOT, c.MORE, c.SOURCES)).split()
    ok(len(words) <= 80, f'{len(words)} words on the card')

    # sources, addresses, words that must not stand
    src = c.table('sources.tsv') if (O / 'tables' / 'sources.tsv').exists() else [dict(zip(h, x)) for h, *L in [[l.split('\t') for l in (O / 'sources.tsv').read_text(encoding='utf-8').rstrip('\n').split('\n')]] for x in L]
    ok(len(src) > 50 and all(re.fullmatch('[0-9a-f]{64}', r['sha256_of_the_saved_file']) and r['address'].startswith('https://') for r in src), 'the sources')
    for a in re.findall(r'\]\(([^)\s]+)\)', page + limits):
        ok(a.startswith('https://') or (O / a).exists(), 'no file ' + a)
    everything = ''.join(p.read_text(encoding='utf-8') for p in O.rglob('*') if p.suffix in ('.md', '.txt', '.tsv'))
    ok(not re.search(r'/(home|mnt|tmp)/', everything), 'a path of a computer')
    w = re.search(r"\bbought\b|\bcoordinat|\billegal|\bhid\b|\bbribe", page + limits, re.I)
    ok(not w, 'a word that must not stand')
    man = [l.split('  ') for l in (O / 'MANIFEST.sha256').read_text().splitlines()]
    ok({n for _, n in man} == {str(p.relative_to(O)) for p in O.rglob('*') if p.is_file() and p.name != 'MANIFEST.sha256'}, 'the list of files')
    ok(all(hashlib.sha256((O / n).read_bytes()).hexdigest() == h for h, n in man), 'a changed file')
    n = c.difference(c.draw())
    ok(n == 0, f'the card: {n} pixels differ')
    print(len(before), 'lines before 2025,', len(since), 'since,', len(sides), 'committees,', len(src), 'sources,', len(words), 'words on the card')


try:
    main()
except (KeyError, ValueError, IndexError, OSError) as x:
    F.append('a cell: ' + repr(x)[:120])
for x in F[:30]:
    print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
