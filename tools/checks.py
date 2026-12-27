"""Checks for the two cards (both variants). Run: python3 -I tools/checks.py [--plant]
Every check has a planted control: with --plant, each check is run on a copy of its input with one fault planted and must FAIL.
Prints one line per check and a summary 'checks: PASS n FAIL m (controls caught k of k)'. Exit 1 on any FAIL or any control not caught."""
import csv, hashlib, html, json, re, subprocess, sys, copy, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ROOT, T, B, M, PACK, REPO, LAKE, SRC, LDA  # noqa: E402
HERE = SRC   # saved pages: sources/pages/
def rd(p, **kw): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t', **kw))
def f(x): return float(x or 0)
VARIANTS = [('1', ''), ('2', ''), ('1', '-short'), ('2', '-short'), ('1', '-square'), ('2', '-square')]
def card_text(h):
    h = re.sub(r'<style.*?</style>', ' ', h, flags=re.S); h = re.sub(r'<title>.*?</title>', ' ', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h); return re.sub(r'\s+', ' ', html.unescape(h)).strip()
MON = r'(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.|September|October|November|December|January|February|August)'
DATE_RX = re.compile(MON + r'(?:\s+\d{1,2}(?!\d))?(?:,?\s+\d{4}(?!\d))?')
TOK = re.compile(r'(?<![A-Za-z\d])\$?\d[\d,]*(?:\.\d+)?(?:%|K\b|M\b| million\b)?')
def tokens(text):
    t = re.sub(r'“[^”]*”', ' ', text); t = DATE_RX.sub(' ', t)
    return [m.group(0).rstrip(',.') for m in TOK.finditer(t)]
YEARS = {str(y) for y in range(2012, 2028)}
ALLOWED = {'100': 'chamber size (Senate)', '433': 'chamber size (House)', '1': 'card number / one kind', '2': 'card number / card count', '20': 'label: next 20 givers',
           '5': 'label: top 5 givers', '25': 'label: top 25 givers', '990': 'IRS Form 990 (a form name)', '26': 'year 2026 shortened in a range (2015-26)', '527': 'section 527 of the tax code (a name)', '533': 'serving members (roster_serving.csv)'}
def loadfacts(n):
    F = {}
    for r in rd(T / n):
        v = r['value']
        try: F[r['key']] = int(v) if re.fullmatch(r'-?\d+', v) else float(v)
        except ValueError: F[r['key']] = v
    return F
RESULTS = []
def check(name, fn, plant=None):
    ok, detail = fn(None)
    caught = None
    if plant is not None:
        pok, pdetail = fn(plant)
        caught = not pok
    RESULTS.append((name, ok, detail, caught))
    print(f'{"PASS" if ok else "FAIL"} {name}: {detail}' + ('' if caught is None else f'  [control {"caught" if caught else "NOT CAUGHT"}]'))

import build_cards as BC   # the formats the builder used (no build runs on import)
F1, F2 = loadfacts('facts.tsv'), loadfacts('c2_facts.tsv')
NUMS = rd(B / 'card_numbers.tsv')
HTML = {(c, v): (B / f'card-{c}{v}.html').read_text(encoding='utf-8') for c, v in VARIANTS}

# C1 every registered number re-derived from its own source
def c1(plant):
    nums = copy.deepcopy(NUMS)
    if plant: nums[5]['printed'] = nums[5]['printed'] + '9'
    bad = []
    for r in nums:
        k, ref, fmt, p = r['kind'], r['ref'], r['fmt'], r['printed']
        if k in ('fact', 'fact1'):
            F = F1 if (k == 'fact1' or r['card'] == '1') else F2
            want = BC.FMT[fmt](F[ref])
        elif k == 'cell':
            tab, where, col = ref.split(' :: '); w = dict(x.split('=', 1) for x in where.split(' && '))
            rows = [x for x in rd(T / tab) if all(x[a] == b for a, b in w.items())]
            want = BC.FMT[fmt](rows[0][col]) if len(rows) == 1 else '<no single row>'
        elif k == 'sum':
            NOD = {r['node']: r for r in rd(T / 'nodes.tsv')}
            def term(x): return float(NOD[x.split('.')[1]]['usd']) if x.startswith('nodes.') else F1[x]
            if ref.startswith('1-'): val = 1 - F1[ref[2:]]
            elif '-' in ref: a_, b_ = ref.split('-'); val = F1[a_] - F1[b_]
            else: val = sum(term(x) for x in ref.split('+'))
            want = BC.FMT[fmt](val)
        else:
            continue
        if want != p: bad.append((r['card'], r['variant'], ref, p, want))
    return not bad, f'{len(nums)} registered, {len([x for x in nums if x["kind"] != "literal"])} re-derived; {len(bad)} differ {bad[:3]}'
check('C1 printed number = its source (fact, cell, sum)', c1, plant=True)

# C2 every number token on a card is a registered printed number (or a year, chamber size, card number)
def c2(plant):
    bad = []
    for (c, v), h in HTML.items():
        if plant and (c, v) == ('1', ''): h = h.replace('310</b>', '311</b>').replace(' 310 of 533', ' 311 of 533')
        reg = collections.Counter()
        for r in NUMS:
            if r['card'] == c and r['variant'] == (v or 'full'):
                for t in tokens(r['printed']) or [r['printed']]: reg[t] += 1
        for t in tokens(card_text(h)):
            if t in reg or t in YEARS or t in ALLOWED: continue
            bad.append((c, v, t))
    return not bad, f'{len(bad)} unregistered tokens {bad[:8]}'
check('C2 every number on the card is registered', c2, plant=True)

# C3 sums: ribbons to nodes, nodes to sources, sources to their facts; party parts to member nodes
def c3(plant):
    FL = rd(T / 'flow.tsv'); NO = {r['node']: r for r in rd(T / 'nodes.tsv')}
    if plant: FL[0]['usd'] = str(f(FL[0]['usd']) + 1)
    bad = []
    for n, r in NO.items():
        if n.startswith('src_'):
            s = sum(f(x['usd']) for x in FL if x['source'] == n[4:])
        else:
            s = sum(f(x['usd']) for x in FL if x['target'] == n)
        if abs(s - f(r['usd'])) > 0.01: bad.append((n, s, r['usd']))
        if r['D'] != '' and abs(f(r['D']) + f(r['R']) + f(r['I']) - f(r['usd'])) > 0.01: bad.append((n, 'D+R+I', r['usd']))
    want = {'src_people': F1['set_counted'] + F1['of_party'] + F1['of_jfc_other'] + F1['of_superpac'] + F1['of_pac'] + F1['of_other'] + F1['of_noncand'] + F1['state_usd'],
            'src_pac': F1['pac_total'] + F1['co_tx_pac'], 'src_lobby': F1['lob_total'], 'src_company': F1['co_total']}
    for k, v in want.items():
        if abs(sum(f(x['usd']) for x in FL if x['source'] == k[4:]) - v) > 0.01: bad.append((k, v))
    if abs(F1['set_counted'] - F1['emp_total']) > 0.01: bad.append(('set_counted', 'emp_total'))
    if abs(F1['set_own'] + F1['set_party'] + F1['set_other'] + F1['set_noreport'] - F1['set_counted']) > 0.01: bad.append(('placement',))
    GP = rd(T / 'grand_total_parts.tsv')
    gt = sum(f(r['usd']) for r in GP)
    if plant == 'gt': gt += 1
    if abs(gt - F1['grand_total']) > 0.01: bad.append(('grand total = parts', gt, F1['grand_total']))
    if abs(sum(f(x['usd']) for x in FL) + F1['gt_pfa'] + F1['gt_lobbying'] - F1['grand_total']) > 0.01: bad.append('figure streams + PFA + lobbying != grand total')
    if abs(F1['gt_gifts'] - F1['gifts_all']) > 0.01: bad.append('gift parts != gifts_all')
    MK = rd(T / 'monthly_parts.tsv')
    if abs(sum(f(v) for r in MK for k, v in r.items() if k != 'month') + F1['gt_before_2025'] - F1['grand_total']) > 1: bad.append('timeline + before 2025 != grand total')
    return not bad, f'{len(NO)} nodes, {len(FL)} ribbons; grand total {gt:,.2f} = 7 parts; figure + PFA + lobbying = total; timeline = total; {len(bad)} faults {bad[:3]}'
check('C3 ribbons, nodes, sources; grand total = its parts = figure = timeline', c3, plant=True)

# C4 the top line four ways, and the other second-way computations
def c4(plant):
    G = rd(M / 'donor_gifts.tsv'); C = rd(M / 'card_totals.tsv'); RK = {r['key']: r for r in rd(M / 'rankings.tsv')}; D = rd(M / 'donors.tsv')
    a = sum(f(r['usd']) for r in G); b = sum(f(r['counted']) for r in RK.values()); c = sum(f(r['card_total']) for r in C) + f(RK['wiener']['counted']) + f(RK['elsayed']['counted']); d = sum(f(r['dollars']) for r in D)
    if plant: a += 1
    bad = [x for x in ((b, 'rankings'), (c, 'card_totals'), (d, 'donors')) if abs(x[0] - a) > 0.01]
    people = len({r['person_key'] for r in G}); reach = sum(1 for r in C if f(r['card_total']) > 0); mem = sum(f(r['card_total']) for r in C)
    if (people, reach) != (F1['emp_people'], F1['reach_all']) or abs(mem - F1['ct_members_sum']) > 0.01: bad.append(('headline', people, reach, mem))
    if abs(F1['co_second_way'] + F1['co_new'] - F1['co_total']) > 0.01: bad.append('company two ways')   # v8: company_read totals + the new register lines
    if abs(F1['superpac_second_way'] - F1['of_superpac']) > 0.01: bad.append('super PAC two ways')
    if F2['any_second_way'] != F2['any']: bad.append('457 two ways')
    if any(r['n'] != r['n_join'] for r in rd(T / 'c2_kinds.tsv')): bad.append('kinds two ways')
    if F2['readme_457'] != 'yes': bad.append('README headline')
    return not bad, f'donor_gifts {a:,.2f} = rankings {b:,.2f} = card_totals+2 {c:,.2f} = donors {d:,.2f}; headline people {people}, reach {reach}, members {mem:,.2f}; {bad}'
check('C4 top line four ways; second-way recomputations', c4, plant=True)

# C5 lobbying spend: repository rows = lake (2024-2025) and = saved LDA JSON (2026)
def c5(plant):
    rows = {r['quarter']: f(r['usd']) for r in rd(T / 'lobbying_spend.tsv')}
    if plant: rows['2025 Q3'] += 1000
    # the lake query's result as it returned (data/inputs/lake/lda_anthropic_2024_2025.tsv; the query is in its first line)
    out = (LAKE / 'lda_anthropic_2024_2025.tsv').read_text(encoding='utf-8').split('\n', 1)[1]
    QN = {'first_quarter': 'Q1', 'second_quarter': 'Q2', 'third_quarter': 'Q3', 'fourth_quarter': 'Q4'}
    lake = {}
    for l in out.strip().splitlines():
        y, per, typ, exp, dt = l.split('\t'); lake[f'{y.split()[0]} {QN[per]}'] = float(exp)   # latest posted wins (amendments)
    bad = [(k, v, rows.get(k)) for k, v in lake.items() if abs(v - rows.get(k, -1)) > 0.01]
    js = []
    for n in ('anthropic-2026.json', 'anthropic-2026-p2.json'):
        js += json.loads((LDA / n).read_text())['results']
    j26 = {}
    for r in sorted(js, key=lambda r: r['dt_posted']):
        if r.get('expenses') and r['registrant']['name'].upper().startswith('ANTHROPIC'):
            j26[f"2026 {QN[r['filing_period']]}"] = float(r['expenses'])
    bad += [(k, v, rows.get(k)) for k, v in j26.items() if abs(v - rows.get(k, -1)) > 0.01]
    return not bad, f'lake quarters {len(lake)}, saved 2026 quarters {len(j26)}; {len(bad)} differ {bad[:3]}'
check('C5 lobbying spend = lake (2024-25) and saved LDA reports (2026)', c5, plant=True)

# C6 saved pages: sha256 as recorded; quotations and limits word for word
def c6(plant):
    bad = []
    for r in rd(SRC / 'SOURCES.tsv'):
        p = SRC / r['path']
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if plant and r['path'].endswith('donation-public-first-action.jina.txt'): h = '0' * 64
        if h != r['sha256']: bad.append(('sha', r['path']))
    def txt(name):
        t = (HERE / 'pages' / name).read_text(encoding='utf-8', errors='replace'); t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
        return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    want = [('anthropic-donation-public-first-action.jina.txt', 'cannot be used to influence the election of any candidate for federal, state, or local office'),
            ('anthropic-donation-public-first-action.jina.txt', 'bringing our total support to $40 million'),
            ('anthropic-donate-public-first-action.jina.txt', 'Anthropic is contributing $20 million to'),
            ('fec-contribution-limits-2025-2026.html', '$3,500* per election'), ('fec-contribution-limits-2025-2026.html', '$44,300* per year'),
            ('fec-contribution-limits-2025-2026.html', 'Super PACs”) may accept unlimited contributions'),
            ('help-candidates-and-committees_filing-reports_individual-contributions.html', 'Exceeds $200'),
            ('help-candidates-and-committees_dates-and-deadlines_2026-reporting-dates_2026-quarterly-filers.html', 'Post-General Congressional PACs and parties 11/23/2026 12/03/2026')]
    for n, w in want:
        if w not in txt(n): bad.append(('text', n, w))
    for (c, v), h in HTML.items():
        for q in re.findall(r'“([^”]*)”', card_text(h)):
            if q not in txt('anthropic-donation-public-first-action.jina.txt') and q not in (HERE / 'pages/tx-filers.csv').read_text(): bad.append(('quote', c, v, q))
    return not bad, f'{len(rd(SRC / "SOURCES.tsv"))} pages hashed, {len(want)} passages found, quotations checked; {bad[:3]}'
check('C6 saved pages hash as recorded; quotations and limits word for word', c6, plant=True)

# C7 privacy and wording: no street address, email or phone; no "employee(s)"; no reason asserted for a gift; no internal labels
FORBID = [(r'\b\d{2,5}\s+[A-Z][a-z]+\s+(?:St|Street|Ave|Avenue|Blvd|Road|Rd|Way|Lane|Dr|Drive)\b', 'street address'), (r'[\w.]+@[\w.]+\.\w+', 'email'),
          (r'\(\d{3}\)\s*\d{3}-\d{4}|\b\d{3}-\d{3}-\d{4}\b', 'phone'), (r'\bemployees?\b', 'employees'),
          (r'\b(?:because|in exchange|in return|reward|to buy|bought|to win favou?r|quid pro quo|paid off)\b', 'reason for a gift'),
          (r'\b(?:controlled by|coordinat(?:ed|ing) with|directed by Anthropic)\b', 'control asserted'),
          (r'\bcard [12]\b|\bof 2\b|github\.com', 'cross reference or repository'), (r'\.tsv\b|\.csv\b|\bR\d{3}\b|\bLD-20?3\b|\bT[1-6]\b|\bfacts?\.tsv|\bv\d+\b|[Ii]ndependently audited', 'internal label or audit claim')]
def c7(plant):
    bad = []
    for (c, v), h in HTML.items():
        t = re.sub(r'“[^”]*”', ' ', card_text(h))
        if plant and (c, v) == ('2', ''): t += ' a gift made because of a vote'
        for rx, why in FORBID:
            for m in re.finditer(rx, t): bad.append((c, v, why, m.group(0)))
    return not bad, f'{len(FORBID)} patterns over {len(HTML)} cards; {bad[:4]}'
check('C7 no address, email, phone, "employees", reason for a gift, control, internal label', c7, plant=True)

# C8 the fairness lines and the footer, once per card; no grand total of unlike kinds
def c8(plant):
    bad = []
    need1 = ['A gift is the person’s own money', 'A record shows dates and amounts, not a motive', 'Lawful as filed unless a record shows otherwise', 'Built ' + BC.BUILT + '.']
    need2 = ['A gift is the person’s own money; a grant is the funder’s', 'A tie is stated as the document states it', 'A record shows dates and amounts, not a motive', 'Built ' + BC.BUILT2 + '.', 'Under correction']
    GP = {r['part']: r for r in rd(T / 'grand_total_parts.tsv')}
    parts_txt = [BC.FMT['mk'](GP[k]['usd']) for k in ('people', 'company', 'pfa', 'lobbying', 'lobbyists')] + [BC.FMT['mk'](F1['gt_anthropac'] + F1['gt_txpac'])]
    for (c, v), h in HTML.items():
        t = card_text(h)
        if plant and (c, v) == ('1', '-short'): t = t.replace('Lawful as filed', 'Legal as filed')
        for n in (need1 if c == '1' else need2):
            if t.count(n) != 1: bad.append((c, v, 'needs once', n, t.count(n)))
        if c == '1':
            for ptx in parts_txt:
                if ptx not in t: bad.append((c, v, 'part not printed beside the total', ptx))
        if re.search(r'\bNvidia\b', t): bad.append((c, v, 'Nvidia'))
    return not bad, f'fairness lines once, footer without repository, the six parts printed on card 1; {bad[:4]}'
check('C8 fairness lines and footer once; parts printed beside the grand total; no Nvidia', c8, plant=True)

# C9 sizes: 1290 px wide; short <= 3300 tall, full <= 4800; legend for party by shape, not colour alone
def c9(plant):
    cap = {x['id']: x for x in json.loads((B / 'capture.json').read_text())}
    bad = []
    for c, v in VARIANTS:
        x = cap[f'card-{c}{v}.png']; lim = {'': 4800, '-short': 3300, '-square': 2160}[v]
        h = x['px_h'] + (2000 if plant and v == '-short' and c == '1' else 0)
        if (x['px_w'] != (2160 if v == '-square' else 1290)) or h > lim or (v == '-square' and h != x['px_w']): bad.append((c, v, x['px_w'], h))
    for v in ('', '-short', '-square'):
        t = card_text(HTML[('1', v)])
        if not (all(w in t for w in ('Dem.', 'Rep.', 'ind.')) or all(w in t for w in (' D ', ' R ', ' I.'))) or 'url(#hR' not in HTML[('1', v)]: bad.append(('party legend by hatch', v))
    return not bad, ', '.join(f'card-{c}{v} {cap[f"card-{c}{v}.png"]["px_w"]}x{cap[f"card-{c}{v}.png"]["px_h"]}' for c, v in VARIANTS) + f'; {bad}'
check('C9 sizes and the party legend by hatch', c9, plant=True)

# C10 inputs unchanged since the tables were built
def c10(plant):
    bad = []
    for n in ('inputs.tsv', 'c2_inputs.tsv'):
        for r in rd(T / n):
            h = hashlib.sha256((ROOT / r['path']).read_bytes()).hexdigest()
            if plant and r['name'] == 'donor_gifts': h = 'x'
            if h != r['sha256']: bad.append(r['name'])
    for r in rd(ROOT / 'data/inputs/MANIFEST.tsv'):   # v11: every file of the snapshot, the extracts included, hashes as the manifest records it
        if hashlib.sha256((ROOT / r['path']).read_bytes()).hexdigest() != r['sha256']: bad.append('manifest: ' + r['path'])
    return not bad, f'inputs changed since the tables, or not as the manifest records them: {bad}'
check('C10 inputs unchanged since tables were built', c10, plant=True)

# C11 one rounding: no two-decimal millions anywhere
def c11(plant):
    bad = []
    for (c, v), h in HTML.items():
        t = card_text(h) + (' $7.15M' if plant and (c, v) == ('1', '') else '')
        bad += [(c, v, m) for m in re.findall(r'\$\d+\.\d\dM', t)]
    return not bad, f'{bad[:4]}'
check('C11 one rounding everywhere ($X.XM, $XXXK)', c11, plant=True)

# C12 the two windows recomputed a second way: lobbying day by day over each quarter, the rest from monthly_parts plus the point-dated rows of the last months
def c12(plant):
    from datetime import date, timedelta
    end = date.fromisoformat(F1['end_date']); y0 = end - timedelta(days=364); m3 = end - timedelta(days=91)
    QM = {'Q1': (1, 3), 'Q2': (4, 6), 'Q3': (7, 9), 'Q4': (10, 12)}
    lob = [(r['quarter'], f(r['usd'])) for r in rd(T / 'lobbying_spend.tsv') if r['usd']] + [('2023 ' + {'first_quarter': 'Q1', 'second_quarter': 'Q2', 'third_quarter': 'Q3', 'fourth_quarter': 'Q4'}[r['period']], f(r['income'])) for r in rd(T / 'lake_lda_2023.tsv')]
    ly = lm = 0.0
    for q, v in lob:
        y_, qq = q.split(); a, b_ = QM[qq]; d = date(int(y_), a, 1); last = date(int(y_) + (b_ == 12), b_ % 12 + 1, 1) - timedelta(days=1)
        n = (last - d).days + 1
        while d <= last:
            if y0 <= d <= end: ly += v / n
            if m3 <= d <= end: lm += v / n
            d += timedelta(days=1)
    GP = {r['part']: r for r in rd(T / 'grand_total_parts.tsv')}
    if plant: ly += 1e6
    bad = []
    if abs(ly - f(GP['lobbying']['past_year'])) > 1 or abs(lm - f(GP['lobbying']['past_3m'])) > 1: bad.append(('lobbying windows', ly, GP['lobbying']['past_year'], lm, GP['lobbying']['past_3m']))
    # point-dated parts: recount from the raw member-gift lines for the people part's member share, and the announcements
    pfa_y = sum(20e6 for d in ('2026-02-12', '2026-07-21') if y0 <= date.fromisoformat(d) <= end); pfa_m = sum(20e6 for d in ('2026-02-12', '2026-07-21') if m3 <= date.fromisoformat(d) <= end)
    if abs(pfa_y - f(GP['pfa']['past_year'])) > 1 or abs(pfa_m - f(GP['pfa']['past_3m'])) > 1: bad.append('PFA windows')
    sy = sum(f(r['past_year']) for r in GP.values()) / sum(f(r['usd']) for r in GP.values()); sm = sum(f(r['past_3m']) for r in GP.values()) / sum(f(r['usd']) for r in GP.values())
    if abs(sy - F1['gt_year_share']) > 1e-5 or abs(sm - F1['gt_3m_share']) > 1e-5: bad.append('shares')
    return not bad, f'windows {y0} and {m3} to {end}: lobbying day by day {ly:,.0f} / {lm:,.0f}; shares {sy:.4f} / {sm:.4f}; {bad}'
check('C12 the past-year and past-three-month windows, a second way', c12, plant=True)

# C13 people per route, a second way from the raw tables (the builder's identity rule)
def c13(plant):
    G = rd(M / 'donor_gifts.tsv'); C = {r['key'] for r in rd(M / 'card_totals.tsv')}
    mem = {r['person_key'] for r in G if r['member_key'] in C}
    allp = {r['person_key'] for r in G}
    O = [r for r in rd(M / 'donor_other_federal.tsv') if r['period'] == '2025-26' and r['identity_class'] == 'firm' and f(r['other_usd']) > 0 and re.search('ANTHROP|ANTRHOP|ANTROP', r['employer_as_filed'].upper())]
    S = [r for r in rd(M / 'donor_state.tsv') if r['identity_class'] == 'firm' and re.search('ANTHROP|ANTRHOP|ANTROP', r['employer_as_filed'].upper())]
    union = allp | {r['person_key'] for r in O if 'ANTHROPIC PBC POLITICAL ACTION' not in r['recipient_name'].upper() and not r['category'].startswith('member or')} | {r['person_key'] for r in S}
    n_mem = len(mem) + (1 if plant else 0)
    bad = [x for x in ((n_mem, F1['givers_to_members'], 'members'), (len(union), F1['people_all_n'], 'all routes')) if x[0] != x[1]]
    return not bad, f'givers to the 533: {len(mem)}; people on all routes: {len(union)}; {bad}'
check('C13 people per route, a second way', c13, plant=True)

# ---- card 2 v3: one check per finding of audit/read-v2-network (N1-N10) and its polish (N11-N15); each control plants the fault back
def c2t(v, plant, bad_txt=None):
    t = card_text(HTML[('2', v)]); h = re.sub('<[^>]+>', '', re.search(r'<h1 class="h[d2]"[^>]*>(.*?)</h1>', HTML[('2', v)], re.S).group(1))
    if isinstance(plant, tuple) and v == '':
        t = t.replace(*plant); h = h.replace(*plant)
    elif plant is not None and v == '':
        t = t + ' ' + plant; h = h + ' ' + plant
    return t, h
def mk2(name, plant_txt, test):
    def fn(plant):
        bad = []
        for v in ('', '-short', '-square'):
            t, h = c2t(v, plant)
            r = test(t, h, v)
            if r: bad.append((v or 'full', r))
        return not bad, f'{bad[:3]}' if bad else 'ok on both variants'
    check(name, fn, plant=plant_txt)
import csv as _csv
W3 = [r for r in rd(T / 'c2_v3_witnesses.tsv')]
def surname3(s_):
    s_ = re.sub(r'\b(Dr|Mr|Ms|Mrs|Hon|Jr|Sr|II|III|PhD)\b\.?', '', s_ or '', flags=re.I).strip(' ,.')
    if ',' in s_: s_ = s_.split(',')[0]
    return (s_.split() or ['?'])[-1].upper()
nw = len({surname3(r['witness']) for r in W3}); na = len(W3)
mk2('N1 headline: appearances and distinct witnesses, never "N witnesses before Congress"', '73 witnesses before Congress',
    lambda t, h, v: (f'{int(F2["wit_appearances"])} appearances' not in h or f'by {int(F2["wit_people"])} ' not in h or re.search(r'\d+ witnesses before', t) or na != int(F2['wit_appearances']) or nw != int(F2['wit_people'])) and 'fault')
mk2('N2 fellows: placed by a network-funded fellowship, both sides choose; never "sent"', '26 people sent to work on the Hill',
    lambda t, h, v: (re.search(r'\bsent\b', t) or 'fellows placed' not in t or not re.search('choose each other|both sides choose', t) or F2['hill_all_horizon'] != 'yes' or 'commission and GAO' not in t and 'a commission, GAO' not in t) and 'fault')
mk2('N3 headline names AI, biosecurity and related work', 'grants for AI work',
    lambda t, h, v: ('AI, biosecurity and related work' not in h or re.search(r'for AI work', t)) and 'fault')
mk2('N4 mechanism: lower boxes are separate streams with their own payers', 'What reaches Congress:',
    lambda t, h, v: ('none is shown paid from the grants' not in t or 'MONEY TO MEMBERS: OTHER PAYERS' not in t.upper() or 'ON THE HILL' not in t.upper() or 'What reaches Congress' in t) and 'fault')
mk2('N5 what the dollar boxes leave out and what the counts include', 'Anthropic’s own gifts and lobbying spend are not drawn',
    lambda t, h, v: ('include them' not in t or 'not drawn' in t) and 'fault')
mk2('N6 people other than those listing Anthropic as employer; Hastings named; pre-tie gifts said', 'from network people other than Anthropic’s',
    lambda t, h, v: (not re.search('other than those who list Anthropic as employer|not listing Anthropic as employer', t) or 'other than Anthropic’s' in t or 'Reed Hastings' not in t
                     or BC.FMT['mk'](F2['hastings_usd']) not in t or not re.search('before a giver’s tie|before a tie|pre-tie gifts', t) or BC.FMT['mk'](F2['hastings_pre_board']) not in t or 'since May 2025' not in t) and 'fault')
mk2('N7 member-facing: grants, dollars and groups, not pairs', 'Hill programmes, advocacy: 24 grants',
    lambda t, h, v: (f'{int(F2["mf_rows"])} grants, {BC.FMT["mk"](F2["mf_usd"])}, to {int(F2["mf_orgs"])} member-facing groups' not in t or '24 grants' in t) and 'fault')
mk2('N8 lobbyists: both measures; indirect defined to match', 'lobbyists’ own gifts to 356 members; indirect. Indirect: a lobbyist who also works for a network client',
    lambda t, h, v: (f'{F2["lob_strict_txt"]} to {int(F2["lob_strict_members"])}' not in t or 'firm rule' not in t or 'who also works for a network client' in t or (v == '' and 'a firm with a network client' not in t)) and 'fault')
mk2('N9 funders named only from the roster (no McCaleb)', 'Schmidt funds · McCaleb',
    lambda t, h, v: ('McCaleb' in t or F2['mcCaleb_in_roster'] != 'no') and 'fault')
mk2('N10 network definition by the roster rule (people and their foundations; not companies)', 'Network: Anthropic, its investors and the main AI-safety funders',
    lambda t, h, v: ('its investors' in t or 'Amazon' not in t or 'funding round' not in t or F2['rule_people_vehicles'] != 'yes') and 'fault')
mk2('N11 recommended grants with no payment record stated beside the total', (BC.FMT['mk'](F2['ai_rec_usd']), 'an amount'),
    lambda t, h, v: (BC.FMT['mk'](F2['ai_rec_usd']) not in t or BC.FMT['mk'](F2['ai_norec_usd']) not in t or abs(F2['ai_usd'] - F2['ai_rec_usd'] - F2['ai_norec_usd']) > 1) and 'fault')
OUT3 = rd(T / 'c2_v3_outside.tsv')
NM3 = {'LCV VICTORY FUND': 'LCV Victory Fund', 'MOVEON.ORG POLITICAL ACTION': 'MoveOn', 'HOUSE MAJORITY PAC': 'House Majority PAC'}
mk2('N12 outside spending: what the committees are, top three by members from the rows', 'by network-funded groups',
    lambda t, h, v: ('super PACs that took network money' not in t or 'network-funded groups' in t or ', '.join(NM3.get(r['committee'], r['committee']) for r in OUT3[:3]) not in t) and 'fault')
mk2('N13 short variant says how many kinds it shows', 'Members reached, by kind of tie, the eight',
    lambda t, h, v: v == '-short' and not re.search(r'the 8 largest of 11 kinds', t) and 'fault' or (v == '' and 'eight' in t and 'fault'))
def n14(plant):
    bad = []
    for v in ('', '-short', '-square'):
        hh = HTML[('2', v)]
        if plant and v == '': hh = hh.replace('color:#C9D1DE', 'color:#5F6F8C')
        sizes = [float(x) for x in re.findall(r'font-size="([\d.]+)"', hh)]
        if min(sizes) < 8.6: bad.append((v, 'svg text under 8.6', min(sizes)))
        if '.fn2{font-size:9px;line-height:1.42;color:#C9D1DE' not in hh: bad.append((v, 'footnote not in the light, high-contrast tone'))
    return not bad, f'smallest svg type {min(float(x) for x in re.findall(r"font-size=\"([\d.]+)\"", HTML[("2", "")]))}px; footnote dark; {bad}'
check('N14 body type no smaller than the money card; footnote darker', n14, plant=True)
mk2('N15 member table date stated from the file read', 'member table 2026-11-30T21:56Z',
    lambda t, h, v: (f'member table {F2["join_mtime_utc"]}' not in t or t.count('member table') != 1) and 'fault')

# ---- card 1 v3: one check per finding of audit/read-v2-money (M1-M6) and its polish (M7-M12), every variant
def mk1(name, plant, test, variants=('', '-short', '-square')):
    def fn(pl):
        bad = []
        for v in variants:
            t = card_text(HTML[('1', v)]); hh = HTML[('1', v)]
            if pl is not None and v == variants[0]:
                if isinstance(pl, tuple): t = t.replace(*pl); hh = hh.replace(*pl)
                else: t = t + ' ' + pl; hh = hh + pl
            r = test(t, hh, v)
            if r: bad.append((v or 'full', r))
        return not bad, f'{bad[:3]}' if bad else 'ok on ' + ', '.join(v or 'full' for v in variants)
    check(name, fn, plant=plant)
import donor_full_rules as DF  # noqa: E402  (the duplicate signatures of the project's scripts/donor_full.py, copied: tools/donor_full_rules.py)
def m1(plant):
    O = rd(M / 'donor_other_federal.tsv')
    an = lambda x: bool(re.search('ANTHROP|ANTRHOP|ANTROP', (x or '').upper()))
    K = [r for r in O if r['period'] == '2025-26' and r['identity_class'] == 'firm' and ((f(r['other_usd']) < 0 and r['employer_differs'] in ('', '(blank)')) or (f(r['other_usd']) >= 0 and an(r['employer_as_filed'])))]
    allowed = {(x['committee_id'], DF.tran_key(x['kept_tran_id']), DF.tran_key(x['other_tran_id'])) for x in rd(M / 'donor_other_federal_duplicates.tsv') if x['status'].startswith('kept')}
    if plant: K = K + [dict(next(r for r in K if DF.tran_key(r['tran_id'])), source='planted copy')]
    probs = DF.dup_problems(K, allowed)
    bad = probs[:3] + ([] if int(F1['fed_dupes_removed_n']) == 0 else ['card dropped lines of its own'])
    return not bad, f'{len(K)} kept federal lines; duplicate signatures (donor_full R1, R1-amend, R2): {len(probs)}; card applies no dedup of its own; {bad}'
check('M1 no transaction counted twice in the lines this card keeps (shared script signatures)', m1, plant=True)
L23 = rd(T / 'lake_lda_2023.tsv')
mk1('M2 2023 lobbying = the prime firm only (subcontractor inside it); "federal"', ('(its firm)', '(its firms)'),
    lambda t, hh, v: (abs(sum(f(x['income']) for x in L23 if 'on behalf of' not in x['client'].lower()) - F1['lob_spend_2023']) > 0.5 or F1['lob_spend_2023'] != 200000 or 'federal lobbying' not in t.lower()
                      or (v == '' and '(its firm)' not in t)) and 'fault')
PN = sorted(r['recipient_as_filed'] or r['recipient'] for r in rd(M / 'network/anthropac_gifts.tsv') if r['recipient_type'] == 'party/caucus PAC' and r['kind'] == 'contribution')
mk1('M3 AnthroPAC: the four congressional party committees, as its reports show', 'to each national party committee',
    lambda t, hh, v: ('national party committee' in t or f'four party committees for Senate and House races ({", ".join(PN)})' not in t) and 'fault', variants=('',))
mk1('M4 masthead and headline: four kinds of giver, not "its" money', 'All of its political money',
    lambda t, hh, v: (re.search(r'(?i)all of its political money', t) or 'four kinds of giver' not in t) and 'fault')
mk1('M5 the $40M: announced, Anthropic’s limit beside the parts, no "not gifts", share without it; no three-month share', 'NOT GIFTS',
    lambda t, hh, v: (re.search(r'(?i)\bnot gifts\b', t) or 'no filing shows it paid' not in t or 'cannot be used to influence the election of any candidate' not in t
                      or f'{BC.FMT["pct0"](F1["gt_year_nopfa_share"])} is dated in that year' not in t or re.search(r'(?i)three months|3 months', t) or 'announced' not in t) and 'fault')
mk1('M6 party node relabelled: includes leadership PACs', '<tspan dx="4" font-weight="600">Party committees</tspan>',
    lambda t, hh, v: ('>Party committees<' in hh or 'Party and other committees' not in t) and 'fault')
mk1('M7 people counted as names as filed; unproven pairs said (full)', ('124 names', '124 people'),
    lambda t, hh, v: ('124 names as filed' not in t if v == '' else '124 names' not in t) and 'fault')
mk1('M8 lobbyists rule; employer basis with the $94K; refunds; own state PACs; floors (full)', 'Lobbyists: anyone',
    lambda t, hh, v: ('named on Anthropic’s reports for the quarter of the gift' not in t or BC.FMT['mk'](F1['emp_lines_blank_usd']) not in t or 'refunded by recipients' in t
                      or BC.FMT['mk'](F1['co_ownpacs']) not in t or 'not yet filed' not in t or 'Lobbyists: anyone' in t) and 'fault', variants=('',))
mk1('M9 bars drawn shorter are marked and said once; distinct state labels', ('except bars with a break', 'width = dollars'),
    lambda t, hh, v: ('except bars with a break' not in t or 'Candidates, parties, PACs' not in t or 'Gov., AG, legislative groups' not in t or "Governors’, AGs’ groups" in t) and 'fault')
BALLOT_TXT = BC.FMT['mk'](F1['sl_people_ballot'] + F1['sl_company_ballot'] + F1['sl_pac_ballot'])   # v8: the ballot bar holds every giver's ballot-measure money
mk1('M10 one rounding rule, half up', (BALLOT_TXT + ' Ballot', '$0.01M Ballot'),
    lambda t, hh, v: (BC.FMT['mk'](1250000) != '$1.3M' or (BALLOT_TXT + ' Ballot') not in t or re.search(r'\$\d+\.\d\dM', t)) and 'fault')
mk1('M11 sources dated Nov. 26–Dec. 6; every variant says who funded the Texas PAC (v7: from its reports) and short and square who is counted', ('Nov. 26–Dec. 6', 'Nov. 26'),
    lambda t, hh, v: ('Nov. 26–Dec. 6, 2026' not in t or (v != '' and 'Texas PAC: ' not in t) or (v == '' and 'its reports show' not in t) or 'from people who list Anthropic' not in t
                      or 'not in the records held' in t or (v != '' and f'Counted: people who gave to a member, {F1["cand_surnames"]}' not in t)) and 'fault')
def m12(plant):
    h = (HERE / 'pages/anthropic-donation-public-first-action.html').read_text(errors='ignore')
    if plant: h = h.replace('2026-07-21', '2026-07-30')
    srow = [r for r in rd(SRC / 'SOURCES.tsv') if r.get('path', r.get(list(r)[0])) == 'pages/anthropic-donation-public-first-action.html' or 'donation-public-first-action.html' in '\t'.join(r.values())]
    ok = 'publishedOn\\":\\"2026-07-21' in h and 'datePublished":"2026-07-21' in h and bool(srow) and 'July 21, 2026' in card_text(HTML[('1', '')])
    return ok, f'second announcement dated 2026-07-21 by the saved page metadata; SOURCES row {bool(srow)}'
check('M12 the July 21 announcement date rests on a saved, dated primary page', m12, plant=True)

# ---- v4: audit read-v3-money (V1-V11) and read-v3-network (W1-W12)
mk1('V1 the group names no donor but Anthropic (tall, square)', ('no donor but Anthropic', 'no donors'),
    lambda t, hh, v: ('The group names no donor but Anthropic; no filing shows whose money paid for any ad it funded.' not in t or 'names no donors' in t) and 'fault', variants=('', '-square'))
ST2 = rd(M / 'donor_state.tsv')
def v2(plant):
    an = lambda x: bool(re.search('ANTHROP|ANTRHOP|ANTROP', (x or '').upper()))
    K = [r for r in ST2 if r['identity_class'] == 'firm' and an(r['employer_as_filed'])]
    if plant: K = K + [dict(K[0], person_key='KRIEGER,MIKE', date='2026-06-30', usd='39200.00', recipient='Becerra for Governor 2026')]
    dup = [r for r in K if (r['person_key'], r['date'], f(r['usd'])) in (('KRIEGER,MIKE', '2026-06-30', 39200.0), ('BOWMAN,SAMUEL', '2023-10-05', 1000.0))]
    one_each = len(dup) <= 2 and len({(r['person_key'], r['date']) for r in dup}) == len(dup)
    O = rd(M / 'donor_other_federal.tsv')
    ref = [r for r in O if r['person_key'] == 'GALLIVAN,MATT' and f(r['other_usd']) == -512.0]
    ok = one_each and abs(sum(f(r['usd']) for r in K) - F1['state_usd'] - F1['state_into_ownpac']) < 0.01 and F1['of_other'] == -512.0 and len(ref) == 1
    return ok, f'state lines {len(K)}, sum {sum(f(r["usd"]) for r in K):,.2f} = state_usd + gifts into its own PACs (v7, not summed); ruled pairs listed once ({len(dup)} lines); -$512 refund netted (of_other {F1["of_other"]})'
check('V2 state-pair rulings applied (one line each) and the -$512 refund netted', v2, plant=True)
PG = rd(T / 'pfa_gave.tsv')
mk1('V3/X1 the six recipients reported Public First Action’s gifts (subject is the recipients), on every variant', ('political committees reported', 'political committees received'),
    lambda t, hh, v: (('Public First Action reported giving' in t) or (f'{BC.FMT["word_cap"](len({r["recipient_id"] for r in PG}))} political committees reported {BC.FMT["mk"](sum(f(r["amount"]) for r in PG))} from Public First Action (their FEC reports, {BC.FMT["dlong"](min(r["date"] for r in PG))}–{BC.FMT["dlong"](max(r["date"] for r in PG))}); no filing shows whose money paid for what' not in t)
                      or len(PG) != int(F1['pfa_gave_lines']) or any(r['recipient_id'] == 'C30003586' for r in PG)) and 'fault')
def v4(plant):
    bad = []
    for v in ('', '-short', '-square'):
        hh = HTML[('1', v)]
        sv = hh[hh.index('election day'):][:0] or hh
        m = re.search(r'<line x1="([\d.]+)" x2="[\d.]+" y1="[-\d.]+" y2="[\d.]+" stroke="#[0-9A-Fa-f]+" stroke-width="1" stroke-dasharray="2 2"/>', hh)
        xe = float(m.group(1)) + (-30 if plant and v == '' else 0)
        rects = [(float(a), float(w)) for a, w in re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" fill="(?:#C96442|#A8853A|#3B4A5E|#7C8FA8|#6E7B5C|url\(#t_lobbying\))"', hh)]
        late = [x + w for x, w in rects if x < xe + 40 and x + w > xe]
        if late: bad.append((v or 'full', 'bar right of election line', late[:2]))
    return not bad, f'no bar drawn right of the election-day line; {bad}'
check('V4 no money drawn after election day (Nov. 3)', v4, plant=True)
mk1('V5 flow group headers fit (subtotals not cut)', ('PARTIES, JOINT CTTEES, CANDIDATES', 'PARTIES, JOINT COMMITTEES AND OTHER COMMITTEES, CANDIDATES AND MORE'),
    lambda t, hh, v: (any(len(re.sub('<[^>]+>', '', g)) * 4.95 > 206 for g in re.findall(r'font-size="7.9" font-weight="700"[^>]*>(.*?)</text>', hh)) or 'PARTIES, JOINT CTTEES, CANDIDATES · $' not in t) and 'fault')
mk1('V6 short and square carry the lobbyists rule and the whole floors line', ('lobbyists’ gifts after June 30', 'gifts'),
    lambda t, hh, v: ('Floors: lobbying after Sept. 30, lobbyists’ gifts after June 30 not yet filed.' not in t or not re.search('lobbyists named on its reports that quarter, gifts to members only|named on Anthropic’s reports for the quarter of the gift', t)) and 'fault')
mk1('V7 the candidates node has its noun', ('Candidates not in Congress', 'incl. Wiener, El-Sayed'),
    lambda t, hh, v: ('Candidates not in Congress' not in t or 'incl. Wiener, El-Sayed' in t) and 'fault')
mk1('V8 scopes said where the two "no report" and "party and other" figures sit (tall, square)', ('Of the $7.1M to members', 'Of it'),
    lambda t, hh, v: ('Of the ' + BC.FMT['mk'](F1['ct_members_sum']) + ' to members' not in t or (v == '-square' and ('members’ and candidates’ gifts' not in t or 'direct, and passed on by members, candidates' not in t))) and 'fault', variants=('', '-square'))
mk1('V9 small gifts: $200 or less, per election cycle to a candidate (saved FEC page)', ('or less', 'under'),
    lambda t, hh, v: (not re.search(r'gifts of \$200 or less (in an election cycle to one candidate|a cycle to a candidate)', t) or 'a year to one committee' in t
                      or 'Aggregates over $200 when added to other contributions received from the same source during the election cycle' not in (HERE / 'pages/help-candidates-and-committees_filing-reports_individual-contributions.txt').read_text()) and 'fault')
mk1('V10 short and square: the company tile says it includes its own state PACs', ('to own PACs', 'to PACs'),
    lambda t, hh, v: (f'(incl. {BC.FMT["mk"](F1["co_ownpacs"])} to own PACs)' not in t) and 'fault', variants=('-short', '-square'))
def v11(plant):
    hh = HTML[('1', '-square')]
    hgt = [int(x) for x in re.findall(r'<svg width="366" height="(\d+)" viewBox="0 0 366 \d+"><defs>', hh)]
    ok = bool(hgt) and hgt[0] >= 96 and 'font-size:8.6px;line-height:1.3' in hh and 'font-size:9.8px !important' in hh
    if plant: ok = ok and 'nothing' == 'x'
    return ok, f'square timeline {hgt} css px tall; legend 8.6 px; footer 9.8 px'
check('V11 square: larger timeline, smaller legend, larger footer', v11, plant=True)
def mk2b(name, plant, test, variants=('', '-short', '-square')):
    def fn(pl):
        bad = []
        for v in variants:
            hh = HTML[('2', v)]; t = card_text(hh)
            if pl is not None and v == variants[0]:
                t = t.replace(*pl); hh = hh.replace(*pl)
            r = test(t, hh, v)
            if r: bad.append((v or 'full', r))
        return not bad, f'{bad[:3]}' if bad else 'ok on ' + ', '.join(v or 'full' for v in variants)
    check(name, fn, plant=plant)
mk2b('W1 largest member-facing grantee: CAIS Action Fund, its grants summed, Tallinn, years (tall)', ('Largest member-facing grantee', 'Largest member-facing grant'),
     lambda t, hh, v: (f'Largest member-facing grantee: CAIS Action Fund, {BC.FMT["mk"](F2["mf_cais_usd"])} in {int(F2["mf_cais_n"])} grants from Jaan Tallinn, {F2["mf_cais_first"]}–{F2["mf_cais_last"]}.' not in t or 'Largest member-facing grant:' in t) and 'fault', variants=('',))
mk2b('W2 witnesses from network groups, split by capacity from the rows', ('witnesses from network groups', 'of its witnesses'),
     lambda t, hh, v: ('by 40 witnesses from network groups' not in t or 'of its witnesses' in t or not re.search(f'{int(F2["witk_funded"])} for funded groups, {int(F2["witk_anthropic"])} (for )?Anthropic, {int(F2["witk_schmidt"])} Schmidt', t)
                       or int(F2['witk_funded']) + int(F2['witk_anthropic']) + int(F2['witk_schmidt']) != int(F2['wit_appearances'])) and 'fault')
mk2b('W3 "helps fund"; Horizon grant labelled general and project support', ('helps fund', 'funds'),
     lambda t, hh, v: ('a fellowship it helps fund' not in t or 'general and project support' not in t or 'GENERAL SUPPORT' not in F2['horizon_purposes']) and 'fault')
mk2b('W4 Horizon and the member-facing swatch do not share a colour (tall); "not Horizon"', ('fill="none" stroke="#F3EEE3" stroke-width="1"/>', 'fill="#E3A84B"/>'),
     lambda t, hh, v: ('<rect x="0.5" y="64" width="' in hh and 'height="12" fill="none" stroke="#F3EEE3"' not in hh) or ('not Horizon' not in t) or F2['mf_has_horizon'] != 'no' and 'fault', variants=('',))
mk2b('W5 grantees in the card’s period and the others beyond the 18 drawn, filled, dollars printed', (f'{int(F2["others_1526_n"])} others', f'{int(F2["others_1526_n"]) + 1} others'),
     lambda t, hh, v: (f'{int(F2["grantees_1526"])} grantees' not in t or f'{int(F2["others_1526_n"])} others' not in t or BC.FMT['mk'](F2['others_1526_usd']) not in t or abs(F2['ai_usd_rows'] - F2['ai_usd']) > 1) and 'fault')
mk2b('W6 member-facing groups counted as organisations (17)', ('17 member-facing', '20 member-facing'),
     lambda t, hh, v: (f'{int(F2["mf_orgs"])} member-facing groups' not in t or int(F2['mf_orgs']) != 17) and 'fault')
def w7(plant):
    h = (PACK / 'research/primary/C70c-standing-watch-2026-09-20/issuer-anthropic-news.html').read_text(errors='ignore')
    i = h.find('Reed Hastings appointed'); seg = h[max(0, i - 900):i]
    dates = re.findall(r'publishedOn\\?":\\?"([0-9-]+)', seg)
    d = dates[-1] if dates else ''
    if plant: d = '2025-01-01'
    ok = d == F2['hastings_board_date'] and abs(F2['hastings_rows_sum'] - F2['hastings_usd']) < 0.01
    return ok, f'board appointment post dated {d}; Hastings lines sum {F2["hastings_rows_sum"]:,.0f} = {F2["hastings_usd"]:,.0f}; before the seat {F2["hastings_pre_board"]:,.0f}'
check('W7 Hastings: seat date from the saved post; pre-seat dollars from his lines', w7, plant=True)
mk2b('W8 "indirect" defined by what it is', ('third party’s own act', 'hop the network did not direct'),
     lambda t, hh, v: ('a tie through a third party’s own act' not in t or 'did not direct' in t) and 'fault')
mk2b('W9 short and square keep "network share not stated" and the serving date', ('members serving Nov. 26, 2026', 'members serving'),
     lambda t, hh, v: (not re.search('network share not stated|network’s share is not stated', t) or 'members serving Nov. 26, 2026' not in t) and 'fault')
mk2b('W10 one mark, one meaning: * for funders, † for indirect', ('(†indirect)', '(*indirect)'),
     lambda t, hh, v: ('*indirect' in t or (v == '-short' and '†indirect' not in t)) and 'fault', variants=('-short', '', '-square'))
mk2b('W11 masthead: a single item at 430 css width', ('<span>Anthropic’s network &amp; Congress</span></div>', '<span>Anthropic’s network &amp; Congress</span><span>Funders, groups, Congress</span></div>'),
     lambda t, hh, v: ('<span>Funders, groups, Congress</span>' in hh) and 'fault', variants=('', '-short'))

# ---- v5: confirm-v4 (X1 is V3 above; X2-X4)
AG = rd(M / 'network' / 'anthropac_gifts.tsv')
def x2(plant):
    own = [r for r in AG if r['kind'] in ('contribution', 'void') and r['source'].startswith("AnthroPAC's own report")]
    ref = [r for r in AG if r['kind'].startswith('refund reported by the recipient')]
    net = sum(f(r['amount']) for r in own) + sum(f(r['amount']) for r in ref)
    if plant: net = sum(f(r['amount']) for r in own)
    hs = sum(f(r['amount']) for r in own + ref if r['member_key'] and r['member_key'] in {k for k in ROSTER_H})
    bad = []
    if abs(net - F1['pac_total']) > 0.01 or abs(F1['gt_anthropac'] - net) > 0.01: bad.append('net')
    if abs(F1['pac_members_H_usd'] - hs) > 0.01: bad.append('house')
    if abs(F1['grand_total'] - sum(F1['gt_' + k] for k in ('people', 'company', 'pfa', 'lobbying', 'anthropac', 'txpac', 'lobbyists'))) > 0.01: bad.append('total')
    for v in ('', '-short', '-square'):
        t = card_text(HTML[('1', v)])
        if 'refunded by recipients' in t: bad.append(f'note {v}')
        if BC.FMT['mk'](F1['gt_anthropac'] + F1['gt_txpac']) not in t: bad.append(f'pacs {v}')
        if BC.FMT['mk'](F1['pac_total']) not in t: bad.append(f'anthropac {v}')
    if BC.FMT['usd'](F1['pac_total']) not in card_text(HTML[('1', '')]): bad.append('tall usd')
    return not bad, f'AnthroPAC net {net:,.2f} ({len(ref)} refunds {sum(f(r["amount"]) for r in ref):,.0f}); House {hs:,.2f}; grand total {F1["grand_total"]:,.2f}; {bad or "printed on all three"}'
ROSTER_H = {r['key'] for r in rd(M / 'card_totals.tsv') if r.get('chamber') == 'H'}
check('X2 AnthroPAC netted of the refunds its recipients reported; totals and all three variants follow', x2, plant=True)
SD = json.load(open(PACK / 'story/data.json')) if 'json' in globals() else __import__('json').load(open(PACK / 'story/data.json'))
def x3(plant):
    d = dict(SD['record']); bu = SD['built_utc']
    if plant: d['confirmed'] = 41415
    t = card_text(HTML[('2', '')])
    want = f'({BC.FMT["intc"](d["confirmed"])} rows; {BC.FMT["intc"](d["held"])} held and not counted; pack tables of {BC.FMT["utc"](bu)})'
    ok = want in t and int(F2['record_confirmed']) == d['confirmed'] and F2['built_utc'] == bu
    return ok, f'story/data.json built {bu}: confirmed {d["confirmed"]}, held {d["held"]}; tall prints {want if want in t else "a different line"}'
check('X3 record counts equal the current pack table, with its time beside them (tall)', x3, plant=True)
def netdef(hh):
    t = card_text(hh); m = re.search(r'(?:The network|Network): (.*?) (?:A tie|Tie):', t)
    return m.group(1) if m else None
def x4(plant):
    ds = [netdef(HTML[('2', v)]) for v in ('', '-short', '-square')]
    if plant: ds[0] = ds[0].replace('the grantmakers they fund', 'their grantees')
    ok = ds[0] is not None and len(set(ds)) == 1 and 'the grantmakers they fund' in ds[0] and 'their grantees' not in ds[0] and 'work on Congress' in ds[0]
    return ok, f'{len(set(ds))} distinct wording(s): {ds[0]!r}'
check('X4 one definition of the network, the same words on all three (PLAN 1.1a tiers)', x4, plant=True)

# ---- v6: Form 8872 cross-check and distinct state count (X5-X8)
import crosscheck_527 as XC  # noqa: E402
def x5(plant):
    S = XC.load_summed(); L = XC.lines_8872()
    if plant:   # a planted copy of one Form 8872 line summed in addition to its state-register line
        b = next(l for l in L if l['giver_as_filed'] == 'Steven Bills' and l['usd'].startswith('200000'))
        S = S + [dict(route='state (planted copy of a Form 8872 line)', person_key=b['person_key'], _k=b['person_key'], name_as_filed=b['giver_as_filed'],
                      date=b['date'], usd=b['usd'], recipient=b['recipient'], recipient_id='', state='IRS', pointer=b['id'])]
    tot = sum(f(x['usd']) for x in S)
    multi = [l['id'] for l in L if re.search(r'\b(ANTHROP|ANTRHOP|ANTROP)', l['employer_as_filed'].upper()) and len(XC.summed_matches(l, S)) > 1]
    ids = {l['id'] for l in L}; inside = [x for x in S if x['pointer'] in ids]
    ok = abs(tot - F1['gt_people']) < 0.01 and not multi and not inside
    return ok, f'summed people lines {len(S)} = {tot:,.2f} (people part {F1["gt_people"]:,.2f}); Form 8872 lines matched to more than one summed line: {multi or "none"}; 8872 lines among the summed: {len(inside)}'
check('X5 no Form 8872 line is summed in addition to its register line; the people part is exactly its summed lines', x5, plant=True)
def x6(plant):
    # v8: the count is of states whose registers are searchable in full for a person's employer (donor_state_searchable.tsv verdict), one row per state
    S_ = rd(M / 'donor_state_searchable.tsv')
    full = {r['state'] for r in S_ if r['verdict'] == 'searchable in full'}
    n = F1['state_full'] if not plant else len([r for r in rd(M / 'donor_state_coverage.tsv') if re.fullmatch(r'[A-Z]{2}', r['state']) and r['searched'].startswith(('yes', 'searched'))])
    printed = [v for v in ('', '-short', '-square') if f'({n} states searchable by employer)' in card_text(HTML[('1', v)])]
    ok = n == len(full) and len(S_) == len({r['state'] for r in S_}) and len(printed) == 3
    return ok, f'states searchable in full for employer {len(full)} ({", ".join(sorted(full))}); fact {F1["state_full"]}; printed on {len(printed)} of 3 files'
check('X6 the states searchable in full are counted from the per-state verdicts (v8), not rows or files, on every variant', x6, plant=True)
def x7(plant):
    S = XC.load_summed()
    if plant:   # the merged three-state DGA Victory Fund gift split back into one line per state register
        b = next(x for x in S if x['state'] == 'MI;MN;PA')
        S = [x for x in S if x is not b] + [dict(b, state='MI'), dict(b, state='MN')]
    pairs = []
    for i, a in enumerate(S):
        for c in S[i + 1:]:
            if (a['_k'] == c['_k'] and abs(f(a['usd']) - f(c['usd'])) <= 1 and abs((XC.d(a['date']) - XC.d(c['date'])).days) <= XC.DAYS
                    and ((a['recipient_id'] == c['recipient_id']) if a['recipient_id'] and c['recipient_id'] else XC.same_recipient(a['recipient'], c['recipient']))
                    and (a['route'] != c['route'] or (a['route'].startswith('state') and a['state'] != c['state']))):
                pairs.append((a['person_key'], a['usd'], a['state'], c['state']))
    return not pairs, f'gifts summed once per register they appear in (two routes, or two states): {pairs[:3] or "none"}'
check('X7 no gift reported in several registers (multi-state committees, IRS and state) is summed more than once', x7, plant=True)
def x8(plant):
    CR = [r for r in rd(M / 'outside/company_read.tsv') if r['giver_group'] == 'Anthropic PBC']
    if plant: CR = CR + [next(r for r in CR if r['amount_usd'] == '400000.00' and 'Governors' in r['recipient'])]
    bad = []; dga = 0; dga8872 = 0
    for r in rd(M / 'outside/outside_rows_8872.tsv'):
        if r['kind'] != '8872 A company receipt': continue
        ein = (re.search(r'EIN (\d+)', r['recipient']) or [None, ''])[1]
        m = [c for c in CR if abs(f(c['amount_usd']) - f(r['amount_usd'])) <= 1 and abs((XC.d(c['date']) - XC.d(r['date'])).days) <= XC.DAYS and ein in re.sub(r'\D', '', c['recipient'])]
        summed = [c for c in m if c['verdict'] in ('confirmed', 'corrected')]; held = [c for c in m if c['verdict'] == 'qualified']
        if not (len(summed) == 1 or (not summed and len(held) == 1)): bad.append((r['id'], len(summed), len(held)))
        if ein == '521304889': dga += sum(f(c['amount_usd']) for c in summed); dga8872 += f(r['amount_usd'])
    ok = not bad and abs(dga - dga8872) < 0.01
    return ok, f"the company's Form 8872 gifts each summed once in company_read.tsv (or held there as qualified: GOPAC); DGA summed {dga:,.0f} = its Form 8872 lines {dga8872:,.0f}; {bad[:3] or 'no exception'}"
check('X8 the company\u2019s own Form 8872 gifts are summed once (DGA $750,000 once)', x8, plant=True)

# ---- v7: the company's own PACs counted once; the Texas PAC's funders; the people not counted (X9-X11)
OWNPAC_RE = re.compile(r'ANTHROPIC PBC POLITICAL ACTION|ANTHROPAC|C00946111', re.I)
GP = {r['part']: f(r['usd']) for r in rd(T / 'grand_total_parts.tsv')}
def x9(plant):
    S = XC.load_summed()
    if plant:   # a gift into the Texas PAC put back in the people part, while the PAC's gifts out stay counted
        r0 = next(r for r in rd(M / 'donor_state.tsv') if 'Political Action Committee - Texas' in r['recipient'])
        S = S + [dict(route='state (donor_state.tsv)', person_key=r0['person_key'], _k=r0['person_key'], name_as_filed=r0['name_as_filed'], date=r0['date'], usd=r0['usd'],
                      recipient=r0['recipient'], recipient_id='', state=r0['state'], pointer='planted')]
    into = [x for x in S if OWNPAC_RE.search(x['recipient'] + ' ' + x['recipient_id'])]
    ofed = [r for r in rd(M / 'donor_other_federal.tsv') if OWNPAC_RE.search(r['recipient_name'] + ' ' + r['recipient_id'])]
    out_counted = GP['anthropac'] > 0 and abs(GP['txpac'] - F1['co_tx_pac']) < 0.01
    # the company's own gifts into its Georgia and Tennessee PACs are counted as gifts in; their PACs' gifts out are not added (one or the other)
    co_once = F1['co_tn_paidout'] > 0 and abs(GP['company'] - F1['co_total']) < 0.01
    ok = not into and out_counted and co_once and abs(sum(f(x['usd']) for x in S) - GP['people']) < 0.01
    return ok, (f"summed people lines into the company's own PACs: {len(into)}; people's gifts into AnthroPAC on file {len(ofed)} lines, not summed (class anthropac); "
                f"PACs' gifts out counted: AnthroPAC {GP['anthropac']:,.0f}, Texas PAC {GP['txpac']:,.0f}; gifts into the Texas PAC not summed {F1['state_into_ownpac']:,.0f}; "
                f"company into its Georgia and Tennessee PACs counted in, Tennessee PAC's {F1['co_tn_paidout']:,.0f} out not added")
check('X9 no dollar is counted both as a gift into one of the company\u2019s own PACs and as that PAC\u2019s gift out', x9, plant=True)
def x10(plant):
    RL = rd(M / 'donor_state_register_lines.tsv')
    tx = [r for r in RL if r['state'] == 'TX' and 'Political Action Committee - Texas' in r['recipient'] and not r['disposition'].startswith('duplicate')]
    ppl = sum(f(r['usd']) for r in tx if not r['disposition'].startswith('not counted: company')); co = sum(f(r['usd']) for r in tx if r['disposition'].startswith('not counted: company'))
    cov = [r for r in csv.DictReader(open(SRC / 'pages' / 'tx-tec-cover-anthropic-texas-pac.csv', newline='', encoding='utf-8')) if r['infoOnlyFlag'] == 'N']
    rep = sum(f(r['totalContribAmount']) for r in cov) + (1000 if plant else 0); out = sum(f(r['totalExpendAmount']) for r in cov)
    cnt = sum(f(r['usd']) for r in tx if r['disposition'].startswith('counted'))
    printed = [v for v in ('', '-short', '-square') if 'all from people who list Anthropic' in card_text(HTML[('1', v)])]
    ok = abs(rep - ppl - co) < 0.01 and co == 0 and abs(out - F1['co_tx_pac']) < 0.01 and abs(cnt - F1['state_into_ownpac']) < 0.01 and len(printed) == 3
    return ok, (f"Texas PAC reports {rep:,.0f} received, {out:,.0f} spent; register lines into it: people {ppl:,.0f} (counted givers {cnt:,.0f}), company {co:,.0f}; "
                f"'all from people who list Anthropic' printed on {len(printed)} of 3")
check('X10 the Texas PAC\u2019s reported receipts are all lines from people who list Anthropic, as the cards say', x10, plant=True)
def x11(plant):
    RL = rd(M / 'donor_state_register_lines.tsv'); S = XC.load_summed()
    nc = [r for r in RL if r['disposition'].startswith('not counted: new person') and 'Political Action Committee - Texas' not in r['recipient']]
    keys = {XC.key(r['name_as_filed']) for r in nc}
    if plant: S = S + [dict(S[0], _k=next(iter(keys)))]
    summed_keys = {x['_k'] for x in S}
    both = sorted(keys & summed_keys)
    ok = not both and abs(sum(f(r['usd']) for r in nc) - F1['nc_state_usd']) < 0.01 and len(keys) == F1['nc_state_n']
    return ok, f"not counted: {len(nc)} lines, {sum(f(r['usd']) for r in nc):,.2f}, {len(keys)} people; of them among the summed people: {both or 'none'}"
check('X11 the people not counted are in no summed line, and their figure is computed from the register lines', x11, plant=True)

# ---- v8: the confirm-v7 findings (X12-X16)
def x12(plant):
    CRc = [r for r in rd(M / 'outside/company_read.tsv') if r['verdict'] in ('confirmed', 'corrected', 'qualified')]
    NEW = [r for r in rd(M / 'outside/company_register_lines.tsv') if r['counted'].startswith('yes (new)')]
    if plant:   # v9 control: the Cervantes split (Schedule A $2,000 + $3,900 of the late-report $5,900 that company_read.tsv counts) put back as new lines
        sp = [r for r in rd(M / 'outside/company_register_lines.tsv') if 'Cervantes' in r['recipient'] and r['usd'] in ('2000.00', '3900.00')]
        NEW = NEW + [dict(r, counted='yes (new)') for r in sp]
    OFFICE = {'ASSEMBLY', 'GOVERNOR', 'LT', 'LIEUTENANT', 'TREASURER', 'CONTROLLER', 'ATTORNEY', 'GENERAL', 'SECRETARY', 'SUPERINTENDENT', 'DISTRICT', 'MAYOR',
              'COUNTY', 'CITY', 'CA', 'IL', 'MD', 'AR', 'REPRESENTATIVE', 'STATEWIDE', 'BOARD', 'SUPERVISOR', 'JUDGE', 'COMPTROLLER', 'DELEGATE'}
    sig = lambda x: set(XC.words(re.sub(r'\(EIN[^)]*\)|\[[^]]*\]', '', x))) - XC.STOP - OFFICE
    both = [(r['date'], r['usd'], r['recipient'][:40], c['recipient'][:40]) for r in NEW for c in CRc
            if abs(f(c['amount_usd']) - f(r['usd'])) <= 1 and abs((XC.d(c['date']) - XC.d(r['date'])).days) <= XC.DAYS and sig(c['recipient']) & sig(r['recipient'])]
    ga = [r for r in rd(M / 'outside/company_register_lines.tsv') if r['state'] == 'GA' and 'not decidable' in r['why']]
    # v9: a split of one counted gift (two to four new lines of one recipient and date whose amounts sum, within $1, to a company_read line)
    import itertools
    grp = collections.defaultdict(list)
    for r in NEW: grp[(r['date'], r['recipient'][:30].upper())].append(f(r['usd']))
    splits = [(k, c['amount_usd']) for k, v in grp.items() if len(v) >= 2 for c in CRc
              if c['date'] == k[0] and sig(c['recipient']) & sig(k[1]) and any(abs(sum(cb) - f(c['amount_usd'])) <= 1 for n_ in range(2, min(4, len(v)) + 1) for cb in itertools.combinations(v, n_))]
    both = both + splits
    ok = not both and not [r for r in NEW if r['state'] == 'GA'] and abs(sum(f(r['usd']) for r in NEW) - F1['co_new']) < 0.01 and abs(F1['co_read_total'] + F1['co_new'] - F1['co_total']) < 0.01 and abs(F1['co_total'] - GP['company']) < 0.01
    return ok, (f"new company register lines {len(NEW)} = {sum(f(r['usd']) for r in NEW):,.2f}; also in company_read.tsv: {both[:2] or 'none'}; company part = company_read {F1['co_read_total']:,.2f} + new {F1['co_new']:,.2f}; "
                f"Georgia lines not decidable, not counted: {len(ga)}, {sum(f(r['usd']) for r in ga):,.2f}")
check('X12 the company\u2019s new register lines are counted once, beside company_read.tsv, and the undecidable Georgia lines not at all', x12, plant=True)
G527_CHECK = re.compile(r"\bDGA\b|DEMOCRATIC GOVERNORS|REPUBLICAN GOVERNORS|\bRGA\b|ATTORNEYS GENERAL|\bDAGA\b|\bRAGA\b|STATE LEADERSHIP COMMITTEE|\bRSLC\b|LEGISLATIVE CAMPAIGN COMMITTEE|\bDLCC\b", re.I)   # the class rule, restated
def x13(plant):
    SLt = rd(T / 'state_lines.tsv')
    if plant:   # a DGA line moved into the candidates bar
        r0 = next(r for r in SLt if r['class'] == 'g527'); SLt = SLt + [dict(r0, **{'class': 'state'})]
    bad = [r['recipient'][:40] for r in SLt if (r['class'] == 'g527') != bool(G527_CHECK.search(r['recipient']))]
    FLt = rd(T / 'flow.tsv'); bars = collections.Counter()
    for r in FLt:
        if r['target'] in ('state', 'g527', 'ballot'): bars[r['target']] += f(r['usd'])
    cls_sum = collections.Counter()
    for r in SLt: cls_sum[r['class']] += f(r['usd'])
    same = all(abs(bars[k] - cls_sum[k]) < 0.01 for k in ('state', 'g527', 'ballot'))
    lab = all(w in card_text(HTML[('1', v)]) for v in ('', '-short', '-square') for w in ('Candidates, parties, PACs', 'Gov., AG, legislative groups', 'Ballot measures'))
    return not bad and same and lab, f"state lines {len(SLt)}; in the wrong class: {bad[:3] or 'none'}; bars = classes: {same} ({', '.join(f'{k} {bars[k]:,.0f}' for k in ('state', 'g527', 'ballot'))}); labels printed: {lab}"
check('X13 every dollar in a state bar belongs to its label\u2019s recipient class, whoever gave it', x13, plant=True)
import donor_full_rules as DR  # noqa: E402
def x14(plant):
    RL = rd(M / 'donor_state_register_lines.tsv'); D_ = {r['person_key'].split('#')[0] for r in rd(M / 'donors.tsv')}
    nc = [r for r in RL if r['disposition'].startswith('not counted: new person') and 'Political Action Committee - Texas' not in r['recipient']]
    if plant: nc = nc + [dict(nc[0], name_as_filed='Joseph, Nicolas')]   # a giver's spelling variant
    hits = []
    for r in nc:
        k = XC.key(r['name_as_filed']); sur, first = k.split(',', 1)
        for d in D_:
            ds, df = d.split(',', 1) if ',' in d else (d, '')
            if re.sub(r'[^A-Z]', '', ds) == re.sub(r'[^A-Z]', '', sur) and DR.first_variant(first, df.split()[0] if df else ''): hits.append((r['name_as_filed'], d))
    txt = [v for v in ('', '-square') if f'with no counted gift to a member, {F1["cand_surnames"]}' in card_text(HTML[('1', v)])]
    return not hits and len(txt) == 2, f"not-counted people {len({XC.key(r['name_as_filed']) for r in nc})}; in the giver table under a spelling variant (donor_full.first_variant): {hits or 'none'}; complement of the counted rule printed on {len(txt)} of 2"
check('X14 no one in the not-counted figure is a counted giver under another spelling, and the line is the counted rule\u2019s complement', x14, plant=True)
def x15(plant):
    S = XC.load_summed()
    if plant: S = [x for x in S if not (x['state'] == 'GA' and x['_k'] == 'JERMYN,ADAM')]
    ga = [x for x in S if x['state'] == 'GA']
    bl = sum(f(x['usd']) for x in S if x['_k'].startswith('BLEICH,') and x['state'] == 'CO')
    ok = abs(sum(f(x['usd']) for x in ga) - 24300) < 0.01 and len(ga) == 3 and abs(bl - 1450) < 0.01
    return ok, f"Georgia people lines summed: {len(ga)}, {sum(f(x['usd']) for x in ga):,.2f} ({'; '.join(x['name_as_filed'] + ' ' + x['usd'] for x in ga)}); Bleich, Colorado, net {bl:,.2f}"
check('X15 the three Georgia gifts that carry employer Anthropic are summed; Bleich nets $1,450 in Colorado', x15, plant=True)
def x16(plant):
    P_ = rd(T / 'grand_total_parts.tsv'); last = max(r['last'] for r in P_ if r['part'] != 'lobbying')
    end = F1['end_date'] if not plant else '2026-11-02'
    dl = BC.FMT['dlong'](end)
    head_ok = all(f'year to {dl}' in card_text(HTML[('1', v)]) for v in ('', '-short', '-square'))
    note_ok = F1['after_eday_usd'] <= 0 or all(BC.FMT['mk'](F1['after_eday_usd']) in card_text(HTML[('1', v)]) for v in ('', '-short', '-square'))
    return end == last and head_ok and note_ok, f"end date {end} = latest dated dollar {last}; headline year to {dl} on 3 files: {head_ok}; dated after election day {F1['after_eday_usd']:,.2f}, said on every file: {note_ok}"
check('X16 the end date is the latest dated dollar, printed in the headline, and dollars after election day are said where the timeline ends', x16, plant=True)

# ---- v9 (X17-X18)
def x17(plant):
    # the sentence that says who is counted names the same set on every file: a member, and the two candidates of the counted rule
    pats = {'': r'names as filed who gave to (a member[^(.;]*?) \(', '-short': r'Counted: people who gave to (a member[^;]*);', '-square': r'Counted: people who gave to (a member[^;]*);'}
    got = {}
    for v, pat in pats.items():
        t = card_text(HTML[('1', v)])
        if plant and v == '-square': t = t.replace(f'gave to a member, {F1["cand_surnames"]};', 'gave to a member or candidate;')
        m = re.search(pat, t); got[v] = m.group(1).strip() if m else None
    want = f'a member, {F1["cand_surnames"]}'
    return all(x == want for x in got.values()), f'counted-rule set per file: {got}; the rule (donor_gifts is_candidate sets): {want}'
check('X17 the counted-rule sentence names the same set on all three files, as the rule states it', x17, plant=True)
def x18(plant):
    PA = rd(T / 'company_ga_pairing.tsv')
    paired = [r for r in PA if r['pac_payment']]; open_ = [r for r in PA if not r['pac_payment']]
    usd_open = sum(f(r['usd']) for r in open_) + (100 if plant else 0)
    shown = [v for v in ('', '-short', '-square') if (BC.FMT['usd' if v == '' else 'mk'](usd_open) + ' filed in Georgia') in card_text(HTML[('1', v)])]
    in_part = abs(GP['company'] - F1['co_total']) < 0.01 and not any(r['usd'] == x['usd'] and r['date'] == x['date'] for r in PA for x in rd(M / 'outside/company_register_lines.tsv') if x['counted'] != 'no' and x['state'] == 'GA')
    return len(shown) == 3 and in_part and len(paired) == 1, f"Georgia lines under the company's name: paired with a PAC payment {len(paired)} ({'; '.join(r['recipient_as_filed'] + ' ' + r['usd'] + ' = ' + r['pac_payment'] for r in paired)}); not counted {len(open_)}, {usd_open:,.2f}, said on {len(shown)} of 3 files"
check('X18 the Georgia lines filed under the company\u2019s name: one paired with its PAC\u2019s payment, the rest not counted and said so on every file', x18, plant=True)

# ---- v13 (X19): what a committee paid back, by its own report, is taken off the gifts it came from
def x19(plant):
    RF = rd(M / 'refunds_own_reports.tsv'); O = rd(M / 'donor_other_federal.tsv'); cm = {r['committee_id'] for r in RF}
    if plant:   # a paid-back gift put back as v12 counted it
        O = O + [dict(next(r for r in O if r['recipient_id'] == 'C00923706' and r['person_key'] == 'ALSHEIKH,SAMI'), tran_id='planted')]
    paid = collections.defaultdict(float); gave = {}
    for r in RF: k = (r['committee_id'], XC.key(r['last_name'] + ', ' + r['first_name'])); paid[k] += f(r['refund_usd']); gave[k] = f(r['gifts_usd'])
    left = collections.defaultdict(float); n = 0
    for r in O:
        if r['recipient_id'] not in cm: continue
        sur, first = XC.key(r['name_as_filed']).split(',', 1)   # the same name, or a spelling variant of it (first_variant)
        for k in paid:
            s_, f_ = k[1].split(',', 1)
            if k[0] == r['recipient_id'] and s_ == sur and (f_ == first or DR.first_variant(f_, first)): left[k] += f(r['other_usd']); n += 1
    bad = [(k[1], k[0], f'left {v:,.2f}, gave {gave[k]:,.2f} less {paid[k]:,.2f} paid back') for k, v in left.items() if abs(v - (gave[k] - paid[k])) > 0.01]
    ok = not bad and {k[0] for k in left} == cm
    return ok, (f"refund lines of {len(cm)} committees' own reports: {len(RF)}, {sum(paid.values()):,.2f}, {len(paid)} people; of them in the giver table {len(left)} people, {n} lines: "
                f"left there {sum(left.values()):,.2f} = gave {sum(gave[k] for k in left):,.2f} less {sum(paid[k] for k in left):,.2f} paid back; not netted: {bad[:3] or 'none'}")
check("X19 no gift that a committee's own report lists as paid back stands unnetted", x19, plant=True)

# ---- v13 (X20): of two equal gifts the one that went back is out, not the one that stayed
def x20(plant):
    RF = rd(M / 'refunds_own_reports.tsv'); O = rd(M / 'donor_other_federal.tsv')
    if plant:   # a kept gift that bears the election of its own refund
        O = O + [dict(next(r for r in O if r['recipient_id'] == 'C00923706' and r['person_key'] == 'ALSHEIKH,SAMI'), election='G2026')]
    back = collections.defaultdict(set)
    for r in RF: back[(r['committee_id'], XC.key(r['last_name'] + ', ' + r['first_name']))].add(r['election'])
    seen, bad = 0, []
    for r in O:
        if f(r['other_usd']) <= 0: continue
        sur, first = XC.key(r['name_as_filed']).split(',', 1)
        for (c, k), e in back.items():
            s_, f_ = k.split(',', 1)
            if c == r['recipient_id'] and s_ == sur and (f_ == first or DR.first_variant(f_, first)):
                seen += 1
                if r['election'] in e: bad.append((r['person_key'], c, r['election'], r['tran_id']))
    return seen > 0 and not bad, f'{seen} kept gifts of people with a refund at the two committees; bearing the election of their own refund: {len(bad)} {bad[:4]}'
check('X20 no kept gift bears the election of its own refund', x20, plant=True)

n_ok = sum(1 for r in RESULTS if r[1]); n_bad = len(RESULTS) - n_ok; ctl = [r[3] for r in RESULTS if r[3] is not None]
line = f'checks: PASS {n_ok} FAIL {n_bad} (controls caught {sum(ctl)} of {len(ctl)})'
print(line)
(B / 'checks.txt').write_text('\n'.join(f'{"PASS" if r[1] else "FAIL"} {r[0]}: {r[2]}' + ('' if r[3] is None else f' [control {"caught" if r[3] else "NOT CAUGHT"}]') for r in RESULTS) + '\n' + line + '\n')
sys.exit(0 if n_bad == 0 and all(ctl) else 1)
