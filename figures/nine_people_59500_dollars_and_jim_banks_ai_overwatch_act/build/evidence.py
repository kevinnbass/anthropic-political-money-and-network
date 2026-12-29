"""Read the six extracts and extract the Senate and newsletter passages."""
from pathlib import Path
from hashlib import sha256
from datetime import date, datetime
from html import unescape
import csv
import re
import sys

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parent
T = ROOT/'tables'
BILL = 'BILLS-119s4456is.htm'
DETAIL = 'bill_and_count.tsv'
dt = date.fromisoformat


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def table(prefix):
    path, = T.glob(prefix+'*.tsv')
    return rows(path)


def amount(group):
    return sum(int(g['dollars']) for g in group)


def at_company(g):
    return g['employer_as_printed_that_day'].lower().startswith('anthropic')


def extract(papers):
    # Editorial inputs come from the title, scope and counting rule.
    bill = (papers/BILL).read_text()
    def find(pattern):
        return re.search(pattern, bill, re.M)[1]
    fgs, brief = 'fgs_newsletter_20260213.html', 'transformer_20260213.html'
    def plain(name):
        raw = re.sub(r'<(script|style)\b.*?</\1>', ' ', (papers/name).read_text(), flags=re.S|re.I)
        return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', raw)).split())
    news, weekly = plain(fgs), plain(brief)
    printed = re.search(r'AI Policy Newsletter - (\w+ \d+, \d{4})', news)[1]
    plan = re.search(r'On (February \d+), Senators Elizabeth (Warren) \(D-MA\) and (Jim Banks) '
                     r'\(R-IN\) announced plans to introduce a Senate version of the AI Overwatch Act', news)
    announced = datetime.strptime(plan[1]+printed[-5:], '%B %d %Y').date()
    meeting = re.search(r'(Anthropic) (CEO) \w+ \w+ met with some Senate (Banking Committee) '
                        r'members (earlier this week) to advocate for export controls', weekly)
    require(datetime.strptime(printed, '%B %d, %Y').strftime('%b %d, %Y') in weekly,
            'newsletter dates')
    info = [
        ('plan_day', announced.isoformat(), fgs),
        ('senator', plan[2], fgs),
        ('newsletter_day', printed, fgs),
        ('company', meeting[1], brief),
        ('role', meeting[2], brief),
        ('committee', meeting[3], brief),
        ('meeting_time', meeting[4], brief),
        ('newsletter', re.search(r'(FGS Global) Inc',news)[1], fgs),
        ('briefing', re.search(r'(Transformer) Weekly',weekly)[1], brief),
        ('number', find(r'^ +(S\. \d+)$'), BILL),
        ('date', find(r'^ +([A-Z][a-z]+ \d+, \d{4})$'), BILL),
        ('sponsor', find(r'^ +(Mr\. \w+) \('), BILL),
        ('action', find(r'\) (introduced the following bill);'), BILL),
        ('title', find(r"or the ``(AI [A-Z]+ Act)''"), BILL),
        ('office', find(r'^ +(IN THE SENATE OF THE UNITED STATES)$'), BILL),
        ('name', 'Jim '+find(r'^ +Mr\. (\w+) \('), 'Page title'),
        ('pac_minimum', '500', 'Counting rule in README.md'),
        ('source', 'Federal Election Commission', 'Report addresses in the gift table'),
        ('record', 'Congressional Record', 'Senate amendment headers'),
    ]
    return 'field\tvalue\tsource\n'+''.join('\t'.join(r)+'\n' for r in info)


if __name__ == '__main__':
    data = extract(Path(sys.argv[1]))
    if '--write' in sys.argv:
        (T/DETAIL).write_text(data)
    require(data == (T/DETAIL).read_text(), 'quotation or count settings')
    print('bill: PASS')
