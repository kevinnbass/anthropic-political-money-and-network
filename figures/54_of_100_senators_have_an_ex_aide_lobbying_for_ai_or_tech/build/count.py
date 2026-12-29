"""Holds this page against its tables and draws the card again.  python3 -IB build/count.py --check
With the saved lobbying reports: python3 -IB build/count.py --papers FOLDER  looks up every former job and every company's report in them."""
import hashlib, json, re, subprocess, sys, unicodedata
from pathlib import Path
O = Path(__file__).resolve().parent.parent
F = []


def ok(cond, what):
    if not cond:
        F.append(what)


def table(name):
    L = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    ok(all(len(r) == len(L[0]) for r in L), name + ': a line with too few or too many cells')
    return [dict(zip(L[0], r)) for r in L[1:]]


S, A, C, R = (table(n) for n in ('the_100_senators.tsv', 'aides.tsv', 'companies.tsv', 'reports.tsv'))
SEVEN = {c['company'] for c in C if c['one_of_the_seven_ai'] == 'yes'}
who = lambda rows: {r['senator'] for r in rows}
own = [r for r in A if r['office'] != 'committee']
tech = [r for r in own if r['industry'] == 'tech']; drug = [r for r in own if r['industry'] == 'drug']
seven = [r for r in tech if set(r['companies'].split(', ')) & SEVEN]
party = {r['senator']: r['party'] for r in S}
N = dict(tech=len(who(tech)), seven=len(who(seven)), drug=len(who(drug)), aides=len({r['lobbyist'] for r in tech}),
         R=sum(party[m] == 'R' for m in who(tech)), D=sum(party[m] == 'D' for m in who(tech)), I=sum(party[m] == 'I' for m in who(tech)),
         techall=len(who(r for r in A if r['industry'] == 'tech')), drugall=len(who(r for r in A if r['industry'] == 'drug')))
# the senators' table says the same as the table of aides
ok(len(S) == 100 and len(party) == 100, 'a hundred senators')
for col, rows in (('aides_tech', tech), ('aides_seven_ai', seven), ('aides_drug', drug)):
    for r in S:
        ok(int(r[col]) == len({a['lobbyist'] for a in rows if a['senator'] == r['senator']}), f"{col}: {r['senator']}")
ok(who(A) <= set(party), 'an aide of somebody who is not on the list')
# twenty companies in each industry, by what they reported
for g in ('tech', 'drug'):
    c = [x for x in C if x['industry'] == g]; d = [int(x['lobbying_dollars_reported']) for x in c]
    ok(d == sorted(d, reverse=True) and [x['counted'] for x in c] == ['yes'] * 20 + ['no'] * (len(c) - 20), 'the twenty of ' + g)
    ok({r['company'] for r in R if r['industry'] == g} == {x['company'] for x in c[:20]}, 'the reports of ' + g)
ok(N['I'] == 1, 'one independent')
ok(len(SEVEN) == 7 and all(c['counted'] == 'yes' for c in C if c['company'] in SEVEN), 'the seven')
quarter = {r['address'] for r in R}
for r in A:
    ok(r['report_for_july_to_september_2026'] in quarter, 'no report for the quarter: ' + r['lobbyist'])
    ok(r['senator'].split(',')[0].split()[-1].lower() in r['former_jobs_as_filed'].lower() or 'jan' in r['senator'].lower(), 'the job does not name ' + r['senator'])
# the page's sentences with their numbers
top = {}
for a in tech:
    top.setdefault(a['senator'], set()).add(a['lobbyist'])
page = '\n'.join((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
for t in (f"{N['tech']} of 100 senators have an ex-aide lobbying for AI or tech", f"{N['seven']} senators", f"{N['drug']} of 100", f"{N['aides']} former aides",
          f"{N['R']} Republicans, {N['D']} Democrats and one independent", f"{N['techall']} senators for AI and tech and {N['drugall']} for drugs", f"{len(top['Charles E. Schumer'])} for Chuck Schumer"):
    ok(t in page, 'the page does not say: ' + t)
ok(not re.search(r'/(?:home|mnt|tmp|root)/', page + ''.join(p.read_text(encoding='utf-8') for p in (O / 'tables').glob('*.tsv'))), 'a path of a computer')
if '--papers' in sys.argv:
    P = Path(sys.argv[sys.argv.index('--papers') + 1])
    src = {r['file']: r['sha256_of_the_saved_file'] for r in (dict(zip(('source_id', 'what', 'address', 'file', 'saved', 'sha256_of_the_saved_file'), l.split('\t'))) for l in (O / 'sources.tsv').read_text(encoding='utf-8').splitlines()[1:]) if r['file']}
    for f, h in src.items():
        ok(hashlib.sha256((P / f).read_bytes()).hexdigest() == h, 'not the saved file: ' + f)
    D = {}
    for f in src:
        if f.endswith('.jsonl'):
            for l in (P / f).read_text(encoding='utf-8').splitlines():
                d = json.loads(l); D[d['filing_uuid']] = d
    letters = lambda t: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower())
    for r in A:
        for col, job in (('report_with_the_former_job', True), ('report_for_july_to_september_2026', False)):
            d = D.get(r[col].split('/')[-3])
            if not d:
                ok(False, 'report not saved: ' + r[col]); continue
            last = letters(r['lobbyist'].split()[-1])
            hit = [l for a in d['lobbying_activities'] for l in a['lobbyists'] if last in letters(l['lobbyist']['last_name'])]
            ok(hit and (not job or any(letters(r['former_jobs_as_filed'])[:60] in letters(l['covered_position'] or '') for l in hit)), f"{r['lobbyist']}: not in {r[col]}")
    print(len(D), 'saved reports read')
senate = {m.upper() for m in re.findall(r'<last_name>(.*?)</last_name>', (P / 'senators_20261215.xml').read_text(encoding='utf-8'))} if '--papers' in sys.argv else set()
ok(not senate or {r['senator'].split(',')[0].split()[-1].upper() for r in S} == {m.split()[-1] for m in senate}, "the Senate's own list")
print(N)
p = subprocess.run([sys.executable, '-IB', str(O / 'build' / 'draw_card.py')], capture_output=True, text=True)
print(p.stdout.strip() or p.stderr[-300:]); ok(p.returncode == 0, 'the card')
for f in F:
    print('!', f)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
