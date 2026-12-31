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
    ok(r['report_for_july_to_september_2026'] in quarter, 'no report for the quarter: ' + r['senator'])
    ok(r['senator'].split(',')[0].split()[-1].lower() in r['former_jobs_as_filed'].lower() or 'jan' in r['senator'].lower(), 'the job does not name ' + r['senator'])
# the page's sentences with their numbers
top = {}
for a in tech:
    top.setdefault(a['senator'], set()).add(a['lobbyist'])
page = '\n'.join((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
for t in (f"{N['tech']} of 100 senators have an ex-aide lobbying for AI or tech", f"{N['seven']} senators", f"{N['drug']} of 100", f"{N['aides']} former aides",
          f"{N['R']} Republicans, {N['D']} Democrats and one independent", f"{N['techall']} senators for AI and tech and {N['drugall']} for drugs", f"{len(top['Charles E. Schumer'])} for Chuck Schumer"):
    ok(t in page, 'the page does not say: ' + t)
# the drugmakers' numbers on the page, and what LIMITS.md says about TikTok, the shared job and any seven drugmakers
pairs = lambda rows: len({(r['lobbyist'], c) for r in rows for c in r['companies'].split(', ')})
people = lambda rows: len({r['lobbyist'] for r in rows})
for t in (f"| 20 drugmakers | {N['drug']} | {people(drug)} |", f"| 20 AI and tech companies | {N['tech']} | {N['aides']} |", f"| 7 starred companies alone | {N['seven']} | {people(seven)} |",
          f"{pairs(tech)} company–aide pairs. Drugmakers account for {pairs(drug)} company–aide pairs", f"share {len({r['lobbyist'] for r in tech} & {r['lobbyist'] for r in drug})} former aides",
          f"Drugmakers have {people(drug)} former aides of {N['drug']} senators", 'TikTok and ByteDance count as one group'):
    ok(t in page, 'the page does not say: ' + t)
usd = {r['filed_by']: int(float(r['expenses'])) for r in R if r['company'] == 'TikTok (ByteDance)' and r['expenses']}
ok(sorted(usd.values()) == [910000, 1210000] and min(usd.values()) > int(next(c for c in C if c['company'] == 'Samsung')['lobbying_dollars_reported']), 'TikTok and ByteDance apart')
apart = [r for r in tech if set(r['companies'].split(', ')) - {'Samsung'}]
P3 = [sum(party[m] == k for m in who(apart)) for k in 'RDI']
ok(f"{len(who(apart))} senators ({P3[0]} Republicans, {P3[1]} Democrats and Bernie Sanders) and {people(apart)} former aides" in page and P3[2] == 1, 'the count with TikTok apart')
def best_seven(rows):
    from itertools import combinations
    seat = {m: 1 << i for i, m in enumerate(sorted(who(rows)))}
    mask = {c['company']: 0 for c in C if c['industry'] == 'drug' and c['counted'] == 'yes'}
    for r in rows:
        for c in r['companies'].split(', '):
            mask[c] |= seat[r['senator']]
    return max((a | b | c | d | e | f | g).bit_count() for a, b, c, d, e, f, g in combinations(mask.values(), 7))
shared = drug + [r for r in A if r['industry'] == 'drug' and r['office'] == 'committee' and 'shared staff' in r['former_jobs_as_filed']]
ok(len(shared) == len(drug) + 1 and f"{people(shared)} former aides for the drugmakers, still {len(who(shared))} senators, and any seven of them would reach {best_seven(shared)} senators at most instead of {best_seven(drug)}" in page, 'the shared job')
# no intern, no fellow, no committee job among the counted: every entry that names the senator is read, and the four that hold a job of each kind are named here
READ = {('Michael F. Bennet', 'Jorge Rueda'), ('Cory A. Booker', 'Daniel Smith'), ('Jeanne Shaheen', 'Peter Fise'), ('Ron Wyden', 'Alexander Perkins')}
JOB = r'staff|asst|assist|aide|counsel|advis|adv\b|corr|chief|director|manager'
for r in own:
    last = r['senator'].split(',')[0].split()[-1].lower()
    parts = [p for p in re.split(r';|\||//', r['former_jobs_as_filed']) if last in p.lower()]
    ok(not parts or any(not re.search(r'\bint(e)?rn\b|fellow', p, re.I) or re.search(JOB, p, re.I) for p in parts), 'an intern or a fellow: ' + r['lobbyist'])
    ok(r['office'] == 'leadership' or (r['senator'], r['lobbyist']) in READ or not parts or any(not re.search(r'committee|cmte|subcom|\bcomm\b', p, re.I) for p in parts), 'a committee job: ' + r['lobbyist'])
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
            ok(hit and (not job or any(letters(r['former_jobs_as_filed'])[:60] in letters(l['covered_position'] or '') for l in hit)), f"{r['senator']}: not in {r[col]}")
    print(len(D), 'saved reports read')
    ok('ByteDance%20retains%2019.9%25%20of%20the%20Joint%20Venture' in (P / 'tiktok_usds_venture_20260123.html').read_text(encoding='utf-8'), 'the share of ByteDance')
senate = {m.upper() for m in re.findall(r'<last_name>(.*?)</last_name>', (P / 'senators_20261215.xml').read_text(encoding='utf-8'))} if '--papers' in sys.argv else set()
ok(not senate or {r['senator'].split(',')[0].split()[-1].upper() for r in S} == {m.split()[-1] for m in senate}, "the Senate's own list")
# Rebuild all derived tables without writing to the entry.
import runpy
from collections import Counter
from decimal import Decimal
from xml.etree import ElementTree as ET

builder = runpy.run_path(str(O / 'build' / 'make_tables.py'))
for filename, rows in builder['derive']().items():
    ok((O / 'tables' / filename).read_bytes() == builder['encode'](rows).encode(), 'recomputed ' + filename)
B = table('by_company.tsv')
G = table('comparison.tsv')
Q = table('passages.tsv')
dates, = table('dates.tsv')
state = Counter(s['state'] for s in S)
ok(len(state) == 50 and set(state.values()) == {2}, 'two senators per state')
twins = Counter(s['state'] for s in S if int(s['aides_tech']))
ok(sum(n == 2 for n in twins.values()) == 15, 'states with two matches')
ok(sum(twins.values()) == N['R'] + N['D'] + N['I'] == N['tech'], 'party and state totals')
for col, rows in [('tech',tech),('seven_ai',seven),('drug',drug)]:
    for s in S:
        people = {a['lobbyist'] for a in rows if a['senator'] == s['senator']}
        ok(people == {x.strip() for x in s['names_'+col].split(';') if x.strip()}, 'names for '+s['senator'])
for s in S:
    for industry in ('tech','drug'):
        ok(int(s['aides_'+industry+'_with_committee_staff']) ==
           len({a['lobbyist'] for a in A if a['industry']==industry and a['senator']==s['senator']}),
           'committee sensitivity '+s['senator'])
for g,rows in [('tech',tech), ('seven',seven), ('drug',drug)]:
    rec, = [r for r in G if r['group']==g]
    ok(int(rec['senators']) == N[g] and int(rec['former_aides']) == len({r['lobbyist'] for r in rows}), 'total '+g)
    if g != 'seven':
        links = {(a['lobbyist'],client) for a in rows for client in a['companies'].split(', ')}
        bars = [r for r in B if r['industry']==g]
        ok(len(bars) == int(rec['companies']) == 20, 'bars '+g)
        ok(len(links) == sum(int(r['former_aides']) for r in bars), 'person-company count '+g)
        for bar in bars:
            name = bar['company']
            c, = [r for r in C if r['company']==name]
            ok(sum(client==name for person,client in links)==int(bar['former_aides']), 'aides for '+name)
            ok(len(who(a for a in rows if name in a['companies'].split(', '))) ==
               int(bar['senators']) == int(c['senators_with_a_former_aide']), 'senators for '+name)
            # Latest expense figure for each reporting entity. Do not add an amendment to its original.
            expense = {}
            for r in sorted(R,key=lambda r:r['posted']):
                if r['company']==name and r['expenses']:
                    expense[r['filed_by']] = Decimal(r['expenses'])
            ok(sum(expense.values()) == int(c['lobbying_dollars_reported']), 'spending for '+name)
        print(g, len(links), 'person-company pairs,',rec['former_aides'],'people,',rec['senators'],'senators')
for i,a in enumerate(A,2):
    ok(any(all(a[k] == s[k] for k in ('senator','party','state')) for s in S), f'senator, row {i}')
    ok(any(r['company'] in a['companies'].split(', ') and r['address']==a['report_for_july_to_september_2026']
           for r in R), f'client, row {i}')

if '--papers' in sys.argv:
    xml = ET.parse(P/'senators_20261215.xml')
    def fullname(m):
        first = m.findtext('first_name')
        main, comma, suffix = first.partition(',')
        return main + ' ' + m.findtext('last_name') + comma + suffix
    ok(xml.findtext('last_updated').startswith(dates['senate']), 'Senate date')
    ok({(fullname(m),m.findtext('party'),m.findtext('state')) for m in xml.findall('member')} ==
       {(s['senator'],s['party'],s['state']) for s in S}, 'all roster names, parties and states')

    def paper(url):
        return D[url.split('/')[-3]]
    def roll(doc):
        return [l for a in doc['lobbying_activities'] for l in a['lobbyists']]
    def key(l):
        return letters(l['lobbyist']['first_name'] + l['lobbyist']['last_name'])
    def person(l):
        return tuple(l['lobbyist'][k] for k in ('first_name','middle_name','last_name'))

    latest = {}
    for r in sorted(R, key=lambda r:paper(r['address'])['dt_posted']):
        doc = paper(r['address'])
        ok((doc['filing_period'],str(doc['filing_year'])) == ('third_quarter',dates['year']), 'period '+r['company'])
        ok([doc['client']['name'],doc['registrant']['name'],doc['filing_type_display'],doc['dt_posted'][:10],
            str(doc['expenses'] or ''),str(doc['income'] or ''),str(len({p['lobbyist']['id'] for p in roll(doc)}))] ==
            [r[k] for k in ('client_as_filed','filed_by','report','posted','expenses','income','lobbyists')],
            'filing details '+r['address'])
        if 'Registration' not in r['report']:
            latest[doc['client']['id'],doc['registrant']['id']] = r
    def all_names(rows):
        return {key(p) for r in rows for p in roll(paper(r['address']))}
    for g in ('tech','drug'):
        alln = all_names(r for r in R if r['industry']==g)
        qn = all_names(r for r in latest.values() if r['industry']==g)
        print(g, len(alln), 'names incl. registrations,', len(qn),'on latest quarterly reports')
        ok(len(alln) == (726 if g=='tech' else 492), 'all names '+g)
        for c in [c for c in C if c['industry']==g and c['counted']=='yes']:
            ok(len(all_names(r for r in R if r['company']==c['company']))==int(c['lobbyists']), 'roll '+c['company'])
    for i,a in enumerate(A,2):
        work = [p for p in roll(paper(a['report_with_the_former_job'])) if key(p)==letters(a['lobbyist'])
                and letters(p['covered_position'] or '')==letters(a['former_jobs_as_filed'])]
        ok(work, f'complete position, row {i}')
        ok(any(key(p)==letters(a['lobbyist']) for p in roll(paper(a['report_for_july_to_september_2026']))),
           f'listed quarterly filing, row {i}')
        for company in a['companies'].split(', '):
            current = [p for r in latest.values() if r['company']==company for p in roll(paper(r['address']))
                       if key(p)==letters(a['lobbyist'])]
            cross = 'another firm' in a['how_the_job_was_found']
            ok(any((person(p)==person(q) if cross else p['lobbyist']['id']==q['lobbyist']['id'])
                   for p in work for q in current), f'job to client, row {i}, {company}')
    for q in Q:
        ok(any(q['passage'] in (p['covered_position'] or '') for p in roll(paper(q['address']))),
           'verbatim passage for '+q['company'])
    print(len(R), 'filing rows,',len(A),'job rows,',len(Q),'quotations checked')

for line in (O / 'MANIFEST.sha256').read_text(encoding='utf-8').splitlines():
    expected, rel = line.split('  ',1)
    ok(hashlib.sha256((O/rel).read_bytes()).hexdigest() == expected, 'manifest '+rel)
print(N)
p = subprocess.run([sys.executable, '-IB', str(O / 'build' / 'draw_card.py')], capture_output=True, text=True)
print(p.stdout.strip() or p.stderr[-300:]); ok(p.returncode == 0, 'the card')
for f in F:
    print('!', f)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
