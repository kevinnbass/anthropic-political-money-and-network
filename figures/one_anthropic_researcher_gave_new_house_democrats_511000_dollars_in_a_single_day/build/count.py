"""count.py --check: counts every number of this page again from tables/, holds README.md, LIMITS.md and ALT.txt against it, draws the card again and compares it, checks MANIFEST.sha256.
--papers FOLDER also compares the tables with the saved clerk_members_elect.xml and gift_lines.tsv. The last line is "count: PASS"."""
import csv, hashlib, re, sys
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BAD = []


def rows(p):
    with open(p, encoding='utf-8') as h:
        return list(csv.DictReader(h, delimiter='\t'))


def ok(what, got, want=True):
    print('ok  ' if got == want else 'BAD ', what, '' if got == want else f'{got}, wanted {want}')
    if got != want:
        BAD.append(what)


def total(x):
    return sum((D(r['dollars']) for r in x), D(0))


def main():
    T = lambda n: rows(ROOT/'tables'/n)
    G, B, A, C, F = T('gift_lines.tsv'), T('the_bars.tsv'), T('the_74.tsv'), T('the_83.tsv'), T('the_166_lines_of_the_report.tsv')
    readme, limits, alt = ((ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    jan, oct_, nov = 'from people at Anthropic, January to October 2026', '2026-11', 'from the researcher on November 13, 2026'
    seat = lambda r: (r['state'], '00' if not r['district'].isdigit() else r['district'].zfill(2))
    # the bars
    for r in G:
        p = r['date'][:7] if r['date'] < oct_ else 'Nov. 13, the researcher' if (r['date'], r['giver']) == ('2026-11-13', 'g0057') else '?'
        if p != r['period']:
            BAD.append('period of '+r['line id'])
    ok('twelve bars, and every line in one', (len(B), {r['period'] for r in G}-{b['period'] for b in B}), (12, set()))
    for b in B:
        L = [r for r in G if r['period'] == b['period']]
        ok('bar '+b['label'], (total(L), len({r['giver'] for r in L}), len({r['member'] for r in L})), (D(b['dollars']), int(b['givers']), int(b['new members'])))
        ok('  in README', f"| ${D(b['dollars']):,.0f} | {b['givers']} | {b['new members']} |" in readme)
        ok('  in ALT', f"${D(b['dollars']):,.0f}" in alt)
    early = [r for r in G if r['date'] < oct_]
    day = [r for r in G if r['date'] == '2026-11-13']
    ok('January to October', (f'{total(early):,.0f}', len({r['giver'] for r in early}), len({r['member'] for r in early})), ('725,527', 73, 49))
    ok('November 13', (total(day), len(day), Counter(Counter(r['member'] for r in day).values()), {r['giver'] for r in day}, {r['dollars'] for r in day}), (D(511000), 146, Counter({2: 73}), {'g0057'}, {'3500.00'}))
    best = max(D(b['dollars']) for b in B[:10])
    ok('August is the best month, the day more than two and a half times it', (best == D(B[7]['dollars']), total(day) > best*5/2), (True, True))
    same = [r for r in early if r['giver'] == 'g0057']
    ok('the researcher before', (total(same), len({r['member'] for r in same}), max(r['date'] for r in same)), (D(42000), 10, '2026-10-21'))
    ok('refunds', [(r['date'], r['dollars']) for r in G if D(r['dollars']) < 0], [('2026-06-16', '-3500.00')])
    ok('other employers on the lines', [(r['date'][:7], r['dollars'], r['employer as written']) for r in G if not re.fullmatch(r'anthropic,?( pbc)?', r['employer as written'].lower()) and D(r['dollars']) > 0], [('2026-10', '250.00', 'Ode with Anthropic')])
    # the 74 and the 83
    ok('74 members, 73 with $7,000', (len(A), len({seat(r) for r in A}), [r['member'] for r in A if D(r[nov]) != 7000], sum(D(r[nov]) for r in A)), (74, 74, ['Eric Jones'], D(511000)))
    ok('each of the 74', [r['member'] for r in A if D(r[jan]) != total(x for x in early if x['member'] == r['member']) or D(r[nov]) != total(x for x in day if x['member'] == r['member'])], [])
    g = Counter(r['group'] for r in C)
    ok('the 83 by group', (len({r['FEC number'] for r in C}), g), (83, Counter({'first-time member': 73, 'back after a gap': 5, 'delegate': 3, 'came in by special election, already seated': 2})))
    ok('the 73 are of the 74', {seat(r) for r in C if r['group'] == 'first-time member'}, {seat(r) for r in A if D(r[nov])})
    ok('the 83 and their committees', {r['to committee'] for r in day} <= {r['FEC number'] for r in C})
    ok('$7,000 each, passed on on November 16', ({D(r[nov]) for r in C}, {r['passed on by PAC for Good'] for r in C}), ({D(7000)}, {'20261116'}))
    for k, w in (('first-time member', 'New Democrats with a vote'), ('back after a gap', 'Democrats who come back after a gap'), ('delegate', 'Delegates without a vote'), ('came in by special election, already seated', 'Democrats who came in by a special election before')):
        ok('  '+w, f'| {w} | {g[k]} | ${g[k]*7000:,} |' in readme)
    # the report
    ok('the 166 lines', Counter((r['committee'], r['date'], r['amount'], r['year_to_date'], r['employer'], r['occupation'], r['election']) for r in F), Counter({('C00768887', '20261113', '3500.00', '581000.00', 'Anthropic', 'AI Researcher', e): 83 for e in ('P2028', 'G2028')}))
    ok('83 names, $581,000', (len({r['memo'] for r in F}), sum(D(r['amount']) for r in F)), (83, D(581000)))
    ok('the lines of the 73 are lines of the report', {r['line id'].split('_')[-1] for r in day} <= {r['transaction'] for r in F})
    # the words
    for w in ('gave $7,000 each to 73 of the 74', '49 of the 74 got $725,527 from 73 people at Anthropic', 'gave to 83 House Democrats, $581,000 in all', '166 lines of $3,500', 'on November 16', '$3,500 for each election', 'Eric Jones of California'):
        ok('README: '+w, w in readme)
    for w in ('$725,527', '$42,000 to ten of the 74 by October 21', '$3,500 of June 16, 2026', '$250, says "Ode with Anthropic"', 'card has $202,150'):
        ok('LIMITS: '+w, w in limits)
    ok('ALT in README', alt.split('\n')[0] in readme)
    for n, t in (('README', readme), ('LIMITS', limits)):
        ok('links of '+n, [u for u in re.findall(r'\]\(([^)]+)\)', t) if not u.startswith('http') and not (ROOT/u).exists()], [])
    src = {r['address'] for r in rows(ROOT/'sources.tsv')}
    ok('outside links are the sources', {u for u in re.findall(r'\]\((http[^)]+)\)', readme)}, src)
    # the card
    sys.path.insert(0, str(ROOT/'build'))
    import draw
    from PIL import Image, ImageChops
    a, b = draw.draw(), Image.open(ROOT/'CARD.png').convert('RGB')
    ok('card, every pixel', a.size == b.size and ImageChops.difference(a, b).getbbox() is None)
    if '--papers' in sys.argv:
        d = Path(sys.argv[sys.argv.index('--papers')+1])
        sums = {r['address']: r['sha256 of the saved file'] for r in rows(ROOT/'sources.tsv')}
        for f, k in (('clerk_members_elect.xml', 'clerk.house.gov'), ('gift_lines.tsv', 'github.com')):
            ok('sum of '+f, hashlib.sha256((d/f).read_bytes()).hexdigest(), next(v for a, v in sums.items() if k in a))
        M = ET.parse(d/'clerk_members_elect.xml').getroot()
        new = {}
        for m in M.iter('member'):
            i = m.find('member-info')
            if i.findtext('party') == 'D' and i.findtext('prior-congress').strip() == '0':
                new[m.findtext('statedistrict')] = (i.find('elected-date').get('date'), i.find('sworn-date').get('date'))
        vote = {s for s in new if s[:2] not in ('DC', 'GU', 'VI')}
        ok('the Clerk: 77 less 3', (M.get('publish-date'), len(new), len(vote)), ('December 17, 2026', 77, 74))
        ok('the Clerk: the same 74 seats', vote == {a+b for a, b in map(seat, A)})
        ok('elected on November 3, no day of swearing-in', {new[s] for s in vote}, {('20261103', '')})
        keep = ('member', 'giver', 'date', 'dollars', 'to committee', 'report of', 'file number', 'line id', 'employer as written')
        who = {r['member'] for r in A}
        S = [r for r in rows(d/'gift_lines.tsv') if r['company'] == 'anthropic' and r['member'] in who and '2026' <= r['date'] and (r['date'] < '2026-11-13' or r['giver'] == 'g0057')]
        ok('the gift lines of the other page', Counter(tuple(r[k] for k in keep) for r in S) == Counter(tuple(r[k] for k in keep) for r in G))
    L = [x.split('  ', 1) for x in (ROOT/'MANIFEST.sha256').read_text().splitlines()]
    here = {f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*') if f.is_file() and '__pycache__' not in f.parts}-{'MANIFEST.sha256'}
    ok('files in MANIFEST.sha256', sorted({n for _, n in L} ^ here), [])
    ok('checksums', [n for h, n in L if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest() != h], [])
    print('count: FAIL '+', '.join(BAD) if BAD else 'count: PASS')
    return bool(BAD)


sys.exit(main())
