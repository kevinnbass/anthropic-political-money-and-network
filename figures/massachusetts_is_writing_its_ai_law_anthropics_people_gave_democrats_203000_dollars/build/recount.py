"""Optional offline check against the state ZIP. No identifying fields leave memory."""
import csv
import io
import re
from collections import Counter
from datetime import date
from decimal import Decimal
from zipfile import ZipFile

PATTERNS = {
    'anthropic': r'(^|[^a-z])anthropic', 'openai': r'open ?ai',
    'google': r'google|deepmind', 'microsoft': r'microsoft',
    'amazon': r'amazon', 'meta': r'^meta($| platforms)|facebook'
}


def recount(archive, gifts, early, six):
    def rows(name):
        with z.open(name + '.txt') as raw:
            yield from csv.DictReader(io.TextIOWrapper(raw, encoding='cp1252', errors='replace'),
                                      delimiter='\t')

    def check(condition, message):
        if not condition:
            raise ValueError(message)

    after, before = [], []
    other = Counter()
    totals = Counter()
    participants = {r['negotiator'].split()[-1]: r for r in six}
    first = date(2026, 7, 31)
    with ZipFile(archive) as z:
        reports = {r['Report_ID']: r for r in rows('reports')}
        for item in rows('report-items'):
            report = reports.get(item['Report_ID'])
            if report is None:
                continue
            try:
                m, d, y = map(int, item['Date'].split('/'))
                day = date(y, m, d)
            except ValueError:
                continue
            if day.year != first.year:
                continue
            name = report['OCPF_Full_Name']
            office = report['OCPF_Office']
            employer = item['Employer'].strip().lower()
            if re.search(PATTERNS['anthropic'], employer + ' ' + item['Occupation'].lower()):
                check(day <= date(2026, 12, 28), 'Later archive')
                identity = (item['Name'] + '|' + item['First_Name']).lower()
                record = (day.isoformat(), name, office, Decimal(item['Amount']),
                          item['Record_Type_ID'], identity, item['Employer'],
                          report['Filing_Date'], item['Report_ID'])
                (after if day >= first else before).append(record)
            if item['Record_Type_ID'] != '201' or office not in ('House', 'Senate'):
                continue
            for surname, member in participants.items():
                if surname not in name or member['chamber'] != office or member['negotiator'].split()[0] not in name:
                    continue
                amount = Decimal(item['Amount'])
                if day >= first:
                    totals[surname] += amount
                for company, pattern in PATTERNS.items():
                    if re.search(pattern, employer):
                        if day >= first:
                            totals[surname, company] += amount
                        else:
                            check('google' in employer, 'Earlier employer')
                            other[surname, company, day] += amount
    for records, expected, prefix in [(after, gifts, 'M'), (before, early, 'E')]:
        codes = {}
        actual = []
        for day, name, office, amount, kind, person, employer, filed, number in sorted(records):
            code = codes.setdefault(person, f'{prefix}{len(codes)+1:02}')
            row = (day, code, employer, name, office, f'{amount:.2f}')
            if prefix == 'M':
                check(kind == '201', 'Unexpected receipt type')
                row += (number, filed)
            actual.append(row)
        check(actual == [tuple(row.values()) for row in expected], 'Gift rows differ in ' + prefix)
    for surname, member in participants.items():
        check(totals[surname] == Decimal(member['all_people_since_july_31']), 'All people')
        for company in PATTERNS:
            check(totals[surname, company] == Decimal(member[f'people_at_{company}_since_july_31']),
                  'Company comparison')
    check(other == {('Finegold', 'google', date(2026, 1, 2)): Decimal(500)}, 'Earlier comparison')
