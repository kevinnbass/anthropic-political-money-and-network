"""Make the frozen input snapshot (data/inputs/) and the saved sources (sources/) from the projects they came from.

NOTE (v11): this script made the snapshot of v5 to v10. For the network card it sets story/data.json back to the values v5 read
and words every status against v5. Since v11 the network card reads the pack as it stands: its pack objects are replaced by
scripts/refresh_network_inputs.py. Do not run this script as it stands: it would undo that, and it would also take in the
money trace tables as they are today, which moves the money card (README, "What is known to be open").

This runs only where those projects are (the author's machine); a clone never needs it. It is kept so that the snapshot can be
remade and audited. Usage:

    python3 scripts/vendor_inputs.py PROJECTS THREE_CHAIRMEN V5_DIR LDA_DIR

PROJECTS        the folder that holds the congress pack (congress/)
THREE_CHAIRMEN  the huang-three-chairmen-ties repository (two files are copied from it, nothing else is read)
V5_DIR          the folder that built the v5 cards (special/one-card-congress): its tables/inputs.tsv and c2_inputs.tsv give the
                sha256 of each input as v5 read it, and its tables/c2_facts.tsv the values v5 read from story/data.json
LDA_DIR         Senate LDA API responses for client "anthropic", fetched for this repository (2024, 2025, 2026 pages 1 and 2)

Writes data/inputs/** with data/inputs/MANIFEST.tsv, and sources/** with sources/SOURCES.tsv. Queries the lake twice
(lake-psql, read-only role) for the Senate LDA rows the build and the checks read."""
import csv, io, datetime, hashlib, html, json, os, re, shutil, subprocess, sys
from pathlib import Path

csv.field_size_limit(10 ** 9)
ROOT = Path(__file__).resolve().parents[1]
PROJ, TC, V5, LDAD = (Path(a).resolve() for a in sys.argv[1:5])
CONG = PROJ / 'congress'
MT = CONG / 'research' / 'money-trace-20261126'
INP = ROOT / 'data' / 'inputs'; SRC = ROOT / 'sources'
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
MAN = []
V5SHA = {}
for n in ('inputs.tsv', 'c2_inputs.tsv'):
    for r in csv.DictReader(open(V5 / 'tables' / n, encoding='utf-8'), delimiter='\t'):
        V5SHA[Path(r['path']).resolve()] = r['sha256']
V5FACT = {r['key']: r['value'] for r in csv.DictReader(open(V5 / 'tables' / 'c2_facts.tsv', encoding='utf-8'), delimiter='\t')}
V5_BUILT = '2026-11-30T23:26:15Z'   # the story/data.json v5 read (its built_utc, printed on the network card)


def sha(b): return hashlib.sha256(b).hexdigest()
def ftime(p): return datetime.datetime.fromtimestamp(p.stat().st_mtime, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def rel_orig(p):
    p = Path(p).resolve()
    for base, pre in ((PROJ, ''), (TC.parent, '')):
        try: return pre + p.relative_to(base).as_posix()
        except ValueError: pass
    raise ValueError(p)


def manifest(dest, orig, what, producer, status, note='', v5_time=''):
    b = dest.read_bytes()
    o = Path(orig) if not isinstance(orig, str) else None
    MAN.append({'path': dest.relative_to(ROOT).as_posix(), 'original_path': rel_orig(o) if o else orig, 'sha256': sha(b), 'bytes': len(b),
                'what': what, 'producer': producer, 'original_file_time_utc': ftime(o) if o else TODAY, 'v5_file_time_utc': v5_time,
                'status': status, 'note': note})


def status_of(src):
    s = V5SHA.get(src.resolve())
    if s is None: return time_status(src)
    return 'same bytes as v5 read' if s == sha(src.read_bytes()) else 'changed after v5 (v5 bytes not kept); gives the same tables (build --check)'


def time_status(src):
    return ('not hashed by v5; file time after v5 (' + ftime(src) + '): changed after v5, v5 bytes not kept; gives the same tables (build --check)'
            if ftime(src) > V5_BUILT else 'not hashed by v5; file time before v5 (' + ftime(src) + '): the bytes v5 read')


def copy(src, dest_rel, what, producer, note=''):
    dest = INP / dest_rel; dest.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, dest)
    manifest(dest, src, what, producer, status_of(src), note)


# ---- 1. money trace tables (the money card) and the roster
MONEY = {
 'donor_gifts.tsv': "people who list Anthropic as employer: each counted gift to a member or candidate (FEC filings)",
 'card_totals.tsv': 'per member: counted total, rank', 'rankings.tsv': 'per member: totals on every basis and ranks',
 'donors.tsv': 'per person: totals', 'donor_other_federal.tsv': "the same people's other federal gifts (parties, joint committees, PACs, super PACs, candidates not in Congress), deduplicated by scripts/donor_full.py",
 'donor_superpac.tsv': 'their gifts to super PACs', 'donor_state.tsv': 'their state and local gifts (state registers)',
 'donor_state_coverage.tsv': 'which state registers were searched, and how far',
 'network/anthropac_gifts.tsv': "AnthroPAC's gifts (its own FEC reports) and refunds its recipients reported",
 'lobbyists/lob_named.tsv': "gifts of lobbyists named on Anthropic's LDA reports (quarter rule)",
 'network/receipts.tsv': 'receipts of network committees as their FEC reports list them (Public First Action and others)',
 'network/members_summary.tsv': 'per member: outside spending by network committees', 'reattributions_applied.tsv': 'gifts reattributed by the filer',
 'outside/company_read.tsv': "Anthropic PBC's own gifts, read line by line", 'outside/company_read_totals.tsv': 'their totals by channel',
 'outside/company_register_lines.tsv': "every state-register line whose giver is Anthropic PBC or its state PACs, each with one disposition (v8: the lines counted = yes (new) are added beside company_read.tsv)",
 'donor_state_searchable.tsv': 'per state: whether its registers are searchable in full for an employer (whole period on disk, employer box filled, every file read), with the reason',
}
for rel, what in MONEY.items():
    copy(MT / rel, f'congress/research/money-trace-20261126/{rel}', what, 'congress project, money trace (research/money-trace-20261126)')
DUP = MT / 'donor_other_federal_duplicates.tsv'
_d = [r for r in csv.DictReader(open(DUP, encoding='utf-8'), delimiter='\t') if r['status'].startswith('kept')]
_dest = INP / 'congress/research/money-trace-20261126/donor_other_federal_duplicates.tsv'
with open(_dest, 'w', newline='', encoding='utf-8') as fh:
    _w = csv.DictWriter(fh, ['period', 'status', 'rule', 'committee_id', 'date', 'kept_tran_id', 'other_tran_id', 'kept_amount', 'other_amount'], delimiter='\t',
                        lineterminator='\n', extrasaction='ignore'); _w.writeheader(); _w.writerows(_d)
manifest(_dest, DUP, 'pairs the duplicate rules R1, R1-amend, R2 found and kept as suspected (a check allows exactly these)', 'congress project, scripts/donor_full.py',
         'extract; ' + time_status(DUP), f'{len(_d)} rows whose status starts "kept" (the only rows the check reads); columns period, status, rule, committee_id, date, kept_tran_id, other_tran_id, kept_amount, other_amount')
# v7: every state-register line whose employer or occupation names Anthropic, with its disposition (donor_full's register reader, GAPS G347).
# The build reads it for the Texas PAC's receipts and the not-counted people; it has no address column (checked by the address scan).
copy(MT / 'donor_state_register_lines.tsv', 'congress/research/money-trace-20261126/donor_state_register_lines.tsv',
     'every state-register line whose employer or occupation names Anthropic, each with one disposition (counted, duplicate, not counted: new person or company)',
     'congress project, scripts/donor_full.py (state register reader)')
copy(MT / 'db_csv/identity_same_name_test.csv', 'congress/research/money-trace-20261126/db_csv/identity_same_name_test.csv',
     'same-name pairs of people tested for identity: verdict proven one, or not established (kept apart)', 'congress project, money trace (GAPS G318)')
copy(CONG / 'research/roster_serving.csv', 'congress/research/roster_serving.csv', 'the 533 members serving on 2026-11-26 (House Clerk and Senate lists)', 'congress pack')

# ---- 2. the two three-chairmen tables (nothing else of that repository)
copy(TC / 'data/lobbying/rows/lobbying_spend.tsv', 'huang-three-chairmen-ties/data/lobbying/rows/lobbying_spend.tsv', "Anthropic's quarterly lobbying spending from its own LDA reports", 'huang-three-chairmen-ties repository')
copy(TC / 'data/ads_key/rows/pfa_funding.tsv', 'huang-three-chairmen-ties/data/ads_key/rows/pfa_funding.tsv', "Anthropic's announced gifts to Public First Action and their sources", 'huang-three-chairmen-ties repository')

# ---- 3. the network card's pack objects
sd_src = CONG / 'story/data.json'; D = json.loads(sd_src.read_text(encoding='utf-8'))
cur = {'built_utc': D['built_utc'], **{f'record.{k}': D['record'][k] for k in ('confirmed', 'held', 'none_found', 'rows')}}
D['built_utc'] = V5_BUILT
for k in ('confirmed', 'held', 'none_found', 'rows'): D['record'][k] = int(V5FACT[f'record_{k}'])
dest = INP / 'congress/story/data.json'; dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(D, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
manifest(dest, sd_src, "the pack's computed objects (story/data.json) the network card reads", 'congress pack, scripts/story_data.py',
         'reconstructed', 'the file v5 read (built 2026-11-30T23:26:15Z, sha256 ' + V5SHA.get(sd_src.resolve(), '?') + ') was rewritten by the pack at '
         + cur['built_utc'] + ' and no copy was kept. This is the later file with the four fields that differ restored to the values v5 read '
         '(from v5 tables/c2_facts.tsv): built_utc ' + cur['built_utc'] + ' -> ' + V5_BUILT + ', record ' + json.dumps({k: cur[k] for k in cur if k != 'built_utc'})
         + ' -> ' + json.dumps({k: D['record'][k] for k in ('confirmed', 'held', 'none_found', 'rows')}) + '. Every other value the build reads gives the same tables as v5 (build --check).')
src = CONG / 'research/members_network.csv'; d = INP / 'congress/research/members_network.csv'; d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, d)
manifest(d, src, 'the pack member join: one row per member, the evidence row ids of each kind of tie', 'congress pack, scripts/build_join.py',
         status_of(src), 'the card prints the file time of the table v5 read (v5_file_time_utc, from v5 tables/c2_facts.tsv join_mtime_utc)',
         v5_time='2026-11-30T' + V5FACT['join_mtime_utc'][:5] + 'Z')
for g in sorted(CONG.glob('figures/congress-*.html')):
    if re.match(r'congress-(01|05|21|24|25|26)-', g.name):
        copy(g, f'congress/figures/{g.name}', 'a pack figure page the network card reads numbers from', 'congress pack figure builders')
copy(CONG / 'research/gap-sweep-20261127/promotion/PG16-20261128/effect.json', 'congress/research/gap-sweep-20261127/promotion/PG16-20261128/effect.json',
     'grants for AI and related work with and without SFF recommendations that have no payment record', 'congress pack, promotion PG16')

# ---- 4. excerpts (texts the build or a check reads; the whole file is not ours to redistribute or is mostly unrelated)
def collapse(t): return re.sub(r'\s+', ' ', t)


def excerpt(src, needles, dest, url, what, producer, before=300, after=300, mode='text', kind='excerpt'):
    raw = src.read_bytes(); t = raw.decode('utf-8', errors='replace')
    if mode == 'text': t = collapse(t)
    spans = []
    for n in needles:
        i = t.find(n)
        if i < 0: raise SystemExit(f'needle not found in {src}: {n!r}')
        spans.append([max(0, i - before), min(len(t), i + len(n) + after)])
    spans.sort(); merged = []
    for a, b in spans:
        if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
        else: merged.append([a, b])
    head = (f'EXCERPT, not the whole page.\nsource: {url}\nsaved copy: {rel_orig(src)} sha256 {sha(raw)} bytes {len(raw)} (file time {ftime(src)})\n'
            f'passages: each passage a card quotes or the build or a check reads, with context; passages are separated by a line […]\n====\n')
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(head + '\n[…]\n'.join(t[a:b] for a, b in merged) + '\n', encoding='utf-8')
    return sha(raw), len(raw)


def pack_excerpt(rel, needles, what, **kw):
    src = CONG / rel; dest = INP / 'congress' / rel
    excerpt(src, needles, dest, f'congress pack {rel}', what, 'congress pack', **kw)
    manifest(dest, src, what, 'congress pack', 'excerpt; ' + time_status(src), 'the lines the build or a check reads; the whole file is not part of this repository')


pack_excerpt('README.md', ['The headline stays 457 of 533.', 'each fellow and office choose each other'], "the pack README: two sentences the build tests")
plan = (CONG / 'PLAN.md').read_text(encoding='utf-8').split('\n')
i0 = next(i for i, l in enumerate(plan) if l.startswith('### 1.1 The network')); i1 = next(i for i, l in enumerate(plan) if l.startswith('### 1.2'))
j0 = next(i for i, l in enumerate(plan) if '**§1.1a Roster criteria.**' in l); j1 = next(i for i, l in enumerate(plan) if '§1.1a amendment (2026-09-28, from X28-R001)' in l)
dest = INP / 'congress/PLAN.md'
dest.write_text(f'EXCERPT, not the whole file.\nsource: congress pack PLAN.md sha256 {sha((CONG / "PLAN.md").read_bytes())} (file time {ftime(CONG / "PLAN.md")})\n'
                'passages: section 1.1 (the network, in tiers) and the section 1.1a roster criteria with their amendments to 2026-09-28: the definition of the network the cards use\n====\n'
                + '\n'.join(plan[i0:i1]) + '\n[…]\n' + '\n'.join(plan[j0:j1 + 1]) + '\n', encoding='utf-8')
manifest(dest, CONG / 'PLAN.md', 'the pack plan, sections 1.1 and 1.1a: who is in the network', 'congress pack', 'excerpt', 'sections 1.1 and 1.1a only')
pack_excerpt('research/primary/C10-anthropic-leadership-and-board/issuer/company.txt', ['Reed Hastings'], "Anthropic's company page (saved): names Reed Hastings on the board")
pack_excerpt('research/primary/C70c-standing-watch-2026-09-20/issuer-anthropic-news.html', ['Reed Hastings appointed'],
             "Anthropic's news index (saved): the post appointing Reed Hastings and its publishedOn date", before=1000, after=200, mode='raw')

# ---- 5. extracts of the pack's gated tables (the rows and columns tools/build_tables2_v3.py reads)
sys.path.insert(0, str(CONG / 'scripts')); os.chdir(CONG)
import build_figures as bf  # noqa: E402
import build_figures2 as b2  # noqa: E402
SJ = [r for r in csv.DictReader(l for l in open(CONG / 'research/members_network.csv', encoding='utf-8') if not l.startswith('#')) if r['cohort'] == 'sitting']
ids = lambda col: {i for r in SJ for i in (r[col] or '').split()}


def extract(name, rows, cols, why):
    dest = INP / 'congress/research' / f'{name}.csv'; dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols, extrasaction='ignore', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    src = CONG / 'research' / f'{name}.csv'
    manifest(dest, src, why, 'congress pack (gated rows)', 'extract; ' + time_status(src), f'{len(rows)} rows; columns {", ".join(cols)} (the rest of the table is not read)')
    return {r['row_id'] for r in rows if 'row_id' in r}


keep = set()
keep |= extract('entities', b2.EN, ['row_id', 'name'], 'roster entities: row id and name (witness capacity; one roster name test)')
t9 = ids('t9_ids'); keep |= extract('travel', [r for r in b2.TV if (r['event'] or '').startswith('hearing testimony') or r['row_id'] in t9],
                                    ['row_id', 'event', 'entity_id', 'traveler', 'date', 'source_type'], 'hearing testimony rows, and the travel rows members_network.csv cites')
TS = bf.load('testimony_from_statements'); extract('testimony_from_statements', TS, list(TS[0].keys()), 'testimony found in member statements')
tsid = {r['row_id'] for r in TS}
keep |= extract('member_statements', [r for r in b2.MS if r['row_id'] in tsid], ['row_id', 'date', 'speaker'], 'the statement rows testimony_from_statements cites')
keep |= extract('revolving_door', [r for r in b2.RD if r['direction'] == 'network->hill'], ['row_id', 'direction', 'prior_org', 'person', 'org_now'], 'moves from network groups to Hill offices')
GRX = [dict(r, note=r['note'] if '990_group=approved_future' in (r['note'] or '') else '') for r in b2.GR if bf.ev(r) and bf.amt(r['amount_usd']) > 0]
keep |= extract('grants', GRX, ['row_id', 'payer', 'payee', 'payee_id', 'amount_usd', 'date', 'fiscal_year', 'purpose', 'program', 'member_facing_function', 'note'],
                'network funders’ grants bound as evidence with a positive amount (the only ones the build counts); note kept only where it holds '
                '990_group=approved_future, the one text the build tests')
t3b = ids('t3b_ids'); keep |= extract('super_pac_c4', [r for r in b2.SP if r['row_id'] in t3b], ['row_id', 'payer'], 'outside-spending rows members_network.csv cites (payer only)')
t1 = ids('t1_ids'); keep |= extract('hard_money', [r for r in b2.HM if r['row_id'] in t1], ['row_id', 'payer', 'amount_usd', 'date'], 'gifts of network people that members_network.csv cites')
GPU = bf.load('grant_payment_unproven'); extract('grant_payment_unproven', GPU, list(GPU[0].keys()), 'grant payments that may restate an award (not added)')
shutil.copyfile(CONG / 'research/grant_causes.csv', INP / 'congress/research/grant_causes.csv')
manifest(INP / 'congress/research/grant_causes.csv', CONG / 'research/grant_causes.csv', 'one cause class per grant row', 'congress pack, lane C158', time_status(CONG / 'research/grant_causes.csv'))
dest = INP / 'congress/case_roles.tsv'
with open(dest, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['row_id', 'role'])
    for rid in sorted(keep): w.writerow([rid, bf.ROLE.get(rid, '')])
manifest(dest, CONG / 'case.json', "each extracted row's binding role in the pack's case.json (evidence or other; empty if unbound)", 'congress pack, case.json',
         'extract; ' + time_status(CONG / 'case.json'), 'the role of every row in the extracts above; case.json itself (93 MB) is not part of this repository')

# ---- 6. the lake (two query results, saved as returned)
def lake(name, q, what):
    out = subprocess.run(['lake-psql', '-At', '-F', '\t', '-c', q], capture_output=True, text=True, check=True).stdout
    dest = INP / 'lake' / name; dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text('# ' + q + '\n' + out, encoding='utf-8')
    manifest(dest, 'lake.lda_filings (PostgreSQL lake of the author; Senate LDA filings)', what, 'Senate Lobbying Disclosure Act filings via the lake', 'query result')


lake('lda_2023.tsv', "select filing_period, filing_type, income, registrant::json->>'name', client::json->>'name' from lake.lda_filings "
     "where ((client::json->>'name') ilike 'anthropic%' or (client::json->>'name') ilike '%on behalf of anthropic%') and filing_year='2023' and income is not null order by 1, 4",
     "2023: outside firms' lobbying income from Anthropic")
lake('lda_anthropic_2024_2025.tsv', "select filing_year||' '||upper(left(filing_period,1))||'', filing_period, filing_type, expenses, dt_posted from lake.lda_filings where (client::json->>'name') ilike 'anthropic%' "
     "and (registrant::json->>'name') ilike 'anthropic%' and expenses is not null and filing_year in ('2024','2025') order by dt_posted",
     "Anthropic's own LDA reports 2024-2025 (a check compares them with lobbying_spend.tsv)")

# ---- v6: IRS Form 8872 lines (the cross-check of people's gifts to section 527 groups; nothing from them is summed)
OUTR = MT / 'outside/outside_rows.tsv'
KINDS = ('8872 A filed employer/occupation receipt', '8872 A conduit filed employer/occupation receipt', '8872 A company receipt')
_cols = ['id', 'kind', 'date', 'amount_usd', 'giver', 'giver_tie_to_anthropic', 'recipient', 'register', 'address_of_the_very_page', 'saved_as', 'already_held', 'confidence', 'check_result']
_rows = [r for r in csv.DictReader(open(OUTR, encoding='utf-8'), delimiter='\t') if r['kind'] in KINDS]
_dest = INP / 'congress/research/money-trace-20261126/outside/outside_rows_8872.tsv'
with open(_dest, 'w', newline='', encoding='utf-8') as fh:
    _w = csv.DictWriter(fh, _cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); _w.writeheader(); _w.writerows(_rows)
manifest(_dest, OUTR, 'IRS Form 8872 Schedule A lines whose employer box names Anthropic (individuals and the ActBlue Non-Federal conduit) and the company\u2019s own 8872 gifts',
         'congress project, lane hide-irs-527 (outside/outside_rows.tsv)', 'extract; ' + time_status(OUTR),
         f'{len(_rows)} rows of the kinds {", ".join(KINDS)}; the column exact_quotation (it carries contributors\u2019 street addresses) is left out; outside_rows.tsv is 100 MB')
PG57 = CONG / 'research/gap-sweep-20261127/promotion/PG57-20261201'
_c = [r for r in csv.DictReader(open(PG57 / 'candidates.csv', encoding='utf-8')) if r['payer_type'] == 'individual']
for r in _c:
    first = r['quote_300'].split('\n')[0].split(' / ')[0]
    parts = re.split(r'\s{2,}', first.strip())
    r['employer_as_filed'] = parts[1] if len(parts) > 1 else ''
    sp = CONG / r['saved_path']; r['saved_sha256'] = sha(sp.read_bytes())
_dest = INP / 'congress/research/gap-sweep-20261127/promotion/PG57-20261201/candidates_people.csv'; _dest.parent.mkdir(parents=True, exist_ok=True)
with open(_dest, 'w', newline='', encoding='utf-8') as fh:
    _w = csv.DictWriter(fh, ['payer', 'employer_as_filed', 'payee', 'payee_id', 'date', 'amount_usd', 'filing_type', 'period', 'url', 'saved_path', 'saved_sha256', 'offset', 'role'],
                        lineterminator='\n', extrasaction='ignore'); _w.writeheader(); _w.writerows(_c)
manifest(_dest, PG57 / 'candidates.csv', 'IRS Form 8872 lines of individuals found by the PG57 review (giver, employer as filed, payee, date, amount, report)', 'congress pack, review PG57',
         'extract; ' + time_status(PG57 / 'candidates.csv'), f'{len(_c)} individual lines; employer read from the report line; quote_300 and note (they carry street addresses) left out')
_d = INP / 'congress/research/gap-sweep-20261127/promotion/PG57-20261201/reports.csv'; shutil.copyfile(PG57 / 'reports.csv', _d)
manifest(_d, PG57 / 'reports.csv', 'the 76 IRS Form 8872 reports PG57 read', 'congress pack, review PG57', time_status(PG57 / 'reports.csv'))

with open(INP / 'MANIFEST.tsv', 'w', newline='', encoding='utf-8') as fh:
    cols = ['path', 'original_path', 'sha256', 'bytes', 'what', 'producer', 'original_file_time_utc', 'v5_file_time_utc', 'status', 'note']
    w = csv.DictWriter(fh, cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(sorted(MAN, key=lambda r: r['path']))

# ---- 7. sources/: saved pages (government records whole; news and company pages as excerpts) and the Senate LDA responses
PG = V5 / 'pages'; SRCROWS = []
V5S = {r['path']: r for r in csv.DictReader(open(PG / 'SOURCES.tsv', encoding='utf-8'), delimiter='\t')}


def src_row(path_rel, url, fetched, how, what, kind, whole_sha='', whole_bytes=''):
    b = (SRC / path_rel).read_bytes()
    SRCROWS.append({'path': path_rel, 'url': url, 'fetched_utc': fetched, 'how': how, 'what the card takes from it': what, 'sha256': sha(b), 'bytes': len(b),
                    'kind': kind, 'whole_sha256': whole_sha or sha(b), 'whole_bytes': whole_bytes or len(b)})


for name in ('fec-contribution-limits-2025-2026.html', 'help-candidates-and-committees_filing-reports_individual-contributions.html',
             'help-candidates-and-committees_filing-reports_individual-contributions.txt',
             'help-candidates-and-committees_dates-and-deadlines_2026-reporting-dates_2026-quarterly-filers.html',
             'help-candidates-and-committees_dates-and-deadlines_2026-reporting-dates_2026-quarterly-filers.txt', 'tx-filers.csv'):
    (SRC / 'pages').mkdir(parents=True, exist_ok=True)
    r = V5S.get('pages/' + name) or V5S.get('pages/' + name.replace('.txt', '.html'))
    if name == 'tx-filers.csv':   # the Texas export: drop street, mailing, postal-code and telephone columns (people's addresses); city and state kept
        rows = list(csv.reader(open(PG / name, newline='', encoding='utf-8')))
        keep_c = [i for i, c in enumerate(rows[0]) if not re.search(r'(Addr[12]|PostalCode|Region|PhoneNumber|PhoneExt)$', c)]
        with open(SRC / 'pages' / name, 'w', newline='', encoding='utf-8') as fh:
            csv.writer(fh, lineterminator='\n').writerows([[x[i] for i in keep_c] for x in rows])
        whole = (PG / name).read_bytes()
        src_row('pages/' + name, r['url'], r['fetched_utc'], r['how'], r['what the card takes from it'],
                f'whole government record with {len(rows[0]) - len(keep_c)} columns removed (street and mailing addresses, postal codes, telephone numbers of filers, treasurers and chairs; city and state kept)',
                sha(whole), len(whole))
        continue
    whole = (PG / name).read_bytes(); t = whole.decode('utf-8')
    t2, nk = re.subn(r"API_KEY = '[A-Za-z0-9]+'", "API_KEY = '[removed: the fec.gov site API key the page embeds]'", t)
    (SRC / 'pages' / name).write_text(t2, encoding='utf-8')
    src_row('pages/' + name, r['url'], r['fetched_utc'], r['how'] + ('' if name.endswith(('.html', '.csv')) else ' (text of the page)'), r['what the card takes from it'],
            'whole (government record)' + (f'; the site API key the page embeds in its script ({nk} place) replaced by a note' if nk else ''), sha(whole), len(whole))
# v7: the Texas PAC's own report covers (TEC bulk export, cover.csv): what it reports received and spent. Columns kept: no names, addresses or phones.
import zipfile
_TZ = MT / 'lanes/sweep-state-money/pages/tx-tec.zip'
_cols = ['recordType', 'formTypeCd', 'reportInfoIdent', 'receivedDt', 'infoOnlyFlag', 'filerIdent', 'filerName', 'reportTypeCd1', 'periodStartDt', 'periodEndDt',
         'totalContribAmount', 'totalExpendAmount', 'contribsMaintainedAmount']
with zipfile.ZipFile(_TZ) as z, z.open('cover.csv') as fh:
    _r = csv.DictReader(io.TextIOWrapper(fh, encoding='utf-8', errors='replace'))
    _rows = [x for x in _r if x['filerIdent'] == '00091213']
with open(SRC / 'pages' / 'tx-tec-cover-anthropic-texas-pac.csv', 'w', newline='', encoding='utf-8') as fh:
    _w = csv.DictWriter(fh, _cols, lineterminator='\n', extrasaction='ignore'); _w.writeheader(); _w.writerows(_rows)
_wb = _TZ.read_bytes()
src_row('pages/tx-tec-cover-anthropic-texas-pac.csv', 'https://prd.tecprd.ethicsefile.com/public/cf/public/TEC_CF_CSV.zip', ftime(_TZ), 'bulk export saved by the congress project (lanes/sweep-state-money/pages/tx-tec.zip); cover.csv rows of filer 00091213',
        "the Texas PAC's reported receipts and expenditures (total contributions, total expenditures, period), to show what it received came from people who list Anthropic",
        f'extract: the {len(_rows)} cover rows of filer 00091213 (Anthropic PBC Political Action Committee - Texas), {len(_cols)} columns (no names, addresses or telephone numbers)', sha(_wb), len(_wb))
HT = [h for h in sorted((V5 / 'build').glob('card-*.html'))]
QUOTES = sorted({q for h in HT for q in re.findall(r'“([^”]*)”', collapse(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', h.read_text(encoding='utf-8'), flags=re.S)))))})
EX = [
 ('pages/anthropic-donation-public-first-action.jina.txt', PG / 'anthropic-donation-public-first-action.jina.txt',
  ['cannot be used to influence the election of any candidate for federal, state, or local office', 'bringing our total support to $40 million'], 'text'),
 ('pages/anthropic-donate-public-first-action.jina.txt', PG / 'anthropic-donate-public-first-action.jina.txt', ['Anthropic is contributing $20 million to'], 'text'),
 ('pages/anthropic-donation-public-first-action.html', PG / 'anthropic-donation-public-first-action.html', ['publishedOn\\":\\"2026-07-21', 'datePublished":"2026-07-21'], 'raw'),
 ('pages/anthropic-donate-public-first-action.html', PG / 'anthropic-donate-public-first-action.html', ['datePublished":"2026-02-12'], 'raw'),
]
jina = collapse((PG / 'anthropic-donation-public-first-action.jina.txt').read_text(encoding='utf-8'))
EX[0][2].extend(q for q in QUOTES if q in jina)
for rel, src, needles, mode in EX:
    r = V5S[rel]
    ws, wb = excerpt(src, needles, SRC / rel, r['url'], '', '', mode=mode)
    src_row(rel, r['url'], r['fetched_utc'], r['how'], r['what the card takes from it'], 'excerpt', ws, wb)
for rel, src, needles, url, fetched, what in (
 ('pages/reuters-financetime.html', MT / 'lanes/mt2-public-first/pages/reuters-financetime.html', ['broad coalition of donors'],
  'https://financetime.org/legal/government/corporate-political-donations-shatter-record-646-million-so-far-us-midterms-2026-08-27', '',
  'Reuters (reprint), 2026-08-27: a Public First Action spokesperson said its money comes from "a broad coalition of donors" and declined to name them (card: "names no donor but Anthropic")'),
 ('pages/mission-local-debate.html', MT / 'lanes/audit-a6-5/members/cornyn/statement_pages/mission-local-debate.html', ['half of its total fundraising'],
  'https://missionlocal.org/2026/10/scott-wiener-connie-chan-ai-debate/', '', 'Mission Local, 2026-10-14: a spokesperson said Anthropic’s amount was "half of its total fundraising"')):
    ws, wb = excerpt(src, needles, SRC / rel, url, '', '', mode='text')
    src_row(rel, url, fetched or ftime(src), 'project saved copy (' + rel_orig(src) + ')', what, 'excerpt', ws, wb)
for n in ('anthropic-2024.json', 'anthropic-2025.json', 'anthropic-2026.json', 'anthropic-2026-p2.json'):
    (SRC / 'lda').mkdir(parents=True, exist_ok=True); shutil.copyfile(LDAD / n, SRC / 'lda' / n)
    y = n[10:14]; pg = '&page=2' if 'p2' in n else ''
    src_row('lda/' + n, f'https://lda.gov/api/v1/filings/?client_name=anthropic&filing_year={y}{pg}', ftime(LDAD / n), 'fetched from the Senate LDA API for this repository',
            f"Anthropic's own quarterly lobbying reports {y}" + (' (page 2)' if pg else ''), 'whole (government record)')
with open(SRC / 'SOURCES.tsv', 'w', newline='', encoding='utf-8') as fh:
    cols = ['path', 'url', 'fetched_utc', 'how', 'what the card takes from it', 'sha256', 'bytes', 'kind', 'whole_sha256', 'whole_bytes']
    w = csv.DictWriter(fh, cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(SRCROWS)
print(f'inputs {len(MAN)}, sources {len(SRCROWS)}, quotations on the cards {len(QUOTES)}')
