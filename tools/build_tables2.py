"""Card 2 tables: Anthropic's wider network and Congress, from the pack's own computed objects (story/data.json, written by
scripts/story_data.py, which asserts its numbers equal the pack's figure pages) and the pack's join (research/members_network.csv).
Read only. Writes tables/c2_facts.tsv, c2_kinds.tsv, c2_dist.tsv, c2_givers.tsv, c2_grants.tsv, c2_ailobby.tsv, c2_inputs.tsv."""
import csv, hashlib, json, re
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ROOT, T, PACK  # noqa: E402
IN = {'story_data': PACK / 'story/data.json', 'join': PACK / 'research/members_network.csv', 'readme': PACK / 'README.md',
      'fig01': next(PACK.glob('figures/congress-01-*.html')), 'fig25': next(PACK.glob('figures/congress-25-*.html')),
      'fig21': next(PACK.glob('figures/congress-21-*.html')), 'fig05': next(PACK.glob('figures/congress-05-*.html')), 'fig24': next(PACK.glob('figures/congress-24-*.html')), 'fig26': next(PACK.glob('figures/congress-26-*.html'))}
D = json.loads(IN['story_data'].read_text(encoding='utf-8'))
J = [r for r in csv.DictReader(l for l in open(IN['join'], encoding='utf-8') if not l.startswith('#'))]
S = [r for r in J if r['cohort'] == 'sitting']; assert len(S) == 533
FACTS = []
def fact(k, v, src, how):
    if isinstance(v, float): v = round(v, 6) if abs(v) < 1.5 else round(v, 2)
    FACTS.append((k, v, src, how)); return v
def wtsv(name, cols, rows):
    with open(T / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(cols)
        for r in rows: w.writerow([r[c] for c in cols] if isinstance(r, dict) else r)
fact('built_utc', D['built_utc'], 'story/data.json', 'when the pack computed these objects'); fact('as_of', D['as_of'], 'story/data.json', 'roster date')
fact('members', D['members_n'], 'story/data.json', 'serving members'); fact('any', D['any'], 'story/data.json', 'members with a counted row of any of the eleven kinds')
fact('none', D['none'], 'story/data.json', 'members with none'); fact('only_indirect', D['only_indirect'], 'story/data.json', 'members whose only kinds are indirect (lobbyists own gifts, outside spending)')
fact('direct_any', D['any'] - D['only_indirect'], 'derived', 'any - only_indirect: members with at least one direct kind')
for p in 'DRI': fact(f'any_{p}', D['party'][p], 'story/data.json', f'members with any, party {p}')
# second way, from the join: union of the eleven kinds' counted rows per sitting member
union = sum(1 for r in S if any(int(r[f"t{k['t']}_n"] or 0) > 0 for k in D['kinds']))
fact('any_second_way', union, 'research/members_network.csv', 'sitting members with t<k>_n > 0 for any of the eleven kinds')
fact('any_connection_col', sum(1 for r in S if r['any_connection'] == 'yes'), 'research/members_network.csv', "the join's own any_connection column (wider: also bills sponsored, fellows' offices, policy-shop citations)")
K = []
for k in D['kinds']:
    n2 = sum(1 for r in S if int(r[f"t{k['t']}_n"] or 0) > 0)
    K.append({'t': k['t'], 'key': k['key'], 'label': k['label'], 'indirect': 'yes' if k['indirect'] else '', 'n': k['n'], 'n_join': n2, 'D': k['D'], 'R': k['R'], 'I': k['I'], 'usd': round(k['usd'], 2)})
wtsv('c2_kinds.tsv', ['t', 'key', 'label', 'indirect', 'n', 'n_join', 'D', 'R', 'I', 'usd'], K)
wtsv('c2_dist.tsv', ['kinds', 'members'], [{'kinds': ('6+' if i == 6 else str(i)), 'members': n} for i, n in enumerate(D['dist'])])
fact('dist_3plus', sum(D['dist'][3:]), 'story/data.json dist', 'members with three or more kinds')
G = [{'g': g['g'], 'usd': round(g['usd'], 2), 'gifts': g['gifts'], 'givers': g['givers']} for g in D['direct']['groups']]
wtsv('c2_givers.tsv', ['g', 'usd', 'gifts', 'givers'], G)
fact('direct_usd', D['direct']['usd'], 'story/data.json direct', 'gifts from network people, all cycles in the pack'); fact('direct_members', D['direct']['members'], 'story/data.json', 'members')
fact('direct_gifts', D['direct']['gifts'], 'story/data.json', 'gifts')
anth = next(g for g in D['direct']['groups'] if g['g'] == 'Anthropic employees')
fact('direct_anth_usd', anth['usd'], 'story/data.json direct.groups', "the pack's count of Anthropic employees' gifts (its gated rows)")
fact('direct_nonanth_usd', D['direct']['usd'] - anth['usd'], 'derived', 'network people other than Anthropic employees')
fact('direct_nonanth_share', (D['direct']['usd'] - anth['usd']) / D['direct']['usd'], 'derived', 'share')
for g in D['direct']['groups']:
    key = re.sub(r'[^a-z]+', '_', g['g'].lower()).strip('_'); fact(f'g_{key}', g['usd'], 'story/data.json direct.groups', g['g'])
fact('pac_usd', D['pac']['usd'], 'story/data.json pac', 'network PACs to members'); fact('pac_members', D['pac']['members'], 'story/data.json pac', 'members')
for p in D['pac']['by']:
    key = re.sub(r'[^a-z]+', '_', p['pac'].lower()).strip('_'); fact(f'pac_{key}_usd', p['usd'], 'story/data.json pac.by', p['pac']); fact(f'pac_{key}_members', p['members'], 'story/data.json pac.by', p['pac'] + ' members')
    fact(f'pac_{key}_first', p['first'], 'story/data.json pac.by', 'first'); fact(f'pac_{key}_last', p['last'], 'story/data.json pac.by', 'last')
fact('lob_usd', D['lob']['usd'], 'story/data.json lob', "lobbyists' own gifts, firm window (measure A)"); fact('lob_members', D['lob']['members'], 'story/data.json lob', 'members')
fact('lob_strict_txt', D['lob']['strict_usd_txt'], 'story/data.json lob', 'measure B, as figure 10 prints it'); fact('lob_strict_members', D['lob']['strict_members'], 'story/data.json lob', 'measure B members')
fact('lob_firms_txt', D['lob']['firms_n_txt'], 'story/data.json lob', 'firms')
fact('sup_members', D['superpac']['members'], 'story/data.json superpac', 'members named in outside spending by committees that took network money')
fact('grants_txt', D['scale']['grants_txt'], 'story/data.json scale (README figure 21 sentence)', 'network funders grants for AI, technology, biosecurity, catastrophic risk, 2015-2026')
wtsv('c2_grants.tsv', ['y', 'usd', 'usd_txt'], D['scale']['grants_years'])
fact('grants_sum_years', sum(g['usd'] for g in D['scale']['grants_years']), 'c2_grants.tsv', 'sum of the twelve years as printed (rounded per year)')
fact('grants_2025_txt', next(g['usd_txt'] for g in D['scale']['grants_years'] if g['y'] == '2025'), 'c2_grants.tsv', '2025')
fact('moskovitz_txt', D['scale']['moskovitz_txt'], 'story/data.json scale (figure 12)', 'Dustin Moskovitz into outside-spending groups and political nonprofits, 2016-2026')
a = D['lobbying']['ai_2025']
for k in ('network_txt', 'labs_txt', 'share_txt', 'all_txt'): fact(f'ai25_{k}', a[k], 'story/data.json lobbying.ai_2025 (figure 29)', k)
wtsv('c2_ailobby.tsv', ['y', 'network', 'labs', 'network_txt', 'labs_txt'], D['lobbying']['ai_series'])
fact('ai25_labs_x', a['labs'] / a['network'], 'derived', 'labs over network, 2025')
for k in ('members', 'to_hill', 'to_network', 'fellows', 'placements', 'horizon'): fact(f'people_{k}', D['people'][k], 'story/data.json people', k)
for k in ('members', 'statements', 'testimony'): fact(f'words_{k}', D['words'][k], 'story/data.json words', k)
fact('bills_members', D['bills']['members'], 'story/data.json bills', 'members whose own bill a network lobbying report names')
fact('travel_members', next(k['n'] for k in D['kinds'] if k['key'] == 'travel'), 'story/data.json kinds', 'travel and events')
for k in ('confirmed', 'held', 'none_found', 'rows'): fact(f'record_{k}', D['record'][k], 'story/data.json record (figure 23)', k)
txt = IN['readme'].read_text(encoding='utf-8')
fact('readme_457', 'yes' if 'The headline stays 457 of 533.' in txt else 'no', 'README.md', 'the README states the headline 457 of 533')
# ---- v2: the mechanism, read from the pack's own figure pages (as story_data.py reads them) and data.json
import html as _h
def page(k):
    t = IN[k].read_text(encoding='utf-8'); t = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', t, flags=re.S)
    return [l.strip() for l in _h.unescape(re.sub(r'<[^>]+>', '\n', t)).split('\n') if l.strip()]
def usd(s_):
    m = re.fullmatch(r'\$([\d.,]+)([KMB]?)', s_.strip()); assert m, s_
    return float(m.group(1).replace(',', '')) * {'': 1, 'K': 1e3, 'M': 1e6, 'B': 1e9}[m.group(2)]
P21 = page('fig21'); J21 = ' | '.join(P21)
mg = re.search(r'the (\d+) largest of (\d+)[;)]', J21); fact('grantees_n', int(mg.group(2)), 'figure 21 page', 'grantees for AI and related work (all funders)')
i0 = next(i for i, l in enumerate(P21) if l.startswith('Grantees receiving the most'))
GR = []
for a_, v_ in zip(P21[i0 + 1::2], P21[i0 + 2::2]):
    if not re.fullmatch(r'\$[\d.,]+[KMB]?', v_): break
    GR.append({'grantee': a_, 'usd_txt': v_, 'usd': usd(v_)})
wtsv('c2_grantees.tsv', ['grantee', 'usd_txt', 'usd'], GR)
mp = re.search(r'the (\d+) largest grantee-funder pairs of (\d+)\)', J21); fact('mf_pairs_n', int(mp.group(2)), 'figure 21 page', 'grantee-funder pairs for member-facing work')
i1 = next(i for i, l in enumerate(P21) if l.startswith('Grants to member-facing work'))
MF = []
for a_, v_ in zip(P21[i1 + 1::2], P21[i1 + 2::2]):
    if not re.fullmatch(r'\$[\d.,]+[KMB]?', v_): break
    g_, fu = [x.strip() for x in a_.split('←')]; MF.append({'grantee': g_, 'funder_as_printed': fu, 'usd_txt': v_, 'usd': usd(v_)})
wtsv('c2_memberfacing.tsv', ['grantee', 'funder_as_printed', 'usd_txt', 'usd'], MF)
fact('no_grant_to_office', 'yes' if 'no grant in the record reaches a member\'s office directly' in J21.replace('’', "'") else 'no', 'figure 21 page', 'the pack states no grant reaches a member office directly')
fact('horizon_grants_txt', next(g['usd_txt'] for g in GR if g['grantee'].upper().startswith('HORIZON')), 'figure 21 page', 'Horizon Institute grants for AI and related work')
fact('funders_n', 7, 'figure 21 page title "the seven largest network funders"', 'literal from the page'); assert 'by the seven largest network funders' in J21
q = D['direct']['by_quarter']
fact('direct_nonanth_q_sum', sum(x['o'] for x in q), 'story/data.json direct.by_quarter', 'others, all quarters (must equal direct_nonanth_usd)')
fact('direct_first_year', min(x['q'][:4] for x in q if x['a'] + x['o'] > 0), 'story/data.json direct.by_quarter', 'first year with a counted gift')
fact('direct_nonanth_first_year', min(x['q'][:4] for x in q if x['o'] > 0), 'story/data.json direct.by_quarter', 'first year, other network people')
fact('direct_nonanth_2426', sum(v for k, v in D['direct']['groups_2426'].items() if k != 'Anthropic employees'), 'story/data.json direct.groups_2426', 'other network people, 2024-26 cycles')
fact('nonanth_givers', sum(g['givers'] for g in D['direct']['groups'] if g['g'] != 'Anthropic employees'), 'story/data.json direct.groups', 'givers other than Anthropic employees')
nonanth_members = sum(1 for m in D['members'] if m.get('d', 0) - m.get('am', 0) + m.get('ap', 0) > 0.005)
fact('words_testimony_check', int(re.search(r'(\d+) appearances since 2015', page('fig26')[0]).group(1)), 'figure 26 page title', 'testimony (second read)')
P05 = ' | '.join(page('fig05')); fact('to_hill_check', int(re.search(r'Network → Hill: (\d+) people', P05).group(1)), 'figure 05 page', 'network to Hill (second read)')
P24 = ' | '.join(page('fig24')); m24 = re.search(r'\((\d+) placements of (\d+) fellows', P24); fact('horizon_fellows_fig24', int(m24.group(2)), 'figure 24 page', 'Horizon fellows placed in offices')
fact('horizon_offices_note', 'yes' if 'Horizon also has funders outside the network' in P24 else 'no', 'figure 24 page', 'the page says Horizon has funders outside the network')
wtsv('c2_facts.tsv', ['key', 'value', 'source', 'how'], FACTS)
wtsv('c2_inputs.tsv', ['name', 'path', 'sha256'], [(k, p.relative_to(ROOT).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest()) for k, p in IN.items()])
print('\n'.join(f'{k}\t{v}' for k, v, *_ in FACTS))
# ---- v2: the mechanism figure's table (one row per box; the figure is drawn from it by build_cards.mech_svg)
MECH = [
 {'tier': 'stream', 'key': 'fellows', 'big': 'people_to_hill', 'fmt': 'int', 'text': 'moved from network groups to Hill offices', 'whose': 'Horizon fellows, by the pack’s count', 'indirect': ''},
 {'tier': 'stream', 'key': 'witness', 'big': 'words_testimony', 'fmt': 'int', 'text': 'witness appearances before committees since 2015', 'whose': 'Anthropic’s own included', 'indirect': ''},
 {'tier': 'stream', 'key': 'bills', 'big': 'bills_members', 'fmt': 'int', 'text': 'members whose own bill a network lobbying report names', 'whose': 'a report names a bill, not a position', 'indirect': ''},
 {'tier': 'stream', 'key': 'travel', 'big': 'travel_members', 'fmt': 'int', 'text': 'members with travel or events tied to the network', 'whose': 'sponsors on members’ travel filings', 'indirect': ''},
 {'tier': 'stream', 'key': 'pac', 'big': 'pac_ari_pac_usd', 'fmt': 'mk', 'text': 'from Americans for Responsible Innovation’s PAC', 'whose': 'to {pac_ari_pac_members} members; the PAC’s money', 'indirect': ''},
 {'tier': 'stream', 'key': 'people', 'big': 'direct_nonanth_usd', 'fmt': 'mk', 'text': 'from network people other than Anthropic’s', 'whose': 'their own money, {direct_nonanth_first_year}–2026', 'indirect': ''},
 {'tier': 'stream', 'key': 'lobbyists', 'big': 'lob_usd', 'fmt': 'mk', 'text': 'lobbyists’ own gifts', 'whose': 'to {lob_members} members; indirect', 'indirect': 'yes'},
 {'tier': 'stream', 'key': 'outside', 'big': 'sup_members', 'fmt': 'int', 'text': 'members in outside spending by network-funded groups', 'whose': 'indirect; dollars under correction', 'indirect': 'yes'},
]
wtsv('c2_mech.tsv', ['tier', 'key', 'big', 'fmt', 'text', 'whose', 'indirect'], MECH)
wtsv('c2_facts.tsv', ['key', 'value', 'source', 'how'], FACTS)
