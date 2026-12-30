"""Check the tables, the page, the card and all pixels. --papers FOLDER compares every check, name and vote with the saved papers."""
import argparse
import collections
import csv
import hashlib
import re
import sys
import unicodedata
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "Anthropic's last eight Assembly checks all went to members of one committee."
DAYS = draw_card.DAYS


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c)).upper()


def flat(s):
    return re.sub(r'[^a-z0-9$]', '', plain(s).lower())


def papers(P, M, K, N, V, F, C, committee, eight):
    def rows(n):
        with (P/n).open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f, delimiter='\t'))
    # who sits in the Assembly, and on the committee, by district
    house = {int(r['district']): r for r in rows('state_page_legislature.tsv') if r['chamber'] == 'Assembly'}
    need({r['name'] for r in house.values() if r['party'] == 'Democratic'} == {r['member'] for r in M}, 'the 60 names')
    for n in ('roster_20260415.txt', 'roster_20260816.txt'):
        seats = [x.split('\t') for x in (P/n).read_text(encoding='utf-8').splitlines()[2:]]
        need(len(seats) == 15 and {house[int(s[3])]['name'] for s in seats if s[2] == 'Dem'} == committee, n)
    # the other two committees, by the district of each seat
    for name, n in (('Judiciary', 'roster_judiciary_20261017.txt'), ('Appropriations', 'roster_appropriations_20261021.txt'), ('Privacy and Consumer Protection', 'roster_20260816.txt')):
        lines = (P/n).read_text(encoding='utf-8').splitlines()
        need(lines[0] == 'Committee on '+name, n)
        seats = sorted(house[int(x.split('\t')[3])]['name'] for x in lines[2:] if x.split('\t')[2] == 'Dem')
        need(seats == sorted(r['member'] for r in C if r['committee'] == name), 'the members of '+name)
    agenda = (P/'agenda_20260701.txt').read_text(encoding='utf-8')
    bills = re.findall(r'(?ms)^ (\d+)\. +([AS]B \d+)(.*?)(?=^ \d+\. |\Z)', agenda)
    need([int(b[0]) for b in bills] == list(range(1, 18)), '17 bills on the agenda')
    need([b[1] for b in bills if re.search(r'artificial\s+intelligence|chatbot', b[2], re.I)] == ['SB 300', 'SB 903', 'SB 1119', 'SB 813', 'SB 1106'], 'five titles with AI or chatbots')
    pac = rows('bay_area_pac.tsv')
    need(sum(r['filing'] == '2934649' and 'for Assembly 2024' in r['to or purpose'] for r in pac) == 13, 'the PAC’s 13 Assembly campaigns')
    # every check: once by our table of the state, once by the receivers' filings in the register
    got = collections.Counter((r['name'], r['date'], int(r['dollars'])) for r in rows('state_page_california.tsv') if r['chamber'] == 'Assembly')
    need(got == collections.Counter((r['member'], r['day'], int(r['dollars'])) for r in K), 'checks against the table of the state')
    reg = {(plain(r['campaign']).strip(), r['date'], int(float(r['dollars']))) for r in rows('register_company_rows_2026.tsv') if r['company'] == 'Anthropic' and 'ASSEMBLY' in plain(r['campaign'])}
    mine = {(plain(r['campaign as filed']).strip(), r['day'], int(r['dollars'])) for r in K}
    need(reg <= mine, 'a check in the register that we lack: '+str(sorted(reg-mine)))
    need({r[0] for r in mine-reg} <= {'ASH KALRA FOR ASSEMBLY 2026', 'SORIA FOR SENATE 2026'}, 'checks not in the register: '+str(sorted(mine-reg)))
    n = rows('notice_3225050.tsv')
    need(sorted((r['to'], r['dollars']) for r in n) == sorted((r['to'], r['dollars']) for r in N) and all(r['day'] == '10/30/2026' for r in n), 'the company’s notice')
    # Meta, Amazon, Google
    co = collections.Counter(tuple(r.values()) for r in rows('state_page_companies.tsv'))
    s = collections.Counter()
    for (c, name, _, day, usd), k in co.items():
        s[c, name] += int(float(usd))*(1 if c == 'Meta' and day in ('2026-02-10', '2026-03-03') else k)
    need(all(int(r[c]) == s[c, r['member']] for r in F for c in ('Meta', 'Amazon', 'Google')), 'the other companies')
    # the roll call, read again from its lines
    page = (P/'rollcall_20260701.txt').read_text(encoding='utf-8').split('\f')[1].splitlines()
    a, b = [next(x for x in page if w in x).index(w)-3 for w in ('SB 813', 'SB 903')]
    for r in V:
        last = plain(r['member']).split()[-1]
        c = next(x for x in page if plain(x).startswith(last))[a:b]
        v = 'not voting' if 'Not' in c else 'yes' if c.find('X') < c.find(':') else 'no'
        need(v == r['vote on July 1, 2026'], 'roll call: '+r['member'])
    floor = collections.Counter((r['member'], r['vote']) for r in rows('state_page_two_votes.tsv') if r['bill'] == 'SB 813' and r['chamber'] == 'Assembly')
    need(floor == collections.Counter((r['member'], r['vote']) for r in draw_card.table('assembly_vote_on_sb_813')), 'the vote of the Assembly')
    k = 0
    for f, words in (('wikipedia_primary_day.txt', 'The primary election was held on June 2, 2026.'), ('legiscan_sb574.txt', 'Generative artificial intelligence: attorneys and arbitrators.'), ('bay_area_pac.tsv', 'To amplify the voice of the Bay Area in statewide politics.'), ('bay_area_pac.tsv', 'controlled by an officeholder: N'),
                     ('sb813_committee_analysis_20260630.txt', 'SB 813 would establish the California Artificial Intelligence Standards and Safety Commission'), ('sb813_senate_floor_20260922.txt', 'This bill requires the Government Operations Agency (GovOps) to create and publish requirements, procedures, and qualification criteria for independent verification organizations'),
                     ('sb813_committee_analysis_20260630.txt', 'Frontier AI models, like airplanes, should be required to go through technical testing and auditing, and their release should be blocked or reversed as a threat to public safety if they do not meet high standards of safety.'),
                     ('sb813_senate_floor_20260922.txt', 'SUPPORT: (Verified 8/30/26) Anthropic'), ('fppc_limits.txt', 'Senate and Assembly $5,900 $11,800 No Limit'),
                     ('wikipedia_district_42.txt', 'Irwin was term-limited and unable to run for re-election'), ('agenda_20260701.txt', 'Agentic artificial intelligence'), ('agenda_20260701.txt', 'Mental health professionals: artificial intelligence'),
                     ('agenda_20260701.txt', 'Companion chatbots: children’s safety'), ('bill_histories.tsv', '(Ayes 11. Noes  2.) (July  1)'), ('bill_histories.tsv', '(Ayes 67. Noes  6. Page 6872.)'), ('bill_histories.tsv', '2026-09-09 00:00:00 Approved by the Governor')):
        t = flat((P/f).read_text(encoding='utf-8', errors='replace'))
        need(flat(words) in t and flat(words)+'zz' not in t, f+': '+words[:50])
        k += 1
    print(len(K), 'checks, 60 members, 15 votes and', k, 'passages found in the papers.')


def check(args):
    M, K, N, V, F, C = [draw_card.table(n) for n in ('the_60_democrats', 'every_check', 'the_companys_notice_of_october_30', 'committee_roll_call_on_sb_813', 'four_companies', 'three_committees')]
    committee = {r['member'] for r in M if r['on the committee'] == 'yes'}
    eight = {r['member'] for r in M if int(r[DAYS[-1]])}
    need(len(M) == 60 and len(committee) == 11 and len(eight) == len(N) == 8 and eight <= committee, 'eight of eight')
    g = collections.Counter()
    for r in K:
        g[r['member'], r['day']] += int(r['dollars'])
    for r in M:
        need(all(int(r[d]) == g[r['member'], d] for d in DAYS) and int(r['all in 2026']) == sum(int(r[d]) for d in DAYS), 'sum of '+r['member'])
    need(sum(g.values()) == sum(int(r['all in 2026']) for r in M), 'all dollars')
    need(sorted(int(r['dollars']) for r in N) == sorted(int(r[DAYS[-1]]) for r in M if int(r[DAYS[-1]])), 'the notice')
    need(sum(int(r['dollars']) for r in N) == 26200, 'the eight checks together')
    seven = [m for m in eight if min(r['day'] for r in K if r['member'] == m) > '2026-07-01']
    need(len(seven) == 7 and all(min(r['day'] for r in K if r['member'] == m) < '2026-08-30' for m in seven), 'seven first checks between the votes')
    low = {r['member'] for r in M if 0 < int(r['all in 2026'])-int(r[DAYS[-1]]) < 5900}
    need(len(low) == 30 and low & committee == eight, 'the 30 under the limit')
    for c, want in (('Anthropic', (10, 5)), ('Meta', (5, 19)), ('Amazon', (3, 19)), ('Google', (1, 16))):
        need(tuple(sum(int(r[c]) >= 5900 for r in F if (r['member'] in committee) == k) for k in (True, False)) == want, 'count of '+c)
    total = {r['member']: r['all in 2026'] for r in M}
    need(all(total[r['member']] == r['Anthropic'] for r in F), 'Anthropic in the two tables')
    # the three committees against the 60, one line each on the page
    by = {r['member']: r for r in M}
    passed = set()
    for name, n, full, got in (('Privacy and Consumer Protection', 11, 10, 8), ('Judiciary', 9, 3, 1), ('Appropriations', 11, 2, 1)):
        G = [r for r in C if r['committee'] == name]
        for r in G:
            m = by[r['member']]
            before = int(m['all in 2026'])-int(m[DAYS[-1]])
            need((r['on the Privacy committee'], int(r['before October 30']), int(r['October 30']), r['all in 2026']) == (m['on the committee'], before, int(m[DAYS[-1]]), m['all in 2026']) and (r['had money and room'] == 'yes') == (0 < before < 5900), 'three committees: '+r['member'])
        need((len(G), sum(int(r['all in 2026']) >= 5900 for r in G), sum(int(r['October 30']) > 0 for r in G)) == (n, full, got), 'count of '+name)
        need(all(r['member'] in committee for r in G if int(r['October 30'])), 'an October check off the committee')
        passed |= {r['member'] for r in G if r['had money and room'] == 'yes' and not int(r['October 30'])}
    need(len(passed) == 7 and not passed & committee, 'the seven who were passed over')
    votes = {r['member']: r['vote on July 1, 2026'] for r in V}
    need(collections.Counter(votes.values()) == {'yes': 11, 'no': 2, 'not voting': 2} and all(votes[m] == 'yes' for m in eight), 'roll call')
    need({r['member'] for r in V if r['check on October 30'] == 'yes'} == eight, 'roll call and checks')
    fl = collections.Counter((r['party'], r['vote']) for r in draw_card.table('assembly_vote_on_sb_813'))
    need(fl['Democratic', 'yes'] == 59 and fl['Democratic', 'no'] == 0 and sum(v for (p, a), v in fl.items() if a == 'yes') == 67, 'the vote of the Assembly')
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# '+TITLE+'\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    for words in ('Together they are $26,200', '| Judiciary | Oct. 17 | 9 | 3 | 1: Isaac Bryan, also on Privacy | 3 |', '| Appropriations | Oct. 21 | 11 | 2 | 1: Gail Pellerin, also on Privacy | 5 |', '| Privacy and Consumer Protection | Aug. 16 | 11 | 10 | 8 | 0 |', '| Meta | 5 of 11 | 19 of 49 |', 'Meta $3,218 and $2,861', '59 of the Assembly’s 60 Democrats', '5 of 11 against 19 of 49', 'five of 17 bills', '30 Democrats of the Assembly had money'):
        need(words in page, 'the page lacks: '+words)
    need(not re.search(r'\ball eight sit\b|drawn by lot|don’t favor', page+limits, re.I), 'an old sentence')
    for r in M:
        need(f"| {r['member']} | "+' | '.join([f'${int(r[d]):,}' if int(r[d]) else '–' for d in DAYS]+[f"${int(r['all in 2026']):,}"])+' |' in page, 'the page: '+r['member'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        papers(args.papers, M, K, N, V, F, C, committee, eight)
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
