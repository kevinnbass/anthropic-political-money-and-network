"""Makes the tables out of the papers: the PAC's eight filings and our extract, without names, of the FEC's file of gifts.
python3 -IB build/make_tables.py PAPERS OUT_FOLDER"""
import sys
from collections import defaultdict
from pathlib import Path
FILINGS = ['2001310', '2002593', '2007365', '2009037', '2012822', '2030438', '2035446', '2053331']
WHAT = {'2001310': 'registration', '2002593': 'letter asking to report every month', '2007365': 'report for July 2026', '2009037': 'registration, changed: the new name', '2012822': 'report for August 2026', '2030438': 'report for September 2026', '2035446': 'report for October 1 to 14, 2026', '2053331': 'report for October 15 to November 23, 2026'}
PAC = 'C00957266'
iso = lambda s: f'{s[:4]}-{s[4:6]}-{s[6:]}'
two = lambda v: f'{v:.2f}'


def filing(P, n):
    return [l.split('\x1c') for l in (P / f'{n}.fec').read_text(encoding='latin-1').split('\n') if l.strip()]


def rows(p):
    L = [l.split('\t') for l in p.read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(L[0], r)) for r in L[1:]]


def kind(c):
    if c['designation'] == 'J':
        return 'joint fund'
    if c['type'] == 'O':
        return 'super PAC'
    if c['type'] in 'HSP':
        return 'candidate'
    return 'party' if c['type'] == 'Y' else 'other PAC'


def tables(P):
    P = Path(P)
    T = {}
    gifts, filed, paid = [], [], []
    for n in FILINGS:
        F = filing(P, n)
        a = F[1]
        name = a[3] if a[0] in ('F1N', 'F1A') else a[2]
        total = got = 0.0
        if a[0] == 'F3XN':
            day, total, spent = iso(a[21]), float(a[23]), float(a[25])
        else:
            day, spent = iso(a[13 if a[0] == 'F99' else 14]), 0.0
        filed.append([n, day, a[0], name, WHAT[n], two(total), two(spent)])
        out = 0.0
        for r in F[2:]:
            if r[0] == 'SA11AI':
                gifts.append([iso(r[19]), two(float(r[20])), r[23], r[24], 'yes' if 'ANTHROPIC' in r[23] else 'no', n])
                got += float(r[20])
            elif r[0] in ('SB21B', 'SB23'):
                paid.append([iso(r[19]), r[6].strip(), two(float(r[20])), r[22].strip() if r[0] == 'SB21B' else 'gift to a political committee', n])
                out += float(r[20])
        if a[0] == 'F3XN' and (abs(got - total) > .001 or abs(out - spent) > .001):
            raise ValueError(f'{n}: the lines are not the total of the report')
    gifts.sort(key=lambda r: (r[0], r[4] != 'yes', r[2], r[3]))
    paid.sort(key=lambda r: (r[0], r[1], r[2]))
    T['its_filings.tsv'] = (['number', 'day_printed', 'form', 'name_of_the_pac', 'what', 'money_in', 'money_out'], filed)
    T['the_19_gifts.tsv'] = (['day', 'dollars', 'employer_as_printed', 'job_as_printed', 'prints_anthropic', 'report'], gifts)
    T['what_it_paid.tsv'] = (['day', 'to', 'dollars', 'purpose_as_printed', 'report'], paid)
    C = {c['committee_id']: c for c in rows(P / 'committees_extract.tsv')}
    X = rows(P / 'the_12_elsewhere_extract.tsv')
    inside = [r for r in X if r['how_counted'] == 'counted' or r['how_counted'].startswith('paid back') and 'prints no' not in r['how_counted']]
    if sum(float(r['dollars']) for r in X if r['how_counted'] == 'this PAC') != sum(float(g[1]) for g in gifts if g[4] == 'yes'):
        raise ValueError('the gifts to this PAC differ between the file and the reports')
    g, b, who = defaultdict(float), defaultdict(float), defaultdict(set)
    year = defaultdict(lambda: [0, 0.0, 0.0])
    for r in inside:
        v, c, y = float(r['dollars']), r['committee_id'], year[r['day'][:4]]
        if r['how_counted'] == 'counted':
            g[c] += v
            who[c].add(r['giver'])
            y[0] += 1
            y[1] += v
        else:
            b[c] -= v
            y[2] -= v
    R = [[C[c]['committee'], c, kind(C[c]), str(len(who[c])), two(g[c]), two(b[c]), two(g[c] - b[c])] for c in g]
    R.sort(key=lambda r: (-float(r[6]), r[0]))
    T['the_12_elsewhere_by_committee.tsv'] = (['committee', 'committee_id', 'kind', 'how_many_of_the_12', 'given', 'paid_back', 'net'], R)
    K = defaultdict(lambda: [0, 0.0])
    for r in R:
        K[r[2]][0] += 1
        K[r[2]][1] += float(r[6])
    T['the_12_elsewhere_by_kind.tsv'] = (['kind', 'committees', 'net'], [[k, str(n), two(v)] for k, (n, v) in sorted(K.items(), key=lambda z: -z[1][1])])
    T['the_12_elsewhere_by_year.tsv'] = (['year', 'lines_of_gifts', 'given', 'paid_back', 'net'], [[y, str(n), two(a), two(z), two(a - z)] for y, (n, a, z) in sorted(year.items())])
    who_gave = defaultdict(float)
    for r in inside:
        who_gave[r['giver']] += float(r['dollars'])
    if len(who_gave) != 12:
        raise ValueError('not 12 people')
    T['the_12_elsewhere_by_person.tsv'] = (['net_of_each_of_the_12_largest_first'], [[two(v)] for v in sorted(who_gave.values(), reverse=True)])
    T['the_12_elsewhere_lines.tsv'] = (['day', 'dollars', 'committee_id', 'committee', 'employer_as_printed', 'type', 'how_counted', 'report', 'fec_line'], [[r['day'], r['dollars'], r['committee_id'], C[r['committee_id']]['committee'], r['employer_as_printed'] or '-', r['type'], r['how_counted'], r['report'], r['fec_line']] for r in X])
    return T


if __name__ == '__main__':
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for n, (H, R) in tables(sys.argv[1]).items():
        (out / n).write_text('\n'.join('\t'.join(r) for r in [H] + R) + '\n', encoding='utf-8')
        print(n, len(R))
