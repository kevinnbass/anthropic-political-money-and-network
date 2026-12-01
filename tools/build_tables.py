"""One card: Anthropic's money in Congress. Builds tables/ from the project's tables (read only).
Run: python3 -I tools/build_tables.py   (from anywhere; paths are absolute)
Writes tables/facts.tsv (key, value, source, how), flow.tsv, monthly.tsv, top_members.tsv, givers_top.tsv,
lobbying_spend.tsv, superpacs.tsv, reconcile.tsv, inputs.tsv (sha256 of every input).
Every number the card prints comes from facts.tsv or one cell of these tables."""
import csv, hashlib, json, re, collections
from pathlib import Path
from datetime import date
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ROOT, T, M, REPO, LAKE, SRC  # noqa: E402
import donor_full_rules as DFR  # noqa: E402
T.mkdir(parents=True, exist_ok=True)
IN = {
 'donor_gifts': M / 'donor_gifts.tsv', 'card_totals': M / 'card_totals.tsv', 'rankings': M / 'rankings.tsv',
 'donors': M / 'donors.tsv', 'donor_other_federal': M / 'donor_other_federal.tsv', 'donor_superpac': M / 'donor_superpac.tsv',
 'donor_state': M / 'donor_state.tsv', 'donor_state_coverage': M / 'donor_state_coverage.tsv',
 'donor_state_register_lines': M / 'donor_state_register_lines.tsv', 'donor_state_searchable': M / 'donor_state_searchable.tsv',
 'company_register_lines': M / 'outside' / 'company_register_lines.tsv',
 'anthropac_gifts': M / 'network' / 'anthropac_gifts.tsv', 'lob_named': M / 'lobbyists' / 'lob_named.tsv',
 'network_receipts': M / 'network' / 'receipts.tsv', 'network_members': M / 'network' / 'members_summary.tsv',
 'lobbying_spend': REPO / 'lobbying' / 'rows' / 'lobbying_spend.tsv', 'pfa_funding': REPO / 'ads_key' / 'rows' / 'pfa_funding.tsv',
 'reattributions': M / 'reattributions_applied.tsv',
 'net_receipts': M / 'network' / 'receipts.tsv', 'company_read': M / 'outside' / 'company_read.tsv', 'company_read_totals': M / 'outside' / 'company_read_totals.tsv',
}
def rd(k): return list(csv.DictReader(open(IN[k], newline='', encoding='utf-8'), delimiter='\t'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def f(x): return float(x or 0)
FACTS = []
def fact(k, v, src, how):
    if isinstance(v, float): v = round(v, 6) if abs(v) < 1.5 else round(v, 2)
    FACTS.append((k, v, src, how)); return v
def wtsv(name, cols, rows):
    with open(T / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(cols)
        for r in rows: w.writerow([r[c] for c in cols] if isinstance(r, dict) else r)
def anth(s): return bool(re.search(r'ANTHROP|ANTRHOP|ANTROP', (s or '').upper()))

# ------------------------------------------------------------ 1. the 124 people's counted gifts to members and two candidates
G = rd('donor_gifts')
tot = fact('emp_total', sum(f(r['usd']) for r in G), 'donor_gifts.tsv', 'sum usd, all 1,424 counted lines (535 sets)')
fact('emp_lines', len(G), 'donor_gifts.tsv', 'rows')
fact('emp_people', len({r['person_key'] for r in G}), 'donor_gifts.tsv', 'distinct person_key')
ds = sorted(r['date'] for r in G); fact('emp_first', ds[0], 'donor_gifts.tsv', 'min date'); fact('emp_last', ds[-1], 'donor_gifts.tsv', 'max date')
fact('emp_pre2025', sum(f(r['usd']) for r in G if r['date'] < '2025-01-01'), 'donor_gifts.tsv', 'sum usd date < 2025-01-01')
fact('emp_pre2025_lines', sum(1 for r in G if r['date'] < '2025-01-01'), 'donor_gifts.tsv', 'rows date < 2025-01-01')
fact('emp_2026', sum(f(r['usd']) for r in G if r['date'] >= '2026-01-01'), 'donor_gifts.tsv', 'sum usd date >= 2026-01-01')
cand = [r for r in G if r['is_candidate'] == 'yes']; mem = [r for r in G if r['is_candidate'] != 'yes']
fact('emp_members', sum(f(r['usd']) for r in mem), 'donor_gifts.tsv', 'sum usd, is_candidate blank (serving members)')
fact('emp_cands', sum(f(r['usd']) for r in cand), 'donor_gifts.tsv', 'sum usd, is_candidate yes (Wiener, El-Sayed)')
for ch in 'SH':
    for p in 'DRI':
        fact(f'emp_{ch}_{p}', sum(f(r['usd']) for r in mem if r['chamber'] == ch and r['party'] == p), 'donor_gifts.tsv', f'sum usd chamber {ch} party {p}, serving')
    fact(f'emp_{ch}', sum(f(r['usd']) for r in mem if r['chamber'] == ch), 'donor_gifts.tsv', f'sum usd chamber {ch}, serving')
fact('emp_direct', sum(f(r['usd']) for r in G if r['basis_direct_joint'] == 'direct'), 'donor_gifts.tsv', 'basis_direct_joint = direct')
fact('emp_joint', sum(f(r['usd']) for r in G if r['basis_direct_joint'] == 'joint'), 'donor_gifts.tsv', 'basis_direct_joint = joint')
own = fact('emp_own', sum(f(r['own_reported_usd']) for r in G), 'donor_gifts.tsv', 'sum own_reported_usd (ended up with the member or candidate own committees)')
po = fact('emp_partyother', sum(f(r['attributed_party_other_usd']) for r in G), 'donor_gifts.tsv', 'sum attributed_party_other_usd (a joint committee passed it to a party or other committee)')
nr = fact('emp_noreport', sum(f(r['in_no_report_usd']) for r in G), 'donor_gifts.tsv', 'sum in_no_report_usd (in no recipient report yet)')
RKL = rd('rankings'); ROST = {}
for r in csv.DictReader([l for l in open(M.parent / 'roster_serving.csv', encoding='utf-8') if not l.startswith('#')]):
    if r['member_bioguide'] != 'VACANT': ROST[r['member_bioguide']] = r['party'][:1].upper()
for r in RKL:
    assert abs(f(r['own_doc']) + f(r['party_doc']) + f(r['other_doc']) + f(r['in_no_report']) - f(r['counted'])) < 0.01, r['key']
    r['_p'] = ROST.get(r['bioguide'], 'D' if r['key'] in ('wiener', 'elsayed') else '?')
assert not [r['key'] for r in RKL if r['_p'] == '?'], [r['key'] for r in RKL if r['_p'] == '?']
RS = lambda ch: [r for r in RKL if r['is_candidate'] != 'yes' and r['chamber'] == ch]
RC = [r for r in RKL if r['is_candidate'] == 'yes']
fact('set_own', sum(f(r['own_doc']) for r in RKL), 'rankings.tsv', 'sum own_doc, 535 sets (ended up with the member own committees, by the recipients reports)')
fact('set_party', sum(f(r['party_doc']) for r in RKL), 'rankings.tsv', 'sum party_doc (a joint committee passed it to a party committee)')
fact('set_other', sum(f(r['other_doc']) for r in RKL), 'rankings.tsv', 'sum other_doc (passed to another committee)')
fact('set_noreport', sum(f(r['in_no_report']) for r in RKL), 'rankings.tsv', 'sum in_no_report (no recipient report shows it yet)')
fact('set_counted', sum(f(r['counted']) for r in RKL), 'rankings.tsv', 'sum counted')
for ch in 'SH':
    fact(f'set_own_{ch}', sum(f(r['own_doc']) for r in RS(ch)), 'rankings.tsv', f'own_doc, chamber {ch}, serving')
    for p in 'DRI': fact(f'set_own_{ch}_{p}', sum(f(r['own_doc']) for r in RS(ch) if r['_p'] == p), 'rankings.tsv + roster_serving.csv', f'own_doc chamber {ch} party {p}')
fact('set_own_C', sum(f(r['own_doc']) for r in RC), 'rankings.tsv', 'own_doc, the two candidates')
for p in 'DRI':
    fact(f'set_party_{p}', sum(f(r['party_doc']) + f(r['other_doc']) for r in RKL if r['_p'] == p), 'rankings.tsv + roster', f'party_doc + other_doc, recipient party {p}')
    fact(f'set_noreport_{p}', sum(f(r['in_no_report']) for r in RKL if r['_p'] == p), 'rankings.tsv + roster', f'in_no_report, recipient party {p}')
fact('line_vs_set_moved', sum(abs(f(r['own_doc']) - sum(f(x['own_reported_usd']) for x in G if x['member_key'] == r['key'])) for r in RKL), 'rankings.tsv vs donor_gifts.tsv', 'dollars placed differently by set reading vs line reading (own)')
fact('line_vs_set_sets', sum(1 for r in RKL if abs(f(r['own_doc']) - sum(f(x['own_reported_usd']) for x in G if x['member_key'] == r['key'])) > 0.01 or abs(f(r['in_no_report']) - sum(f(x['in_no_report_usd']) for x in G if x['member_key'] == r['key'])) > 0.01), 'rankings.tsv vs donor_gifts.tsv', 'sets placed differently')
fact('emp_own_S', sum(f(r['own_reported_usd']) for r in mem if r['chamber'] == 'S'), 'donor_gifts.tsv', 'own_reported_usd, serving senators')
fact('emp_own_H', sum(f(r['own_reported_usd']) for r in mem if r['chamber'] == 'H'), 'donor_gifts.tsv', 'own_reported_usd, serving House')
fact('emp_own_C', sum(f(r['own_reported_usd']) for r in cand), 'donor_gifts.tsv', 'own_reported_usd, two candidates')
for p in 'DRI':
    for ch in 'SH':
        fact(f'emp_own_{ch}_{p}', sum(f(r['own_reported_usd']) for r in mem if r['chamber'] == ch and r['party'] == p), 'donor_gifts.tsv', f'own_reported_usd chamber {ch} party {p}')
    fact(f'emp_partyother_{p}', sum(f(r['attributed_party_other_usd']) for r in G if r['party'] == p), 'donor_gifts.tsv', f'attributed_party_other_usd, recipient party {p}')
    fact(f'emp_noreport_{p}', sum(f(r['in_no_report_usd']) for r in G if r['party'] == p), 'donor_gifts.tsv', f'in_no_report_usd, recipient party {p}')
fact('emp_own_C_D', sum(f(r['own_reported_usd']) for r in cand if r['party'] == 'D'), 'donor_gifts.tsv', 'own_reported_usd, candidates, D')
# gifts by month
mon = collections.Counter(); 
for r in G: mon[r['date'][:7]] += f(r['usd'])
months = []; y, m = 2025, 1
while (y, m) <= (2026, 11):
    k = f'{y}-{m:02d}'; months.append({'month': k, 'usd': round(mon.get(k, 0.0), 2)}); m += 1
    if m == 13: y, m = y + 1, 1
wtsv('monthly.tsv', ['month', 'usd'], months)
fact('emp_in_monthly_window', sum(x['usd'] for x in months), 'monthly.tsv', 'sum of months Jan 2025 - Nov 2026')
top3 = sorted(months, key=lambda x: -x['usd'])[:3]
fact('busy_top3_usd', sum(x['usd'] for x in top3), 'monthly.tsv', 'three largest months')
fact('busy3_share', sum(x['usd'] for x in top3) / tot, 'monthly.tsv / emp_total', 'three largest months over all counted dollars')
for i, x in enumerate(top3, 1): fact(f'busy{i}_month', x['month'], 'monthly.tsv', f'rank {i} month'); fact(f'busy{i}_usd', x['usd'], 'monthly.tsv', f'rank {i} month dollars')
fact('peak_month', top3[0]['month'], 'monthly.tsv', 'largest month'); fact('peak_usd', top3[0]['usd'], 'monthly.tsv', 'largest month dollars')
q3 = sum(x['usd'] for x in months if x['month'] in ('2026-07', '2026-08', '2026-09'))
fact('jul_sep26_usd', q3, 'monthly.tsv', 'July + Aug + Sept 2026'); fact('jul_sep26_share', q3 / tot, 'monthly.tsv', 'July-Sept 2026 share of all')
h1 = sum(x['usd'] for x in months if '2026-04' <= x['month'] <= '2026-10')
fact('apr_oct26_usd', h1, 'monthly.tsv', 'Apr-Oct 2026'); fact('apr_oct26_share', h1 / tot, 'monthly.tsv', 'Apr-Oct 2026 share')

# ------------------------------------------------------------ 2. members reached, concentration on the member side
C = rd('card_totals')
assert len(C) == 533
for ch, n in (('S', 100), ('H', 433)):
    rows = [r for r in C if r['chamber'] == ch]; assert len(rows) == n, (ch, len(rows))
    fact(f'reach_{ch}', sum(1 for r in rows if f(r['card_total']) > 0), 'card_totals.tsv', f'chamber {ch}, card_total > 0')
fact('reach_all', sum(1 for r in C if f(r['card_total']) > 0), 'card_totals.tsv', 'card_total > 0')
fact('reach_none', sum(1 for r in C if f(r['card_total']) == 0), 'card_totals.tsv', 'card_total = 0')
ct = sorted(C, key=lambda r: -f(r['card_total'])); msum = sum(f(r['card_total']) for r in C)
fact('ct_members_sum', msum, 'card_totals.tsv', 'sum card_total, 533')
fact('top10_members_usd', sum(f(r['card_total']) for r in ct[:10]), 'card_totals.tsv', 'ten largest')
fact('top10_members_share', sum(f(r['card_total']) for r in ct[:10]) / msum, 'card_totals.tsv', 'ten largest over 533 total')
fact('over100k', sum(1 for r in C if f(r['card_total']) > 100000), 'card_totals.tsv', 'card_total > 100,000')
half = 0; acc = 0
for r in ct:
    acc += f(r['card_total']); half += 1
    if acc >= msum / 2: break
fact('members_to_half', half, 'card_totals.tsv', 'fewest members holding half the 533 total')
top = []
for ch in 'SH':
    for r in [x for x in ct if x['chamber'] == ch][:5]:
        rk = [x for x in rd('rankings') if x['key'] == r['key']][0]
        top.append({'chamber': ch, 'key': r['key'], 'name': r['name'], 'usd': r['card_total'], 'people': r['people'], 'rank': r['rank'],
                    'party': next(x['party'] for x in G if x['member_key'] == r['key']), 'own_usd': rk['own_doc'], 'party_doc': rk['party_doc']})
wtsv('top_members.tsv', ['chamber', 'rank', 'key', 'name', 'party', 'usd', 'people', 'own_usd', 'party_doc'], top)
# the two candidate sets
RK = {r['key']: r for r in rd('rankings')}
for k in ('wiener', 'elsayed'): fact(f'cand_{k}', f(RK[k]['counted']), 'rankings.tsv', f'counted, {k}')

# ------------------------------------------------------------ 3. givers: concentration
D = rd('donors'); D.sort(key=lambda r: int(r['rank_dollars']))
fact('givers', len(D), 'donors.tsv', 'rows'); dsum = sum(f(r['dollars']) for r in D)
fact('donors_sum', dsum, 'donors.tsv', 'sum dollars')
for n in (1, 5, 10, 25):
    fact(f'top{n}_givers_usd', sum(f(r['dollars']) for r in D[:n]), 'donors.tsv', f'top {n} by dollars')
    fact(f'top{n}_givers_share', sum(f(r['dollars']) for r in D[:n]) / dsum, 'donors.tsv', f'top {n} share')
fact('givers_over100k', sum(1 for r in D if f(r['dollars']) >= 100000), 'donors.tsv', 'dollars >= 100,000')
fact('givers_under10k', sum(1 for r in D if f(r['dollars']) < 10000), 'donors.tsv', 'dollars < 10,000')
wtsv('givers_top.tsv', ['rank_dollars', 'name', 'dollars', 'members', 'rep_usd', 'dem_usd'], [{k: r[k] for k in ('rank_dollars', 'name', 'dollars', 'members', 'rep_usd', 'dem_usd')} for r in D[:5]])
fact('givers_both_parties', sum(1 for r in D if f(r['rep_usd']) > 0 and f(r['dem_usd']) > 0), 'donors.tsv', 'rep_usd > 0 and dem_usd > 0')
fact('givers_only_D', sum(1 for r in D if f(r['rep_usd']) == 0 and f(r['dem_usd']) > 0), 'donors.tsv', 'dem only')
fact('givers_only_R', sum(1 for r in D if f(r['rep_usd']) > 0 and f(r['dem_usd']) == 0), 'donors.tsv', 'rep only')

# ------------------------------------------------------------ 4. the same people, other federal committees 2025-26 (employer Anthropic as filed; refunds netted)
O = rd('donor_other_federal')
def keep(r):
    if r['period'] != '2025-26' or r['identity_class'] != 'firm': return False
    if f(r['other_usd']) < 0: return r['employer_differs'] in ('', '(blank)')       # a refund: netted
    return anth(r['employer_as_filed'])
OK = [r for r in O if keep(r)]
# v3 (audit read-v2-money 1): a line is dropped only on proven identity: (i) the same committee id, transaction id and filing number,
# or (ii) the same committee, giver, date and amount (within $1) with one transaction id contained in the other's. Of a pair, the net
# copy is kept where one copy's note says member shares of the gift are already counted (the joint-committee rule); otherwise the
# e-filing copy (cents as filed). Removed lines are kept in tables/fed_dupes_removed.tsv with the reason.
def _pair_keep(a, b):
    ma, mb = re.search(r'\$([\d,.]+) of this gift is counted as member shares', a['note'] or ''), re.search(r'\$([\d,.]+) of this gift is counted as member shares', b['note'] or '')
    sa, sb = (f(ma.group(1).replace(',', '')) if ma else 0), (f(mb.group(1).replace(',', '')) if mb else 0)
    if sa != sb: return (a, b, 'net copy kept: the other repeats member shares already counted') if sa > sb else (b, a, 'net copy kept: the other repeats member shares already counted')
    return (a, b, 'e-filing copy kept (cents as filed)') if a['source'].startswith('FEC e-filing') else (b, a, 'e-filing copy kept (cents as filed)')
DUP = []; _seen = {}
for r in OK:
    k1 = (r['recipient_id'], r['tran_id'], r['file_num'])
    if r['tran_id'] and k1 in _seen: DUP.append(_pair_keep(_seen[k1], r) + ('same committee, transaction id and filing',)); continue
    _seen[k1] = r
_byk = collections.defaultdict(list)
for r in OK: _byk[(r['recipient_id'], r['person_key'], r['date'])].append(r)
for v in _byk.values():
    for i in range(len(v)):
        for j in range(i + 1, len(v)):
            a, b = v[i], v[j]
            if (a['tran_id'], a['file_num']) != (b['tran_id'], b['file_num']) and a['tran_id'] and b['tran_id'] and abs(f(a['gross_usd']) - f(b['gross_usd'])) <= 1 and (a['tran_id'] in b['tran_id'] or b['tran_id'] in a['tran_id']):
                DUP.append(_pair_keep(a, b) + ('same committee, giver, date, amount; transaction id contained',))
# coordinator 2026-11-30: the shared table is deduplicated upstream (scripts/donor_full.py, rules R1/R1-amend/R2); this card applies
# no dedup of its own. The test above only detects: any pair found is listed and fails the checks (C14 requires zero).
OK = OK
wtsv('fed_dupes_removed.tsv', ['committee_id', 'tran_id', 'file_num', 'person_key', 'date', 'removed_usd', 'kept_usd', 'removed_source', 'reason', 'rule'],
     [{'committee_id': d[1]['recipient_id'], 'tran_id': d[1]['tran_id'], 'file_num': d[1]['file_num'], 'person_key': d[1]['person_key'], 'date': d[1]['date'],
       'removed_usd': d[1]['other_usd'], 'kept_usd': d[0]['other_usd'], 'removed_source': d[1]['source'], 'reason': d[2], 'rule': d[3]} for d in DUP])
fact('fed_dupes_removed_n', len(DUP), 'tables/fed_dupes_removed.tsv', 'duplicate pairs found on proven identity among kept lines (none dropped here; must be 0)')
fact('fed_dupes_removed_usd', sum(f(d[1]['other_usd']) for d in DUP), 'tables/fed_dupes_removed.tsv', 'their dollars')
left = [r for r in O if r['period'] == '2025-26' and not keep(r)]
fact('of_left_usd', sum(f(r['other_usd']) for r in left), 'donor_other_federal.tsv', 'lines not kept: lead only, counted by identity, or another employer as filed')
def cls(r):
    c, n = r['category'], r['recipient_name'].upper()
    if 'ANTHROPIC PBC POLITICAL ACTION' in n: return 'anthropac'
    if c == 'party committee': return 'party'
    if c.startswith('joint fundraising'): return 'jfc_other'
    if c in ('super PAC', 'hybrid PAC'): return 'superpac'
    if c.startswith('PAC'): return 'pac'
    if c.startswith('candidate who does not serve'): return 'noncand'
    if c.startswith('member or candidate-set'): return 'member_uncounted'
    return 'other'
by = collections.Counter(); nb = collections.Counter()
for r in OK: by[cls(r)] += f(r['other_usd']); nb[cls(r)] += 1
for k in ('anthropac', 'party', 'jfc_other', 'superpac', 'pac', 'noncand', 'member_uncounted', 'other'):
    fact(f'of_{k}', by[k], 'donor_other_federal.tsv', f'2025-26, firm, employer Anthropic as filed (refunds netted), class {k}')
def ptyp(n):
    n = n.upper()
    if re.search(r'DSCC|DCCC|DEMOCRATIC', n): return 'D'
    if re.search(r'NRSC|NRCC|REPUBLICAN', n): return 'R'
    return '?'
for p in 'DR?': fact(f'of_party_{p}', sum(f(r['other_usd']) for r in OK if cls(r) == 'party' and ptyp(r['recipient_name']) == p), 'donor_other_federal.tsv', f'party committees by name, {p}')
fact('of_party_nat', sum(f(r['other_usd']) for r in OK if cls(r) == 'party' and r['recipient_name'].upper() in ('DSCC', 'DCCC', 'NRSC', 'NRCC') or (cls(r) == 'party' and 'DNC SERVICES' in r['recipient_name'].upper())), 'donor_other_federal.tsv', 'national party committees (DSCC DCCC NRSC NRCC DNC)')
sp = collections.Counter(); spn = collections.Counter()
for r in OK:
    if cls(r) == 'superpac': sp[r['recipient_name']] += f(r['other_usd']); spn[r['recipient_name']] += 1
wtsv('superpacs.tsv', ['recipient', 'usd', 'lines'], [{'recipient': k, 'usd': round(v, 2), 'lines': spn[k]} for k, v in sp.most_common()])
fact('of_superpac_people', len({r['person_key'] for r in OK if cls(r) == 'superpac' and f(r['other_usd']) > 0}), 'donor_other_federal.tsv', 'distinct givers to super/hybrid PACs')
fact('of_superpac_top_name', sp.most_common(1)[0][0], 'superpacs.tsv', 'largest'); fact('of_superpac_top_usd', sp.most_common(1)[0][1], 'superpacs.tsv', 'largest usd')
# second way: donor_superpac.tsv 2025-26 rows with the same filter equal the super/hybrid class
SP2 = sum(f(r['other_usd']) for r in rd('donor_superpac') if r['period'] == '2025-26' and keep(r))
fact('superpac_second_way', SP2, 'donor_superpac.tsv', 'same filter, 2025-26')
# ------------------------------------------------------------ 5. state races
ST = rd('donor_state')
STk_all = [r for r in ST if r['identity_class'] == 'firm' and anth(r['employer_as_filed'])]
# v7: gifts INTO the company's own PACs are not in the people part, as for AnthroPAC since v1 (class 'anthropac' is not summed): the PAC's gifts
# out are counted (AnthroPAC; the Texas PAC), so the same money is counted once, where it leaves the PAC
OWNPAC = re.compile(r'ANTHROPIC PBC POLITICAL ACTION', re.I)
STk = [r for r in STk_all if not OWNPAC.search(r['recipient'])]
ST_OWN = [r for r in STk_all if OWNPAC.search(r['recipient'])]
fact('state_into_ownpac', sum(f(r['usd']) for r in ST_OWN), 'donor_state.tsv', "people's gifts into the company's own state PACs (the Texas PAC): not in the people part; the PAC's gifts out are counted")
fact('state_into_ownpac_n', len(ST_OWN), 'donor_state.tsv', 'their rows')
fact('state_usd', sum(f(r['usd']) for r in STk), 'donor_state.tsv', 'firm, employer Anthropic as filed')
fact('state_lines', len(STk), 'donor_state.tsv', 'rows')
sts = set()
for r in STk: sts.update(r['state'].split(';'))
fact('state_n', len(sts), 'donor_state.tsv', 'states with a kept gift')
fact('state_gov_usd', sum(f(r['usd']) for r in STk if r['governor'] == 'yes'), 'donor_state.tsv', 'governor = yes')
fact('state_first', min(r['date'] for r in STk), 'donor_state.tsv', 'min date'); fact('state_last', max(r['date'] for r in STk), 'donor_state.tsv', 'max date')
cov = rd('donor_state_coverage'); two = [r for r in cov if re.fullmatch(r'[A-Z]{2}', r['state'])]
def _cl(v): return 'full' if v.startswith(('yes', 'searched')) else 'part' if v.startswith('partly') else 'blocked' if v.startswith('blocked') else 'other'
# v8: whether a state is searchable in full for a PERSON'S EMPLOYER comes from donor_state_searchable.tsv (whole period on disk, employer box
# filled, every file read); one row per state; its verdict is counted as it stands (v5 counted rows, v6 distinct states of the coverage table,
# v7 (unpublished) distinct states with a file read whole)
SRCH = rd('donor_state_searchable')
assert len({r['state'] for r in SRCH}) == len(SRCH)
_v = lambda r: r['verdict']
fact('state_full', sum(1 for r in SRCH if _v(r) == 'searchable in full'), 'donor_state_searchable.tsv', 'states searchable in full for an employer (verdict "searchable in full")')
fact('state_full_list', ', '.join(r['state'] for r in SRCH if _v(r) == 'searchable in full'), 'donor_state_searchable.tsv', 'those states')
fact('state_full_screen', ', '.join(r['state'] for r in SRCH if _v(r).startswith('in full by an earlier')), 'donor_state_searchable.tsv', 'in full only by an earlier lane screen whose export is not on disk (not counted in state_full)')
fact('state_part', sum(1 for r in SRCH if _v(r) == 'in part'), 'donor_state_searchable.tsv', 'states searchable in part')
fact('state_blocked', sum(1 for r in SRCH if _v(r) == 'not'), 'donor_state_searchable.tsv', 'states not searchable')
fact('state_full_rows', sum(1 for r in two if _cl(r['searched']) == 'full'), 'donor_state_coverage.tsv', 'rows of the coverage table searched in full (v5 printed a count of these rows)')

# ------------------------------------------------------------ 6. AnthroPAC (its own reports; dated by its sending date, ruling R199; voids netted)
A = rd('anthropac_gifts')
Ak = [r for r in A if r['kind'] in ('contribution', 'void') and r['source'].startswith("AnthroPAC's own report")]
# v5 (confirm-v4 row 2): refunds reported by recipients are netted, as the people's refunds are
AR = [r for r in A if r['kind'].startswith('refund reported by the recipient')]
assert len(AR) == 2 and abs(sum(f(r['amount']) for r in AR) + 5000) < 0.01, AR
Ak = Ak + AR
def acls(r):
    if r['member_key']: return 'members'
    if r['recipient_type'] == 'party/caucus PAC': return 'party'
    return 'other'
ab = collections.Counter()
for r in Ak: ab[acls(r)] += f(r['amount'])
fact('pac_total', sum(ab.values()), 'network/anthropac_gifts.tsv', "contributions + voids (AnthroPAC's own reports) less refunds reported by recipients")
for k in ('members', 'party', 'other'): fact(f'pac_{k}', ab[k], 'network/anthropac_gifts.tsv', f'class {k}')
pm = collections.Counter()
for r in Ak:
    if r['member_key']: pm[r['member_key']] += f(r['amount'])
fact('pac_members_n', sum(1 for v in pm.values() if v > 0), 'network/anthropac_gifts.tsv', 'distinct member_key with net > 0')
ROSTER = {r['key']: r for r in C}
pmS = [k for k, v in pm.items() if v > 0 and k in ROSTER and ROSTER[k]['chamber'] == 'S']
fact('pac_members_S_usd', sum(pm[k] for k in pmS), 'network/anthropac_gifts.tsv', 'net to senators')
fact('pac_members_H_usd', sum(v for k, v in pm.items() if v > 0 and k in ROSTER and ROSTER[k]['chamber'] == 'H'), 'network/anthropac_gifts.tsv', 'net to House members')
fact('pac_members_x_usd', sum(v for k, v in pm.items() if k not in ROSTER), 'network/anthropac_gifts.tsv', 'net to member keys not on the roster')
gp = collections.Counter(); 
for r in Ak:
    if r['member_key'] and r['member_key'] in ROSTER:
        p = ROST.get(ROSTER[r['member_key']]['bioguide'], '?'); gp[p] += f(r['amount'])
for p in 'DR': fact(f'pac_members_{p}', gp[p], 'network/anthropac_gifts.tsv + donor_gifts party', f'net to members of party {p}')
fact('pac_members_I', gp['I'], 'network/anthropac_gifts.tsv', 'independents'); assert gp['?'] == 0
ad = sorted(r['date'] for r in Ak if r['kind'] == 'contribution')
fact('pac_first', ad[0], 'network/anthropac_gifts.tsv', 'first contribution date (sending date)'); fact('pac_last', ad[-1], 'network/anthropac_gifts.tsv', 'last contribution date')
fact('pac_party_each', 15000.0, 'network/anthropac_gifts.tsv', 'each of the four national party committees (checked in checks.py)')
assert sorted(f(r['amount']) for r in Ak if acls(r) == 'party') == [15000.0] * 4
fact('of_anthropac_people', len({r['person_key'] for r in OK if cls(r) == 'anthropac' and f(r['other_usd']) > 0}), 'donor_other_federal.tsv', 'of the 124, how many gave to AnthroPAC')

# ------------------------------------------------------------ 7. lobbyists named for Anthropic (their own money)
L = rd('lob_named')
fact('lob_total', sum(f(r['amount_usd']) for r in L), 'lobbyists/lob_named.tsv', 'sum amount_usd')
fact('lob_lines', len(L), 'lobbyists/lob_named.tsv', 'rows'); fact('lob_people', len({r['lobbyist_id'] for r in L}), 'lobbyists/lob_named.tsv', 'distinct lobbyist_id')
fact('lob_members', len({r['member_key'] for r in L}), 'lobbyists/lob_named.tsv', 'distinct member_key')
fact('lob_first', min(r['date'] for r in L), 'lobbyists/lob_named.tsv', 'min'); fact('lob_last', max(r['date'] for r in L), 'lobbyists/lob_named.tsv', 'max')
for ch in 'SH': fact(f'lob_{ch}', sum(f(r['amount_usd']) for r in L if ROSTER.get(r['member_key'], {}).get('chamber') == ch), 'lobbyists/lob_named.tsv', f'chamber {ch}')
fact('lob_x', sum(f(r['amount_usd']) for r in L if r['member_key'] not in ROSTER), 'lobbyists/lob_named.tsv', 'not a serving member key')
fact('lob_firms', len({r['registrant'] for r in L}), 'lobbyists/lob_named.tsv', 'distinct registrant')

# ------------------------------------------------------------ 8. reach of all three
reached = {r['key'] for r in C if f(r['card_total']) > 0} | {k for k, v in pm.items() if v > 0 and k in ROSTER} | {r['member_key'] for r in L if r['member_key'] in ROSTER}
fact('reach_any3', len(reached), 'card_totals + anthropac_gifts + lob_named', 'members with money from any of the three')
fact('reach_any3_none', 533 - len(reached), 'derived', '533 - reach_any3')
for ch, n in (('S', 100), ('H', 433)): fact(f'reach_any3_{ch}', sum(1 for k in reached if ROSTER[k]['chamber'] == ch), 'derived', f'chamber {ch}')

# ------------------------------------------------------------ 9. the company: lobbying spend (its own reports) and Public First Action
LS = [r for r in rd('lobbying_spend') if r['side'] == 'anthropic' and r['kind'] == 'spend_in_house']
lsp = [{'quarter': r['quarter'], 'usd': r['usd'], 'src': r['src'], 'locator': r['locator']} for r in LS]
wtsv('lobbying_spend.tsv', ['quarter', 'usd', 'src', 'locator'], lsp)
fact('lob_spend_2025_26', sum(f(r['usd']) for r in LS if r['quarter'] >= '2025'), 'lobbying_spend.tsv', 'Anthropic own reports, 2025 Q1 - 2026 Q3')
fact('lob_spend_2024', sum(f(r['usd']) for r in LS if r['quarter'].startswith('2024')), 'lobbying_spend.tsv', '2024')
fact('lob_spend_last_q', max(r['quarter'] for r in LS if r['usd']), 'lobbying_spend.tsv', 'latest quarter with a report')
fact('lob_spend_last_usd', [f(r['usd']) for r in LS if r['quarter'] == max(x['quarter'] for x in LS if x['usd'])][0], 'lobbying_spend.tsv', 'latest quarter')
fact('lob_spend_2026', sum(f(r['usd']) for r in LS if r['quarter'].startswith('2026')), 'lobbying_spend.tsv', '2026 Q1-Q3')
PF = {r['row_id']: r for r in rd('pfa_funding')}
fact('pfa_announced', f(PF['AK-FU-01']['usd']) + f(PF['AK-FU-02']['usd']), 'pfa_funding.tsv AK-FU-01 + AK-FU-02', 'two announcements')
fact('pfa_each', f(PF['AK-FU-01']['usd']), 'pfa_funding.tsv AK-FU-01', 'first')
NR = [r for r in rd('network_receipts') if r['donor'] == 'C30003586' and r['counted'] == '1']
fact('pfa_onward', sum(f(r['amount']) for r in NR), 'network/receipts.tsv', 'counted lines from Public First Action (C30003586)')
fact('pfa_onward_n', len({r['recipient_id'] for r in NR}), 'network/receipts.tsv', 'distinct recipients')
NM = rd('network_members')
def any_pos(r, cols): return any(f(r[c]) > 0 for c in cols)
pcols = ['pfa_direct_ads_supporting_member', 'pfa_direct_ads_opposing_member']
fact('pfa_ads_members', sum(1 for r in NM if any_pos(r, pcols)), 'network/members_summary.tsv', 'members a committee Public First Action funded directly ran ads for or against')
fact('pfa_ads_usd', sum(f(r[c]) for r in NM for c in pcols), 'network/members_summary.tsv', 'those ads, dollars')
fact('pfa_documented', sum(f(r['pfa_proportional_lo']) * 0 + f(r['documented']) for r in NM), 'network/members_summary.tsv', "documented column: a filed line tying Anthropic's money to an ad (0 expected)")

# ------------------------------------------------------------ 9b. the company's own state and 527 giving (outside/company_read.tsv: confirmed and corrected lines only)
CR = [r for r in rd('company_read') if r['verdict'] in ('confirmed', 'corrected')]
def ch_(r): return r['channel_as_read']
CO = collections.Counter(); CON = collections.Counter()
for r in CR: CO[(r['giver_group'], ch_(r))] += f(r['amount_usd']); CON[(r['giver_group'], ch_(r))] += 1
pbc = lambda c: CO[('Anthropic PBC', c)]
fact('co_parties', pbc('state and local parties and caucuses'), 'outside/company_read.tsv', 'Anthropic PBC, state and local parties and caucuses')
fact('co_527', pbc('national 527 groups'), 'outside/company_read.tsv', 'Anthropic PBC, national 527 groups (governors, attorneys general, legislative)')
fact('co_ballot', pbc('ballot measures'), 'outside/company_read.tsv', 'Anthropic PBC, ballot measures')
fact('co_cands', pbc('state or local candidates and other committees'), 'outside/company_read.tsv', 'Anthropic PBC, state or local candidates and other committees')
fact('co_ownpacs', pbc('into its own state PACs (Georgia)') + pbc('into its own state PACs (Tennessee)'), 'outside/company_read.tsv', 'Anthropic PBC into its own state PACs (Georgia, Tennessee)')
fact('co_tn_paidout', CO[('Anthropic PBC Tennessee PAC (12384)', 'paid out by its state PACs (Tennessee)')], 'outside/company_read.tsv', 'its Tennessee PAC paid out (not added: the same money)')
fact('co_tx_pac', CO[('AnthroPAC (state filings)', 'paid out by its state PACs (Texas)')], 'outside/company_read.tsv', 'its Texas state PAC paid out')
# v7: who funded the Texas PAC, from the Texas register (donor_state_register_lines.tsv: lines naming Anthropic as employer, and lines filed by the company);
# duplicates (a report superseded by its corrected report) left out
RL = rd('donor_state_register_lines')
TXIN = [r for r in RL if r['state'] == 'TX' and OWNPAC.search(r['recipient']) and not r['disposition'].startswith('duplicate')]
_co = lambda r: r['disposition'].startswith('not counted: company')
fact('tx_in_people', sum(f(r['usd']) for r in TXIN if not _co(r)), 'donor_state_register_lines.tsv', 'into the Texas PAC from people who list Anthropic (Texas register)')
fact('tx_in_counted', sum(f(r['usd']) for r in TXIN if r['disposition'].startswith('counted')), 'donor_state_register_lines.tsv', 'of it, from counted givers (= state_into_ownpac)')
fact('tx_in_new', sum(f(r['usd']) for r in TXIN if r['disposition'].startswith('not counted: new person')), 'donor_state_register_lines.tsv', 'of it, from people not in the giver table')
fact('tx_in_company', sum(f(r['usd']) for r in TXIN if _co(r)), 'donor_state_register_lines.tsv', 'into the Texas PAC from the company (lines filed by Anthropic PBC)')
fact('tx_in_n', len({r['name_as_filed'].upper() for r in TXIN if not _co(r)}), 'donor_state_register_lines.tsv', 'distinct names giving into the Texas PAC')
fact('tx_in_last', max(r['date'] for r in TXIN), 'donor_state_register_lines.tsv', 'last gift into the Texas PAC on the register read')
# its own report covers (TEC cover.csv extract): the reports in force (infoOnlyFlag N: the corrected November report replaces the first)
TXC = [r for r in csv.DictReader(open(SRC / 'pages' / 'tx-tec-cover-anthropic-texas-pac.csv', newline='', encoding='utf-8')) if r['infoOnlyFlag'] == 'N']
fact('tx_rep_in', sum(f(r['totalContribAmount']) for r in TXC), 'sources/pages/tx-tec-cover-anthropic-texas-pac.csv', "the Texas PAC's reported contributions received (reports in force)")
fact('tx_rep_out', sum(f(r['totalExpendAmount']) for r in TXC), 'sources/pages/tx-tec-cover-anthropic-texas-pac.csv', 'its reported expenditures')
_pe = max(r['periodEndDt'] for r in TXC); fact('tx_rep_through', f'{_pe[:4]}-{_pe[4:6]}-{_pe[6:]}', 'sources/pages/tx-tec-cover-anthropic-texas-pac.csv', 'end of the last period reported')
fact('tx_all_people', int(abs(sum(f(r['totalContribAmount']) for r in TXC) - sum(f(r['usd']) for r in TXIN if not _co(r))) < 0.01), 'derived',
     '1 when every dollar the PAC reports received is a line from a person who lists Anthropic')
assert CO[('AnthroPAC (state filings)', 'paid out by its state PACs (Texas)')] <= sum(f(r['usd']) for r in TXIN), "the Texas PAC gave out more than came in on the register read"
# v7: people on the state registers who list Anthropic but are not in the giver table (they gave to no member or federal candidate): not counted
def _nk(n):
    n = re.sub(r'[^A-Za-z, \-]', ' ', n or '').upper().strip()
    if ',' in n: last, first = n.split(',', 1)
    else: parts = n.split(); last, first = (parts[-1], ' '.join(parts[:-1])) if parts else ('', '')
    return re.sub(r'\s+', ' ', last.strip()) + ',' + ((first.split() or [''])[0])
NC = [r for r in RL if r['disposition'].startswith('not counted: new person') and not OWNPAC.search(r['recipient'])]
fact('nc_state_usd', sum(f(r['usd']) for r in NC), 'donor_state_register_lines.tsv', 'not counted: new person, less gifts into the company\'s own PACs')
fact('nc_state_n', len({_nk(r['name_as_filed']) for r in NC}), 'donor_state_register_lines.tsv', 'distinct people (surname, first given name)')
fact('nc_state_lines', len(NC), 'donor_state_register_lines.tsv', 'their lines')
fact('co_read_total', sum(v for (g, c), v in CO.items() if g == 'Anthropic PBC'), 'outside/company_read.tsv', 'every confirmed/corrected Anthropic PBC line')
# v8: the company's own lines in the state registers that company_read.tsv lacks (outside/company_register_lines.tsv, counted = "yes (new)")
CRL = rd('company_register_lines')
CNEW = [r for r in CRL if r['counted'].startswith('yes (new)')]
assert all(r['giver_class'] == 'company' for r in CNEW)
fact('co_new', sum(f(r['usd']) for r in CNEW), 'outside/company_register_lines.tsv', 'company register lines counted = yes (new)')
fact('co_new_n', len(CNEW), 'outside/company_register_lines.tsv', 'their lines')
for st_ in sorted({r['state'] for r in CNEW}): fact(f'co_new_{st_}', sum(f(r['usd']) for r in CNEW if r['state'] == st_), 'outside/company_register_lines.tsv', f'new company lines, {st_}')
# v9: the Georgia lines filed under the company's name that the fixer could not pair with a payment of its Georgia PAC (filer 106053). One is the
# PAC's payment net of a processing fee (the confirm-v8 check): the same day, the PAC paid the candidate an amount at most 5% above the line, and the
# recipient committee carries the payee's given name or a short form of it (Sam for Georgia / Samuel Park). Paired lines are the PAC's gifts out
# (not counted again); the others are dated after the PAC's last report and stay not counted until a later report shows who paid.
_ga = [r for r in CRL if r['counted'] == 'no' and r['state'] == 'GA' and 'not decidable' in r['why']]
_pacpay = [r for r in CRL if r['state'] == 'GA' and r['giver_class'] == 'company_pac']
def _given(n): return [w for w in re.findall(r'[A-Z]+', n.upper()) if len(w) > 2]
PAIR = []
for r in _ga:
    m = [p for p in _pacpay if p['date'] == r['date'] and 0 <= f(p['usd']) - f(r['usd']) <= 0.05 * f(r['usd'])
         and any(DFR.first_variant(a, b) or b.startswith(a) for a in _given(r['recipient']) for b in _given(p['recipient']))]
    PAIR.append({'date': r['date'], 'usd': r['usd'], 'recipient_as_filed': r['recipient'], 'register_line': f"{r['file']} line {r['line']}",
                 'pac_payment': (f"{m[0]['date']} {m[0]['usd']} to {m[0]['recipient']} ({m[0]['file']} line {m[0]['line']})" if len(m) == 1 else ''),
                 'difference_usd': (round(f(m[0]['usd']) - f(r['usd']), 2) if len(m) == 1 else ''),
                 'reading': ("the Georgia PAC's payment, net of a processing fee: not counted again" if len(m) == 1 else
                             "after the Georgia PAC's last report (Oct. 20, 2026), no payment of it matches: not counted until its next report shows who paid")})
wtsv('company_ga_pairing.tsv', ['date', 'usd', 'recipient_as_filed', 'register_line', 'pac_payment', 'difference_usd', 'reading'], PAIR)
fact('co_ga_paired', sum(f(r['usd']) for r in PAIR if r['pac_payment']), 'tables/company_ga_pairing.tsv', "Georgia lines under the company's name paired with a payment of its Georgia PAC (net of a fee)")
fact('co_ga_undecided', sum(f(r['usd']) for r in PAIR if not r['pac_payment']), 'tables/company_ga_pairing.tsv', "Georgia lines under the company's name after its Georgia PAC's last report: not counted until a later report shows who paid")
fact('co_ga_undecided_n', sum(1 for r in PAIR if not r['pac_payment']), 'tables/company_ga_pairing.tsv', 'their lines')
fact('co_total', sum(v for (g, c), v in CO.items() if g == 'Anthropic PBC') + sum(f(r['usd']) for r in CNEW), 'company_read.tsv + company_register_lines.tsv', 'the company part: confirmed/corrected lines and the new register lines')
fact('co_lines', sum(n for (g, c), n in CON.items() if g == 'Anthropic PBC') + len(CNEW), 'company_read.tsv + company_register_lines.tsv', 'lines')
fact('co_first', min([r['date'] for r in CR if r['giver_group'] == 'Anthropic PBC'] + [r['date'] for r in CNEW]), 'company_read.tsv + company_register_lines.tsv', 'first'); fact('co_last', max([r['date'] for r in CR if r['giver_group'] == 'Anthropic PBC'] + [r['date'] for r in CNEW]), 'outside/company_read.tsv', 'last')
fact('co_qualified_527', sum(f(r['amount_usd']) for r in rd('company_read') if r['verdict'] == 'qualified'), 'outside/company_read.tsv', 'qualified lines, not counted')
TOTS = {(r['standing'], r['channel']): f(r['usd']) for r in rd('company_read_totals')}
fact('co_second_way', sum(v for (st, c), v in TOTS.items() if st == 'counted' and not c.startswith('paid out')), 'outside/company_read_totals.tsv', 'counted channels, Anthropic PBC (not the PACs paying out)')
co527 = collections.Counter()
for r in CR:
    if ch_(r) == 'national 527 groups': co527[re.sub(r'\s*\(EIN.*', '', r['recipient'])] += f(r['amount_usd'])
wtsv('company_527.tsv', ['recipient', 'usd'], [{'recipient': k, 'usd': v} for k, v in co527.most_common()])
fact('co_largest_name', 'California Democratic Party', 'outside/company_read.tsv', 'largest single recipient (checked)')
fact('co_largest_usd', sum(f(r['amount_usd']) for r in CR if r['recipient'].startswith('California Democratic Party')), 'outside/company_read.tsv', 'to California Democratic Party')
# lobbying by year: 2023 from the lake (outside firms' income; no in-house report yet), 2024 on from Anthropic's own reports (they include its firms)
# the lake query's result, saved as it returned (data/inputs/lake/lda_2023.tsv; the query is in its first line)
out = (LAKE / 'lda_2023.tsv').read_text(encoding='utf-8').split('\n', 1)[1]
L23 = [l.split('\t') for l in out.strip().splitlines()]
wtsv('lake_lda_2023.tsv', ['period', 'type', 'income', 'registrant', 'client'], L23)
L23P = [x for x in L23 if not re.search('on behalf of', x[4], re.I)]   # v3: a subcontractor filing for "X on behalf of Anthropic" is paid by the prime firm, inside its income
fact('lob_spend_2023', sum(f(x[2]) for x in L23P), 'tables/lake_lda_2023.tsv (lake.lda_filings)', '2023: the prime firm\'s income from Anthropic (Aquia); Tower 19 files Aquia as its client, inside it')
fact('lob_sub_2023', sum(f(x[2]) for x in L23 if x not in L23P), 'tables/lake_lda_2023.tsv', '2023 subcontractor income reported for "Aquia Group on behalf of Anthropic" (not added)')
LY = collections.Counter()
for r in LS: LY[r['quarter'][:4]] += f(r['usd'])
for y in ('2024', '2025', '2026'): fact(f'lob_spend_{y}y', LY[y], 'lobbying_spend.tsv', f'{y}, Anthropic own reports')
fact('lob_spend_all', sum(f(x[2]) for x in L23P) + sum(LY.values()), 'derived', '2023 prime firm + 2024-2026 Q3 own')
SF = [r for r in rd('lobbying_spend') if r['side'] == 'anthropic' and r['kind'] == 'spend_firms']
for y in ('2024', '2025', '2026'): fact(f'lob_firms_{y}y', sum(f(r['usd']) for r in SF if r['quarter'].startswith(y)), 'lobbying_spend.tsv', f'{y}: firms income reported (inside Anthropic own figure)')

# ------------------------------------------------------------ 10. reconcile: the top line three ways
rk_sum = sum(f(r['counted']) for r in rd('rankings'))
ctc = msum + f(RK['wiener']['counted']) + f(RK['elsayed']['counted'])
REC = [('donor_gifts.tsv (1,424 lines)', round(tot, 2)), ('rankings.tsv counted (535 sets)', round(rk_sum, 2)),
       ('card_totals.tsv (533) + rankings counted for the two candidates', round(ctc, 2)), ('donors.tsv (124 givers)', round(dsum, 2))]
wtsv('reconcile.tsv', ['source', 'usd'], REC)
fact('reconcile_spread', max(x[1] for x in REC) - min(x[1] for x in REC), 'reconcile.tsv', 'max - min of the four ways')
fact('ended_sum', round(own + po + nr, 2), 'donor_gifts.tsv', 'own + party/other + in no report')

# ------------------------------------------------------------ 10b. v8: state money by recipient class, one rule for people, company and PAC money
# g527: governors', attorneys-general and legislative campaign groups (DGA and its Victory Fund, RGA, DAGA, RAGA, RSLC, DLCC; any state account);
# ballot: a ballot-measure committee (the source's own mark: donor_state "ballot", company_read channel "ballot measures", company register kind
# "ballot measure"); state: every other state or local recipient (candidates, parties, PACs, including the company's own state PACs)
G527 = re.compile(r"\bDGA\b|DEMOCRATIC GOVERNORS|REPUBLICAN GOVERNORS|\bRGA\b|ATTORNEYS GENERAL|\bDAGA\b|\bRAGA\b|STATE LEADERSHIP COMMITTEE|\bRSLC\b|"
                  r"LEGISLATIVE CAMPAIGN COMMITTEE|\bDLCC\b", re.I)
def rclass(recipient, ballot):
    return 'g527' if G527.search(recipient or '') else 'ballot' if ballot else 'state'
SL = ([{'giver': 'people', 'date': r['date'], 'usd': r['usd'], 'recipient': r['recipient'], 'class': rclass(r['recipient'], r['ballot'] == 'yes'), 'source': 'donor_state.tsv'} for r in STk]
      + [{'giver': 'company', 'date': r['date'], 'usd': r['amount_usd'], 'recipient': r['recipient'], 'class': rclass(r['recipient'], r['channel_as_read'] == 'ballot measures'),
          'source': f"company_read.tsv line {r['line']}"} for r in CR if r['giver_group'] == 'Anthropic PBC']
      + [{'giver': 'company', 'date': r['date'], 'usd': r['usd'], 'recipient': r['recipient'], 'class': rclass(r['recipient'], r['kind'] == 'ballot measure'),
          'source': f"company_register_lines.tsv {r['state']} {r['file']} line {r['line']}"} for r in CNEW]
      + [{'giver': 'pac', 'date': r['date'], 'usd': r['amount_usd'], 'recipient': r['recipient'], 'class': rclass(r['recipient'], r['channel_as_read'] == 'ballot measures'),
          'source': f"company_read.tsv line {r['line']}"} for r in CR if r['giver_group'].startswith('AnthroPAC')])
wtsv('state_lines.tsv', ['giver', 'class', 'date', 'usd', 'recipient', 'source'], SL)
SC = collections.Counter()
for r in SL: SC[(r['giver'], r['class'])] += f(r['usd'])
for g_ in ('people', 'company', 'pac'):
    for c_ in ('state', 'g527', 'ballot'): fact(f'sl_{g_}_{c_}', round(SC[(g_, c_)], 2), 'tables/state_lines.tsv', f'{g_} money to recipient class {c_}')
assert abs(sum(SC[('people', c)] for c in ('state', 'g527', 'ballot')) - sum(f(r['usd']) for r in STk)) < 0.01
fact('state_after_eday', sum(f(r['usd']) for r in SL if r['date'] > '2026-11-03'), 'tables/state_lines.tsv', 'state money dated after election day (Nov. 3, 2026)')

# ------------------------------------------------------------ 11. the flow (one row per ribbon)
F_ = {k: v for k, v, *_ in FACTS}
FLOW = [
 # source, target, usd, fact key
 ('people', 'senate', F_['set_own_S'], 'set_own_S'),
 ('people', 'house', F_['set_own_H'], 'set_own_H'),
 ('people', 'cands', F_['set_own_C'] + F_['of_noncand'], 'set_own_C+of_noncand'),
 ('people', 'party', F_['set_party'] + F_['set_other'] + F_['of_party'], 'set_party+set_other+of_party'),
 ('people', 'noreport', F_['set_noreport'], 'set_noreport'),
 ('people', 'jfc', F_['of_jfc_other'], 'of_jfc_other'),
 ('people', 'superpac', F_['of_superpac'], 'of_superpac'),
 ('people', 'pacs', F_['of_pac'] + F_['of_other'], 'of_pac+of_other'),   # v4: class other holds one netted refund (-$512, reader P9)
 ('people', 'state', F_['sl_people_state'], 'sl_people_state'),
 ('people', 'g527', F_['sl_people_g527'], 'sl_people_g527'),
 ('people', 'ballot', F_['sl_people_ballot'], 'sl_people_ballot'),
 ('pac', 'senate', F_['pac_members_S_usd'], 'pac_members_S_usd'),
 ('pac', 'house', F_['pac_members_H_usd'], 'pac_members_H_usd'),
 ('pac', 'party', F_['pac_party'], 'pac_party'),
 ('pac', 'pacs', F_['pac_other'] + F_['pac_members_x_usd'], 'pac_other+pac_members_x_usd'),
 ('lobby', 'senate', F_['lob_S'], 'lob_S'),
 ('lobby', 'house', F_['lob_H'], 'lob_H'),
 ('company', 'state', F_['sl_company_state'], 'sl_company_state'),
 ('company', 'g527', F_['sl_company_g527'], 'sl_company_g527'),
 ('company', 'ballot', F_['sl_company_ballot'], 'sl_company_ballot'),
 ('pac', 'state', F_['sl_pac_state'], 'sl_pac_state'),
 ('pac', 'g527', F_['sl_pac_g527'], 'sl_pac_g527'),
 ('pac', 'ballot', F_['sl_pac_ballot'], 'sl_pac_ballot'),
]
wtsv('flow.tsv', ['source', 'target', 'usd', 'facts'], [(a, b, round(c, 2), d) for a, b, c, d in FLOW])
# party inside each member destination, all three sources (roster party of the member)
def pp(rows, val, key):
    out = collections.Counter()
    for r in rows:
        k = r[key]
        if k in ROSTER: out[(ROSTER[k]['chamber'], ROST[ROSTER[k]['bioguide']])] += val(r)
    return out
PACP = pp([r for r in Ak if r['member_key']], lambda r: f(r['amount']), 'member_key')
LOBP = pp(L, lambda r: f(r['amount_usd']), 'member_key')
for ch in 'SH':
    for p_ in 'DRI':
        fact(f'pac_{ch}_{p_}', PACP[(ch, p_)], 'network/anthropac_gifts.tsv + roster', f'AnthroPAC net, chamber {ch}, party {p_}')
        fact(f'lob_{ch}_{p_}', LOBP[(ch, p_)], 'lobbyists/lob_named.tsv + roster', f'lobbyists, chamber {ch}, party {p_}')
F_.update({k: v for k, v, *_ in FACTS})
NODES = []
def node(n, usd, D='', R='', I='', reach=''):
    NODES.append({'node': n, 'usd': round(usd, 2), 'D': D if D == '' else round(D, 2), 'R': R if R == '' else round(R, 2), 'I': I if I == '' else round(I, 2), 'reach': reach})
for ch, nm in (('S', 'senate'), ('H', 'house')):
    node(nm, sum(x[2] for x in FLOW if x[1] == nm), *[F_[f'set_own_{ch}_{p_}'] + F_[f'pac_{ch}_{p_}'] + F_[f'lob_{ch}_{p_}'] for p_ in 'DRI'], reach=F_[f'reach_any3_{ch}'])
node('cands', sum(x[2] for x in FLOW if x[1] == 'cands'))
node('party', sum(x[2] for x in FLOW if x[1] == 'party'), F_['set_party_D'] + F_['of_party_D'] + 30000.0, F_['set_party_R'] + F_['of_party_R'] + 30000.0, 0.0)
assert F_['pac_party'] == 60000.0   # DSCC + DCCC (D) 30,000; NRSC + NRCC (R) 30,000: checks.py re-derives
node('noreport', F_['set_noreport'], F_['set_noreport_D'], F_['set_noreport_R'], F_['set_noreport_I'])
for n in ('jfc', 'superpac', 'pacs', 'state', 'g527', 'ballot'): node(n, sum(x[2] for x in FLOW if x[1] == n))
for n in ('people', 'pac', 'lobby', 'company'): node('src_' + n, sum(x[2] for x in FLOW if x[0] == n))
wtsv('nodes.tsv', ['node', 'usd', 'D', 'R', 'I', 'reach'], NODES)
fact('people_all', sum(x[2] for x in FLOW if x[0] == 'people'), 'flow.tsv', 'sum of the people ribbons')
fact('people_federal', sum(x[2] for x in FLOW if x[0] == 'people' and x[1] != 'state'), 'flow.tsv', 'people ribbons, federal')
fact('people_fed_other', F_['of_party'] + F_['of_jfc_other'] + F_['of_superpac'] + F_['of_pac'] + F_['of_noncand'], 'donor_other_federal.tsv', 'the 124 people, federal, outside the member count (AnthroPAC apart)')
fact('to_party_all', F_['set_party'] + F_['set_other'] + F_['of_party'] + F_['pac_party'], 'flow.tsv', 'people and AnthroPAC to party committees (direct, and passed on by members joint committees)')
F_.update({k: v for k, v, *_ in FACTS})
fact('superpac_share_people_fed', F_['of_superpac'] / F_['people_federal'], 'flow.tsv', 'super PACs over the people federal total')

wtsv('facts.tsv', ['key', 'value', 'source', 'how'], FACTS)
wtsv('inputs.tsv', ['name', 'path', 'sha256'], [(k, p.relative_to(ROOT).as_posix(), sha(p)) for k, p in IN.items()])
print(json.dumps({k: v for k, v, *_ in FACTS}, indent=0)[:6000])

# ============================================================ v2 additions (2026-11-30 revision round)
F_.update({k: v for k, v, *_ in FACTS}); NEW = []
def fact2(k, v, src, how): NEW.append(fact(k, v, src, how)); F_[k] = FACTS[-1][1]
mem_keys = {r['key'] for r in C}
fact2('givers_to_members', len({r['person_key'] for r in G if r['member_key'] in mem_keys}), 'donor_gifts.tsv', 'distinct person_key with a counted line to one of the 533 serving members')
fact2('cand_surnames', ' or '.join(sorted({r['set_name'].split()[-1] for r in G if r['is_candidate'] == 'yes'}, reverse=True)), 'donor_gifts.tsv', 'the two candidates (not members) whose givers are counted: set_name of is_candidate rows')
fact2('givers_to_cands_only', len({r['person_key'] for r in G}) - len({r['person_key'] for r in G if r['member_key'] in mem_keys}), 'donor_gifts.tsv', 'givers whose counted lines are only to the two candidate sets')
P_ALL = {r['person_key'] for r in G} | {r['person_key'] for r in OK if cls(r) in ('party', 'jfc_other', 'superpac', 'pac', 'noncand', 'other')} | {r['person_key'] for r in STk}
fact2('people_all_n', len(P_ALL), 'donor_gifts + donor_other_federal + donor_state', 'distinct people across every people route drawn (identity: the member line, or class firm with employer Anthropic as filed)')
fact2('people_outside_members_n', len(P_ALL - {r['person_key'] for r in G}), 'derived', 'people on other routes who are not among the member givers (expected 0: the other tables cover the same donors)')
fact2('people_other_routes_n', len({r['person_key'] for r in OK if cls(r) in ('party', 'jfc_other', 'superpac', 'pac', 'noncand', 'other') and f(r['other_usd']) > 0} | {r['person_key'] for r in STk}), 'donor_other_federal + donor_state', 'people with a kept line on any non-member route')
# serving members only: where the $7.1M counted for members is now
RS_ = [r for r in RKL if r['is_candidate'] != 'yes']
fact2('mem_own', sum(f(r['own_doc']) for r in RS_), 'rankings.tsv', 'serving members: on their own committees reports')
fact2('mem_party', sum(f(r['party_doc']) + f(r['other_doc']) for r in RS_), 'rankings.tsv', 'serving members: passed on to party and other committees')
fact2('mem_noreport', sum(f(r['in_no_report']) for r in RS_), 'rankings.tsv', 'serving members: in no report yet')
# every gift route, by date: total and 2026 share
def yr(d): return str(d)[:4]
rows_all = ([(r['date'], f(r['usd'])) for r in G] + [(r['date'], f(r['other_usd'])) for r in OK if cls(r) in ('party', 'jfc_other', 'superpac', 'pac', 'noncand', 'other')]
            + [(r['date'], f(r['usd'])) for r in STk] + [(r['date'], f(r['amount'])) for r in Ak] + [(r['date'], f(r['amount_usd'])) for r in L]
            + [(r['date'], f(r['amount_usd'])) for r in CR if r['giver_group'] == 'Anthropic PBC' or r['giver_group'].startswith('AnthroPAC')]
            + [(r['date'], f(r['usd'])) for r in CNEW])
tot_all = sum(v for _, v in rows_all)
fact2('gifts_all', tot_all, 'flow.tsv sources (people, PACs, lobbyists, company)', 'every gift drawn, all givers')
fact2('gifts_all_2026', sum(v for d, v in rows_all if yr(d) == '2026'), 'same rows', 'dated 2026')
fact2('gifts_all_2026_share', F_['gifts_all_2026'] / tot_all, 'derived', 'share dated 2026')
fact2('emp_2026_share', F_['emp_2026'] / F_['emp_total'], 'donor_gifts.tsv', 'member gifts dated 2026, share')
fact2('gifts_all_flow_check', sum(x[2] for x in FLOW), 'flow.tsv', 'sum of ribbons (must equal gifts_all)')
fact2('aug_usd', [m['usd'] for m in months if m['month'] == '2026-08'][0], 'monthly.tsv', 'Aug. 2026 (for the time-strip title check)')
for g, ks in (('congress', ('senate', 'house')), ('parties', ('party', 'noreport', 'jfc')), ('outside', ('superpac', 'pacs')), ('states', ('state', 'g527', 'ballot'))):
    fact2(f'grp_{g}', sum(x[2] for x in FLOW if x[1] in ks), 'flow.tsv', f'group {g}: ' + '+'.join(ks))
MA = collections.Counter()
for d, v in rows_all: MA[str(d)[:7]] += v
MALL = [{'month': m['month'], 'usd': round(MA.get(m['month'], 0.0), 2)} for m in months]
wtsv('monthly_all.tsv', ['month', 'usd'], MALL)
fact2('all_in_window', sum(x['usd'] for x in MALL), 'monthly_all.tsv', 'Jan 2025 - Nov 2026')
fact2('all_before_2025', sum(v for d, v in rows_all if str(d) < '2025-01-01'), 'same rows', 'dated before 2025 (not drawn)')
topm = sorted(MALL, key=lambda x: -x['usd'])
fact2('all_top_month', topm[0]['month'], 'monthly_all.tsv', 'largest month'); fact2('all_top_usd', topm[0]['usd'], 'monthly_all.tsv', 'largest month dollars')
fact2('all_2nd_month', topm[1]['month'], 'monthly_all.tsv', 'second'); fact2('all_2nd_usd', topm[1]['usd'], 'monthly_all.tsv', 'second dollars')
fact2('all_top2_share', (topm[0]['usd'] + topm[1]['usd']) / tot_all, 'monthly_all.tsv', 'two largest months share of all')
wtsv('facts.tsv', ['key', 'value', 'source', 'how'], FACTS)
print('v2:', {k: F_[k] for k in ('all_top_month', 'all_top_usd', 'all_2nd_month', 'all_2nd_usd', 'all_top2_share', 'all_before_2025', 'all_in_window', 'givers_to_members', 'givers_to_cands_only', 'people_all_n', 'people_outside_members_n', 'people_other_routes_n', 'mem_own', 'mem_party', 'mem_noreport', 'gifts_all', 'gifts_all_2026_share', 'emp_2026_share', 'gifts_all_flow_check', 'aug_usd', 'grp_congress', 'grp_parties', 'grp_outside', 'grp_states')})

# ============================================================ v2b: the grand total, its parts, the two windows (owner, 2026-11-30)
from datetime import date as _d, timedelta as _td
def D_(s): return _d.fromisoformat(str(s)[:10])
QS = {'Q1': ('01-01', '03-31'), 'Q2': ('04-01', '06-30'), 'Q3': ('07-01', '09-30'), 'Q4': ('10-01', '12-31'),
      'first_quarter': ('01-01', '03-31'), 'second_quarter': ('04-01', '06-30'), 'third_quarter': ('07-01', '09-30'), 'fourth_quarter': ('10-01', '12-31')}
# dated pieces of every part: (part, start, end, usd); a point-dated dollar has start == end; a quarter's lobbying is spread evenly over its days
PIECES = []
# v6: every summed line of the people part, one row each (tables/people_lines_summed.tsv); the cross-check of IRS Form 8872 lines and the
# multi-register checks read it; its sum must equal the people part (check X5)
PEOPLE_LINES = ([{'route': 'members (donor_gifts.tsv)', 'person_key': r['person_key'], 'name_as_filed': r['name_as_filed'], 'date': r['date'], 'usd': r['usd'],
                  'recipient': r['committee'], 'recipient_id': r['committee_id'], 'state': '', 'pointer': f"file {r['filing_file']} tran {r['filing_tran']}"} for r in G]
                + [{'route': 'other federal (donor_other_federal.tsv)', 'person_key': r['person_key'], 'name_as_filed': r['name_as_filed'], 'date': r['date'], 'usd': r['other_usd'],
                    'recipient': r['recipient_name'], 'recipient_id': r['recipient_id'], 'state': '', 'pointer': f"file {r['file_num']} tran {r['tran_id']}"}
                   for r in OK if cls(r) in ('party', 'jfc_other', 'superpac', 'pac', 'noncand', 'other')]
                + [{'route': 'state (donor_state.tsv)', 'person_key': r['person_key'], 'name_as_filed': r['name_as_filed'], 'date': r['date'], 'usd': r['usd'],
                    'recipient': r['recipient'], 'recipient_id': '', 'state': r['state'], 'pointer': r['source'][:160]} for r in STk])
wtsv('people_lines_summed.tsv', ['route', 'person_key', 'name_as_filed', 'date', 'usd', 'recipient', 'recipient_id', 'state', 'pointer'], PEOPLE_LINES)
for d, v in [(r['date'], f(r['usd'])) for r in G] + [(r['date'], f(r['other_usd'])) for r in OK if cls(r) in ('party', 'jfc_other', 'superpac', 'pac', 'noncand', 'other')] + [(r['date'], f(r['usd'])) for r in STk]:
    PIECES.append(('people', D_(d), D_(d), v))
for r in CR:
    if r['giver_group'] == 'Anthropic PBC': PIECES.append(('company', D_(r['date']), D_(r['date']), f(r['amount_usd'])))
    elif r['giver_group'].startswith('AnthroPAC'): PIECES.append(('txpac', D_(r['date']), D_(r['date']), f(r['amount_usd'])))
for r in CNEW: PIECES.append(('company', D_(r['date']), D_(r['date']), f(r['usd'])))   # v8
for r in Ak: PIECES.append(('anthropac', D_(r['date']), D_(r['date']), f(r['amount'])))
for r in L: PIECES.append(('lobbyists', D_(r['date']), D_(r['date']), f(r['amount_usd'])))
for rid in ('AK-FU-01', 'AK-FU-02'): PIECES.append(('pfa', D_(PF[rid]['date']), D_(PF[rid]['date']), f(PF[rid]['usd'])))
for r in LS:
    if r['usd']:
        y_, q_ = r['quarter'].split(); a_, b_ = QS[q_]; PIECES.append(('lobbying', D_(f'{y_}-{a_}'), D_(f'{y_}-{b_}'), f(r['usd'])))
for per, typ, inc, reg, cli in L23P:
    a_, b_ = QS[per]; PIECES.append(('lobbying', D_(f'2023-{a_}'), D_(f'2023-{b_}'), f(inc)))
def in_window(p, lo, hi):
    part_, a_, b_, v = p
    days = (b_ - a_).days + 1; ov = (min(b_, hi) - max(a_, lo)).days + 1
    return v * max(0, ov) / days
END = max(p[2] for p in PIECES if p[0] not in ('lobbying',))
fact2('end_date', END.isoformat(), 'every dated dollar (gifts, PAC lines, announcements)', 'latest date on file')
EDAY = _d(2026, 11, 3)
fact2('after_eday_usd', sum(p[3] for p in PIECES if p[0] != 'lobbying' and p[1] > EDAY), 'every dated dollar', 'dated after election day, Nov. 3, 2026 (v8: company lines in Illinois)')
fact2('after_eday_parts', ', '.join(sorted({p[0] for p in PIECES if p[0] != 'lobbying' and p[1] > EDAY})), 'every dated dollar', 'parts with dollars dated after election day')
Y0 = END - _td(days=364); M3 = _d(END.year, END.month, END.day) - _td(days=91)
fact2('win_year_start', Y0.isoformat(), 'derived', '12 months ending on end_date'); fact2('win_3m_start', M3.isoformat(), 'derived', 'three months (92 days) ending on end_date')
PARTS = [('people', 'People who list Anthropic as their employer (their own money)'), ('company', 'Anthropic PBC: gifts in state politics'),
         ('pfa', 'Anthropic PBC: announced for Public First Action'), ('lobbying', 'Anthropic PBC: lobbying (its and its firms’ reports)'),
         ('anthropac', 'AnthroPAC, its federal PAC'), ('txpac', 'Texas PAC in its name'), ('lobbyists', 'Lobbyists it hired (their own money)')]
PT = []
for k_, lab in PARTS:
    ps = [p for p in PIECES if p[0] == k_]; tot_ = sum(p[3] for p in ps)
    yr_ = sum(in_window(p, Y0, END) for p in ps); m3_ = sum(in_window(p, M3, END) for p in ps)
    PT.append({'part': k_, 'label': lab, 'usd': round(tot_, 2), 'past_year': round(yr_, 2), 'past_3m': round(m3_, 2), 'first': min(p[1] for p in ps).isoformat(), 'last': max(p[2] for p in ps).isoformat()})
    fact2(f'gt_{k_}', tot_, 'grand_total_parts.tsv', lab)
wtsv('grand_total_parts.tsv', ['part', 'label', 'usd', 'past_year', 'past_3m', 'first', 'last'], PT)
GT = sum(x['usd'] for x in PT)
fact2('grand_total', GT, 'grand_total_parts.tsv', 'sum of the seven parts (unlike kinds; parts printed beside it)')
fact2('gt_year', sum(x['past_year'] for x in PT), 'grand_total_parts.tsv', 'dated in the 12 months to end_date (lobbying quarters spread by day)')
fact2('gt_3m', sum(x['past_3m'] for x in PT), 'grand_total_parts.tsv', 'dated in the three months to end_date')
fact2('gt_year_share', F_['gt_year'] / GT, 'derived', 'past-year share'); fact2('gt_3m_share', F_['gt_3m'] / GT, 'derived', 'past-three-months share')
fact2('gt_gifts', GT - F_['gt_pfa'] - F_['gt_lobbying'], 'derived', 'the gift parts only (must equal gifts_all)')
# monthly stack, Jan 2025 - Nov 2026, by part (lobbying spread by day over its quarter; announcements on their dates)
MK = []
for m in months:
    y_, mo_ = int(m['month'][:4]), int(m['month'][5:]); lo = _d(y_, mo_, 1); hi = (_d(y_ + (mo_ == 12), mo_ % 12 + 1, 1) - _td(days=1))
    row = {'month': m['month']}
    for k_, _ in PARTS: row[k_] = round(sum(in_window(p, lo, hi) for p in PIECES if p[0] == k_), 2)
    MK.append(row)
wtsv('monthly_parts.tsv', ['month'] + [k_ for k_, _ in PARTS], MK)
fact2('mk_window_sum', sum(sum(r[k_] for k_, _ in PARTS) for r in MK), 'monthly_parts.tsv', 'Jan 2025 - Nov 2026, all parts')
fact2('gt_before_2025', GT - F_['mk_window_sum'], 'derived', 'dated before 2025 (not drawn)')
gm = sorted(MK, key=lambda r: -sum(r[k_] for k_, _ in PARTS if k_ != 'pfa'))
fact2('gt_top_month_nopfa', gm[0]['month'], 'monthly_parts.tsv', 'largest month without the announcements')
fact2('gt_top_usd_nopfa', sum(gm[0][k_] for k_, _ in PARTS if k_ != 'pfa'), 'monthly_parts.tsv', 'its dollars')
# people per route (owner note: count people per route by script)
for route, rows_ in (('members', [r for r in G if r['member_key'] in mem_keys]), ('cands', [r for r in G if r['member_key'] not in mem_keys])):
    fact2(f'np_{route}', len({r['person_key'] for r in rows_}), 'donor_gifts.tsv', f'people with a counted line, route {route}')
for c_ in ('party', 'jfc_other', 'superpac', 'pac', 'noncand', 'other'):
    fact2(f'np_{c_}', len({r['person_key'] for r in OK if cls(r) == c_ and f(r['other_usd']) > 0}), 'donor_other_federal.tsv', f'people, route {c_}')
fact2('np_state', len({r['person_key'] for r in STk}), 'donor_state.tsv', 'people, state route')
wtsv('facts.tsv', ['key', 'value', 'source', 'how'], FACTS)
# v4 (reader P12, coordinator M3): Public First Action's own giving, as the recipient committees' FEC reports show it (the pack's network receipts, counted lines)
PFR = [r for r in rd('net_receipts') if r['donor'] == 'C30003586' and r['counted'] == '1']
fact2('pfa_gave_usd', sum(f(r['amount']) for r in PFR), 'network/receipts.tsv (donor C30003586, counted)', 'Public First Action to political committees, by their FEC reports')
fact2('pfa_gave_lines', len(PFR), 'network/receipts.tsv', 'counted lines'); fact2('pfa_gave_n', len({r['recipient_id'] for r in PFR}), 'network/receipts.tsv', 'committees')
fact2('pfa_gave_first', min(r['date'] for r in PFR), 'network/receipts.tsv', 'first'); fact2('pfa_gave_last', max(r['date'] for r in PFR), 'network/receipts.tsv', 'last')
wtsv('pfa_gave.tsv', ['recipient_id', 'recipient', 'date', 'amount', 'file', 'line'], [{k: r[k] for k in ('recipient_id', 'recipient', 'date', 'amount', 'file', 'line')} for r in PFR])
fact2('gt_nopfa', GT - F_['gt_pfa'], 'derived', 'grand total without the $40M announcements')
fact2('gt_year_nopfa_share', (F_['gt_year'] - sum(x['past_year'] for x in PT if x['part'] == 'pfa')) / (GT - F_['gt_pfa']), 'derived', 'past-year share without Public First Action')
fact2('gt_3m_nopfa_share', (F_['gt_3m'] - sum(x['past_3m'] for x in PT if x['part'] == 'pfa')) / (GT - F_['gt_pfa']), 'derived', 'past-three-month share without Public First Action')
fact2('pac_refunds', -sum(f(r['amount']) for r in A if r['kind'].startswith('refund')), 'network/anthropac_gifts.tsv', 'refunds reported by recipients (netted in pac_total and the card total since v5)')
fact2('pac_party_names', ', '.join(sorted(r['recipient_as_filed'] if r['recipient_as_filed'] else r['recipient'] for r in Ak if acls(r) == 'party')), 'network/anthropac_gifts.tsv', 'the four party committees as filed')
fact2('emp_lines_blank_usd', sum(f(r['usd']) for r in G if not anth(r['employer_as_filed'])), 'donor_gifts.tsv', 'member gifts counted on lines that do not file Anthropic (the person files it on other lines)')
fact2('people_names_pairs', sum(1 for r in csv.DictReader(open(M / 'db_csv/identity_same_name_test.csv', encoding='utf-8')) if r['verdict'] == 'not established'), 'db_csv/identity_same_name_test.csv (GAPS G318)', 'name pairs whose identity is not established, kept apart (counted from the file; v5 typed the same 3)')
wtsv('facts.tsv', ['key', 'value', 'source', 'how'], FACTS)
print('v2b:', {k: F_[k] for k in ('end_date', 'win_year_start', 'win_3m_start', 'grand_total', 'gt_year', 'gt_3m', 'gt_year_share', 'gt_3m_share', 'gt_gifts', 'gifts_all', 'gt_before_2025', 'gt_top_month_nopfa', 'gt_top_usd_nopfa', 'np_members', 'np_cands', 'np_party', 'np_jfc_other', 'np_superpac', 'np_pac', 'np_noncand', 'np_state')})
