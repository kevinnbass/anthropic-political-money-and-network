"""The July 2026 report of Banks for Senate against its new version of September, line by line, out of the FEC's raw files.
python3 -IB data/count_banks.py FOLDER     FOLDER holds 1994865.fec, 2011599.fec, 1994622.fec, 2011598.fec, 2025003.fec and the two saved lists of filings
A line is found again by its transaction number. No donor's name is printed: each of the seven people has a letter."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

CAMPAIGN, JOINT, NEXT = ('1994865', '2011599'), ('1994622', '2011598'), '2025003'
ID, KIND, LAST, FIRST, DAY, DOLLARS, EMPLOYER, JOB, MEMO = 2, 5, 7, 8, 19, 20, 23, 24, 42
LETTERS = {}
usd = lambda v: f'${v:,.0f}'
day = lambda d: f'{d[:4]}-{d[4:6]}-{d[6:]}'
core = lambda t: re.sub(r'\W+', ' ', t).strip().upper()


def lines(folder, number):
    """all lines of Schedule A of one report, by transaction number"""
    out = {}
    for raw in (Path(folder) / f'{number}.fec').read_bytes().decode('latin1').split('\n'):
        v = raw.rstrip('\r').split('\x1c')
        if v[0].startswith('SA') and len(v) > MEMO:
            if v[ID] in out:
                raise ValueError('a transaction number twice: ' + v[ID])
            out[v[ID]] = v
    return out


def pairs(folder, two):
    """the lines that named Anthropic in the first version, each with its line in the second"""
    a, b = (lines(folder, n) for n in two)
    hit = [k for k, v in a.items() if 'ANTHROPIC' in v[EMPLOYER].upper()]
    out = []
    for k in hit:
        x, y = a[k], b[k]
        who = (x[LAST], x[FIRST])
        out.append((x, y, who, [i for i, (p, q) in enumerate(zip(x, y)) if p != q]))
    out.sort(key=lambda r: (r[0][0], r[0][DAY], r[2], r[0][ID]))
    for r in out:
        LETTERS.setdefault(r[2], 'ABCDEFGHIJ'[len(LETTERS)])
    return out, sum('ANTHROPIC' in v[EMPLOYER].upper() for v in b.values())


def entries(folder, two):
    P, after = pairs(folder, two)
    if after or any(d != [EMPLOYER] for *_, d in P):
        raise ValueError('something else changed, or the name is still there')
    return [(day(x[DAY]), LETTERS[w], usd(float(x[DOLLARS])), x[JOB], x[EMPLOYER], y[EMPLOYER], 'behind the transfer of the joint fund' if x[MEMO] == 'X' else 'direct') for x, y, w, _ in P]


def others(folder):
    """the other lines of persons whose employer reads otherwise in the new version of the campaign's report"""
    a, b = (lines(folder, n) for n in CAMPAIGN)
    c = Counter()
    for k, v in a.items():
        if v[KIND] == 'IND' and k in b and core(v[EMPLOYER]) != core(b[k][EMPLOYER]) and 'ANTHROPIC' not in v[EMPLOYER].upper():
            c[v[EMPLOYER], b[k][EMPLOYER]] += 1
    return sorted(((x, y, str(n)) for (x, y), n in c.items()), key=lambda r: (r[1] != 'INFORMATION REQUESTED', r))


def still(folder):
    """how many lines name these employers, before and after"""
    a, b = (lines(folder, n) for n in CAMPAIGN)
    n = lambda d, w: str(sum(w in v[EMPLOYER].upper() for v in d.values()))
    return [(t, n(a, w), n(b, w)) for t, w in (('Anthropic', 'ANTHROPIC'), ('METR', 'METR'), ('Encode', 'ENCODE'), ('Blackstone', 'BLACKSTONE'), ('General Mills', 'GENERAL MILLS'), ('Lewis and Wilkins', 'LEWIS AND WILKINS'))]


def next_report(folder):
    """what the campaign's report for July to September 2026 has of the seven people, and of Anthropic's own PAC"""
    LETTERS.clear()
    seven = {w: LETTERS[w] for _, _, w, _ in pairs(folder, CAMPAIGN)[0]}
    out = []
    for v in lines(folder, NEXT).values():
        if (v[LAST], v[FIRST]) in seven and v[KIND] == 'IND':
            out.append((day(v[DAY]), 'person ' + seven[v[LAST], v[FIRST]], usd(float(v[DOLLARS])), v[JOB], v[EMPLOYER]))
        elif 'ANTHROPIC' in v[6].upper():
            out.append((day(v[DAY]), v[6], usd(float(v[DOLLARS])), '-', '-'))
        elif 'ANTHROPIC' in v[EMPLOYER].upper():
            raise ValueError('a person with Anthropic in the next report')
    return sorted(out)


def filings(folder):
    out = []
    for who, f in (('Banks for Senate', 'fec_filings_campaign_20261228.json'), ('Banks Victory Fund', 'fec_filings_joint_fund_20261228.json')):
        for x in json.loads((Path(folder) / f).read_text(encoding='utf-8'))['results']:
            what = x.get('document_description') or x['form_type']
            out.append((x['receipt_date'][:10], who, ('a letter of the FEC: ' + what[6:]) if what.startswith('RFAI: ') else what, str(x.get('file_number') or '-') if x['form_type'] != 'FRQ' else '-', 'a new version of ' + str(x['amendment_chain'][0]) if x.get('amendment_indicator') == 'A' and x['form_type'].startswith('F3') else ''))
    return sorted(out)


def tables(folder):
    LETTERS.clear()
    head = ['day', 'person', 'dollars', 'job', 'employer_in_july', 'employer_in_september', 'how_it_came']
    return {
        'the_13_entries.tsv': (head, entries(folder, CAMPAIGN)),
        'the_joint_fund.tsv': (head, entries(folder, JOINT)),
        'other_changed_employers.tsv': (['july', 'september', 'lines'], others(folder)),
        'names_before_and_after.tsv': (['employer', 'lines_in_july', 'lines_in_september'], still(folder)),
        'the_next_report.tsv': (['day', 'who', 'dollars', 'job', 'employer'], next_report(folder)),
        'the_filings.tsv': (['day', 'committee', 'what', 'number', 'version'], [r[:4] + (r[4] or 'first version',) if r[3] != '-' else r[:4] + ('-',) for r in filings(folder)]),
    }


if __name__ == '__main__':
    for n, (h, L) in tables(sys.argv[1]).items():
        print(n, h)
        for r in L:
            print('  ', r)
