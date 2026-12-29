"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import hashlib, html, io, re, subprocess, sys, zipfile
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
import draw_card
F = []
def ok(x, w):
    if not x: F.append(w)
def rows(n):
    L = [l.split('\t') for l in (O / n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    ok(all(len(r) == len(L[0]) for r in L), n + ': a line with too few or too many cells')
    return [dict(zip(L[0], r)) for r in L[1:]]
fix = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'})
norm = lambda t: re.sub(r'[\W_]+', '', t.translate(fix)).lower()
S, B, L, Q = rows('sources.tsv'), rows('tables/the_four_bills.tsv'), rows('tables/left_out.tsv'), rows('tables/quotations.tsv')
AD = {s['source_id']: s['address'] for s in S}
T, LI, AL = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
TITLE = "Anthropic's own trade group fought the AI laws Anthropic wanted"
# the count, worked out from the words in the papers and not from the card
YES, NO = {'support', 'proponent'}, {'oppose', 'opposition', 'opponent', 'oppose unless amended'}
split = [r for r in B if r['anthropic_in_the_paper'].lower() in YES and r['technet_in_the_paper'].lower() in NO]
ok(len(B) == len(split) == 4 and len({r['state'] for r in B}) == 3, 'four bills in three states, yes against no')
ok(sum(r['what_became_of_it'].startswith('law since') for r in B) == 3, 'three are law')
for r in B:
    ok((r['card_anthropic'], r['card_technet']) == ('YES', 'NO'), 'the card: ' + r['bill'])
    ok((r['card_technet_under'] == 'unless changed') == ('unless' in r['technet_in_the_paper'].lower()), 'unless changed: ' + r['bill'])
    under = ' ' + r['card_technet_under'] if r['card_technet_under'] else ''
    ok(f"{r['card_place']}, {r['card_bill']}, {r['bill']}: Anthropic YES, TechNet NO{under}." in AL, 'the words under the picture: ' + r['bill'])
    line = next((l for l in T.split('\n') if l.startswith(f"| {r['state']}, {r['bill']} | {r['what_it_does']} |")), '')
    for c in ('anthropic_in_the_paper', 'anthropic_day', 'technet_in_the_paper', 'technet_day', 'what_became_of_it'):
        ok(r[c] in line, f"{r['bill']}: {c} is not on the page")
    for c in ('anthropic_source', 'technet_source', 'source_of_that'):
        for k in r[c].split(', '): ok('(' + AD[k] + ')' in line, f"{r['bill']}: no link to {k}")
for r in L:
    ok(all(r[c] in T for c in ('bill', 'anthropic', 'technet', 'why_it_is_not_among_the_four')), 'left out: ' + r['bill'])
for q in Q:
    ok('"' + q['words'] + '"' in T, q['id'] + ' is not on the page')
ok(T.startswith('# ' + TITLE + '\n') and f'![{AL.strip()}](CARD.png)' in T and ' '.join(draw_card.HEAD).translate(fix) == TITLE and TITLE in AL, 'the title')
ok(draw_card.FOOT in AL and draw_card.SOURCES in AL, 'the foot of the card')
for s in S:
    ok('(' + s['address'] + ')' in T, 'a source without a link: ' + s['source_id'])
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']), 'the hash of ' + s['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)', T + LI):
    ok(a in AD.values() if a.startswith('http') else (O / a).exists(), 'an address: ' + a)
for x in ('Every day of the membership', 'What Anthropic pays TechNet', 'Why TechNet stood against a bill', 'That Anthropic wanted both answers', 'That SB 53 got a flat no'):
    ok(x in LI, 'a limit: ' + x)
w = re.search(r'\bsecret|\bon purpose\b|\bbought\b|\bcoordinat|\bhypocri|\billegal|\blied?\b|\b(he|him|his|she|her|hers)\b', re.sub(r'\]\([^)]*\)', ']', T + LI + AL), re.I)
ok(not w, 'a word that must not stand: ' + (w[0] if w else ''))
words = ' '.join(draw_card.HEAD + tuple(x for c in draw_card.COLUMNS for x in c[:2]) + (draw_card.FOOT, draw_card.SOURCES) + tuple(' '.join((r['card_place'], r['card_bill'], r['bill'], r['card_anthropic'], r['card_technet'], r['card_technet_under'])) for r in B)).split()
print(len(words), 'words on the card'); ok(len(words) <= 80, 'more than 80 words on the card')
n = draw_card.difference(draw_card.draw()); print(n, 'pixels of the card differ'); ok(n == 0, 'the card')

if '--papers' in sys.argv:
    have = {hashlib.sha256(p.read_bytes()).hexdigest(): p for p in Path(sys.argv[sys.argv.index('--papers') + 1]).rglob('*') if p.is_file()}
    def read(p):
        b = p.read_bytes()
        if b[:4] == b'%PDF': return subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, check=True).stdout.decode('utf-8', 'replace')
        if b[:2] == b'PK': b = zipfile.ZipFile(io.BytesIO(b)).read('word/document.xml').replace(b'</w:p>', b'\n').replace(b'<w:br/>', b'\n')
        t = b.decode('utf-8', 'replace')
        return html.unescape(re.sub(r'<[^>]+>', '' if '<w:' in t[:3000] else ' ', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t))) if '<' in t[:3000] else t
    X = {}
    for s in S:
        p = have.get(s['sha256_of_the_saved_file']); ok(p, 'no copy of ' + s['source_id']); X[s['source_id']] = read(p) if p else ''
    for q in Q: ok(norm(q['words']) in norm(X[q['source_id']]), q['id'] + ' is not in its paper')
    def lists(t):
        """heading -> names below it, for the lists at the end of a California analysis"""
        d, h = {}, None
        for l in (re.sub(r'\s+', ' ', z).strip() for z in t.split('\n')):
            m = re.match(r'(?i)(support if amended|oppose unless amended|support|opposition|oppose)(:? ?\(verified ?([\d/]+)\))?:?$', l)
            if m: h = (m[1].lower(), m[3]); d[h] = []
            elif re.match(r'(?i)(arguments in|analysis prepared)', l): h = None
            elif h and l: d[h].append(l.lower())
        return d
    under = lambda s, h, day, who: any(x.startswith(who) for x in lists(X[s]).get((h, day), []))
    ok(under('S3', 'support', None, 'anthropic') and under('S3', 'oppose unless amended', None, 'technet') and not under('S3', 'support', None, 'technet'), 'SB 53, Assembly')
    ok(under('S4', 'opposition', '9/9/25', 'technet'), 'SB 53, Senate')
    ok(under('S12', 'support', '8/25/26', 'anthropic') and under('S12', 'opposition', '8/25/26', 'technet'), 'AB 1405')
    ok(under('S14', 'opposition', None, 'technet'), 'AB 1405 in 2025')
    ok(under('S18', 'oppose', None, 'technet') and under('S19', 'support', '8/30/26', 'anthropic') and not re.search('technet', X['S19'], re.I), 'SB 813')
    ok(under('S21', 'opposition', '8/28/24', 'technet'), 'SB 1047')
    def reg(bill, who): return [m[1] for m in re.finditer(r'(?m)^ *' + bill + r' .*\b' + who + r'.*? (support|oppose|neutral)\s*$', X['S5'])]
    ok(reg('LB1083', 'Anthropic') == ['support'] and reg('LB1083', 'TechNet') == ['oppose'], 'LB 1083')
    ok(all(reg('LB1083', z) == ['oppose'] for z in ('Google', 'Meta Platforms', 'Amazon')), 'LB 1083, the three others')
    ok(reg('LB1185', 'Anthropic') == reg('LB1185', 'TechNet') == ['support'], 'LB 1185')
    slip = lambda s, who, side, day: any(who in l and f'|{side}|' in l and day in l for l in X[s].split('\n'))
    for s, d in (('S7', '2026-05-13'), ('S8', '2026-05-26')): ok(slip(s, '|Anthropic|', 'Proponent', d) and slip(s, '|TechNet|', 'Opponent', d), 'SB 315, ' + d)
    ok(slip('S9', '|TechNet|', 'Opponent', '2026-05-20') and slip('S7', '|OpenAI|', 'Proponent', '2026-05-13'), 'SB 315, May 20, and OpenAI')
    for z in ('SB53\t.*2025-09-29.*Approved by the Governor', 'AB1405\t.*2026-09-09.*Approved by the Governor'): ok(re.search(z, X['S15']), 'signed: ' + z[:6])
    ok(re.search(r'Apr 17, 2026\s+Indefinitely postponed', X['S6']), 'Nebraska'); ok('104-0538' in X['S11'] and '7/06/2026' in X['S11'], 'Illinois, the law')
    ok('June 6, 2024' in X['S1'] and 'technet.org/membership/anthropic' in have[S[1]['sha256_of_the_saved_file']].read_text(encoding='utf-8', errors='replace'), 'the member')
    r = have[S[15]['sha256_of_the_saved_file']].read_text(encoding='utf-8'); g = lambda k: re.findall(rf'<{k}>(\d+)<', r)
    dues = [int(m) for m in re.findall(r'<Desc>(?:MEMBERSHIP|SUPPLEMENTAL) DUES</Desc>.*?<TotalRevenueColumnAmt>(\d+)<', r, re.S)]
    ok(len(dues) == 2 and f'${sum(dues):,}' in T and f"${int(g('CYTotalRevenueAmt')[0]):,}" in T, 'the dues'); print(sum(dues), 'dues')
    print(len(S), 'papers read,', len(Q), 'quotations and every position looked up')
print(len(B), 'bills,', len(L), 'left out,', len(Q), 'quotations,', len(S), 'sources')
for x in F: print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
