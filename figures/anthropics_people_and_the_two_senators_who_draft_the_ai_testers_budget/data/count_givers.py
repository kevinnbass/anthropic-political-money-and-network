"""Counts who gave to the six committees of Jerry Moran and Chris Van Hollen, by the employer that the reports print.
python3 -I data/count_givers.py FOLDER     the folder has the raw reports as NUMBER.fec
Money that comes through one of the two joint funds is counted once, at the fund; the campaign names the same gift again, up to seven days later.
Money through other joint funds is counted at the campaign."""
import collections, datetime, re, sys
from pathlib import Path
MORAN = {'C00458315': 'Moran for Kansas', 'C00455717': 'Free State PAC', 'C00616268': 'Moran Victory Committee'}
HOLLEN = {'C00573758': 'Van Hollen for Senate', 'C00416743': 'Victory Now PAC', 'C00487207': 'Van Hollen Victory Fund'}
FUNDS = ('C00616268', 'C00487207')
NAMED = {'Anthropic': r'ANTHROP|ANTROP|ANTRHO', 'Southwest Airlines': r'^SOUTHWEST( AIRLINES( CO)?)?$', 'OpenAI': r'OPEN ?AI', 'Google': r'GOOGLE|ALPHABET|DEEPMIND', 'Microsoft': r'MICROSOFT', 'Meta': r'^META\b|FACEBOOK', 'Amazon': r'^AMAZON|\bAWS\b', 'Apple': r'^APPLE( INC\.?| COMPUTER)?$', 'Nvidia': r'NVIDIA', 'Oracle': r'ORACLE', 'AMD': r'^AMD\b|ADVANCED MICRO'}
NOBODY = re.compile(r'^(|N ?A|NONE|SELF|SELF ?EMPLOYED|RETIRED|NOT EMPLOYED|UNEMPLOYED|HOMEMAKER|INFORMATION REQUESTED.*|REQUESTED|BEST EFFORTS.*|COMMUNITY VOLUNTEER|VOLUNTEER|STUDENT|INDIAN TRIBE|NOT APPLICABLE|DISABLED)$')

ONE = {'SOUTHWEST AIRLINES': r'^SOUTHWEST( AIRLINES)?$', 'JOHNS HOPKINS': r'^JOHNS? HOPKINS|\bJHU\b', 'NOVACOAST': r'^NOVACOAST'}


def read(folder):
    out = []
    for p in sorted(Path(folder).glob('*.fec')):
        lines = [[c.strip('"') for c in x.split('\x1c')] + [''] * 50 for x in p.read_text(encoding='utf-8', errors='replace').split('\n') if x]
        who = lines[1][1]
        if who not in MORAN and who not in HOLLEN:
            continue
        for r in lines:
            if r[0].startswith('SA') and r[5] == 'IND' and r[19] >= '20250101':
                out.append(dict(who=who, report=p.stem, line=r[0], id=r[2], last=r[7].upper(), first=r[8].upper(), state=r[15], day=r[19], usd=float(r[20] or 0), employer=r[23].strip(), memo=r[42]))
    date = lambda x: datetime.datetime.strptime(x['day'], '%Y%m%d')
    own = collections.defaultdict(list)
    for x in out:
        if x['who'] in FUNDS and x['line'] == 'SA11AI':
            own[x['who'] in MORAN, x['last'], x['first'][:3]].append(date(x))
    again = lambda x: any(0 <= (date(x) - d).days <= 7 for d in own[x['who'] in MORAN, x['last'], x['first'][:3]])
    return [x for x in out if (x['line'].startswith('SA11') and x['memo'] != 'X') or (x['line'] == 'SA12' and x['memo'] == 'X' and not again(x))]


def person(x):
    return x['last'], x['first'].split(' ')[0][:4], x['state']


def company(rows, pattern):
    g = [x for x in rows if re.search(pattern, x['employer'].upper())]
    m, h = (sum(x['usd'] for x in g if x['who'] in S) for S in (MORAN, HOLLEN))
    return len({person(x)[:2] for x in g}), m, h


def top(rows, n=8):
    """the employers with the most money, spellings of one name put together by its first two words, and by ONE"""
    money, people, show = collections.Counter(), collections.defaultdict(set), collections.defaultdict(collections.Counter)
    for x in rows:
        e = re.sub(r' +', ' ', re.sub(r'[^A-Z ]', ' ', x['employer'].upper())).strip()
        if NOBODY.match(e):
            continue
        k = re.sub(r'[^A-Z0-9& ]', ' ', x['employer'].upper())
        k = re.sub(r'\b(INC|INCORPORATED|LLC|LLP|LP|PBC|CO|CORP|CORPORATION|COMPANY|THE|LTD|PC|PA|GROUP|USA|US)\b', ' ', k).split()
        k = ' '.join(k[:2])
        for one, q in ONE.items():
            if re.search(q, k):
                k = one
        if not k:
            continue
        money[k] += x['usd']
        people[k].add(person(x)[:2])
        show[k][x['employer']] += 1
    return [(k.title() if k in ONE else show[k].most_common(1)[0][0], len(people[k]), round(v)) for k, v in money.most_common(n)]


def names_before(rows, day):
    """how many names stand in Van Hollen's reports before that day, and how many of them print Anthropic"""
    g = [x for x in rows if x['who'] in HOLLEN and x['day'] < day]
    return len({(x['last'], x['first'].split(' ')[0], x['state']) for x in g}), sum(bool(re.search(NAMED['Anthropic'], x['employer'].upper())) for x in g)


if __name__ == '__main__':
    R = read(sys.argv[1])
    print(len(R), 'lines')
    for n, p in NAMED.items():
        print(n, *company(R, p))
    for t in top(R):
        print(*t)
    print(names_before(R, '20260824'))
