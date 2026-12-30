"""Reads the monthly unemployment rate (all civilian workers) out of the two printed tables of Economic Indicators and writes tables/unemployment_monthly.tsv. Months in both issues must agree."""
import re, subprocess
from pathlib import Path
R = Path(__file__).resolve().parent.parent
MON = {m: i+1 for i, m in enumerate('Jan Feb Mar Apr May June July Aug Sept Oct Nov Dec'.split())}
def issue(name):
    t = subprocess.run(['pdftotext', '-layout', '-f', '14', '-l', '14', str(R/'papers'/name), '-'], check=True, capture_output=True).stdout.decode('utf8', 'replace')
    assert 'Selected Unemployment Rates' in t and 'Bureau of Labor Statistics' in t
    out, y = {}, None
    for l in t.splitlines():
        m = re.match(r'\s*(?:(20\d\d):\s*)?(Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)\b[^\d]*(\d+\.\d)?', l)
        if not m: continue
        if m[1]: y = m[1]
        if y: out[f'{y}-{MON[m[2]]:02d}'] = m[3] or ''
    return out
a, b = issue('ECONI-2026-05.pdf'), issue('ECONI-2026-11.pdf')
assert all(a[k] == b[k] for k in a if k in b), 'the issues differ'
rows = {**{k: (v, 'May 2026', 'ECONI-2026-05.pdf') for k, v in a.items()}, **{k: (v, 'November 2026', 'ECONI-2026-11.pdf') for k, v in b.items()}}
with (R/'tables/unemployment_monthly.tsv').open('w', encoding='utf8') as f:
    f.write('month\tpercent\tissue\tplace\taddress\tsaved file\n')
    for k in sorted(rows):
        v, i, s = rows[k]; n = s[:-4]
        f.write(f'{k}\t{v}\tEconomic Indicators, {i}\tpage 12, Selected Unemployment Rates, All civilian workers\thttps://www.govinfo.gov/content/pkg/{n}/pdf/{s}\t{s}\n')
print(len(rows), 'months;', sum(k in b for k in a), 'in both issues, all equal')
