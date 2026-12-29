"""Regenerate derived tables from the frozen entry. Default: compare only."""
import csv
from datetime import date
from io import StringIO
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / 'tables'


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def encode(rows):
    out = StringIO()
    w = csv.DictWriter(out, list(rows[0]), delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def derive():
    aides, companies, reports = [read(TABLES / (n + '.tsv')) for n in
        ('aides', 'companies', 'reports')]
    groups = {}
    for key, field in [('tech', 'tech'), ('seven', 'tech'), ('drug', 'drug')]:
        groups[key] = [c for c in companies if c['counted'] == 'yes' and c['industry'] == field
                       and (key != 'seven' or c['one_of_the_seven_ai'] == 'yes')]
    own = [a for a in aides if a['office'] in ('own office', 'leadership')]

    def totals(names):
        matches = [a for a in own if names.intersection(a['companies'].split(', '))]
        return dict(former_aides=len({a['lobbyist'] for a in matches}),
                    senators=len({a['senator'] for a in matches}))

    rows, summary = [], []
    for key, selection in groups.items():
        names = {c['company'] for c in selection}
        summary.append(dict(group=key, companies=len(names), **totals(names)))
        if key == 'seven':
            continue
        for c in selection:
            name = c['company']
            short = name.split(' (')[0]
            if len(short.split()) == 3 and short.endswith(' Enterprise'):
                short = ''.join(word[0] for word in short.split())
            rows.append(dict(industry=key, company=name, label=short,
                             seven=c['one_of_the_seven_ai'], **totals({name})))
    rows.sort(key=lambda r: (r['industry'] != 'tech', -r['former_aides'], r['company'].lower()))

    # The first position on each row also appears on that client's quarter report.
    # The earlier form in aides.tsv can be a different filing. Check both in count.py.
    by_url = {r['address']: r for r in reports}
    quotes = []
    for prefix in ('Legislative Director, Senator Schumer', 'Leg. Aide, Sen. Thune'):
        eligible = [a for a in own if a['industry'] == 'tech' and a['former_jobs_as_filed'].startswith(prefix)]
        a = max(eligible, key=lambda a: int(re.findall(r'\d{4}', a['former_jobs_as_filed'].split(';')[0])[-1]))
        r = by_url[a['report_for_july_to_september_2026']]
        quotes.append(dict(company=r['company'], firm=r['filed_by'], posted=r['posted'],
                           passage=a['former_jobs_as_filed'].split(';')[0], address=r['address']))

    roster, = [r for r in read(ROOT / 'sources.tsv') if r['file'].endswith('.xml')]
    roster_day = date.fromisoformat(re.search(r'\d{8}', roster['file'])[0])
    field, = [k for k in aides[0] if k.startswith('report_for_')]
    start, end, year = re.fullmatch('report_for_(.*)_to_(.*)_(.*)', field).groups()
    dates = [dict(start=start.title(), end=end.title(), year=year, senate=roster_day.isoformat())]
    return {'by_company.tsv': rows, 'comparison.tsv': summary, 'passages.tsv': quotes, 'dates.tsv': dates}


if __name__ == '__main__':
    for filename, values in derive().items():
        path = TABLES / filename
        data = encode(values).encode()
        if '--write' in sys.argv:
            path.write_bytes(data)
        elif path.read_bytes() != data:
            sys.exit('table differs: ' + filename)
        print(filename, len(values))
