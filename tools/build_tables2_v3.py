"""Card 2 v3 facts (2026-11-30): the numbers the independent read (audit/read-v2-network) asked for, each computed here from
the pack's own rows with the pack's own filters (scripts/build_figures2.py: GR, TV, MS, RD, SP, ev, amt, load). Read-only on the
pack. Appends to tables/c2_facts.tsv (run after build_tables2.py) and writes tables/c2_v3_*.tsv."""
import csv, json, re, sys, collections, os, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import T, PACK, INP  # noqa: E402
import pack as b  # noqa: E402  (the pack's rows and filters, from the vendored extracts; see tools/pack.py)
def rd(p):
    with open(p, newline='') as f: return list(csv.DictReader([x for x in f if not x.startswith('#')], delimiter='\t' if str(p).endswith('.tsv') else ','))
FACTS = rd(T / 'c2_facts.tsv'); have = {r['key'] for r in FACTS}
def fact(k, v, src, how):
    assert k not in have, k; have.add(k); FACTS.append({'key': k, 'value': v, 'source': src, 'how': how})
def wtsv(name, cols, rows):
    with open(T / name, 'w', newline='') as fh:
        w = csv.DictWriter(fh, cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rows)
D = json.load(open(PACK / 'story/data.json'))
# --- 1. witnesses: appearances and distinct people (logic of scripts/alt_testimony.py)
def surname(s):
    s = re.sub(r'\b(Dr|Mr|Ms|Mrs|Hon|Jr|Sr|II|III|PhD)\b\.?', '', s or '', flags=re.I).strip(' ,.')
    if ',' in s: s = s.split(',')[0]
    return (s.split() or ['?'])[-1].upper()
ent = {r['row_id']: r['name'] for r in b.EN}
rows = [r for r in b.TV if (r['event'] or '').startswith('hearing testimony') and (r['entity_id'] or '').strip() and b.ev(r)]
A = [(r['date'], r['traveler'], ent.get(r['entity_id'], '?')) for r in rows]
held = {(r['date'], surname(r['traveler'])) for r in rows}; ms = {r['row_id']: r for r in b.MS}
for t in b.load('testimony_from_statements'):
    m = ms.get(t['row_id'])
    if not m or not b.ev(m) or (m['date'], surname(m['speaker'])) in held: continue
    A.append((m['date'], m['speaker'], ent.get(t['entity_id'], '?')))
fact('wit_appearances', len(A), 'travel.csv + testimony_from_statements.csv', 'appearances (alt_testimony.py rule)')
wit = {surname(x[1]) for x in A}
fact('wit_people', len(wit), 'travel.csv + testimony_from_statements.csv', 'distinct witnesses by surname')
fact('wit_first_year', min(x[0][:4] for x in A), 'same', 'first appearance year'); fact('wit_last_year', max(x[0][:4] for x in A), 'same', 'last appearance year')
fact('wit_anthropic', sum(1 for x in A if x[2].upper().startswith('ANTHROPIC')), 'same', 'appearances in Anthropic capacity')
wtsv('c2_v3_witnesses.tsv', ['date', 'witness', 'org'], [{'date': a, 'witness': w, 'org': o} for a, w, o in sorted(A)])
# --- 2. fellows: network -> hill moves, all Horizon; hosts
RD = [r for r in b.RD if b.ev(r) and r['direction'] == 'network->hill']
def pkey(n): return re.sub(r'[^a-z]', '', (n or '').lower().split(',')[0] if ',' in (n or '') else (n or '').lower().split()[-1] if (n or '').split() else '')
fact('hill_rows', len(RD), 'revolving_door.csv', 'network->hill evidence rows')
fact('hill_all_horizon', 'yes' if all('HORIZON' in (r['prior_org'] or '').upper() for r in RD) else 'no', 'revolving_door.csv', 'every prior_org is Horizon')
def host(o):
    u = (o or '').upper()
    return 'commission' if 'COMMISSION' in u else 'gao' if ('GOVERNMENT ACCOUNTABILITY' in u or u.strip() == 'GAO') else 'committee' if 'COMMITTEE' in u else 'office'
hp = collections.defaultdict(set)
for r in RD: hp[host(r['org_now'])].add(pkey(r['person']))
for k in ('office', 'committee', 'commission', 'gao'): fact(f'hill_host_{k}', len(hp[k]), 'revolving_door.csv org_now', f'people placed at a {k} (name-folded)')
P24 = (PACK / 'figures/congress-24-horizon-fellows.svg')
fact('horizon_choose', 'yes' if 'each fellow and office choose each other' in (PACK / 'README.md').read_text() else 'no', 'README.md figure 24 row', 'the pack says fellow and office choose each other')
# --- 3/9. grants: the AI class with and without SFF recommendations that have no payment record (PG16 effect file)
e = json.load(open(PACK / 'research/gap-sweep-20261127/promotion/PG16-20261128/effect.json'))['story']
ai_after = e['after']['scale.grants_and_grant_bar']['all_funder_ai_2015_2026']; ai_q1b = e['Q1b_sff_recommendations_without_payment_record_to_context']['scale.grants_and_grant_bar']['all_funder_ai_2015_2026']
fact('ai_usd', ai_after['dollars'], 'PG16 effect.json story.after', 'AI, biosecurity and related grants, 2015-2026'); fact('ai_norec_usd', ai_q1b['dollars'], 'PG16 effect.json story.Q1b', 'without SFF recommendations lacking a payment record')
fact('ai_rec_usd', ai_after['dollars'] - ai_q1b['dollars'], 'derived', 'recommendations with no payment record'); fact('ai_rec_rows', ai_after['rows'] - ai_q1b['rows'], 'derived', 'their rows')
fact('mcCaleb_in_roster', 'no' if not any('MCCALEB' in (r['name'] or '').upper() for r in b.EN) else 'yes', 'research/entities.csv', 'Jed McCaleb has a roster row')
# --- 7. member-facing grants (figure 21 rule)
G = [r for r in b.GR if b.ev(r) and b.amt(r['amount_usd']) > 0 and '990_group=approved_future' not in (r['note'] or '')]
MF = [r for r in G if (r['member_facing_function'] or '').strip()]
fact('mf_rows', len(MF), 'grants.csv', 'member-facing grant rows, every cause, all years'); fact('mf_usd', sum(b.amt(r['amount_usd']) for r in MF), 'grants.csv', 'their dollars')
fact('mf_grantees', len({(r['payee_id'] or r['payee']).strip() for r in MF}), 'grants.csv', 'distinct grantees')
cais = [r for r in MF if 'CAIS' in (r['payee'] or '').upper() or 'CENTER FOR AI SAFETY ACTION' in (r['payee'] or '').upper()]
fact('mf_cais_usd', sum(b.amt(r['amount_usd']) for r in cais), 'grants.csv', 'CAIS Action Fund member-facing grants')
fact('mf_cais_payers', ' / '.join(sorted({r['payer'] for r in cais})), 'grants.csv', 'their payer as filed')
# --- 6. network people's gifts other than people listing Anthropic as employer
gr = {g['g']: g for g in D['direct']['groups']}
fact('hastings_usd', gr['Reed Hastings']['usd'], 'story/data.json direct.groups', 'Reed Hastings (Anthropic director)')
fact('direct_nonanth_pre2021', sum(x['o'] for x in D['direct']['by_quarter'] if x['q'][:4] < '2021'), 'story/data.json direct.by_quarter', 'others, dated before 2021 (Anthropic founded 2021)')
fact('hastings_board_quote', 'yes' if 'Reed Hastings' in (PACK / 'research/primary/C10-anthropic-leadership-and-board/issuer/company.txt').read_text() else 'no', 'saved Anthropic company page', 'Hastings named on the board')
# --- 10. roster rule words
plan = (PACK / 'PLAN.md').read_text()
fact('rule_people_vehicles', 'yes' if 'led or joined a priced Anthropic round at $50M or more, or holds 1% or more, personally or through a controlled vehicle' in plan else 'no', 'PLAN.md 1.1a', 'investors in the network are people and their vehicles')
# --- polish: travel basis, outside-spending committees
SJ = [r for r in rd(PACK / 'research/members_network.csv') if r['cohort'] == 'sitting']
tv = {r['row_id']: r for r in b.TV}; t9 = collections.Counter()
for r in SJ:
    ids = (r['t9_ids'] or '').split()
    if not ids: continue
    t9['filing' if any('gift' in (tv.get(i, {}).get('source_type') or '') for i in ids) else 'page'] += 1
fact('travel_filing', t9['filing'], 'members_network.csv t9_ids -> travel.csv source_type', 'members whose tie is on a travel filing'); fact('travel_page', t9['page'], 'same', 'members whose tie is an event page or cite')
sp = {r['row_id']: r for r in b.SP}; com = collections.defaultdict(set)
for r in SJ:
    for i in (r['t3b_ids'] or '').split():
        c = (sp.get(i, {}).get('payer') or '?').strip().upper(); c = {'HMP': 'HOUSE MAJORITY PAC', 'SMP': 'SENATE MAJORITY PAC'}.get(c, c); com[c].add(r['key'])
top = sorted(com.items(), key=lambda kv: -len(kv[1]))[:5]
wtsv('c2_v3_outside.tsv', ['committee', 'members'], [{'committee': c, 'members': len(m)} for c, m in top])
fact('sup_committees_n', len(com), 'members_network.csv t3b_ids -> super_pac_c4.csv', 'committees naming members')
# --- the 533 members, each with the kinds of tie that reach them (for the dot matrix); counts must equal the pack's 457 / 341 / 116 / 76
KD = rd(T / 'c2_kinds.tsv'); MR = []
for r in SJ:
    ks = [k for k in KD if float(r.get(f"t{k['t']}_n") or 0) > 0]
    st = 'direct' if any(k['indirect'] != 'yes' for k in ks) else 'indirect' if ks else 'none'
    MR.append({'key': r['key'], 'chamber': r['chamber'], 'party': r['party'], 'status': st, 'kinds': len(ks)})
wtsv('c2_v3_members.tsv', ['key', 'chamber', 'party', 'status', 'kinds'], MR)
for st in ('direct', 'indirect', 'none'): fact(f'mx_{st}', sum(1 for m in MR if m['status'] == st), 'members_network.csv sitting, eleven kinds', f'members {st}')
# --- v4 (audit read-v3-network): Hastings before his board seat; grants as figure 21 counts them; member-facing organisations; witnesses by kind
HMr = {r['row_id']: r for r in b.HM}
hids = {i for r in SJ for i in (r['t1_ids'] or '').split()}
hrows = [HMr[i] for i in hids if i in HMr and 'REED' in (HMr[i]['payer'] or '').upper() and 'HASTINGS' in (HMr[i]['payer'] or '').upper()]
fact('hastings_rows_sum', sum(b.amt(r['amount_usd']) for r in hrows), 'members_network.csv t1_ids -> hard_money.csv', 'Hastings counted lines (must equal hastings_usd)')
fact('hastings_board_date', '2025-05-28', 'research/primary/C70c-standing-watch-2026-09-20/issuer-anthropic-news.html (post "Reed Hastings appointed to Anthropic’s board of directors", publishedOn)', 'checked in checks.py N19')
fact('hastings_pre_board', sum(b.amt(r['amount_usd']) for r in hrows if r['date'] < '2025-05-28'), 'hard_money.csv', 'Hastings counted dollars dated before 2025-05-28')
G21 = [r for r in b.GR if b.ev(r) and b.amt(r['amount_usd']) > 0 and '990_group=approved_future' not in (r['note'] or '')]
_unp2 = {r['row_id'] for r in b.load('grant_payment_unproven')}
G21 = [r for r in G21 if r['row_id'] not in _unp2]
AI = [r for r in G21 if b.cause_of(r) == 'ai_tech_biosecurity_gcr' and '2015' <= (r['date'] or r['fiscal_year'] or '')[:4] <= '2026']
def gkey(v): return re.sub(r"(GROUP)?(AI)?$", "", re.sub(r"(INC|LLC|CORPORATION)$", "", re.sub(r"^THE", "", re.sub(r"[^A-Z0-9]", "", (v or "?").upper()))))
bg = collections.Counter(); gf = {}
for r in AI:
    k = gkey(r['payee']); gf.setdefault(k, r['payee']); bg[k] += b.amt(r['amount_usd'])
fact('ai_usd_rows', sum(bg.values()), 'grants.csv, figure 21 rules, 2015-2026', 'must equal ai_usd')
fact('grantees_1526', len(bg), 'grants.csv, figure 21 rules, 2015-2026', 'grantees in the card period')
top18 = bg.most_common(18)
fact('others_1526_n', len(bg) - 18, 'derived', 'grantees beyond the 18 drawn'); fact('others_1526_usd', sum(bg.values()) - sum(v for _, v in top18), 'derived', 'their dollars')
wtsv('c2_v4_top18.tsv', ['grantee', 'usd'], [{'grantee': gf[k], 'usd': v} for k, v in top18])
MFo = {gkey(r['payee']) for r in MF}
wtsv('c2_v4_mf_orgs.tsv', ['key', 'payee_examples'], [{'key': k, 'payee_examples': ' | '.join(sorted({r['payee'] for r in MF if gkey(r['payee']) == k}))} for k in sorted(MFo)])
fact('mf_names', len(MFo), 'grants.csv member-facing rows, figure 21 name key', 'distinct payee names after figure 21 folding')
# identity proven by the filings themselves: a trailing parenthetical abbreviation, and a "dba" line naming both of an organisation's names
def okey(v): return gkey(re.sub(r'\s*\([A-Z]{2,6}\)\s*$', '', v or ''))
alias = {}
# v11: the source line that states both names may be a row whose money is not counted (a recommendation that repeats ledger
# payments); its statement of the two names stands whatever the row's role, so it is read from grants_dba_names.csv (any role)
DBA = [r['payee'] for r in rd(PACK / 'research/grants_dba_names.csv')]
for payee in [r['payee'] for r in MF] + DBA:
    m = re.match(r'(.+?)\s*\(dba\s+(.+?)\)', payee or '', re.I)
    if m: alias[okey(m.group(1))] = okey(m.group(2)); alias[okey(payee)] = okey(m.group(2))
ORG = {alias.get(okey(r['payee']), okey(r['payee'])) for r in MF}
fact('mf_orgs', len(ORG), 'grants.csv member-facing rows', 'organisations: parenthetical abbreviations and dba names folded (identity stated in the filing; dba lines of any role, grants_dba_names.csv)')
fact('mf_has_horizon', 'yes' if any(k.startswith('HORIZON') for k in MFo) else 'no', 'grants.csv', 'Horizon among member-facing grantees')
fact('mf_cais_n', len(cais), 'grants.csv', 'CAIS Action Fund member-facing grant rows')
fact('mf_cais_first', min((r['date'] or r['fiscal_year'])[:4] for r in cais), 'grants.csv', 'first year'); fact('mf_cais_last', max((r['date'] or r['fiscal_year'])[:4] for r in cais), 'grants.csv', 'last year')
HZ = [r for r in G21 if (r['payee'] or '').upper().startswith('HORIZON') and b.cause_of(r) == 'ai_tech_biosecurity_gcr']
fact('horizon_purposes', ' | '.join(sorted({(r['purpose'] or r['program'] or '').strip()[:60] for r in HZ})), 'grants.csv', 'purpose as filed of the Horizon grants')
fact('horizon_rows_usd', sum(b.amt(r['amount_usd']) for r in HZ), 'grants.csv', 'Horizon AI-class grant dollars')
cls_ = lambda o: 'anthropic' if o.upper().startswith('ANTHROPIC') else 'schmidt' if 'SCHMIDT' in o.upper() else 'funded'
for c_ in ('anthropic', 'schmidt', 'funded'): fact(f'witk_{c_}', sum(1 for x in A if cls_(x[2]) == c_), 'c2_v3_witnesses.tsv', f'appearances, {c_} capacity')
# --- member table date
fact('join_mtime_utc', next(r['original_file_time_utc'] for r in rd(INP / 'MANIFEST.tsv') if r['path'] == 'data/inputs/congress/research/members_network.csv')[11:16] + ' UTC', 'research/members_network.csv', 'file time of the member table in the snapshot (data/inputs/MANIFEST.tsv original_file_time_utc)')
with open(T / 'c2_facts.tsv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, ['key', 'value', 'source', 'how'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(FACTS)
print({r['key']: r['value'] for r in FACTS if r['key'] in have and r['key'].startswith(('wit_', 'hill_', 'ai_', 'mf_', 'hastings', 'direct_nonanth_pre', 'travel_', 'sup_comm', 'join_', 'mcCaleb', 'rule_', 'horizon_choose'))})
print([(c, len(m)) for c, m in top])
