"""Counts the state bills on the most powerful AI by one written rule.
python3 -IB data/the_rule.py DATABASE   DATABASE is an SQLite file of state AI bills with their saved texts (tables bills, sessions, jurisdictions, versions, last_text, breadth).
It prints every bill that has one of the signs in the part that would become law, and compares them with tables/the_bills.tsv."""
import csv, re, sqlite3, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
FRONTIER = re.compile(r'\bfrontier[- ](?:large |foundation |generative |general[- ]purpose |ai |a\.i\. |artificial intelligence )*(?:models?|developers?|systems?|frameworks?|labs?|compan\w+|ai\b|artificial intelligence)|frontier (?:ai|artificial intelligence)', re.I)
LINE = re.compile(r'(?:greater|more|less|exceed\w*|excess|least|over)[^.;]{0,60}?(?:\b10\s?[\^º§ˆ*°.]{0,2}\s?2[3-7]\b|10 to the power of 2[3-7]|(?:twenty[- ]?(?:third|fourth|fifth|sixth|seventh)|2[3-7]th) power)|(?:comput\w+ cost|cost of comput\w+|training cost|cost of (?:the )?training|cost\w* of which|to train|trained|training)[^.;]{0,160}?(?:million dollars|\$\s?\d[\d,]{6,})|(?:million dollars|\$\s?\d[\d,]{6,}|million)[^.;]{0,120}?(?:comput\w+ cost|cost of comput\w+|to train|in training)', re.I)
HARM = re.compile(r'catastrophic (?:risks?|harms?)|critical (?:harms?|risks?|safety incidents?)\b', re.I)
SIGNS = ('frontier', '10', 'twenty', 'train', 'comput', 'catastrophic', 'critical ')
# a hit read by a person and found to be about something else
READ_AND_LEFT_OUT = {'ca-20252026-SB833': 'the name of a working group', 'ma-20252026-S3224': 'an amendment to another bill', 'ma-20212022-H142': 'a budget of a commission', 'ma-20212022-HD2664': 'a budget of a commission', 'ma-20252026-HD6293': 'a budget of an authority', 'nj-20262027-A5316': 'money for job training', 'nj-20262027-S4458': 'money for job training', 'or-2025-HB3613': 'risk factors of illness', 'ct-2025-SB2': 'money for job training', 'mn-20252026-HF3426': 'money for teachers', 'mn-20252026-SF3857': 'money for teachers', 'vt-20192020-S124': 'money for a fire service', 'ma-20232024-H83': 'a budget of a commission'}


def main():
    c = sqlite3.connect('file:%s?mode=ro' % sys.argv[1], uri=True)
    q = """select b.unit_id,v.text_file from bills b join sessions s using(session_key) join jurisdictions j on j.jur=s.jur join last_text l using(unit_id) join versions v on v.version_id=l.version_id
           left join breadth r on r.unit_id=b.unit_id where b.record_type='bill' and j.level='state' and coalesce(r.broad,'')<>'yes'"""
    got, read = {}, 0
    for u, f in c.execute(q):
        t = Path(f).read_text(encoding='utf-8', errors='replace')
        read += 1
        low = t.lower()
        if not any(x in low for x in ('frontier', 'catastrophic', 'critical harm', 'critical risk', 'critical safety', 'floating', 'computing power', 'compute cost', 'computational cost', 'cost of comput', 'training cost', 'cost of train', 'cloud compute', 'to train', 'in training')):
            continue
        t = re.sub(r'\s+', ' ', re.sub(r'(?<=\s)\d{1,2}(?=\s+[a-z])', '', t))
        m = re.search('do enact as follows', t) if u.startswith('ca-') else None
        t = t[m.end():] if m else t
        n = [len(p.findall(t)) for p in (FRONTIER, LINE, HARM)]
        if any(n):
            got[u] = n
    kept = {(u.split('-')[0], u.split('-')[-1]): n for u, n in got.items() if u not in READ_AND_LEFT_OUT}
    names = {'Arizona': 'az', 'California': 'ca', 'Colorado': 'co', 'Connecticut': 'ct', 'Illinois': 'il', 'Louisiana': 'la', 'Massachusetts': 'ma', 'Michigan': 'mi', 'Minnesota': 'mn', 'Missouri': 'mo', 'Nebraska': 'ne', 'New Jersey': 'nj', 'New York': 'ny', 'North Carolina': 'nc', 'Pennsylvania': 'pa', 'Rhode Island': 'ri', 'Tennessee': 'tn', 'Texas': 'tx', 'Utah': 'ut'}
    with open(O / 'tables' / 'the_bills.tsv', encoding='utf-8') as f:
        T = {(names[r['state']], r['bill'].replace(' ', '')): [int(r['frontier_model_or_developer_times']), int(r['line_of_computing_or_cost_times']), int(r['test_of_mass_harm_times'])] for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)}
    print(read, 'bills read,', len(got), 'with a sign,', len(kept), 'kept in', len({k[0] for k in kept}), 'states')
    print('more here:', {k: v for k, v in kept.items() if k not in T}, 'more in the table:', sorted(set(T) - set(kept)))
    print('the rule:', 'PASS' if set(T) == set(kept) else 'FAIL', '| the same number of times:', sum(T[k] == kept[k] for k in kept if k in T))


main()
