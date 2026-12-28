"""Who on the task force on AI of the National Conference of State Legislatures got campaign money from Anthropic or from people who list Anthropic as their employer.
python3 -IB data/count_task_force.py FOLDER     FOLDER holds the saved papers of sources.tsv
The members and the sponsors come from the saved page of the task force. The gifts come from the state registers (our extract, one row a gift), from Utah's register, where the employer is taken from federal reports of the same people, and for Alex Bores, who ran for Congress, from the campaign's raw reports to the Federal Election Commission, refunds taken off. No giver's name is printed."""
import csv
import html
import re
import sys
from collections import defaultdict
from pathlib import Path

BORES = ('1958064', '1967248', '1982842', '1993770', '2024825')
FEDERAL = ('1958064', '2032743', '2027556', '2012822', '2025487', '2033320', '2024467', '2023650')
EMPLOYER = re.compile('ANT[HR]+R?OPIC')
TITLE = re.compile(r'(Senator|Representative|Assemblymember|Delegate|Speaker|President) ')
LEFT_OUT = 'Katie Fry Hester'    # $1,000 of Oct. 21, 2026 with a line of minus $1,000 on Nov. 10


def text(folder, name):
    t = (Path(folder) / name).read_text(encoding='utf-8', errors='replace')
    t = html.unescape(re.sub(r'<[^>]+>', '\n', re.sub(r'(?is)<(script|style).*?</\1>', '', t)))
    return [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n') if x.strip()]


def members(folder):
    """State -> lawmakers, those with a title on the page"""
    L = text(folder, 'ncsl_task_force.html')
    a = L.index('Members by States')
    out, state = {}, ''
    for x in L[a + 1:L.index('Meetings', a)]:
        if TITLE.match(x):
            out.setdefault(state, []).append(x)
        elif len(x.split()) < 3:
            state = x
    return out


def sponsors(folder, name):
    L = text(folder, name)
    i = max(k for k, x in enumerate(L) if x == 'Sponsors')
    out = []
    for x in L[i + 1:]:
        if x.startswith('Please contact'):
            break
        out.append(x)
    return out


def lines(folder, n):
    for x in (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252', 'replace').replace('\r', '').split('\n'):
        p = [c.strip().strip('"') for c in x.split('\x1c')]
        if len(p) > 24 and p[5] == 'IND':
            yield p


def who(last, first, z):
    return re.sub('[^A-Z]', '', last.upper()), re.sub('[^A-Z]', '', (first.upper().split() or ['?'])[0]), z[:3]


def bores(folder):
    """people who list Anthropic, what they gave, what went back to them"""
    given, back = defaultdict(float), defaultdict(float)
    L = [(n, p) for n in BORES for p in lines(folder, n)]
    for n, p in L:
        if p[0].startswith('SA11A') and not (len(p) > 42 and p[42] == 'X') and EMPLOYER.search(p[23].upper()):
            given[who(p[7], p[8], p[16])] += float(p[20])
    for n, p in L:
        if p[0].startswith('SB20A') and who(p[7], p[8], p[16]) in given:
            back[who(p[7], p[8], p[16])] += float(p[20])
    return len(given), sum(given.values()), sum(back.values())


def bores_by_report(folder):
    """the same, one row a report: number, first day, last day, gifts, dollars, dollars that went back"""
    keep, out = set(), []
    for n in BORES:
        for p in lines(folder, n):
            if p[0].startswith('SA11A') and not (len(p) > 42 and p[42] == 'X') and EMPLOYER.search(p[23].upper()):
                keep.add(who(p[7], p[8], p[16]))
    for n in BORES:
        g = [float(p[20]) for p in lines(folder, n) if p[0].startswith('SA11A') and not (len(p) > 42 and p[42] == 'X') and EMPLOYER.search(p[23].upper())]
        b = [float(p[20]) for p in lines(folder, n) if p[0].startswith('SB20A') and who(p[7], p[8], p[16]) in keep]
        h = (Path(folder) / f'{n}.fec').read_bytes().decode('cp1252').split('\n')[1].split('\x1c')
        d = [f'{x[:4]}-{x[4:6]}-{x[6:]}' for x in h[15:17]]
        out.append((n, d[0], d[1], len(g), sum(g), sum(b)))
    return out


def fiefia(folder):
    """gifts in Utah's register, which prints no employer: a giver counts when a federal report prints the same name with the same zip code and Anthropic,
    for a day not after the gift. day of the gift, dollars, Utah's report, newest such federal day, the federal report"""
    fed = {}
    for n in FEDERAL:
        for p in lines(folder, n):
            if EMPLOYER.search(p[23].upper()):
                k = who(p[7], p[8], p[16])[:2] + (p[16][:5],)
                fed.setdefault(k, []).append((f'{p[19][:4]}-{p[19][4:6]}-{p[19][6:]}', n))
    out = []
    for r in csv.DictReader(open(Path(folder) / 'utah_gifts_to_fiefia.tsv', encoding='utf-8'), delimiter='\t'):
        q = r['name'].split()
        if len(q) > 1:
            P = [x for x in fed.get(who(q[-1], q[0], r['zip'])[:2] + (r['zip'][:5],), []) if x[0] <= r['day']]
            if P:
                out.append((r['day'], float(r['dollars']), r['state_id'], *max(P)))
    return sorted(out)


def gifts(folder):
    """member, State, day, dollars, company or people, register, report"""
    out = []
    for r in csv.DictReader(open(Path(folder) / 'gifts_to_members.tsv', encoding='utf-8'), delimiter='\t'):
        if r['member'] != LEFT_OUT:
            out.append((r['member'], r['state'], r['day'], float(r['dollars']), 'the company' if r['kind'] == 'company' else 'a person who works there', r['register'].split(' ')[0], r['report']))
    out += [('Doug Fiefia', 'UT', d, v, 'a person who works there', 'https://disclosures.utah.gov/Search/AdvancedSearch', n) for d, v, n, *_ in fiefia(folder)]
    return sorted(out, key=lambda g: (g[0], g[2], g[3], g[4]))


def by_member(folder):
    t = defaultdict(lambda: [0.0, 0.0])
    s = {}
    for m, st, d, v, k, reg, rep in gifts(folder):
        t[m][k != 'the company'] += v
        s[m] = st
    n, a, b = bores(folder)
    t['Alex Bores'][1], s['Alex Bores'] = a - b, 'NY'
    return sorted(((m, s[m], round(c, 2), round(p, 2), round(c + p, 2)) for m, (c, p) in t.items()), key=lambda r: (-r[4], r[0]))


def massachusetts(folder):
    """the givers of the two members from Massachusetts: how many, how many committees there they gave to, how many of those got something from all of them"""
    t, L = defaultdict(set), set()
    for r in csv.DictReader(open(Path(folder) / 'massachusetts_the_nine.tsv', encoding='utf-8'), delimiter='\t'):
        n = re.sub('[^A-Z ]', '', r['donor'].upper()).split()
        k = n[-1] if ',' not in r['donor'] else n[0]    # two spellings of one first name stand in the register
        t[r['recipient']].add(k)
        L.add(k)
    return len(L), len(t), sum(len(v) == len(L) for v in t.values())


def side_by_side(folder):
    t = defaultdict(float)
    for r in csv.DictReader(open(Path(folder) / 'side_by_side.tsv', encoding='utf-8'), delimiter='\t'):
        t[r['company']] += float(r['dollars'])
    return sorted(((c, round(v, 2)) for c, v in t.items()), key=lambda x: -x[1])


usd = lambda v: f'${v:,.2f}'.replace('.00', '')
STATES = {'CA': 'California', 'GA': 'Georgia', 'IL': 'Illinois', 'MA': 'Massachusetts', 'NY': 'New York', 'SC': 'South Carolina', 'UT': 'Utah', 'WA': 'Washington'}
ON_THE_LIST = {'Steve Padilla': 'Stephen C. Padilla', 'Michael O. Moore': 'Michael O. Moore'}    # the register's name, the task force's name


def tables(folder):
    """name -> (columns, rows), the tables of the page"""
    B = by_member(folder)
    M = members(folder)
    have = {ON_THE_LIST.get(r[0], r[0]) for r in B}
    everybody = [(st, x) for st, L in M.items() for x in L]
    if sum(TITLE.sub('', x) in have for _, x in everybody) != len(B):
        raise ValueError('a member with money is not on the list of the task force')
    side = defaultdict(float)
    for r in csv.DictReader(open(Path(folder) / 'side_by_side.tsv', encoding='utf-8'), delimiter='\t'):
        side[r['company'], r['state']] += float(r['dollars'])
    return {
        'the_81.tsv': (['state', 'lawmaker', 'money_from_anthropic_or_its_people'], [(st, x, 'yes' if TITLE.sub('', x) in have else 'left out' if TITLE.sub('', x) == LEFT_OUT else 'none found') for st, x in everybody]),
        'the_13.tsv': (['lawmaker', 'state', 'from_the_company', 'from_people_who_work_there', 'together'], [(m, STATES[st], usd(a), usd(b), usd(t)) for m, st, a, b, t in B]),
        'every_gift.tsv': (['day', 'lawmaker', 'state', 'dollars', 'from', 'report'], [(d, m, STATES[st], usd(v), k, rep.replace(' amend 0', '')) for m, st, d, v, k, _, rep in sorted(gifts(folder), key=lambda g: (g[2], g[0], g[3], g[4], g[6]))]),
        'alex_bores_by_report.tsv': (['report', 'from', 'to', 'gifts', 'dollars', 'went_back'], [(n, a, b, k, usd(g), usd(x)) for n, a, b, k, g, x in bores_by_report(folder)]),
        'the_seven_in_utah.tsv': (['day', 'dollars', 'report_in_utah', 'a_federal_report_prints_anthropic_on', 'that_report'], fiefia(folder) and [(d, usd(v), n, e, f) for d, v, n, e, f in fiefia(folder)]),
        'five_sponsors_in_three_states.tsv': (['company', 'California', 'Illinois', 'Washington', 'together'], [(c, *(usd(side[c, s]) for s in ('CA', 'IL', 'WA')), usd(v)) for c, v in side_by_side(folder)]),
    }


if __name__ == '__main__':
    F = sys.argv[1]
    M = members(F)
    print(sum(map(len, M.values())), 'lawmakers in', len(M), 'States')
    for f in ('ncsl_task_force_20240808.html', 'ncsl_task_force_20260103.html', 'ncsl_task_force.html'):
        s = sponsors(F, f)
        print(f, len(s), 'sponsors, Anthropic', 'Anthropic' in s, [c for c in ('Google', 'Amazon', 'Meta', 'OpenAI') if c in s])
    B = by_member(F)
    for r in B:
        print(r)
    print(len(B), 'members; without Bores', len(B) - 1, round(sum(r[4] for r in B[1:]), 2), '; the company', round(sum(r[2] for r in B), 2), 'to', sum(r[2] > 0 for r in B))
    print('Bores: people, given, back', bores(F), '| Fiefia', fiefia(F))
    print('six companies in three States:', side_by_side(F))
    print('Massachusetts: givers, committees, committees with all of them', massachusetts(F))
    print('Bores by report', bores_by_report(F))
    g = gifts(F)
    print('first and last day', min(x[2] for x in g), max(x[2] for x in g))
