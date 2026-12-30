"""Check the tables, the page, the card and all pixels. --papers FOLDER counts the quarters again from the lobbying reports and finds words and days in their papers."""
import argparse
import collections
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'In 2024 Anthropic had 3 lobbyists with a Republican past. Now: 30.'
QS = [f'{y} Q{q}' for y in range(2023, 2027) for q in range(1, 5)][:15]
REP, DEM = ('a Republican', 'both'), ('a Democrat', 'both')


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9]', '', html.unescape(re.sub(r'\\u([0-9a-f]{4})', lambda m: chr(int(m[1], 16)), t)).lower())


def again(folder, A):
    """The quarters from the reports: which report stands for a quarter, who is on it, tied to the rows by the newest report."""
    F = {}
    for f in sorted((folder/'lda').glob('*.json')):
        for x in json.loads(f.read_text(encoding='utf-8'))['results']:
            F[x['filing_uuid']] = x
    S = collections.defaultdict(dict)
    for x in sorted(F.values(), key=lambda x: ('A' in x['filing_type'], x['dt_posted'])):
        n = x['client']['name'].upper()
        c = 'Anthropic' if 'ANTHROPIC' in n else 'OpenAI' if re.search(r'\bOPEN ?AI\b', n) else ''
        if c and x['filing_type'] not in ('RR', 'RA'):
            q = f"{x['filing_year']} Q{('first', 'second', 'third', 'fourth').index(x['filing_period'].split('_')[0])+1}"
            S[c, q][x['registrant']['name']] = {re.sub(r'\s+', ' ', p['lobbyist']['first_name']+' '+p['lobbyist']['last_name']).upper().strip() for a in x['lobbying_activities'] for p in a['lobbyists']}
    got = collections.defaultdict(set)
    for (c, q), v in S.items():
        for people in v.values():
            for p in people:
                got[c, p].add(q)
    need(collections.Counter((c, tuple(sorted(v))) for (c, p), v in got.items()) == collections.Counter((r['company'], tuple(q for q in QS if r[q])) for r in A), 'the quarters of the 79 against the reports')
    for r in A:
        u = r['newest report'].split('/')[-3]
        need(u in F and any(r['last quarter'] in v and p in {re.sub(r'\s+', ' ', l['lobbyist']['first_name']+' '+l['lobbyist']['last_name']).upper().strip() for a in F[u]['lobbying_activities'] for l in a['lobbyists']} and tuple(sorted(v)) == tuple(q for q in QS if r[q]) for (c, p), v in got.items() if c == r['company']), 'newest report of '+r['row'])
    return len(F)


def check(args):
    A, C, P, J, W = [draw_card.table(n) for n in ('the_79_lobbyists', 'quarter_by_quarter', 'the_30_republican_pasts', 'the_day_each_job_began', 'words_on_the_card')]
    need(len(A) == 79 and len(C) == 27, '79 people, 27 quarters')
    for r in C:
        s = [a for a in A if a['company'] == r['company'] and a[r['quarter']]]
        n = [len(s), sum(a['worked for'] in REP for a in s), sum(a['worked for'] in DEM for a in s), sum(a['worked for'] == 'both' for a in s), sum(a['worked for'] == 'not shown' for a in s),
             sum(a['worked for'] in REP and a['works for'] == 'a hired firm' for a in s), sum(a['worked for'] in DEM and a['works for'] == 'a hired firm' for a in s)]
        need([int(v) for v in list(r.values())[2:]] == n, 'the count of '+r['company']+', '+r['quarter'])
    k = {(r['company'], r['quarter']): (int(r['lobbyists']), int(r['worked for a Republican']), int(r['worked for a Democrat'])) for r in C}
    need((k['Anthropic', '2024 Q4'], k['Anthropic', '2026 Q3'], k['OpenAI', '2026 Q3']) == ((5, 3, 3), (42, 30, 10), (22, 8, 12)), 'the numbers of the title')
    now = {a['row']: a for a in A if a['company'] == 'Anthropic' and a['2026 Q3'] and a['worked for'] in REP}
    need(len(P) == 30 and {p['row'] for p in P} == set(now), 'the 30')
    for p in P:
        a = now[p['row']]
        need((p['firm'], p['first quarter'], p['report']) == (a['on the report of'], a['first quarter'], a['newest report']), 'row '+p['row'])
    a24, a26 = k['Anthropic', '2024 Q4'], k['Anthropic', '2026 Q3']
    need((k['Anthropic', '2024 Q3'], round(100*a24[1]/a24[0]), round(100*a26[1]/a26[0])) == ((5, 3, 3), 60, 71), 'the shares')
    need((k['Anthropic', '2025 Q4'][1:], [k['OpenAI', q][1:] for q in ('2024 Q4', '2025 Q1', '2025 Q2')]) == ((17, 6), [(7, 6), (8, 5), (9, 9)]), 'the quarters named on the page')
    began = {j['firm']: j['day'] for j in J if j['company'] == 'Anthropic'}
    need((sum(began[p['firm']] > '2025-01-20' for p in P), sum(p['firm'] == 'Aquia' for p in P), sum(p['firm'] == 'Anthropic itself' for p in P)) == (19, 5, 6), '19 with new firms, 5 at Aquia, 6 in-house')
    need(sum(a['company'] == 'Anthropic' and a['2026 Q3'] == 'yes' and a['worked for'] in DEM and a['works for'] == 'the company' for a in A) == 3, 'three in-house with a Democratic past')
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# '+TITLE+'\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    need(all(p['report'] in page for p in P) and all(j['registration'] in page for j in J) and all(w['address'] in page for w in W), 'addresses on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        n = again(args.papers, A)
        for j in J:
            t = re.sub(r'\s+', ' ', (args.papers/'registrations'/(j['registration'].split('/')[-3][:8]+'.txt')).read_text(encoding='utf-8'))
            m = re.search(r'Effective Date of Registration\s*(\d+)/(\d+)/(\d+)', t)
            need(m and f'{m[3]}-{int(m[1]):02d}-{int(m[2]):02d}' == j['day'], 'day of '+j['firm'])
        text = {}

        def find(f, w):
            if f not in text:
                t = (args.papers/(f if '/' in f else 'pages/'+f)).read_text(encoding='utf-8', errors='replace')
                text[f] = flat(re.sub(r'(?s)<(script|style)\b.*?</\1>|<[^>]+>', '', t) if f.endswith('.html') and f != 'fierce_api.html' else t)
            # three dots stand for a name that we leave out, at most 40 letters
            need(re.search('.{0,40}?'.join(flat(x) for x in w.split('…')), text[f]), f+': '+w[:60])
            return 1
        q = sum(find(w['saved file'], w['the whole passage']) for w in W)
        for f, w in WORDS:
            q += find(f, w)
        print(n, 'lobbying papers read again,', len(J), 'days and', q, 'passages found.')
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


WORDS = [('h29777.htm', 'Staff Present: …, Counsel; …, Clerk; and …, Minority Counsel'), ('h29777.htm', 'BOB GOODLATTE, Virginia, Chairman'), ('bachus.txt', 'has announced the Republican staff members of the House Financial Services Committee'),
         ('h44616.txt', 'Minority Chief Oversight Counsel'), ('h44616.txt', 'DOUG COLLINS, Georgia, Ranking Member'), ('h59580.txt', 'SUSAN M. COLLINS, Maine, Chairman'), ('h59580.txt', 'Chief Counsel and Staff Director …, Minority Chief Counsel and Staff Director'),
         ('publicintegrity_ballard.txt', 'served as the Florida finance chairman for the Republican presidential campaigns of both McCain in 2008 and Romney in 2012'), ('publicintegrity_ballard.txt', 'became the director of operations to then-Florida Gov. Bob Martinez'),
         ('report_2015_bush.txt', 'Special Assistant for Legislative Affairs to President George W. Bush'), ('election_opb_20261104.html', 'Democrats have cemented control of both chambers of Congress'), ('election_opb_20261104.html', 'Come January, when the new Congress is sworn in'),
         ('wfmd.txt', 'announced on Feb. 27 that Anthropic was designated a supply chain risk to national security'), ('wfmd.txt', 'a former Trump administration official, sits on the board of directors'), ('ballard_team_page.txt', 'presidential campaign during the 2024 cycle'),
         ('anthropic_global_affairs_officer.txt', 'worked in the White House and federal agencies in three presidential administrations'), ('influencewatch_miller.txt', 'established in 2017 by Republican strategist Jeff Miller'), ('fortune_20260630.txt', 'the single largest donor to Trump Super PAC MAGA Inc'), ('fortune_20260630.txt', 'grew up in Democratic political campaigns'), ('report_intern_budd.txt', 'Intern, Rep. Ted Budd'), ('wikipedia_oas_ambassadors.html', '2018–2021 Donald Trump'),
         ('continental_team_page.txt', 'brings nearly a decade of experience across the Trump Administration'), ('blog_navigators.txt', 'who served as Trump’s deputy assistant for legislative affairs in 2020'), ('fierce_api.html', 'joined the firm in 2002 after serving President George W. Bush as Special Assistant to the President'),
         ('fierce_api.html', 'after serving President George W. Bush as a Special Assistant to the President for Legislative Affairs'), ('thorn_run_team_page.txt', 'in the offices of Small Business Chairman Roger Williams (R-TX) and former Congressman John Culberson (R-TX)'),
         ('kountoupes_denham_team_page.txt', 'for President Bill Clinton'), ('report_shuler_tanner.txt', 'Rep. Heath Shuler'), ('registration_sen_kennedy.txt', 'Sen. Edward M. Kennedy'), ('ballard_team_page.txt', 'Under President Donald J Trump'),
         ('registration_sen_gregg.txt', 'Sen. Judd Gregg'), ('influencewatch_miller.txt', 'who ran the 2016 presidential campaign of former Texas Governor Rick Perry (R)'), ('influencewatch_miller.txt', 'political director for former Speaker of the U.S. House Kevin McCarthy'),
         ('obama_foundation_speaker.txt', 'Head of Public Policy, Anthropic'), ('olderad.txt', 'specifically focused on the Democratic party in the House of Representatives'), ('fortune_20260630.txt', 'including hiring a number of Republicans and former Trump officials')]

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
