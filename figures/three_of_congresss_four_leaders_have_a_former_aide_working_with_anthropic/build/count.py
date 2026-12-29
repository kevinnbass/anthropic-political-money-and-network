"""Holds this page against its tables.  python3 -IB build/count.py --check
With the saved papers in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib, html, re, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
F = []


def ok(x, w):
    if not x:
        F.append(w)


def rows(n):
    L = [l.split('\t') for l in (O / n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    ok(all(len(r) == len(L[0]) for r in L), n + ': a line with too few or too many cells')
    return [dict(zip(L[0], r)) for r in L[1:]]


sys.path.insert(0, str(O / 'build'))
import draw_card
plain = lambda t: t.replace('\u2019', "'")
norm = lambda t: re.sub(r'[\W_]+', '', t).lower()
T, LI, ALT = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
S = rows('sources.tsv'); LE = rows('tables/the_four_leaders.tsv'); A = rows('tables/former_aides_by_company.tsv')
C = rows('tables/companies_compared.tsv'); M = rows('tables/members_of_congress.tsv')
AD = {r['address']: r for r in S}; ID = {r['source_id']: r for r in S}
TITLE = "Three of Congress's four leaders have a former aide working with Anthropic"
# the title and the card
ok(len(LE) == 4 and sum(r['tie_found'] == 'yes' for r in LE) == 3, 'three of four')
ok(T.startswith('# ' + TITLE + '\n') and plain(' '.join(draw_card.HEAD)) == TITLE and TITLE in ALT, 'the title')
ok('![' + ALT.strip() + '](CARD.png)' in T and draw_card.FOOT in ALT, 'the words under the picture')
for r in LE:
    for k in ('leader', 'post_on_the_card'):
        ok(norm(r[k]) in norm(ALT), 'not in ALT: ' + r[k])
    ok(norm(r['old_job_on_the_card'] + r['today_on_the_card']) in norm(ALT), 'a box of the card and ALT: ' + r['leader'])
    if r['tie_found'] == 'yes':
        for k in ('leader', 'former_aide', 'last_day_on_that_office_pay'):
            ok(r[k] in T, 'not on the page: ' + r[k])
        ok(all(r[k] in ID and ID[r[k]]['address'] in T for k in ('old_job_paper', 'pay_paper', 'tie_paper')), 'a paper: ' + r['leader'])
# the leaders of each company, counted again out of the rows
for r in C:
    y = sorted({a['leader'] for a in A if a['company'] == r['company'] and a['names_the_leader'] == 'yes'})
    l = {a['leader'] for a in A if a['company'] == r['company'] and a['names_the_leader'] == 'yes' and a['kind'] == 'lobbyist'}
    p = sorted({a['leader'] for a in A if a['company'] == r['company']} - set(y))
    ok((r['leaders_with_the_council_counted'], r['leaders_by_lobbyists_alone'], r['which'], r['one_more_only_by_the_House_pay_records'])
       == (str(len(y)), str(len(l)), ', '.join(y) or 'none', ', '.join(p) or 'none'), 'the count of ' + r['company'])
    ok(f"| {r['company']} | {len(y)} | {r['which']} | {r['one_more_only_by_the_House_pay_records']} |" in T, 'the row of ' + r['company'])
ok({a['company'] for a in A} <= {r['company'] for r in C}, 'a company is missing')
g = {r['company']: r['leaders_by_lobbyists_alone'] for r in C}
ok((g['Anthropic'], g['OpenAI'], g['Amazon'], g['Meta']) == ('1', '2', '2', '2'), 'by lobbyists alone')
# the members
ok(len({r['member'] for r in M}) == len(M), 'a member twice')
n, rep, dem = len(M), sum(r['party'] == 'R' for r in M), sum(r['party'] == 'D' for r in M)
ok(rep + dem == n and f'former aides of {n} sitting members work with Anthropic: {rep} Republicans and {dem} Democrats' in T, 'the members')
# sources
ok(all(r[k] in AD for r in A for k in ('paper_with_the_job', 'newest_paper')) and all(r['paper_with_the_job'] in AD for r in M), 'a paper without a source line')
ok(all(re.fullmatch('[0-9a-f]{64}', r['sha256']) for r in S) and len(AD) == len(S), 'sources.tsv')
# words that must not stand
w = re.search(r"\bbought\b|coordinat|\billegal|\bhid\b|\bbribe|\b(he|him|his|she|her|hers)\b|/home/|/mnt/|/tmp/", T + LI + ALT, re.I)
ok(not w, 'a word that must not stand: ' + (w[0] if w else ''))
d = draw_card.difference(draw_card.draw()); ok(d == 0, f'the card: {d} pixels differ'); print(d, 'pixels of the card differ')
if '--papers' in sys.argv:
    P = Path(sys.argv[sys.argv.index('--papers') + 1]); W = {}; seen = 0; no = []
    for r in S:
        f = P / r['saved_file']
        if not f.exists():
            no.append(r['source_id']); continue
        ok(hashlib.sha256(f.read_bytes()).hexdigest() == r['sha256'], 'another file: ' + r['source_id'])
        if f.suffix == '.html':
            W[r['address']] = norm(html.unescape(re.sub(r'<[^>]+>', ' ', f.read_text(encoding='utf-8', errors='replace'))))
    for r in A + M:
        if r['paper_with_the_job'] in W:
            for q in r['old_job_as_printed'].split(' / '):
                ok(norm(q) in W[r['paper_with_the_job']], 'not in its paper: ' + q[:60]); seen += 1
    s4 = W.get(ID['S4']['address'], '')
    ok(not s4 or all(norm(x) in s4 for x in ('Thune/Klobuchar Draft AI Safety Legislation', 'Williams', 'Vreeburg', 'Hull', 'Blalock', 'Chadwick', 'Clifton')), 'the newest report')
    s1 = W.get(ID['S1']['address'], '')
    ok(not s1 or all(norm(r['tie_today_as_printed']) in s1 for r in LE[:2]), 'the council page')
    print(seen, 'old jobs looked up; papers not in the folder:', ', '.join(no) or 'none')
for x in F:
    print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
