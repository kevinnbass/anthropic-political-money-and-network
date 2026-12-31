"""Check the tables, the page, the card and all pixels. --papers FOLDER counts again from the sources, by two ways."""
import argparse
import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
import draw_card__v2
from draw_card import need, table, usd
ROOT = Path(__file__).resolve().parent.parent
TITLE = '60 of 100 senators in 2026 had money from people at Anthropic'
OLDER = '60 of 100 senators have money from people at Anthropic'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def check(args):
    S, L, X, C, G, Z, M = [table(n) for n in ('the_100_senators', 'the_lines', 'not_in_the_count', 'other_employers', 'the_givers', 'older_sums', 'anthropic_and_microsoft')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(S), len({r['bioguide'] for r in S}), len({r['senator'] for r in S}), len(L)) == (100, 100, 100, 657), 'a row is missing')
    need(len({(r['report'], r['line in the report']) for r in L}) == len(L), 'a line stands twice')
    straight, joint, n = defaultdict(D), defaultdict(D), defaultdict(int)
    for r in L:
        need('2025-01-01' <= r['day of the gift'] <= '2026-12-09', 'a day outside the count')
        (joint if r['kind'] == 'joint' else straight)[r['senator']] += D(r['dollars'])
        n[r['senator']] += 1
    need(set(n) <= {r['senator'] for r in S}, 'a line of somebody else')
    for r in S:
        k = r['senator']
        need((D(r['dollars']), D(r['given straight to the committees']), D(r['shares of joint funds']), int(r['lines in the reports'])) == (straight[k]+joint[k], straight[k], joint[k], n[k]), 'the lines give another sum: '+k)
        need(f"| {k} | {r['party']}-{r['state']} | {usd(r['dollars'])} | {usd(straight[k])} | {usd(joint[k])} |" in page, 'a senator on the page: '+k)
        need(f"{r['last name']} {r['state']} {usd(r['dollars'])}" in alt, 'a senator in the description: '+k)
    v = [D(r['dollars']) for r in S]
    need(v == sorted(v, reverse=True) and min(v) == 0, 'the order')
    size = {p: (sum(r['party'] == p for r in S), sum(r['party'] == p and D(r['dollars']) > 0 for r in S), sum(D(r['dollars']) for r in S if r['party'] == p)) for p in 'RDI'}
    need(size == {'R': (52, 30, D(1088600)), 'D': (46, 29, D(1212750)), 'I': (2, 1, D(5000))} and sum(v) == 2306350, 'the parties')
    for name, p in (('Republicans', 'R'), ('Democrats', 'D'), ('Independents', 'I')):
        need(f'| {name} | {size[p][0]} | {size[p][1]} | {usd(size[p][2])} |' in page, 'a party on the page')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+OLDER), 'headline or description')
    need((ROOT/'ALT__v2.txt').read_text(encoding='utf-8') == alt.replace(OLDER, TITLE, 1), 'the description of the new card')
    need(sum(0 < x <= 10000 for x in v) == 21 and '21 of the 60 have $10,000 or less' in page, 'the small sums')
    own = [r['party'] for r in S if straight[r['senator']] > 0]
    need((len(own), own.count('D'), own.count('R'), own.count('I')) == (45, 26, 18, 1) and '45 senators,** not 60: 26 Democrats, 18 Republicans and one independent' in page, 'the direct gifts alone')
    need(max(r['day of the gift'] for r in L if r['senator'] == 'Sherrod Brown') == '2026-11-02', 'the last gift to Brown')
    for r in X:
        need(f"| {r['who']} | {usd(r['dollars'])} | {r['what it is']} |" in page and f"{r['who']} {usd(r['dollars'])}" in alt, 'what is not in the count: '+r['who'])
    state = defaultdict(D)
    for r in table('state_campaigns'):
        state[r['senator']] += D(r['dollars'])
    need(all(D(r['dollars']) == state[r['who']] for r in X if r['who'] in state) and len(state) == 3, 'the campaigns for governor')
    for r in C:
        need(int(r['senators']) == sum(int(r[k]) for k in ('Republicans', 'Democrats', 'independents')), 'an employer does not add up')
        need(f"| {r['employer']} | {r['senators']} | {r['Republicans']} | {r['Democrats']} | {r['independents']} | {usd(r['dollars'])} |" in page, 'an employer on the page')
    need((C[0]['senators'], D(C[0]['dollars'])) == ('60', sum(v)), 'Anthropic among the employers')
    gave, reach, many = defaultdict(D), defaultdict(set), defaultdict(int)
    for r in L:
        gave[r['giver']] += D(r['dollars'])
        reach[r['giver']].add(r['senator'])
        many[r['giver']] += 1
    need([(r['giver'], D(r['dollars']), int(r['senators']), int(r['lines in the reports'])) for r in G] == [(str(i), gave[str(i)], len(reach[str(i)]), many[str(i)]) for i in range(1, 63)] and len(gave) == 62, 'the givers')
    need([D(r['dollars']) for r in G] == sorted((D(r['dollars']) for r in G), reverse=True), 'the order of the givers')
    ten = sum(D(r['dollars']) for r in G[:10])
    need(ten == 1253700 and ten*2 > sum(v) and f'more than half, {usd(ten)}' in page and 'have 62 names' in page and 'About 60 people' in page, 'the ten largest')
    need(len(Z) == 34 and all(D(r['dollars here']) == next(D(s['dollars']) for s in S if s['senator'] == r['senator']) for r in Z), 'the older sums')
    for r in Z:
        need(f"| {r['senator']} | {usd(r['dollars here'])} | {usd(r['dollars in the older table'])} | {usd(r['of these to joint funds, counted whole'])} |" in page, 'an older sum on the page')
    for r in M:
        need(f"| {r['what']} | {r['senators']} | {usd(r['dollars'])} |" in page, 'Microsoft on the page')
    soft = sum(D(r['dollars']) for r in M[1:])
    need(sum(int(r['senators']) for r in M[1:]) == 59 and soft*4 < sum(v) and D(M[1]['dollars'])*4 < D(M[0]['dollars']), 'Microsoft beside Anthropic')
    K = table('akin_gump')
    need(len(K) == 63 and {r['senator'] for r in K} <= {r['senator'] for r in S} and f"[63 senators](tables/akin_gump.tsv), {usd(sum(D(r['dollars']) for r in K))} in gifts" in page, 'the lobbying firm')
    known = {usd(x) for r in S for x in (r['dollars'], r['given straight to the committees'], r['shares of joint funds'])} | {usd(r['dollars']) for r in X+C} | {usd(s[2]) for s in size.values()}
    known |= {usd(sum(straight.values())), usd(sum(joint.values())), '$10,000', '$200', '$2.3', '$500', '$51,500', '$13,000', usd(sum(D(r['dollars']) for r in K)), usd(ten), usd(soft)} | {usd(r[k]) for r in Z for k in list(r)[1:]} | {usd(r['dollars']) for r in M}
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', words):
            need(x.rstrip(',') in known, name+' has a sum that is in no table: '+x)
        need(not re.search(r'\b(bought|bribe\w*|coordinated|Anthropic (?:gave|paid))\b(?! the money or asked)', words), name+' says too much')
    need(all(x in page for x in ("people's own money, not the company's", 'Nothing here ties a gift to a vote', 'does not say that Anthropic is first', 'campaigns for governor')), 'a limit is missing')
    if args.papers:
        P = args.papers
        for r in rows(ROOT/'sources.tsv'):
            need(digest(P/r['file']) == r['sha256'], 'another file: '+r['file'])
        today = {m.findtext('bioguide_id').strip(): (m.findtext('party'), m.findtext('state')) for m in ET.parse(P/'senators_cfm.xml').getroot().iter('member')}
        need(today == {r['bioguide']: (r['party'], r['state']) for r in S}, 'the Senate has other members')
        first, other = defaultdict(D), defaultdict(lambda: defaultdict(D))
        for r in rows(P/'LD1_LINES_TOP_COMPANIES.tsv'):
            if r['bioguide'] in today:
                other[r['company']][r['bioguide']] += D(r['signed_usd'])
        # one report has employer and job in each other's columns
        swapped = [c for c in (x.split('\x1c') for x in (P/'2050797.fec').read_text(encoding='latin-1').split('\n')) if c[0].startswith('SA') and 'ANTHROPIC' in c[24].upper()]
        lee = next(r['bioguide'] for r in S if r['senator'] == 'Mike Lee')
        need(len(swapped) == 3 and lee not in other['Anthropic'], 'the swapped columns')
        for c in swapped:
            other['Anthropic'][lee] += D(c[20])
        first = other['Anthropic']
        need(all(D(r['dollars']) == first[r['bioguide']] for r in S), 'the source lines give another sum')
        need(sorted((sum(x > 0 for x in o.values()), sum(o.values())) for o in other.values()) == sorted((int(r['senators']), D(r['dollars'])) for r in C), 'the other employers')
        # the second way: sums printed on two other public pages, one for the seats, one for the states
        seat = {r['bioguide']: D(r['from_people_who_list_anthropic_usd']) for r in rows(P/'LD8_SENATORS.tsv')}
        need(len(seat) == 65 and all(first[b] == x+(13000 if b == lee else 0) for b, x in seat.items()), 'the page of the seats has another sum')
        spelled = defaultdict(lambda: [D(0), set(), 0])
        for r in rows(P/'LD1_LINES_TOP_COMPANIES.tsv'):
            if r['company'] == 'Anthropic' and r['bioguide'] in today:
                k = spelled[re.sub('[^A-Z,]', '', r['donor'].upper())]
                k[0] += D(r['signed_usd'])
                k[1].add(r['bioguide'])
                k[2] += 1
        for c in swapped:
            k = spelled[re.sub('[^A-Z,]', '', (c[7]+','+c[8]).upper())]
            k[0] += D(c[20])
            k[1].add(lee)
            k[2] += 1
        need(sorted((a, len(b), c) for a, b, c in spelled.values()) == sorted((D(r['dollars']), int(r['senators']), int(r['lines in the reports'])) for r in G), 'the givers in the source lines')
        four = {r['company']: r for r in rows(P/'LD4_COMPANIES.tsv')}
        need([(int(m['senators']), D(m['dollars'])) for m in M[:2]] == [(int(four[c]['senators'])+a, D(four[c]['senators_usd'])+13000*a) for c, a in (('Anthropic', 1), ('Microsoft', 0))], 'the page of the companies')
        wash = defaultdict(D)
        for r in rows(P/'fec_bulk_dec20_microsoft_washington.tsv'):
            wash[r['senator']] += D(r['dollars'])
        need([D(m['dollars']) for m in M[2:]] == [wash['Patty Murray'], wash['Maria Cantwell']], 'the two of Washington')
        far = {r['bioguide']: D(r['usd']) for r in rows(P/'LD4_SENATORS_57.tsv')}
        need(len(far) == 57 and all(first[b] == x for b, x in far.items()), 'the page of the states has another sum')
        need({r['senator'] for r in S if D(r['dollars']) > 0 and r['bioguide'] not in far} == {'Adam Schiff', 'Alex Padilla', 'Mike Lee'}, 'the two Californians and Mike Lee')
        old = rows(P/'frozen_employee_gifts.tsv')
        zero = {r['bioguide']: r['senator'] for r in S if D(r['dollars']) == 0}
        need({zero[r['bioguide']] for r in old if r['bioguide'] in zero and r['date'] >= '2025'} == {'Tim Scott', 'Bernie Sanders'}, 'another zero has a gift in the older table')
        was = defaultdict(D)
        for r in old:
            if r['date'] >= '2025':
                was[r['bioguide']] += D(r['usd'])
        need({(r['senator'], D(r['dollars'])-was[r['bioguide']]) for r in S if D(r['dollars']) != was[r['bioguide']]} == {(r['senator'], D(r['dollars here'])-D(r['dollars in the older table'])) for r in Z}, 'the older table')
        pac = {r['member_bioguide'] for r in rows(P/'anthropac_gifts.tsv')} & set(zero)
        need({zero[b] for b in pac} == {'Maria Cantwell', 'Bernie Moreno', 'Chuck Schumer', 'Rick Scott'}, 'the PAC and the zeros')
        need(sum(D(r['amount']) for r in rows(P/'BK1_lines_first_filed_and_amended.tsv') if r['committee_id'] == 'C00577999') == 45500, 'the corrected report')
        print('Counted again from the sources: 100 senators, 65 and 57 sums the same on two other pages, but for Mike Lee.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for k, im in [*draw_card.pictures(), *draw_card__v2.pictures()]:
        with Image.open(ROOT/k) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+k)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(digest(ROOT/k) == a, k)
    print('Cards, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
