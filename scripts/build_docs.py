"""Write the generated documents from the committed tables, build records and templates:

    docs/NUMBER_SOURCES.tsv   every number printed on the two tall cards: value, table row or expression, inputs, public source
    docs/DATA.md              every table and input, with its columns
    docs/CHECKS.md            every check, what it proves, its control, its last result
    docs/METHOD.md, AGENTS.md from docs/templates/ (numbers filled in from the tables, never typed)
    CHANGES.md                v1 to v13, from docs/ROUNDS.md

python3 scripts/build_docs.py          write them
python3 scripts/build_docs.py --check  exit 1 if any written file would change (stale)"""
import ast, csv, json, re, sys
from pathlib import Path

csv.field_size_limit(10 ** 9)
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_cards as BC  # noqa: E402  (formats and facts; importing it builds nothing)

T, B, INP = ROOT / 'tables', ROOT / 'build', ROOT / 'data' / 'inputs'
MTP = 'data/inputs/congress/research/money-trace-20261126/'
PKP = 'data/inputs/congress/'


def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


F1, F2 = BC.F1, BC.F2
FMT = BC.FMT
MAN = rd(INP / 'MANIFEST.tsv')

# ---------------------------------------------------------------- template filling
def fill(text):
    def one(m):
        kind, key, fmt = (m.group(1).split(':') + ['', ''])[:3]
        if kind in ('f1', 'f2'):
            F = F1 if kind == 'f1' else F2
            return FMT[fmt or 'str'](F[key])
        if kind == 's1':
            return FMT[fmt](sum(F1[k] for k in key.split('+')))
        if kind == 'd1':   # difference a-b
            a, b = key.split('-')
            return FMT[fmt](F1[a] - F1[b])
        if kind == 'BLOCK':
            return BLOCKS[key]()
        raise KeyError(m.group(0))
    return re.sub(r'\{\{([^}]+)\}\}', one, text)


def table_md(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])


def parts_table():
    GP = rd(T / 'grand_total_parts.tsv')
    rows = [[r['label'], FMT['usd'](float(r['usd'])), FMT['usd'](float(r['past_year'])), r['first'], r['last']] for r in GP]
    rows.append(['**All seven**', '**' + FMT['usd'](F1['grand_total']) + '**', '**' + FMT['usd'](F1['gt_year']) + '**', '', ''])
    return table_md(['Part', 'Dollars', f'In the year {BC.FMT["dlong"](F1["win_year_start"])} to {BC.FMT["dlong"](F1["end_date"])}', 'First dated', 'Last dated'], rows)


def headline(n):
    return next(r['headline'] for r in rd(B / 'headlines.tsv') if r['card'] == str(n))


def checks_line():
    return (B / 'checks.txt').read_text(encoding='utf-8').strip().splitlines()[-1]


AUD = ROOT / 'audit'


def audit_table():
    rows = []
    for d, what in (('read-v2-money', 'independent read of v2, money card'), ('read-v2-network', 'independent read of v2, network card'),
                    ('read-v3-money', 'independent read of v3, money card'), ('read-v3-network', 'independent read of v3, network card'),
                    ('confirm-v4', 'confirm-only pass on v4, both cards'), ('confirm-v7', 'confirm-only check of v7 (not published), money card; 58 new state rows opened on the registers'),
                    ('confirm-v8', 'confirm-only check of v8 (not published), money card; 111 new company lines opened on the filings'),
                    ('confirm-v9', 'confirm-only check of v9 (not published), money card; total recomputed, fill rates measured again'),
                    ('confirm-v12', 'confirm-only check of v11 (network card) and v12 (money card): every number and sentence that moved, recomputed from the inputs and the saved FEC reports')):
        p = AUD / d
        if d == 'confirm-v12':   # its own form: verdicts in capitals, and claims made wrong on purpose (controls.tsv) counted apart
            C = rd(p / 'confirm.tsv'); K = {r['claim_id'] for r in rd(p / 'controls.tsv')}; real = [r for r in C if r['claim_id'] not in K]
            ok = sum(1 for r in real if r['verdict'] == 'CONFIRMED'); wd = sum(1 for r in real if r['verdict'] == 'CONFIRMED, WORDING')
            ref = sum(1 for r in C if r['claim_id'] in K and r['verdict'] == 'NOT CONFIRMED')
            rows.append([f'`audit/{d}/`', what, f'{len(real)} claims checked, {ok} confirmed, {wd} confirmed with a wording point, {len(real) - ok - wd} not; '
                         f'{ref} of {len(K)} claims made wrong on purpose refused', f'{len(rd(p / "dispositions.tsv"))} (documents only; no number and no picture changed)'])
            continue
        if d.startswith('confirm'):
            C = rd(p / 'confirm.tsv'); conf = sum(1 for r in C if r['verdict'].startswith('confirmed'))
            fixed_in = {'confirm-v4': 'v5', 'confirm-v7': 'v8, published in v10', 'confirm-v8': 'v9, published in v10', 'confirm-v9': 'v10'}[d]
            rows.append([f'`audit/{d}/`', what, f'{len(C)} claims checked, {conf} confirmed, {len(C) - conf} not', f'{len(rd(p / "dispositions.tsv"))} (all fixed in {fixed_in})'])
        else:
            Fd = rd(p / 'findings.tsv'); Dd = rd(p / 'dispositions.tsv')
            sev = {}
            for r in Dd: sev[r['severity'].split('→')[0]] = sev.get(r['severity'].split('→')[0], 0) + 1
            rows.append([f'`audit/{d}/`', what, f'{len(Fd)} elements read', f'{len(Dd)} findings (' + ', '.join(f'{v} {k}' for k, v in sorted(sev.items())) + ')'])
    return table_md(['Folder', 'What', 'Read', 'Findings with one disposition each'], rows)


def not_applied():
    out = []
    for d in ('read-v2-money', 'read-v2-network', 'read-v3-money', 'read-v3-network'):
        for r in rd(AUD / d / 'dispositions.tsv'):
            if re.match(r'(not applied|not changed)', r['disposition'], re.I):
                out.append(f'- `audit/{d}`: {r["finding"].strip()} -> {r["disposition"].strip()}')
    return '\n'.join(out) or '- none'


def clean_time():
    p = ROOT / 'docs' / 'CLEAN_CLONE_CHECK.txt'
    if not p.exists(): return 'about ten seconds'
    m = re.findall(r'CHECK PASSED in (\d+) s', p.read_text(encoding='utf-8'))
    return f'about {m[0]} seconds on the author’s machine (docs/CLEAN_CLONE_CHECK.txt)' if m else 'about ten seconds'


def inputs_list():
    rows = []
    for r in MAN:
        rows.append([f'`{r["path"].replace("data/inputs/", "")}`', r['what'], r['status'].split(';')[0]])
    return table_md(['Input (under data/inputs/)', 'What', 'Status'], rows)


def pfa_files():
    PG = rd(T / 'pfa_gave.tsv')
    return ', '.join(sorted({r['file'] for r in PG}))


def _states():
    R = [r for r in rd(INP / 'congress/research/money-trace-20261126/donor_state_coverage.tsv') if re.fullmatch(r'[A-Z]{2}', r['state'])]
    cls = lambda v: 'full' if v.startswith(('yes', 'searched')) else 'part' if v.startswith('partly') else 'blocked' if v.startswith('blocked') else 'other'
    best = {}
    for r in R:
        c = cls(r['searched']); order = ['full', 'part', 'blocked', 'other']
        best[r['state']] = min(best.get(r['state'], 'other'), c, key=order.index)
    rows = {k: sum(1 for r in R if cls(r['searched']) == k) for k in ('full', 'part', 'blocked')}
    return R, best, rows


def states_list(k):
    # v9: from donor_state_searchable.tsv (one row per state: its measured fill rate, verdict and reason)
    S = rd(INP / 'congress/research/money-trace-20261126/donor_state_searchable.tsv')
    want = {'full': lambda v: v == 'searchable in full', 'screen': lambda v: v.startswith('in full by an earlier'), 'part': lambda v: v == 'in part', 'blocked': lambda v: v == 'not'}[k]
    R = [r for r in S if want(r['verdict'])]
    rate = lambda r: f" {r['fill_rate_pct']}%" if r.get('fill_rate_pct') else ''
    if k == 'full':
        return ', '.join(r['state'] + rate(r) for r in R) + f' ({len(R)} states)'
    if k == 'screen':
        return ', '.join(r['state'] for r in R) + (f' ({R[0]["reason"]})' if R else '')
    return '; '.join(f"{r['state']}{rate(r)} ({r['reason']})" for r in R) + f' ({len(R)} states)'


def states_rule():
    S = rd(INP / 'congress/research/money-trace-20261126/donor_state_searchable.tsv')
    return next(r['rule'] for r in S if r.get('rule'))


def states_note():
    S = rd(INP / 'congress/research/money-trace-20261126/donor_state_searchable.tsv')
    n = sum(1 for r in S if r['verdict'] == 'searchable in full')
    lo = min((r for r in S if r['verdict'] == 'searchable in full'), key=lambda r: float(r['fill_rate_pct']))
    return ('History of this count: v5 printed 10 (rows of `donor_state_coverage.tsv`, Arkansas counted twice); v6 printed 9 (distinct states of that table); '
            'v7, not published, would have printed 16 (states with a register file read whole); v8, not published, 11 (a first per-state verdict, without a '
            f'measured fill rate: it held North Dakota and left out Georgia); v9, not published, and v10 print {n}, by the measured rule above. The count is of states searchable for '
            'PEOPLE who list Anthropic as employer. Gifts found in a state searchable only in part are still counted wherever the line carries the employer '
            '(Illinois: the people\u2019s and the company\u2019s lines found there are counted); such a state is not searchable in full because most of its lines '
            'leave the box empty, so other gifts there may not be found. '
            f'The card says \u201c{n} states searchable by employer\u201d, not \u201cin full\u201d (v10; v9 said \u201cin full\u201d), because the rule asks for the box '
            f'to be filled on at least 50% of lines, not on all of them: the lowest rate among the {n} is {lo["fill_rate_pct"]}% ({lo["state"]}).')


def xcheck():
    X = rd(T / 'people_527_crosscheck.tsv'); A = [r for r in X if r['employer_names_anthropic'] == 'yes']
    F = {r['key']: r['value'] for r in rd(T / 'crosscheck_facts.tsv')}
    cnt = [r for r in A if r['matches'] == '1']; nf = [r for r in A if r['matches'] == '0']
    cond = [r for r in nf if r['kind'].startswith('conduit')]; gift = [r for r in nf if not r['kind'].startswith('conduit')]
    usd = lambda R: f"${sum(float(r['usd']) for r in R):,.0f}"
    by = {}
    for r in cnt: by[r['status'].replace('counted: ', '')] = by.get(r['status'].replace('counted: ', ''), 0) + 1
    out = [f'IRS Form 8872 cross-check (v6; `tables/people_527_crosscheck.tsv`, rule in `tools/crosscheck_527.py`; nothing from it is added to any total). '
           f'Of {len(A)} Form 8872 lines whose employer box names Anthropic, {len(cnt)} ({usd(cnt)}) are already counted, each exactly once: '
           + '; '.join(f'{v} through {k}' for k, v in sorted(by.items())) + '. '
           f'{len(nf)} ({usd(nf)}) have no counted line: {len(cond)} ActBlue Non-Federal conduit copies ({usd(cond)}), for which no summed state line was found '
           '(ActBlue Non-Federal passes gifts on to state and local recipients; the gift passed on may be to a recipient in a state not searched), and these gifts to the filing group: '
           + '; '.join(f"{r['giver_as_filed']} to {re.sub(r' [(]EIN.*', '', r['recipient'])}, {r['date']}, ${float(r['usd']):,.0f}" for r in gift) + '. '
           'They are listed, not added. Checks X5 (no Form 8872 line summed on top of its register line), X7 (no gift summed once per register: '
           'multi-state committees such as the DGA Victory Fund, filed in several states, are one line) and X8 (the company’s own Form 8872 gifts summed once; '
           'the DGA’s $750,000 once) pass, each with a planted fault that fails. '
           f'IRS Form 8872 has been read for people only in reports posted after March 2026 (and the few earlier lines above); earlier reports are not read.']
    return ' '.join(out)


def cls_full(r): return r['searched'].startswith(('yes', 'searched'))


BLOCKS = {'STATES_RULE': states_rule, 'STATES_SCREEN': lambda: states_list('screen'), 'STATES_FULL': lambda: states_list('full'), 'STATES_PART': lambda: states_list('part'), 'STATES_BLOCKED': lambda: states_list('blocked'),
          'STATES_NOTE': states_note, 'XCHECK': xcheck, 'PARTS_TABLE': parts_table, 'HEADLINE_1': lambda: headline(1), 'HEADLINE_2': lambda: headline(2), 'CHECKS_LINE': checks_line,
          'AUDIT_TABLE': audit_table, 'NOT_APPLIED': not_applied, 'CLEAN_TIME': clean_time, 'INPUTS_TABLE': inputs_list, 'PFA_FILES': pfa_files,
          'N_INPUTS': lambda: str(len(MAN)), 'N_CHECKS': lambda: str(len([l for l in (B / 'checks.txt').read_text().splitlines() if l.startswith(('PASS', 'FAIL'))]))}

# ---------------------------------------------------------------- number sources
PUBLIC = {
 'donor_gifts.tsv': "FEC: the receiving committees' reports (bulk itemized-receipt files and e-filings); each input line names its filing (filing_file, filing_tran)",
 'donors.tsv': 'FEC, as donor_gifts.tsv', 'rankings.tsv': 'FEC, as donor_gifts.tsv', 'card_totals.tsv': 'FEC, as donor_gifts.tsv',
 'donor_other_federal.tsv': "FEC: the receiving committees' reports (source, file_num, tran_id, image_num on each line)",
 'refunds_own_reports.tsv': "FEC: the two campaigns' own reports (file_num, tran_id on each line)",
 'donor_superpac.tsv': 'FEC, as donor_other_federal.tsv', 'reattributions_applied.tsv': "FEC: the filers' reattribution lines",
 'donor_state.tsv': 'state campaign-finance registers (state and source on each line)',
 'donor_state_register_lines.tsv': 'state campaign-finance registers, read line by line (register, file and line on each row)',
 'tx-tec-cover-anthropic-texas-pac.csv': "Texas Ethics Commission bulk export: the Texas PAC's report covers (filer 00091213)", 'donor_state_coverage.tsv': 'state campaign-finance registers (which were searched)',
 'anthropac_gifts.tsv': "FEC: AnthroPAC's own reports (committee C00946111); refunds from its recipients' reports",
 'lob_named.tsv': "Senate LDA: Anthropic's LD-2 reports (who lobbied for it each quarter) and those lobbyists' LD-203 contribution reports",
 'receipts.tsv': "FEC: the recipients' reports", 'members_summary.tsv': 'FEC independent-expenditure reports',
 'company_read.tsv': "FEC and state registers (Anthropic PBC's gifts as listed); Texas Ethics Commission for the Texas PAC (sources/pages/tx-filers.csv)",
 'company_read_totals.tsv': 'as company_read.tsv', 'lobbying_spend.tsv': "Senate LDA: Anthropic's own LD-2 reports (sources/lda/)",
 'lda_2023.tsv': 'Senate LDA: 2023 LD-2 reports of the firms lobbying for Anthropic', 'lda_anthropic_2024_2025.tsv': "Senate LDA: Anthropic's own LD-2 reports",
 'pfa_funding.tsv': "Anthropic's announcements of Feb. 12 and July 21, 2026 (sources/pages/anthropic-*.html)",
 'roster_serving.csv': 'House Clerk and Senate member lists (members serving Nov. 26, 2026)',
 'data.json': "the congress pack's gated rows: FEC, Senate LDA, IRS Form 990 grant schedules and funders' grant lists, hearing witness lists, travel filings, member statements",
 'members_network.csv': "the congress pack's gated rows, one row per member (each row id cites its document in the pack)",
 'grants.csv': "IRS Form 990 grant schedules and funders' published grant lists", 'travel.csv': 'congressional hearing witness lists; House and Senate travel filings',
 'testimony_from_statements.csv': "members' statements naming a witness", 'member_statements.csv': "members' statements",
 'revolving_door.csv': 'fellowship and staff pages', 'entities.csv': "the congress pack roster", 'super_pac_c4.csv': 'FEC independent-expenditure reports',
 'hard_money.csv': "FEC: the receiving committees' reports", 'grant_causes.csv': 'the congress pack (cause class per grant)', 'case_roles.tsv': "the congress pack's case file",
 'effect.json': "the congress pack's promotion record PG16 (its measure, computed again for v11)", 'grant_payment_unproven.csv': 'the congress pack',
 'grants_dba_names.csv': "funders' published grant lists (lines that state both names of an organisation)",
 'congress-21-grants-to-intermediaries.html': "the pack's figure 21 page (grants)", 'congress-24-fellowship-pipeline.html': "the pack's figure 24 page (fellows)",
 'congress-26-committee-testimony.html': "the pack's figure 26 page (testimony)", 'congress-05-revolving-door-both-directions.html': "the pack's figure 5 page",
 'congress-01-connection-grid.html': "the pack's figure 1 page", 'congress-25-ie-for-and-against-members.html': "the pack's figure 25 page",
 'README.md': "the pack README (excerpt)", 'identity_same_name_test.csv': "the project's identity test of same-name pairs (FEC lines of each name)", 'PLAN.md': 'the pack plan, sections 1.1 and 1.1a (excerpt)', 'company.txt': "Anthropic's company page (saved; excerpt)",
}
BYBASE = {Path(r['path']).name: r['path'] for r in MAN}
KEYWORDS = [('figure 21', 'congress-21-grants-to-intermediaries.html'), ('figure 24', 'congress-24-fellowship-pipeline.html'),
            ('figure 26', 'congress-26-committee-testimony.html'), ('figure 05', 'congress-05-revolving-door-both-directions.html'),
            ('roster', 'roster_serving.csv'), ('PG16', 'effect.json'), ('story/data.json', 'data.json'), ('company page', 'company.txt'),
            ('lake_lda_2023', 'lda_2023.tsv'), ('PLAN.md', 'PLAN.md'), ('README', 'README.md')]
PART_INPUTS = {'people': ['donor_gifts.tsv', 'donor_other_federal.tsv', 'donor_state.tsv'], 'company': ['company_read.tsv'], 'pfa': ['pfa_funding.tsv'],
               'lobbying': ['lobbying_spend.tsv', 'lda_2023.tsv'], 'anthropac': ['anthropac_gifts.tsv'], 'txpac': ['company_read.tsv'], 'lobbyists': ['lob_named.tsv']}
NODE_INPUTS = {'senate': ['donor_gifts.tsv', 'rankings.tsv', 'anthropac_gifts.tsv', 'lob_named.tsv', 'roster_serving.csv'],
               'house': ['donor_gifts.tsv', 'rankings.tsv', 'anthropac_gifts.tsv', 'lob_named.tsv', 'roster_serving.csv'],
               'cands': ['donor_gifts.tsv', 'donor_other_federal.tsv', 'company_read.tsv'], 'party': ['rankings.tsv', 'donor_other_federal.tsv', 'anthropac_gifts.tsv'],
               'noreport': ['rankings.tsv'], 'jfc': ['donor_other_federal.tsv'], 'superpac': ['donor_other_federal.tsv'], 'pacs': ['donor_other_federal.tsv', 'anthropac_gifts.tsv'],
               'state': ['donor_state.tsv', 'company_read.tsv'], 'g527': ['company_read.tsv'], 'ballot': ['company_read.tsv'],
               'src_people': PART_INPUTS['people'], 'src_pac': ['anthropac_gifts.tsv', 'company_read.tsv'], 'src_lobby': ['lob_named.tsv'], 'src_company': ['company_read.tsv']}
TABLE_INPUTS = {'c2_kinds.tsv': ['data.json', 'members_network.csv'], 'c2_grantees.tsv': ['congress-21-grants-to-intermediaries.html'],
                'monthly_parts.tsv': sorted({x for v in PART_INPUTS.values() for x in v})}


ALL_MONEY = sorted({x for v in PART_INPUTS.values() for x in v})
OVERRIDE = {k: ALL_MONEY for k in ('gt_year_share', 'gt_year_nopfa_share', 'end_date', 'win_year_start', 'gt_before_2025', 'gt_year', 'gt_top_usd_nopfa', 'gt_top_month_nopfa')}
OVERRIDE.update({k: ['grants.csv', 'case_roles.tsv', 'grant_causes.csv', 'grant_payment_unproven.csv'] for k in ('others_1526_n', 'others_1526_usd', 'ai_rec_usd', 'ai_rec_rows')})
OVERRIDE.update({'ai_rec_usd': ['effect.json'], 'ai_rec_rows': ['effect.json']})
OVERRIDE.update({k: ['card_totals.tsv', 'anthropac_gifts.tsv', 'lob_named.tsv', 'roster_serving.csv'] for k in ('reach_any3_S', 'reach_any3_H', 'reach_any3')})
OVERRIDE.update({k: ['travel.csv', 'testimony_from_statements.csv', 'member_statements.csv', 'entities.csv', 'case_roles.tsv'] for k in ('wit_first_year', 'wit_last_year')})
OVERRIDE.update({'direct_nonanth_usd': ['data.json'], 'people_names_pairs': ['identity_same_name_test.csv']})


def inputs_for_source(src):
    out = [b for b in BYBASE if (b in src or re.search(r'\b' + re.escape(b.rsplit('.', 1)[0]) + r'\b', src)) and b not in ('README.md', 'PLAN.md', 'data.json')]
    out += [b for k, b in KEYWORDS if k in src]
    return sorted(set(out))


FACTSRC = {}
for n, F in (('facts.tsv', F1), ('c2_facts.tsv', F2)):
    for r in rd(T / n): FACTSRC[r['key']] = (n, r['source'], r['how'])


def fact_inputs(key, seen=None):
    seen = seen or set()
    if key in seen or key not in FACTSRC: return []
    seen.add(key)
    n, src, how = FACTSRC[key]
    ins = inputs_for_source(src) + OVERRIDE.get(key, [])
    if key.startswith('gt_') and key[3:] in PART_INPUTS: ins += PART_INPUTS[key[3:]]
    if not ins:   # derived: follow the keys named in its "how"
        for k in re.findall(r'[a-z][a-z0-9_]+', how):
            if k in FACTSRC and k != key: ins += fact_inputs(k, seen)
    if not ins and src.endswith('.tsv') and (T / src).exists():
        ins += TABLE_INPUTS.get(src, sorted({x for v in PART_INPUTS.values() for x in v}))
    return sorted(set(ins))


def number_sources():
    rows = []
    NAME = {'1': 'anthropic-political-money-tall.png', '2': 'anthropic-network-and-congress-tall.png'}
    for r in rd(B / 'card_numbers.tsv'):
        if r['variant'] != 'full': continue
        k, ref = r['kind'], r['ref']
        if k == 'fact':
            n, src, how = FACTSRC[ref]; F = F1 if n == 'facts.tsv' else F2
            val, frm, howt, ins = F[ref], f'tables/{n} key={ref}', f'{src}: {how}', fact_inputs(ref)
        elif k == 'cell':
            tab, where, col = ref.split(' :: '); a, b_ = where.split('=')
            row = next(x for x in rd(T / tab) if x[a] == b_)
            val, frm, howt = row[col], f'tables/{tab} row {where}, column {col}', ''
            ins = PART_INPUTS.get(b_) if tab == 'grand_total_parts.tsv' else NODE_INPUTS.get(b_) if tab == 'nodes.tsv' else TABLE_INPUTS.get(tab, [])
            if tab == 'c2_kinds.tsv': howt = 'members per kind of tie, from the pack join'
        elif k == 'sum':
            parts = ref.split('+'); vals = []; ins = []
            for p in parts:
                if p.startswith('nodes.'):
                    vals.append(float(next(x for x in rd(T / 'nodes.tsv') if x['node'] == p[6:])['usd'])); ins += NODE_INPUTS.get(p[6:], [])
                else:
                    vals.append(F1[p]); ins += fact_inputs(p)
            val, frm, howt = round(sum(vals), 2), 'sum of ' + ' + '.join(parts), ' + '.join(f'{v:,.2f}' for v in vals)
        else:
            val, frm, howt, ins = r['printed'], 'literal', ref, []
        ins = sorted(set(ins))
        pub = '; '.join(dict.fromkeys(PUBLIC.get(i, '') for i in ins if PUBLIC.get(i)))
        if 'pfa_gave' in ref:
            pub = f"FEC: the six recipients' reports, filings {pfa_files()} (tables/pfa_gave.tsv)"
        if k == 'literal' and '$200' in r['printed']:
            pub = 'FEC page sources/pages/help-candidates-and-committees_filing-reports_individual-contributions.html'
        rows.append([NAME[r['card']], r['part'], r['printed'], val, k, frm, howt, '; '.join(BYBASE.get(i, i) for i in ins), pub])
    import io
    s = io.StringIO(); w = csv.writer(s, delimiter='\t', lineterminator='\n')
    w.writerow(['card', 'part', 'printed', 'value', 'kind', 'from', 'how', 'input_files', 'public_source']); w.writerows(rows)
    return s.getvalue()

# ---------------------------------------------------------------- DATA.md
TABLE_DESC = {
 'facts.tsv': 'Every money-card number with its source table and how it is computed (key, value, source, how).',
 'c2_facts.tsv': 'Every network-card number with its source and how it is computed.',
 'grand_total_parts.tsv': 'The seven parts of the grand total: dollars, dollars in the past year, first and last dated dollar.',
 'people_lines_summed.tsv': 'v6: every line the people part sums, one row each (route, person, date, dollars, recipient, state, filing pointer); its sum equals the people part (check X5).',
 'people_527_crosscheck.tsv': 'v6: each IRS Form 8872 line (gifts to section 527 groups) whose employer box names Anthropic, with the summed line it matches or "no counted line found". Rule in tools/crosscheck_527.py; nothing here is summed.',
 'multi_register_pairs.tsv': 'v6: pairs of summed people lines that look like one gift in two registers (two routes, or two states); must be empty (check X7).',
 'company_527_crosscheck.tsv': "v6: the company's own Form 8872 gifts against company_read.tsv: each summed once, or held there as qualified (check X8).",
 'crosscheck_facts.tsv': 'v6: counts from the Form 8872 cross-check.',
 'monthly_parts.tsv': 'Dollars by part and month (lobbying spread evenly over the days of its quarter; the $40 million on its two announcement dates).',
 'monthly.tsv': "The people's counted gifts to members and candidates by month.", 'monthly_all.tsv': 'All gift parts by month.',
 'flow.tsv': 'One row per ribbon of the flow figure: source, target, dollars, the facts it sums.', 'nodes.tsv': 'Flow figure nodes: dollars, party split, members reached.',
 'top_members.tsv': 'Members with the most counted gifts.', 'givers_top.tsv': 'The largest givers among people who list Anthropic as employer.',
 'superpacs.tsv': 'Their gifts to super PACs by recipient.', 'company_527.tsv': "Anthropic PBC's gifts to section 527 groups by recipient.",
 'lobbying_spend.tsv': "Anthropic's quarterly lobbying spending (its own LD-2 reports).", 'lake_lda_2023.tsv': "2023 lobbying firms' income from Anthropic (lake query result).",
 'reconcile.tsv': "The people's total computed four ways (all must agree).", 'fed_dupes_removed.tsv': 'Duplicate pairs found among kept federal lines (must be empty).',
 'pfa_gave.tsv': "Public First Action's gifts as its six recipients reported them (file number and line).",
 'inputs.tsv': 'sha256 of each money-card input as the build read it.', 'c2_inputs.tsv': 'sha256 of each network-card input as the build read it.',
 'c2_kinds.tsv': 'Members reached by each of the eleven kinds of tie, two ways (n and n_join), with party split.', 'c2_dist.tsv': 'Members by number of kinds of tie.',
 'c2_givers.tsv': 'Network people giving to members, by group.', 'c2_grants.tsv': 'Network grants by year.', 'c2_ailobby.tsv': 'AI lobbying by year (network and labs).',
 'c2_mech.tsv': 'The channels drawn on the network card.', 'c2_grantees.tsv': 'Largest grantees as the pack figure 21 page prints them.',
 'c2_memberfacing.tsv': 'Member-facing grants as figure 21 prints them.', 'c2_v3_witnesses.tsv': 'Every witness appearance counted (date, witness, organisation).',
 'c2_v3_outside.tsv': 'Committees whose outside spending names members, by members named.', 'c2_v3_members.tsv': 'The 533 members: tie status (direct, indirect, none) and kinds.',
 'c2_v4_mf_orgs.tsv': 'Member-facing grantees folded into organisations.', 'c2_v4_top18.tsv': 'The 18 largest grantees drawn to scale.',
}
BUILD_DESC = {'card-1.html': 'the money card page (tall)', 'card-2.html': 'the network card page (tall)', 'card-1-short.html': 'money card, tall-short', 'card-2-short.html': 'network card, tall-short',
              'card-1-square.html': 'money card, square', 'card-2-square.html': 'network card, square', 'card_numbers.tsv': 'every printed number with how it was produced (fact, cell, sum, literal) and its variant',
              'headlines.tsv': 'the two headlines', 'number_sources.tsv': 'every printed number with its source, all variants', 'story.tsv': 'the cards in order with their headlines',
              'jobs.json': 'the render jobs (page, PNG, width)', 'capture.json': 'the render record (pixel sizes)', 'checks.txt': 'the last check run, one line per check'}


def cols_of(p):
    if p.suffix == '.json':
        try:
            d = json.loads(p.read_text(encoding='utf-8')); return 'JSON object; top-level keys: ' + ', '.join(list(d)[:40])
        except Exception: return 'JSON'
    if p.suffix in ('.tsv', '.csv'):
        with open(p, encoding='utf-8') as fh:
            for l in fh:
                if l.startswith('#'): continue
                return 'columns: ' + ', '.join(next(csv.reader([l], delimiter='\t' if p.suffix == '.tsv' else ',')))
    return 'text (excerpt)' if 'EXCERPT' in p.read_text(encoding='utf-8', errors='replace')[:200] else 'text'


def data_md():
    out = ['# Data', '', 'Generated by `scripts/build_docs.py` from the files themselves. Inputs: `data/inputs/MANIFEST.tsv` gives each one’s original path, sha256, '
           'producer, date and status. Saved source pages: `sources/SOURCES.tsv`.', '', '## Tables the build writes (tables/)', '']
    for p in sorted(T.glob('*.tsv')):
        out += [f'### tables/{p.name}', '', TABLE_DESC.get(p.name, ''), '', cols_of(p), '']
    out += ['## Build records (build/)', '']
    for p in sorted(B.glob('*')):
        out += [f'- `build/{p.name}`: {BUILD_DESC.get(p.name, "")}']
    out += ['', '## Inputs (data/inputs/)', '']
    for r in MAN:
        p = ROOT / r['path']
        out += [f'### {r["path"]}', '', f'{r["what"]}. From `{r["original_path"]}` ({r["producer"]}); {r["status"]}. {r["note"]}'.strip(), '', cols_of(p), '']
    out += ['## Saved sources (sources/)', '']
    for r in rd(ROOT / 'sources' / 'SOURCES.tsv'):
        out += [f'- `sources/{r["path"]}` ({r["kind"]}): {r["url"]}. {r["what the card takes from it"]}']
    return '\n'.join(out) + '\n'

# ---------------------------------------------------------------- CHECKS.md
def checks_md():
    src = (ROOT / 'tools' / 'checks.py').read_text(encoding='utf-8'); tree = ast.parse(src)
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    res = {}
    for l in (B / 'checks.txt').read_text(encoding='utf-8').splitlines():
        m = re.match(r'(PASS|FAIL) (.+?): (.*?)(?: \[control (caught|NOT CAUGHT)\])?$', l)
        if m: res[m.group(2)] = (m.group(1), m.group(3), m.group(4))
    out = ['# Checks', '', 'Generated by `scripts/build_docs.py` from `tools/checks.py` and the last run (`build/checks.txt`). Each check runs twice: once on the build, '
           'where it must pass, and once with a planted fault (its control), where it must fail. `build.py` fails unless every check passes and every control is caught.', '',
           f'Last run: `{checks_line()}`', '']
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ('check', 'mk1', 'mk2', 'mk2b')): continue
        if not n.args or not isinstance(n.args[0], ast.Constant): continue
        name = n.args[0].value
        if n.func.id == 'check':
            fn = n.args[1].id if isinstance(n.args[1], ast.Name) else ''
            plant = next((k.value for k in n.keywords if k.arg == 'plant'), None)
            body = funcs.get(fn)
            lines = [l.strip() for l in ast.get_source_segment(src, body).splitlines()[1:] if re.search(r'\bplant\b', l)] if body else []
            ctl = 'planted fault: `' + ' / '.join(lines)[:600] + '`' if lines else 'none'
        else:
            plant = n.args[1] if len(n.args) > 1 else None
            if isinstance(plant, ast.Tuple):
                a, b_ = (ast.literal_eval(x) if isinstance(x, ast.Constant) else '`' + ast.get_source_segment(src, x) + '` (computed)' for x in plant.elts)
                ctl = f'planted fault: the first card file’s text with “{a}” replaced by “{b_}” must fail'
            elif isinstance(plant, ast.Constant) and isinstance(plant.value, str):
                ctl = f'planted fault: “{plant.value}” added to the first card file’s text must fail'
            else:
                ctl = 'see tools/checks.py'
        st = res.get(name, ('?', '', ''))
        out += [f'## {name}', '', f'- result: {st[0]}: {st[1]}', f'- control: {ctl}' + (f' (last run: {st[2]})' if st[2] else ''), '']
    return '\n'.join(out) + '\n'

# ---------------------------------------------------------------- CHANGES.md
def changes_md():
    t = (ROOT / 'docs' / 'ROUNDS.md').read_text(encoding='utf-8')
    out = ['# Changes, v1 to v13', '', 'Generated by `scripts/build_docs.py` from `docs/ROUNDS.md` (one entry per build round). The audit reports behind v3 to v5 are in `audit/`.', '']
    for sec in re.split(r'\n(?=## Round )', t):
        m = re.match(r'## Round (\d+)(.*)', sec)
        if not m or 'repository' in m.group(2) or 'not published' in m.group(2): continue   # v7, v8 and v9 were not published: their rounds are in the v10 entry
        v = re.match(r' \(v(\d+)\)', m.group(2))
        out += [f'## v{v.group(1) if v else m.group(1)}' + re.sub(r'^ \(v\d+\)', '', m.group(2)), '']
        for l in sec.splitlines()[1:]:
            if re.match(r'- (Set out|What was wrong|Changed|Moved|Result|Grand total|Failed|Tried and dropped|Inputs)', l):
                out.append(l)
        out.append('')
    return '\n'.join(out) + '\n'


OUTPUTS = {
 'docs/NUMBER_SOURCES.tsv': number_sources, 'docs/DATA.md': data_md, 'docs/CHECKS.md': checks_md, 'CHANGES.md': changes_md,
 'docs/METHOD.md': lambda: fill((ROOT / 'docs/templates/METHOD.md').read_text(encoding='utf-8')),
 'AGENTS.md': lambda: fill((ROOT / 'docs/templates/AGENTS.md').read_text(encoding='utf-8')),
}


def main(argv):
    stale = []
    for rel, fn in OUTPUTS.items():
        text = fn(); p = ROOT / rel
        if '--check' in argv:
            if not p.exists() or p.read_text(encoding='utf-8') != text: stale.append(rel)
        else:
            p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding='utf-8')
    if '--check' in argv:
        print('stale: ' + ', '.join(stale) if stale else f'docs current ({len(OUTPUTS)} files)')
        return 1 if stale else 0
    print(f'wrote {len(OUTPUTS)} files')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
