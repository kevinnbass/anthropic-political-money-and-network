"""Holds the page against its tables and draws the card again.
python3 -IB build/count.py --check           the last line is "count: PASS"
python3 -IB build/count.py --papers FOLDER   looks up the lines and the quotations in copies of the papers, too (needs pdftotext)"""
import csv
import html
import re
import subprocess
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
from datetime import date
from PIL import Image

# Lock the received and derived evidence independently of the image and manifest.
EVIDENCE = {'sources.tsv': 'e7f1a23bf9df4329f02ccbe70409d299ed4b6c8d40d9faae137195e4f3000099',
 'tables/left_out.tsv': '92a04f107cc1f3c3f156d1f80020976334c1f50ba4f492cc9e17a53fa5f9a9d4',
 'tables/paper_checks.tsv': 'e622acf4656c8760f082654a582145bd64ad3bb80ca88f61ed91001135e7941c',
 'tables/previous_law.tsv': '3e849109bf09cf4ae555262a6d9613fec3a715b6eaf966fce8235b0291164e46',
 'tables/quotations.tsv': '87b9a8f909ddf43c394b27a12945816cc366e6cdd229779679aa686257b63492',
 'tables/report_lines.tsv': '211aeb9deb79dee7163860d51f4c4f9aa88a01489cf95016163f1656f9ef5121',
 'tables/revenue.tsv': 'a037f05460a5db967382fba32b744fb73b610db2a534f819b0a129a170914218',
 'tables/scope.tsv': '51b0af1ee69c7d40983053ea18da83cebc63962c5535d6e944c7c42391e597a0',
 'tables/states.tsv': 'e95cc377f9a67e937e8141a0c16edc4e40acdfbb83af530bdf2f1221613fd854',
 'tables/the_bills.tsv': 'bb76f8b3a5c3e7e3e6df688c967121a99895f75e531ecc905ef865cc80d3b141',
 'tables/the_four_laws.tsv': '75a45c05fd7d467118bf89138edd3d1a4ccae2f42f26d06abc5e2af45d1ea7d1',
 'tables/who_stood_where.tsv': 'd8e88c1d0e92516c04e2bb4cd923cfac7dafd72acea73095e61eda52d934e2ad'}

bad = []


def ok(x, what):
    if not x:
        bad.append(what)


def rows(n):
    with open(O / n, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def flat(t):
    """one space, straight quotation marks, no line numbers"""
    t = t.translate({0x201c: '"', 0x201d: '"', 0x2018: "'", 0x2019: "'"})
    return re.sub(r'\s+', ' ', t)


for path, expected in EVIDENCE.items():
    f = O / path
    ok(f.is_file() and sha256(f.read_bytes()).hexdigest() == expected, 'changed evidence: ' + path)
if bad:
    for fault in bad:
        print('FAULT', fault)
    print('count: FAIL')
    sys.exit(1)

import draw_card as art
Y, LI, AL = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
L, B, X, Q, S, V = (rows(n) for n in ('tables/the_four_laws.tsv', 'tables/the_bills.tsv', 'tables/left_out.tsv', 'tables/quotations.tsv', 'sources.tsv', 'tables/who_stood_where.tsv'))
AD = {s['source_id']: s['address'] for s in S}

# the four laws
ok([r['state'] for r in L] == ['California', 'New York', 'Illinois', 'Connecticut'], 'the four states')
ok([r['anthropic_says_it_helped_pass'] for r in L] == ['yes'] * 3 + ['no paper found'], 'the three and the fourth')
for r in L:
    w = r['the_line_in_the_laws_own_words']
    ok(r['revenue_line_dollars'] == '500000000' and ('five hundred million dollars' in w or '$500,000,000' in w) and 'annual gross revenues in excess of' in flat(w), 'the line of ' + r['state'])
    ok(re.search(r'10\^26|ten to the twenty-sixth', r['second_line_computing_power']), 'the second line of ' + r['state'])
    ok(w in Y and '(' + r['address'] + ')' in Y and AD[r['source_id']] == r['address'], 'the law on the page: ' + r['state'])
# the bills
C, G = Counter(b['state'] for b in B), [b for b in B if b['what_became_of_it'] == 'Became law']
ok(len({(b['state'], b['bill'], b['address']) for b in B}) == len(B), 'a bill stands twice')
ok(f'## {len(B)} bills in {len(C)} states' in Y and f'[the {len(B)} bills](tables/the_bills.tsv)' in Y, 'the count of the bills')
ok({b['state'] for b in G} == {r['state'] for r in L} and len(G) == 5 and Counter(b['state'] for b in G)['New York'] == 2, 'the signed bills are those of the four states')
ok('Five were signed, one was vetoed.' in Y and sum(b['what_became_of_it'] == 'Vetoed' for b in B) == 1, 'signed and vetoed')
for b in B:
    n = [int(b[k]) for k in ('frontier_model_or_developer_times', 'line_of_computing_or_cost_times', 'test_of_mass_harm_times')]
    ok(sum(n) > 0 and b['address'].split(':')[0] in ('http', 'https', 'ftp'), 'a bill without a sign or a paper: ' + b['state'] + ' ' + b['bill'])
for s, n in C.items():
    ok(f"| {s} | {n} | {sum(b['state'] == s for b in G) or ''} |" in Y, 'the table by state: ' + s)
i, j = (sum(b['on_the_ledgers_list_of_56'] == k for b in B) for k in ('yes', 'no'))
ok(i + sum(x['on_the_ledgers_list_of_56'] == 'yes' for x in X) == 56 and f'{i} of them pass the rule. {j} others pass it, too' in Y, 'against the list of 56')
ok(sum('202720280' in b['address'] for b in B) == 7 and 'seven of those were introduced in California on December 7, 2026' in Y, 'the new bills of California')
# quotations, sources, who stood where
for z in Q:
    ok(z['words'] in Y, 'a quotation is not on the page: ' + z['id'])
for s in S:
    ok('(' + s['address'] + ')' in Y or s['source_id'] == 'S14' and s['address'] in Y, 'a source without a link: ' + s['source_id'])
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']), 'the hash of ' + s['source_id'])
for v in V:
    ok(f"| {v['who']} | {v['what_it_is']} | {v['law']} | {v['side']} | [{v['day']}]({v['address']}) |" in Y, 'who stood where: ' + v['who'] + ', ' + v['law'])
# Independent inventory of the displayed records, their sources, and the limits
def evidence(name):
    return rows('tables/' + name + '.tsv')

proof = evidence('report_lines')
financial, = evidence('revenue')
first, = evidence('previous_law')
scope, = evidence('scope')
papers = {r['id']: r for r in evidence('paper_checks')}
ok(len(B) == 55 and len(C) == 19 and len({(b['state'], b['bill']) for b in B}) == len(B), '55 distinct bills in 19 states')
ok(Counter(b['what_became_of_it'] for b in B) == {
    'Became law': 5, 'Vetoed': 1, 'Did not pass': 15, 'Replaced by another bill': 3,
    'In committee': 18, 'Introduced': 13}, 'outcomes')
ok({(b['state'], b['bill'], b['day_signed_or_vetoed']) for b in B if b['what_became_of_it']=='Vetoed'}
   == {('California','SB 1047','2024-09-29')}, 'California veto')
for law in L:
    state = law['state']
    signed = sorted((b['day_signed_or_vetoed'], b['bill']) for b in G if b['state']==state)
    ok([d for d, label in signed] == law['signed'].split(' and '), 'signing dates: ' + state)
    ok([label for d,label in signed] == law['bill'].replace('-B','').split(', replaced by '), 'signed numbers: ' + state)
    ok(art.excerpt(law) in law['the_line_in_the_laws_own_words'], 'excerpt: ' + state)
    ok((state in Q[0]['words']) == (law['anthropic_says_it_helped_pass']=='yes'), 'claim: ' + state)
    ok((state in Q[3]['words']) == (state in Q[0]['words']), 'same states: ' + state)
    sid=law['source_id']
    if sid in papers:
        ok(law['the_line_in_the_laws_own_words'] in papers[sid]['checked_text'], 'statutory text: ' + sid)
ok(len(papers)==15 and all(papers[k]['sha256']==s['sha256_of_the_saved_file']
   for s in S if (k:=s['source_id']) in papers), 'paper register')
ok(first['text'] in papers['S4']['checked_text'] and first['compute_dollars']=='100000000' and
   first['inspected_sha256']==papers['S4']['sha256'] and 'is REPEALED' in papers['S3']['checked_text'], 'first New York law')
ok(financial['text']=='$4.6 billion in 2025' and financial['dollars']=='4600000000' and
   financial['text'] in papers['S12']['checked_text'] and financial['address']==AD['S12'] and
   financial['year']=='2025' and financial['company']=='Anthropic', 'revenue comparison')
ok(scope['through']=='Dec. 27, 2026' and scope['missing_texts']=='232' and scope['first_year']=='2024', 'scope')
ok(len(proof)==4 and [p['page'] for p in proof]==['8','9','9','9'], 'report pages')
ok(flat(' '.join(p['words'] for p in proof)) == Q[0]['words'] and Q[0]['words'] in papers['S1']['checked_text'], 'report crop transcript')
ok([p['words'] for p in proof if p['marked']=='yes']==[V[0]['words']], 'report highlight')
for p in proof:
    path=O/'data'/p['file']
    ok(sha256(path.read_bytes()).hexdigest()==p['sha256'] and
       Image.open(path).size==(int(p['width']),int(p['height'])), 'crop: '+p['file'])
support={'California':'for','New York':'for','Illinois':'for'}
conditional='against, unless amended'
ok(art.positions()=={'Anthropic':support, 'OpenAI':support, 'TechNet':{'California':conditional,'Illinois':'against'},
    'CCIA':{'California':conditional,'Illinois':'against','Connecticut':'against'},
    'NetChoice':{'Illinois':'against','Connecticut':'against'},'Chamber of Progress':{'Connecticut':'against','Illinois':'against'}}, 'positions')
ok(flat(V[2]['words'])==Q[3]['words'], 'OpenAI quotation')
head = ' '.join(art.HEAD)
ok(Y.startswith('# ' + head + '\n') and AL.startswith(head) and '(ALT.txt)' in Y, 'the title and the description')
ok(len(AL)<1000 and Q[0]['words'] in flat(AL) and art.ALSO in AL and '232' in AL, 'accessible account')
for state in C:
    ok(state in Y.split('<details>')[1].split('</details>')[0], 'state in description: ' + state)
for x in ("\"Helped pass\" is Anthropic's own account.", "**Anthropic wasn't alone.**", "**Authorship remains unproved.**",
          'Anthropic\'s sentence doesn\'t say whether the company was for or against it.', "**Connecticut's law does less.**",
          '**No fifth state in this count.**'):
    ok(x in Y, 'a sentence of fairness: ' + x)
for x in ('That Anthropic wrote a law.', 'That Anthropic had no part in Connecticut.', "That the revenue line was Anthropic's idea.", 'Every bill.'):
    ok('**' + x + '**' in LI, 'a limit: ' + x)
for path in EVIDENCE:
    ok('(' + path + ')' in Y, 'table link: ' + path)
try:
    page = art.Page().compose()
    labels = [label for panel, size, label in page.labels]
    own = re.sub(r'\]\([^)]*\)', ']', Y + AL + ' '.join(labels))
    ok(not re.search(r'\bbought\b|\bwrote the law|\bcoordinat|\billegal|\bcaptur|\bonly Anthropic\b', own, re.I), 'language')
    ok(Counter(page.plotted)==Counter((b['state'],b['bill'],b['what_became_of_it']) for b in B), 'one mark per bill')
    for b in B:
        label=b['bill'].replace(' ','')
        day=b['day_signed_or_vetoed']
        ok(labels.count(label)==1+bool(day), 'label: '+label)
        if day:
            ok(date.fromisoformat(day).strftime('%m/%d/%Y') in labels, 'governor action: '+day)
    ok(all(x in labels for x in ['5 signed','1 vetoed','49 others','$500 million','$4.6 billion',art.ALSO]),
       'legend, dollar labels, or company statement')
    ok(Counter(s for n,t,s in page.labels if n==4 and s in ('+','−','*'))=={'+':6,'−':9,'*':2}, 'matrix marks')
    ok(art.SHARED=='$500 million' and '$500 million a year in revenue' in Y, 'common line')
    ok(page.image.size==(3000,3750), 'shape')
    minimum=min(t for _,t,s in page.labels)
    words=sum(any(c.isalnum() for c in w) for s in labels for w in s.split())
    ok(minimum>=48 and 200<=words<=350, 'label sizes or word count')
    page.check()
    print(f'{len(B)} bills, {len(C)} states, {len(G)} signed, 1 veto, 49 others')
    print(f'{words} words and numbers, minimum type {minimum} px, all three images match pixel for pixel')
except (ValueError, OSError) as ex:
    bad.append('the card: ' + str(ex))

# A manifest records the delivered copy, independently of the checks above.
if '--check' in sys.argv:
    known={}
    for line in (O/'MANIFEST.sha256').read_text().splitlines():
        h, f = line.split('  ',1)
        known[f.removeprefix('./')]=h
    actual={p.relative_to(O).as_posix():sha256(p.read_bytes()).hexdigest()
            for p in O.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256' and '__pycache__' not in p.parts}
    for name in sorted(known.keys()|actual.keys()):
        ok(known.get(name)==actual.get(name), 'manifest: ' + name)
# the papers themselves
if '--papers' in sys.argv:
    have = {sha256(p.read_bytes()).hexdigest(): p for p in Path(sys.argv[sys.argv.index('--papers') + 1]).iterdir() if p.is_file()}

    def text(sid):
        p = have.get(next(s['sha256_of_the_saved_file'] for s in S if s['source_id'] == sid))
        if p is None:
            print('NOT COMPARED, no copy in the folder:', sid)
            return None
        if p.read_bytes()[:4] == b'%PDF':
            t = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout
        else:
            t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style).*?</\1>', ' ', p.read_text(encoding='utf-8', errors='replace'))))
        t = re.sub(r'\n\s*\d+   ?Our assessment\s*\n', '\n', t)          # the foot of a page
        return flat(re.sub(r'(\w)-\n\s*(?:\d+\s+)?', r'\1', re.sub(r'(?m)^ {0,2}\d{1,2} {2,}', '', t)))
    squeeze = lambda t: re.sub(r'\W+', '', t).lower()
    for r in L:
        t = text(r['source_id'])
        ok(t is None or squeeze(r['the_line_in_the_laws_own_words']) in squeeze(re.sub(r'\w+ Enrolled.{0,60}?\b[ab]\b', ' ', t)), 'the words of the law: ' + r['state'])
    for z in Q:
        t = text(z['source_id'])
        ok(t is None or squeeze(z['words']) in squeeze(t), 'the words of ' + z['who'])
    ok('fivehundredmillion' not in squeeze(text('S4')) and 'onehundredmilliondollars' in squeeze(text('S4')), "New York's first law")
    ok('floating' not in text('S11') and '1,000,000 monthly users' in text('S11'), "Washington's law")
    for sid in ('S1', 'S8'):
        ok('Connecticut' not in text(sid) and 'Illinois' in text(sid), 'Connecticut in ' + sid)
    ok('$4.6 billion in 2025' in text('S12'), 'the revenue')
    print('the papers read')
for x in bad:
    print('FAULT', x)
print('count:', 'FAIL' if bad else 'PASS')
sys.exit(1 if bad else 0)
