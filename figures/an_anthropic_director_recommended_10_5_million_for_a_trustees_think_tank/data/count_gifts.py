"""The gifts to RAND for which the donor's own pages name Luke Muehlhauser, out of the archive of the pages (month, words) and the donor's list (day).
python3 -IB data/count_gifts.py FOLDER     FOLDER holds the saved papers of sources.tsv"""
import csv
import re
import sys
from pathlib import Path

M = 'January February March April May June July August September October November December'.split()


def rand(folder):
    csv.field_size_limit(10 ** 8)
    days = {}
    for r in csv.DictReader(open(Path(folder) / 'funder_list_2026-12-23.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r['grantee'] == 'RAND Corporation':
            days.setdefault((r['dated'][:7], float(r['dollars'])), []).append(r['dated'])
    out = {}
    for r in csv.DictReader(open(Path(folder) / 'cg_grants_archive.csv', encoding='utf-8-sig')):
        if not r['Organization Name'].startswith('RAND'):
            continue
        m, y = r['Date'].split()
        d = float(r['Amount'].strip('$').replace(',', ''))
        text = re.sub(r'\s+', ' ', r['Details'])
        who = re.search(r'recommended by ([A-Z]\w+ [A-Z][\w-]+)', text)
        day = days.get((f'{y}-{M.index(m) + 1:02d}', d), ['not on the list'])[0]
        out[(int(y), M.index(m) + 1, d, r['Grant'].split(' \u2014 ')[-1].strip())] = (day, who[1] if who else 'not named', r['Focus Area'], 'yes' if 'Matheny' in text else 'no')
    return [(k[0], k[1], k[2], k[3], *v) for k, v in sorted(out.items())]


def awards(folder):
    """every award to RAND on the donor's list, in the order of its days, with the name on the donor's own page where we have one"""
    A = {(r[4], r[2]): (r[5], r[7]) for r in rand(folder)}
    out = []
    for r in csv.DictReader(open(Path(folder) / 'funder_list_2026-12-23.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r['grantee'] == 'RAND Corporation':
            who, disc = A.get((r['dated'], float(r['dollars'])), ('no page with a name', '-'))
            out.append((r['dated'], f"${float(r['dollars']):,.0f}", r['title'], 'no page with a name' if who == 'not named' else who if who in ('Luke Muehlhauser', 'no page with a name') else 'somebody else at the donor', disc if who != 'not named' else '-', r['areas']))
    return sorted(out)


def paid(folder):
    """what the tax returns of Good Ventures Foundation have for RAND as paid in the year"""
    out = []
    for f in ('gv_202441369349105564.xml', 'gv_202501349349105365.xml'):
        t = (Path(folder) / f).read_text(encoding='utf-8')
        a, b = (re.search(f'<TaxPeriod{x}Dt>([^<]+)', t)[1] for x in ('Begin', 'End'))
        for m in re.finditer(r'<GrantOrContributionPdDurYrGrp>(.*?)</GrantOrContributionPdDurYrGrp>', t, re.S):
            if 'THE RAND CORPORATION' in m[1]:
                out.append((a, b, f"${int(re.search(r'<Amt>([0-9]+)', m[1])[1]):,}", f[3:21]))
    return out


def tables(folder):
    R = [r for r in rand(folder) if r[5] == 'Luke Muehlhauser']
    # the first paper that we have with the seat is of April 17, 2023; the resignation is of May 28, 2024
    seat = lambda d: 'no paper for that day' if d < '2023-04-17' else 'on the board' if d < '2024-05-28' else 'after it'
    back = {'2023-04-06': 'a line of the same sum, paid by June 30, 2023', '2023-10-02': 'paid by June 30, 2023', '2024-04-05': 'a line of the same sum, paid by June 30, 2024', '2024-07-01': 'paid by June 30, 2024'}
    return {'the_gifts.tsv': (['day_on_the_donors_list', 'dollars', 'title', 'recommended_by', 'to_be_spent_at_mathenys_discretion', 'the_tax_return_says', 'muehlhauser_and_anthropic_on_the_lists_day'], [(r[4], f'${r[2]:,.0f}', r[3], r[5], r[7], back.get(r[4], '-'), seat(r[4])) for r in R]),
            'every_award_to_rand.tsv': (['day_on_the_donors_list', 'dollars', 'title', 'recommended_by', 'to_be_spent_at_mathenys_discretion', 'area'], awards(folder)),
            'paid_by_the_tax_returns.tsv': (['year_from', 'year_to', 'paid_to_rand', 'return'], paid(folder))}


if __name__ == '__main__':
    for r in rand(sys.argv[1]):
        print(r)
    T = tables(sys.argv[1])['the_gifts.tsv'][1]
    v = lambda t: int(t.strip('$').replace(',', ''))
    print(len(T), sum(v(t[1]) for t in T))
