"""v6: cross-check of IRS Form 8872 lines (gifts to section 527 groups, filed with the IRS) against the lines the money card sums.

Nothing here is added to any total. For each Form 8872 line whose employer box names Anthropic (individuals, and the ActBlue Non-Federal
conduit's lines for them), it looks for the same gift among the summed people lines (tables/people_lines_summed.tsv: donor_gifts,
donor_other_federal, donor_state as the build counts them):

    MATCH RULE: the same name key (surname, first given name; letter case, middle initials and punctuation aside), the amount within
    $1, the date within 10 days (registers date a gift differently: the IRS report dates Steven Bills's DGA gift Sept. 17, the state
    registers Sept. 21), and the same recipient (two federal lines: the same FEC committee id): a gift to the filing group matches a summed line whose recipient shares a significant
    word with it or is named by its initials (Democratic Governors Association = DGA Victory Fund); a conduit's copy (ActBlue
    Non-Federal passes gifts on to state and local recipients) matches a summed state line of any recipient. Its control is in
    tools/checks.py (X5 and X7).

It also lists, for the multi-register risk, every pair of summed people lines with the same name key, amount within $1 and date within
10 days found in two different registers (one gift summed twice would show here), and the company's own 8872 gifts against
company_read.tsv (each must be summed exactly once).

Writes tables/people_527_crosscheck.tsv, tables/multi_register_pairs.tsv, tables/company_527_crosscheck.tsv, tables/crosscheck_facts.tsv."""
import csv, re, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import T, M, PACK  # noqa: E402

DAYS = 10


def rd(p, d='\t'):
    with open(p, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter=d))


def wtsv(name, cols, rows):
    with open(T / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rows)


def key(name):
    """name key: SURNAME,FIRST (from 'SURNAME, FIRST M' or 'First M. Surname')"""
    n = re.sub(r'[^A-Za-z, \-]', ' ', name or '').upper().strip()
    if ',' in n:
        last, first = n.split(',', 1)
    else:
        parts = n.split(); last, first = (parts[-1], ' '.join(parts[:-1])) if parts else ('', '')
    first = (first.split() or [''])[0]
    return f'{re.sub(r"\s+", " ", last.strip())},{first}'


def d(s): return date.fromisoformat(s[:10])
def f(x): return float(x or 0)


STOP = {'THE', 'OF', 'AND', 'FOR', 'INC', 'PAC', 'FUND', 'VICTORY', 'COMMITTEE', 'FRIENDS', 'PEOPLE', 'CAMPAIGN', 'ACTION', 'EIN', 'NON', 'FEDERAL',
        'ASSOCIATION', 'DEMOCRATIC', 'REPUBLICAN', 'STATE', 'NATIONAL', 'TO', 'ELECT', 'CITIZENS', 'GOV', 'CONGRESS', 'SENATE', 'HOUSE', 'AMERICA',
        'AMERICAN', 'AMERICANS', 'MAJORITY', 'TEAM', 'LEADERSHIP', 'PARTY', 'COUNCIL', 'NEW', 'UNITED', 'PROJECT', 'FUTURE', 'VOTERS', 'DR', 'JR'}


def words(name): return [w for w in re.findall(r'[A-Z]+', (name or '').upper()) if len(w) > 1]


def same_recipient(a, b):
    wa, wb = words(re.sub(r'\(EIN[^)]*\)', '', a)), words(b)
    if set(wa) - STOP & set(wb) - STOP: return True
    ini = lambda ws: ''.join(w[0] for w in ws if w not in ('THE', 'OF', 'AND', 'INC'))
    return any(len(x) >= 3 and (x in wb or x in wa) for x in (ini(wa), ini(wb)))


def summed_matches(line, summed):
    k, a, dt = line['person_key'], f(line['usd']), d(line['date'])
    near = [s for s in summed if s['_k'] == k and abs(f(s['usd']) - a) <= 1 and abs((d(s['date']) - dt).days) <= DAYS]
    if line['kind'].startswith('conduit'):
        return [s for s in near if s['route'].startswith('state')]
    return [s for s in near if same_recipient(line['recipient'], s['recipient'])]


def load_summed():
    S = rd(T / 'people_lines_summed.tsv')
    for s in S: s['_k'] = s['person_key'].split('#')[0]
    return S


def lines_8872():
    out = []
    for r in rd(M / 'outside/outside_rows_8872.tsv'):
        if r['kind'] == '8872 A company receipt': continue
        out.append({'id': r['id'], 'source': 'outside/outside_rows_8872.tsv', 'giver_as_filed': r['giver'], 'person_key': key(r['giver']),
                    'employer_as_filed': re.search(r'employer as filed: ([^;]+)', r['giver_tie_to_anthropic']).group(1).strip(),
                    'recipient': r['recipient'], 'kind': 'conduit copy (ActBlue Non-Federal)' if 'conduit' in r['kind'] else 'gift to the filer',
                    'date': r['date'], 'usd': r['amount_usd'], 'report': r['address_of_the_very_page'], 'already_held_as_noted': r['already_held'][:120]})
    seen = {(o['person_key'], o['usd'], o['date'][:10], o['recipient'][:12].upper()) for o in out}
    for r in rd(PACK / 'research/gap-sweep-20261127/promotion/PG57-20261201/candidates_people.csv', ','):
        k = key(r['payer'])
        if (k, r['amount_usd'], r['date'], r['payee'][:12].upper()) in seen: continue      # the same report line as an outside_rows row
        out.append({'id': f'PG57 {r["payer"]} {r["date"]}', 'source': 'PG57 candidates_people.csv', 'giver_as_filed': r['payer'], 'person_key': k,
                    'employer_as_filed': r['employer_as_filed'], 'recipient': f'{r["payee"]} (EIN {r["payee_id"]})', 'kind': 'gift to the filer',
                    'date': r['date'], 'usd': r['amount_usd'], 'report': r['url'], 'already_held_as_noted': ''})
    return out


def main():
    S = load_summed()
    L = lines_8872()
    global ST_ALL
    ST_ALL = rd(M / 'donor_state.tsv')
    rows = []
    for l in L:
        anth = bool(re.search(r'\b(ANTHROP|ANTRHOP|ANTROP)', l['employer_as_filed'].upper()))
        m = summed_matches(l, S) if anth else []
        if not anth:
            status = 'not in scope: employer as filed is not Anthropic'
        elif m:
            status = 'counted: ' + '; '.join(sorted({x['route'] for x in m}))
        else:
            status = 'no counted line found'
        # any row of donor_state.tsv (summed or not: other identity class or employer) for the same name key, amount and date window
        st_any = [r for r in ST_ALL if r['person_key'].split('#')[0] == l['person_key'] and abs(f(r['usd']) - f(l['usd'])) <= 1
                  and abs((d(r['date']) - d(l['date'])).days) <= DAYS] if anth and not m else []
        rows.append(dict(l, employer_names_anthropic='yes' if anth else 'no', matches=len(m), status=status,
                         donor_state_any_row='; '.join(f"{r['state']} {r['recipient'][:40]} ({r['identity_class']})" for r in st_any),
                         matched_date='; '.join(x['date'] for x in m), matched_recipient='; '.join(x['recipient'][:60] for x in m),
                         matched_state='; '.join(x['state'] for x in m)))
    wtsv('people_527_crosscheck.tsv', ['id', 'source', 'giver_as_filed', 'person_key', 'employer_as_filed', 'employer_names_anthropic', 'kind', 'recipient', 'date', 'usd',
                                       'status', 'matches', 'matched_date', 'matched_recipient', 'matched_state', 'donor_state_any_row', 'report', 'already_held_as_noted'], rows)
    # multi-register pairs among the summed people lines
    pairs = []
    for i, a in enumerate(S):
        for b in S[i + 1:]:
            if (a['_k'] == b['_k'] and abs(f(a['usd']) - f(b['usd'])) <= 1 and abs((d(a['date']) - d(b['date'])).days) <= DAYS
                    and ((a['recipient_id'] == b['recipient_id']) if a['recipient_id'] and b['recipient_id'] else same_recipient(a['recipient'], b['recipient'])) and (a['route'] != b['route'] or (a['route'].startswith('state') and a['state'] != b['state']))):
                pairs.append({'person_key': a['_k'], 'usd': a['usd'], 'date_a': a['date'], 'route_a': a['route'], 'recipient_a': a['recipient'][:70], 'state_a': a['state'],
                              'date_b': b['date'], 'route_b': b['route'], 'recipient_b': b['recipient'][:70], 'state_b': b['state']})
    wtsv('multi_register_pairs.tsv', ['person_key', 'usd', 'date_a', 'route_a', 'recipient_a', 'state_a', 'date_b', 'route_b', 'recipient_b', 'state_b'], pairs)
    # the company's own 8872 gifts against company_read.tsv
    CR = [r for r in rd(M / 'outside/company_read.tsv') if r['verdict'] in ('confirmed', 'corrected') and r['giver_group'] == 'Anthropic PBC']
    comp = []
    for r in rd(M / 'outside/outside_rows_8872.tsv'):
        if r['kind'] != '8872 A company receipt': continue
        ein = re.search(r'EIN (\d+)', r['recipient']); ein = ein.group(1) if ein else ''
        m = [c for c in CR if abs(f(c['amount_usd']) - f(r['amount_usd'])) <= 1 and abs((d(c['date']) - d(r['date'])).days) <= DAYS and (ein and ein in re.sub(r'\D', '', c['recipient']))]
        comp.append({'id': r['id'], 'date': r['date'], 'usd': r['amount_usd'], 'recipient': r['recipient'][:70], 'company_read_lines': len(m),
                     'status': 'summed once' if len(m) == 1 else 'not in company_read.tsv' if not m else f'summed {len(m)} times'})
    wtsv('company_527_crosscheck.tsv', ['id', 'date', 'usd', 'recipient', 'company_read_lines', 'status'], comp)
    A = [r for r in rows if r['employer_names_anthropic'] == 'yes']
    facts = [('xc_lines', len(A), 'Form 8872 lines whose employer box names Anthropic'),
             ('xc_counted', sum(1 for r in A if r['matches'] == 1), 'of them, matched to exactly one summed line'),
             ('xc_multi', sum(1 for r in A if r['matches'] > 1), 'matched to more than one summed line (must be 0)'),
             ('xc_not_found', sum(1 for r in A if r['matches'] == 0), 'no counted line found'),
             ('xc_not_found_usd', round(sum(f(r['usd']) for r in A if r['matches'] == 0), 2), 'their dollars'),
             ('xc_pairs', len(pairs), 'pairs of summed people lines from two registers (two routes, or two states) with the same name key, amount, date within 10 days and recipient (must be 0)'),
             ('xc_company_lines', len(comp), "the company's own 8872 gifts"),
             ('xc_company_once', sum(1 for c in comp if c['status'] == 'summed once'), 'of them summed exactly once in company_read.tsv')]
    wtsv('crosscheck_facts.tsv', ['key', 'value', 'how'], [{'key': k, 'value': v, 'how': h} for k, v, h in facts])
    for k, v, h in facts: print(f'{k}\t{v}\t{h}')


if __name__ == '__main__':
    main()
