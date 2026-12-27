"""Build card 1 (Anthropic's own money in politics) and card 2 (the wider network and Congress) from tables/.
Run through build.py (tables, then this, then tools/render.py on build/jobs.json).
Every printed number goes through fv() (a facts key), cell() (one table cell) or lit() (a literal with its reason) and is
registered in build/card_numbers.tsv; checks.py re-derives each one. Identity never by colour alone (shape, hatch, label)."""
import csv, html, json, math, re, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ROOT, T, B as OUT, PUBLIC  # noqa: E402
OUT.mkdir(parents=True, exist_ok=True)
CSS = (ROOT / 'tools' / 'card_style.css').read_text()
BUILT = 'Dec. 26, 2026'   # v13, the money card (v12 printed Dec. 8, 2026; v8 to v11 Dec. 1, 2026; v5-v7 Nov. 30, 2026)
BUILT2 = 'Dec. 8, 2026'   # the network card, v11 (v5 to v10 printed Nov. 30, 2026)
REPO = ''   # v2: these cards are not in the public repository (checked 2026-11-30), so the footer names no repository
INK, MUT, MUT2, RULE, ACC, ACCD, NAVY, OLIVE, OCHRE = '#141413', '#4A4843', '#77736A', '#E1DCD0', '#C96442', '#9A3E20', '#3D4F6B', '#6F7B62', '#A8842C'
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
MONFULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def rd(n): return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))
def load(n):
    F = {}
    for r in rd(n):
        v = r['value']
        try: F[r['key']] = int(v) if re.fullmatch(r'-?\d+', v) else float(v)
        except ValueError: F[r['key']] = v
    return F
F1, F2 = load('facts.tsv'), load('c2_facts.tsv')
from decimal import Decimal, ROUND_HALF_UP
def _hu(x, d): return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
def M(v, d=1): return f'${_hu(float(v) / 1e6, d)}M'
def K(v): return f'${int(Decimal(repr(float(v) / 1e3)).quantize(Decimal(1), rounding=ROUND_HALF_UP)):,}K'
def mk(v):
    v = float(v); return M(v, 1) if v >= 1e6 else K(v)
FMT = {'usd': lambda v: f'${float(v):,.0f}', 'M1': lambda v: M(v, 1), 'M2': lambda v: M(v, 2), 'K': K, 'mk': mk,
       'mil1': lambda v: f'${_hu(float(v) / 1e6, 1)} million', 'mil0': lambda v: f'${_hu(float(v) / 1e6, 0)} million',
       'int': lambda v: f'{int(float(v))}', 'intc': lambda v: f'{int(float(v)):,}', 'pct0': lambda v: f'{_hu(100 * float(v), 0)}%',
       'str': lambda v: str(v), 'x0': lambda v: f'{float(v):.0f}',
       'mtxt': lambda v: str(v).replace('M', ' million'),
       'mon': lambda v: MONFULL[int(str(v)[5:7]) - 1],   # v12: the month's whole name (before, the abbreviation without its point, September apart: October gave "Oct")
       'dlong': lambda v: (lambda d: f'{MON[d.month - 1]} {d.day}, {d.year}')(date.fromisoformat(str(v))),
       'dshort': lambda v: (lambda d: f'{MON[d.month - 1]} {d.day}')(date.fromisoformat(str(v))),
       'monyr': lambda v: f'{MON[int(str(v)[5:7]) - 1]} {str(v)[:4]}',
       'word_cap': lambda v: ['Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten'][int(float(v))],
       'utc': lambda v: (lambda d: f'{MON[d.month - 1]} {d.day}, {str(v)[11:16]} UTC')(date.fromisoformat(str(v)[:10])),
       'utcday': lambda v: (lambda d: f'{MON[d.month - 1]} {d.day}, {d.year}')(date.fromisoformat(str(v)[:10]))}
NUMS = []; CUR = {'card': 0, 'part': ''}
def _reg(p, kind, ref, fmt): NUMS.append((CUR['card'], CUR['part'], p, kind, ref, fmt)); return p
def fv(key, fmt):
    F = F1 if CUR['card'] == 1 else F2
    return _reg(FMT[fmt](F[key]), 'fact', key, fmt)
def fv1(key, fmt): return _reg(FMT[fmt](F1[key]), 'fact1', key, fmt)   # card 2 may cite card 1's total as its reference point
def cell(table, where, col, fmt):
    rows = [r for r in rd(table) if all(r[k] == v for k, v in where.items())]
    assert len(rows) == 1, (table, where, len(rows))
    return _reg(FMT[fmt](rows[0][col]), 'cell', f'{table} :: ' + ' && '.join(f'{k}={v}' for k, v in where.items()) + f' :: {col}', fmt)
def lit(p, why): return _reg(p, 'literal', why, '')
def esc(s): return html.escape(str(s), quote=False)
def part(p): CUR['part'] = p
EXTRA = """
body{padding:15px 20px 12px}
h1.hd{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:17.6px;line-height:1.16;letter-spacing:-0.35px;margin-top:6px}
.kk{font-size:9.2px;letter-spacing:1.2px;text-transform:uppercase;font-weight:700;color:#9A3E20;margin-top:10px}
.dek{font-size:11px;line-height:1.42;color:#4A4843;margin-top:6px}
.dek b{color:#141413}
.box{padding:9px 11px 8px;margin-top:8px}
.bh{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:14.2px;line-height:1.25;letter-spacing:-0.1px;margin:1px 0 2px}
.bs{font-size:9.6px;color:#77736A;line-height:1.38;margin-bottom:6px}
.note{font-size:9.6px;line-height:1.42;color:#4A4843;margin-top:6px}
.note b{color:#141413}
.two{display:grid;grid-template-columns:1fr 1fr;gap:0 14px}
.tl{font-size:9.6px;line-height:1.35;display:grid;grid-template-columns:1fr auto;gap:0 6px;padding:3px 0;border-top:1px solid #EEEBE2}
.tl .n{font-weight:600}.tl .n i{font-style:normal;font-weight:400;color:#77736A;font-size:8.8px}
.tl .v{font-weight:700;white-space:nowrap}
.sh{font-size:8.4px;letter-spacing:1px;text-transform:uppercase;font-weight:700;color:#77736A;margin:7px 0 3px}
.kb{display:grid;grid-template-columns:118px 1fr 62px;gap:0 6px;align-items:center;padding:2.5px 0;font-size:9.8px;line-height:1.25}
.kb .l{font-weight:600}.kb .l i{display:block;font-style:normal;font-weight:400;color:#77736A;font-size:8.6px}
.kb .v{text-align:right;font-weight:700;white-space:nowrap}.kb .v i{display:block;font-style:normal;font-weight:400;color:#77736A;font-size:8.4px}
.bar{height:9px;background:#EEEBE2;border-radius:2px;position:relative;overflow:hidden}
.bar b{position:absolute;left:0;top:0;bottom:0;border-radius:2px}
.fair{font-size:9.8px;line-height:1.45;color:#141413;font-weight:600;margin-top:10px}
.foot{font-size:9px;margin-top:8px}
.chips{display:flex;flex-wrap:wrap;gap:4px 5px;margin-top:5px}
.chip{font-size:9.2px;border:1px solid #E1DCD0;border-radius:4px;padding:2px 5px;background:#FAF9F5;white-space:normal;line-height:1.3}
.chip b{font-weight:700}
.q{font-size:9.8px;line-height:1.4;padding:4px 0 4px 8px;border-left:2.5px solid #141413;margin-top:5px}
.def{font-size:9.6px;line-height:1.4;padding:3px 0;border-top:1px solid #EEEBE2;display:grid;grid-template-columns:96px 1fr;gap:0 8px}
.def .t{font-weight:700;font-size:9.4px}
"""
def hatch_defs():
    return (f'<defs><pattern id="hR" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="3.2" height="3.2" fill="#FFFFFF"/><rect width="1.5" height="3.2" fill="{INK}"/></pattern>'
            f'<pattern id="hI" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="3" fill="#FFFFFF"/><circle cx="1.5" cy="1.5" r="0.8" fill="{INK}"/></pattern>'
            f'<pattern id="hX" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="4" fill="#F4EFE6"/><rect width="1.4" height="4" fill="#B9B3A6"/></pattern></defs>')
def page(n, mast_r, kicker, head, dek, body, title):
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{esc(title)}</title><style>{CSS}{EXTRA}</style></head><body class="card">'
            f'<div class="mast"><span>{esc(n)}</span><span class="pg">{esc(mast_r)}</span></div>'
            + (f'<div class="kk">{esc(kicker)}</div>' if kicker else '<div style="height:2px"></div>') + f'<h1 class="hd">{head}</h1><div class="dek">{dek}</div>{body}</body></html>')

# ------------------------------------------------------------------------------------------------ v2 card 1
SHORT = False
PIECES1 = {}
SQUARE = False
SQ = 720
FLOWSUM = [0.0]
PFA_DISP = 12.5e6
SRC = {'lobby': OLIVE, 'pac': NAVY, 'tx': '#7C8FA8', 'people': ACC, 'company': OCHRE}
SRC_ORDER = ['lobby', 'pac', 'tx', 'people', 'company']
GROUPS = [('Congress', 'grp_congress', ['senate', 'house']),
          ('Parties and joint committees', 'grp_parties', ['party', 'noreport', 'jfc']),
          ('Candidates not in Congress', None, ['cands']),
          ('Outside groups', 'grp_outside', ['superpac', 'pacs']),
          ('States, at least', 'grp_states', ['state', 'g527', 'ballot']),
          ('The company’s other money', 'gt_notgifts', ['pfa', 'lobspend'])]
DST = {'senate': 'Senators', 'house': 'House members', 'party': 'Party and other committees', 'noreport': 'In no report yet',
       'jfc': 'Other joint committees', 'cands': 'Federal candidates', 'pacs': 'Other PACs', 'superpac': 'Super PACs',
       'state': 'Candidates, parties, PACs', 'g527': 'Gov., AG, legislative groups', 'ballot': 'Ballot measures',
       'pfa': 'Public First Action, announced', 'lobspend': 'Federal lobbying'}
GA_IN_FLOW = [False]
def ga_line(short=False, flow=False):
    # v9: Georgia lines under the company's name dated after its Georgia PAC's last report (tables/company_ga_pairing.tsv): not counted, said once
    if F1['co_ga_undecided'] <= 0: return ''
    if flow: return f'Not counted: {fv("co_ga_undecided", "mk" if short else "usd")} filed in Georgia in its name after its PAC’s last report, until a report shows who paid.'
    if short: return f'Not counted: {fv("co_ga_undecided", "mk")} filed in Georgia under the company’s name after its PAC’s last report, until a report shows who paid.'
    return f'Not counted: {fv("co_ga_undecided", "usd")} filed in Georgia under the company’s name after that PAC’s last report, until a later report shows who paid.'
def eday_note():
    # v8: dollars dated after election day are in the last bar; say so where the timeline ends
    if F1['after_eday_usd'] <= 0: return ''
    if SHORT: return f' Nov.: {fv("after_eday_usd", "mk")} after election day'.replace(' after election day', ' post-election') + '.'
    return f' Last bar to {fv("end_date", "dshort")}; {fv("after_eday_usd", "mk")} after election day.'
def split_(cls_):
    # v8: who gave the money in a state bar, from tables/state_lines.tsv by recipient class (people, company, Texas PAC; zero parts left out)
    parts_ = [(lab, f'sl_{g}_{cls_}') for g, lab in (('people', 'people'), ('company', 'company'), ('pac', 'TX PAC')) if F1[f'sl_{g}_{cls_}'] > 0]
    return ', '.join(f'{lab} {fv(k, "mk")}' for lab, k in parts_)
def flow_svg():
    FL = rd('flow.tsv'); NO = {r['node']: r for r in rd('nodes.tsv')}
    # the Texas PAC is drawn apart from AnthroPAC: its ribbon (pac -> state) gets its own source
    FL = [dict(r, source='tx') if (r['source'] == 'pac' and r['target'] == 'state') else r for r in FL]
    GP = {r['part']: r for r in rd('grand_total_parts.tsv')}
    FL = FL + [{'source': 'company', 'target': 'pfa', 'usd': GP['pfa']['usd']}, {'source': 'company', 'target': 'lobspend', 'usd': GP['lobbying']['usd']}]
    FLOWSUM[0] = sum(float(r['usd']) for r in FL)
    for r in FL: r['disp'] = PFA_DISP if r['target'] == 'pfa' else float(r['usd'])
    W, x0, nw, x1 = 366, 84, 6, 160; lab_x = x1 + nw + 5
    FH = (118.0 if SQUARE else 104.0) if SHORT else 210.0
    tot = sum(r['disp'] for r in FL); k = FH / tot
    sv = {s: sum(r['disp'] for r in FL if r['source'] == s) for s in SRC_ORDER}
    L = {}; y = 4.0
    for s in SRC_ORDER:
        h = sv[s] * k; slot = max(h, 50) if s in ('people', 'company') else max(h, 33); L[s] = (y + (slot - h) / 2, h); y += slot + (10 if s == 'people' else 5)
    Hl = y
    subs = {'senate': f'{cell("nodes.tsv", {"node": "senate"}, "reach", "int")} of 100 senators got some',
            'house': f'{cell("nodes.tsv", {"node": "house"}, "reach", "int")} of 433 House members got some',
            'state': split_('state'), 'g527': split_('g527'), 'ballot': split_('ballot'),
            'pfa': 'a nonprofit; bar drawn shorter (break)', 'noreport': 'members’ and candidates’ gifts', 'party': 'direct, and passed on by members, candidates'}
    if SHORT:
        subs = {k_: v_ for k_, v_ in subs.items() if k_ in (('state', 'g527', 'ballot', 'pfa', 'noreport', 'party') if SQUARE else ('state', 'g527', 'ballot', 'pfa'))}
    GR_ = [GROUPS[0], ('Parties, joint cttees, candidates', 'grp_parties_c', GROUPS[1][2] + GROUPS[2][2])] + GROUPS[3:]
    dv = {}
    for _, _, ks in GR_:
        for d in ks: dv[d] = sum(r['disp'] for r in FL if r['target'] == d)
    R = {}; G = {}; y = 2.0
    for gname, gkey, ks in GR_:
        gy = y; y += 12
        for d in ks:
            h = dv[d] * k; need = (20 if d in subs else 12) if not SHORT else (19 if d in subs else 11.5); slot = max(h, need); R[d] = (y + (slot - h) / 2, h, y, slot); y += slot + (3 if not SHORT else 2)
        G[gname] = (gy, y, gkey); y += (3 if not SHORT else 2)   # v8: tighter between groups (two more split lines in the States group)
    Ht = max(Hl, y) + 2
    out = [f'<svg width="{W}" height="{Ht:.0f}" viewBox="0 0 {W} {Ht:.0f}" role="img" aria-label="flow of money by giver and destination">', hatch_defs(),
           f'<defs><pattern id="hO" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="4" fill="#F3EAD2"/><rect width="1.6" height="4" fill="{OCHRE}"/></pattern></defs>']
    so = {s: L[s][0] for s in SRC_ORDER}
    rib = [(r['source'], r['target'], r['disp']) for s in SRC_ORDER for _, _, ks in GR_ for d in ks for r in FL if r['source'] == s and r['target'] == d and float(r['usd']) > 0]
    tpos = {}
    for d in dv:
        yy = R[d][0]
        for (a, b, v) in rib:
            if b == d: tpos[(a, b)] = yy; yy += v * k
    for (s, d, v) in rib:
        h = max(v * k, 0.9); ys = so[s]; so[s] += v * k; yt = tpos[(s, d)]
        xa, xb = x0 + nw, x1; cx = (xa + xb) / 2; col = SRC[s]; op = '0.36' if s == 'people' else '0.55'
        if d in ('pfa', 'lobspend'): col, op = OCHRE, '0.18'
        out.append(f'<path d="M{xa},{ys:.2f} C{cx},{ys:.2f} {cx},{yt:.2f} {xb},{yt:.2f} L{xb},{yt + h:.2f} C{cx},{yt + h:.2f} {cx},{ys + h:.2f} {xa},{ys + h:.2f} Z" fill="{col}" fill-opacity="{op}" stroke="{col}" stroke-opacity="0.6" stroke-width="0.35"/>')
    lines = {'lobby': ['Lobbyists on', 'its reports'], 'pac': ['AnthroPAC,', 'federal'], 'tx': ['Texas PAC', 'in its name'],
             'people': ['People who list', 'Anthropic as', 'their employer', f'{fv("people_all_n", "int")} names'], 'company': ['Anthropic PBC,', 'the company']}
    sub = {'lobby': f'{fv("lob_people", "int")} people · {fv("lob_total", "mk")}', 'pac': fv('pac_total', 'mk'), 'tx': fv('co_tx_pac', 'mk'),
           'people': cell("nodes.tsv", {"node": "src_people"}, "usd", "mk"), 'company': _reg(mk(F1['gt_company'] + F1['gt_pfa'] + F1['gt_lobbying']), 'sum', 'gt_company+gt_pfa+gt_lobbying', 'mk')}
    for s in SRC_ORDER:
        y_, h = L[s]; col = SRC[s]
        out.append(f'<rect x="{x0}" y="{y_:.2f}" width="{nw}" height="{max(h, 1.8):.2f}" fill="{col}"/>')
        if s == 'company':
            out.append(f'<path d="M{x0 - 3},{y_ + h * 0.62 + 2:.1f} l{nw / 2 + 3:.1f},-4 l{nw / 2 + 3:.1f},4" stroke="#FFFFFF" stroke-width="3" fill="none"/><path d="M{x0 - 3},{y_ + h * 0.62 + 2:.1f} l{nw / 2 + 3:.1f},-4 l{nw / 2 + 3:.1f},4" stroke="{INK}" stroke-width="0.8" fill="none"/>')
        ls = lines[s]; n = len(ls) + 1; cy = y_ + h / 2 - (n * 11) / 2 + 8.5
        for i, t in enumerate(ls):
            out.append(f'<text x="{x0 - 4}" y="{cy + i * 11:.1f}" text-anchor="end" font-size="9.8" font-weight="700" fill="{INK}">{esc(t)}</text>')
        out.append(f'<text x="{x0 - 4}" y="{cy + len(ls) * 11:.1f}" text-anchor="end" font-size="9" fill="{MUT}">{sub[s]}</text>')
        if s == 'company':
            # v9: the company's Georgia lines not counted, said under its own label where the figure has room (else in the notes or foot)
            GA_IN_FLOW[0] = False
            if F1['co_ga_undecided'] > 0:
                import textwrap
                wl = textwrap.wrap(ga_line(SHORT, flow=True), 20 if SHORT else 17); y0 = cy + (len(ls) + 1) * 11 + 3; lh = 9.0
                if y0 + len(wl) * lh <= max(Hl, y) - 2:
                    GA_IN_FLOW[0] = True
                    for i, w in enumerate(wl):
                        out.append(f'<text x="{x0 - 4}" y="{y0 + i * lh:.1f}" text-anchor="end" font-size="7.8" fill="{MUT}">{esc(w)}</text>')
    for gname, (gy, gy2, gkey) in G.items():
        if gkey == 'gt_notgifts': tot_txt = ' · ' + _reg(mk(F1['gt_pfa'] + F1['gt_lobbying']), 'sum', 'gt_pfa+gt_lobbying', 'mk')
        elif gkey == 'grp_parties_c': tot_txt = ' · ' + _reg(mk(F1['grp_parties'] + float(NO['cands']['usd'])), 'sum', 'grp_parties+nodes.cands', 'mk')
        elif gkey: tot_txt = ' · ' + fv(gkey, 'mk')
        else: tot_txt = ' · ' + cell('nodes.tsv', {'node': 'cands'}, 'usd', 'mk')
        out.append(f'<text x="{x1}" y="{gy + 9:.1f}" font-size="7.9" font-weight="700" letter-spacing="0.3" fill="{ACCD}">{esc(gname.upper())}{tot_txt}</text>')
    for d in dv:
        y_, h, slot_y, slot = R[d]; nd = NO.get(d, {'D': ''})
        if d in ('pfa', 'lobspend'):
            out.append(f'<rect x="{x1}" y="{y_:.2f}" width="{nw}" height="{h:.2f}" fill="url(#hO)" stroke="{OCHRE}" stroke-width="0.6"/>')
            if d == 'pfa':
                out.append(f'<path d="M{x1 - 3},{y_ + h / 2 + 2:.1f} l{nw / 2 + 3:.1f},-4 l{nw / 2 + 3:.1f},4" stroke="#FFFFFF" stroke-width="3" fill="none"/><path d="M{x1 - 3},{y_ + h / 2 + 2:.1f} l{nw / 2 + 3:.1f},-4 l{nw / 2 + 3:.1f},4" stroke="{INK}" stroke-width="0.8" fill="none"/>')
        elif nd['D'] != '':
            segs = [(float(nd['D']), INK), (float(nd['R']), 'url(#hR)'), (float(nd['I']), 'url(#hI)')]; yy = y_; tt = sum(x[0] for x in segs)
            for v, fill in segs:
                if v <= 0: continue
                hh = h * v / tt; out.append(f'<rect x="{x1}" y="{yy:.2f}" width="{nw}" height="{hh:.2f}" fill="{fill}" stroke="{INK}" stroke-width="0.4"/>'); yy += hh
        else:
            out.append(f'<rect x="{x1}" y="{y_:.2f}" width="{nw}" height="{max(h, 1.8):.2f}" fill="#B9B3A6"/>')
        if d == 'cands' and True:
            pass
        val = cell('nodes.tsv', {'node': d}, 'usd', 'mk') if d not in ('pfa', 'lobspend') else cell('grand_total_parts.tsv', {'part': {'pfa': 'pfa', 'lobspend': 'lobbying'}[d]}, 'usd', 'mk'); two = d in subs; ty = slot_y + slot / 2 + (-1.8 if two else 3.4)
        name = DST[d] if d != 'cands' else 'Candidates not in Congress'
        out.append(f'<text x="{lab_x}" y="{ty:.1f}" font-size="9.8" fill="{INK}"><tspan font-weight="700">{val}</tspan><tspan dx="4" font-weight="600">{esc(name)}</tspan></text>')
        if two: out.append(f'<text x="{lab_x}" y="{ty + 10.2:.1f}" font-size="8.6" fill="{MUT}">{subs[d]}</text>')
    out.append('</svg>')
    return ''.join(out)
def sw(fill):
    return f'<svg width="10" height="10" style="display:inline-block;vertical-align:-1.5px"><rect x="0.5" y="0.5" width="9" height="9" fill="{fill}" stroke="{INK}" stroke-width="0.6"/></svg>'
KINDS1 = [('people', 'people who list Anthropic', ACC, None), ('company', 'company: state gifts', OCHRE, None),
          ('anthropac', 'AnthroPAC', NAVY, None), ('txpac', 'Texas PAC', '#7C8FA8', None), ('lobbyists', 'lobbyists’ gifts', OLIVE, None),
          ('lobbying', 'lobbying (by quarter)', OLIVE, 'hatch'), ('pfa', 'Public First Action, announced', OCHRE, 'hatch')]
def pat(k, col):
    return f'<pattern id="t_{k}" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="4" fill="#FFFFFF"/><rect width="1.8" height="4" fill="{col}"/></pattern>'
def time_svg():
    MO = rd('monthly_parts.tsv'); W, H, top, bot = (366, 96, 26, 15) if SQUARE else (366, 60, 22, 14) if SHORT else (366, 90, 25, 15)
    cap = 8.5e6; n = len(MO); bw = (W - 30) / n; base = H - bot; sc = (H - top - bot) / cap
    out = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>' + ''.join(pat(k, c) for k, _, c, p in KINDS1 if p) + '</defs>']
    for v in ((4e6, 8e6) if (SHORT and not SQUARE) else (2e6, 4e6, 6e6, 8e6)):
        yy = base - v * sc
        out.append(f'<line x1="28" x2="{W}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#EEEBE2"/><text x="24" y="{yy + 3:.1f}" font-size="8" fill="{MUT2}" text-anchor="end">{lit(M(v, 0), "axis tick")}</text>')
    xs = {}
    for i, r in enumerate(MO):
        x = 30 + i * bw; y = base; xs[r['month']] = x
        # the last month is drawn only as wide as its days on file (Nov. 1 to the end date, v8: Nov. 17)
        bwi = bw if r['month'] != '2026-11' else max(bw * int(str(F1['end_date'])[8:10]) / 30, 2.6) + 2
        for k, _, c, p in KINDS1:
            v = float(r[k])
            if v <= 0: continue
            if k == 'pfa':
                # an announcement of $20M: drawn to the top of the axis with a break, and labelled with its true size
                hh = max(0, (y - top))
                out.append(f'<rect x="{x + 1:.1f}" y="{top:.1f}" width="{bw - 2:.1f}" height="{hh:.1f}" fill="url(#t_pfa)" stroke="{OCHRE}" stroke-width="0.6"/>'
                           f'<path d="M{x:.1f},{top + 10:.1f} l{bw / 2:.1f},-3 l{bw / 2:.1f},3" stroke="#FFFFFF" stroke-width="2.4" fill="none"/>'
                           f'<text x="{x + bw / 2:.1f}" y="{top - 3:.1f}" font-size="8.2" font-weight="700" text-anchor="middle" fill="{ACCD}">{cell("monthly_parts.tsv", {"month": r["month"]}, "pfa", "mk")}</text>')
                y = top; continue
            hh = v * sc
            fill = f'url(#t_{k})' if p else c
            out.append(f'<rect x="{x + 1:.1f}" y="{y - hh:.1f}" width="{bwi - 2:.1f}" height="{hh:.1f}" fill="{fill}"{(" stroke=" + chr(34) + c + chr(34) + " stroke-width=" + chr(34) + "0.5" + chr(34)) if p else ""}/>')
            y -= hh
        if r['month'][5:] == '01':
            out.append(f'<text x="{x + 1:.1f}" y="{H - 4}" font-size="8.4" font-weight="700" fill="{MUT}">{lit(r["month"][:4], "axis year")}</text>')
        elif r['month'][5:] in ('04', '07', '10'):
            out.append(f'<text x="{x + 1:.1f}" y="{H - 4}" font-size="8" fill="{MUT2}">{lit(MON[int(r["month"][5:]) - 1].rstrip("."), "axis month")}</text>')
    # election day, Nov. 3: at its day inside November (v8: November now runs past it, so the line is drawn at the day, not after the sliver)
    xe = xs['2026-11'] + 1 + max(bw * 2.5 / 30, 2.6) if str(F1['end_date']) > '2026-11-03' else xs['2026-11'] + max(bw * 2 / 30, 2.6) + 1.6
    out.append(f'<line x1="{xe:.1f}" x2="{xe:.1f}" y1="{top - 20}" y2="{base}" stroke="{INK}" stroke-width="1" stroke-dasharray="2 2"/>'
               f'<path d="M{xe:.1f},{top - 20} L{xe:.1f},{top - 11} L{xe - 7:.1f},{top - 15.5} Z" fill="{INK}"/>'
               f'<text x="{xe - 10:.1f}" y="{top - 12}" font-size="8.2" text-anchor="end" fill="{INK}">election day, {lit("Nov. 3", "general election date 2026")}</text>')
    out.append(f'<line x1="28" x2="{W}" y1="{base}" y2="{base}" stroke="{MUT2}" stroke-width="0.8"/></svg>')
    return ''.join(out)
def tkey():
    def s_(k, c, p):
        fill = f'repeating-linear-gradient(135deg,{c} 0 1.8px,#FFFFFF 1.8px 4px)' if p else c
        return f'<span style="display:inline-block;width:10px;height:9px;border-radius:2px;vertical-align:-1px;background:{fill};border:0.6px solid {c};margin-right:3px"></span>'
    SH = {'people': 'people', 'company': 'company gifts', 'anthropac': 'AnthroPAC', 'txpac': 'Texas PAC', 'lobbyists': 'lobbyists’ gifts', 'lobbying': 'lobbying', 'pfa': 'Public First Action'}
    return f'<div class="rgk" style="margin:4px 0 0{";font-size:8.6px;line-height:1.3" if SQUARE else ""}">' + ''.join(f'<span style="white-space:nowrap">{s_(k, c, p)}{esc(SH[k])}</span>' for k, lab, c, p in KINDS1) + '</div>'
def stack(parts, h=13, labels=None):
    labels = labels or [''] * len(parts)
    s = ''.join(f'<i style="display:flex;align-items:center;justify-content:center;height:100%;width:{100 * w:.2f}%;{sty};font-style:normal;font-size:8.4px;font-weight:700;color:{lc};white-space:nowrap;overflow:hidden">{t}</i>'
                for (w, sty), (t, lc) in zip(parts, [(x, '#FFFFFF') if not isinstance(x, tuple) else x for x in labels]))
    return f'<div style="display:flex;height:{h}px;border-radius:3px;overflow:hidden;border:0.6px solid #B9B3A6;margin:3px 0 2px">{s}</div>'
def pfa_line():
    return (f'{fv("pfa_gave_n", "word_cap")} political committees reported {fv("pfa_gave_usd", "mk")} from Public First Action (their FEC reports, {fv("pfa_gave_first", "dlong")}–{fv("pfa_gave_last", "dlong")}); '
            f'no filing shows whose money paid for what.')
def nc_line(short=False):
    if short: return f'Not counted: {fv("nc_state_usd", "mk")} of state gifts by {fv("nc_state_n", "int")} more people who list Anthropic.'
    return f'Not counted: {fv("nc_state_usd", "mk")} from {fv("nc_state_n", "int")} who list Anthropic with no counted gift to a member, {fv("cand_surnames", "str")}.'
def tx_line():
    return f'Texas PAC: {fv("tx_rep_in", "mk")} in to {fv("tx_rep_through", "dshort")}, {"all" if F1["tx_all_people"] == 1 else "not all"} from people who list Anthropic; {fv("co_tx_pac", "mk")} out.'
def parts_grid():
    def cellp(k): return cell('grand_total_parts.tsv', {'part': k}, 'usd', 'mk')
    gifts = [('people who list Anthropic as their employer' if not SHORT else 'people who list it as employer', f'{fv("people_all_n", "int")} names as filed', cellp('people'), ACC, ''),
             ('Anthropic PBC, gifts in state politics' if not SHORT else f'company state gifts (incl. {fv("co_ownpacs", "mk")} to own PACs)', 'parties, candidates, groups', cellp('company'), OCHRE, ''),
             ('AnthroPAC and a Texas PAC in its name' if not SHORT else 'PACs in its name', 'federal and state', _reg(mk(F1['gt_anthropac'] + F1['gt_txpac']), 'sum', 'gt_anthropac+gt_txpac', 'mk'), NAVY, ''),
             ('lobbyists named on its reports' if not SHORT else 'its lobbyists†', f'{fv("lob_people", "int")}; gifts to members', cellp('lobbyists'), OLIVE, '')]
    other = [('announced for Public First Action, a nonprofit (Feb. 12, July 21, 2026)',
              f'Anthropic: it “cannot be used to influence the election of any candidate”; no filing shows it paid', cellp('pfa'), OCHRE, 'h'),
             ('federal lobbying, 2023 to Sept. 2026', f'2023 {fv("lob_spend_2023", "mk")} (its firm) · 2024 {fv("lob_spend_2024y", "mk")} · 2025 {fv("lob_spend_2025y", "mk")} · 2026 {fv("lob_spend_2026y", "mk")} (its own reports, incl. its firms)', cellp('lobbying'), OLIVE, 'h')]
    def tile(a, b, v, c, h_, keep_b=False, span=False, rows=False):
        bt = f'3px solid {c}' if not h_ else f'3px dashed {c}'
        if SHORT and not keep_b: b = ''
        return (f'<div style="border-top:{bt};padding-top:3px{";grid-row:2/span 2" if span else ";grid-row:1/span 2" if rows else ""}"><div style="font-family:\'Noto Serif\',serif;font-weight:700;font-size:15.5px;line-height:1.05">{v}</div>'
                f'<div style="font-size:8.6px;line-height:1.25;color:#4A4843;margin-top:2px">{a}' + (f'<br><span style="color:#5E5A52">{b}</span>' if b else '') + '</div></div>')
    sub_ = (f'Without the {fv("pfa_announced", "mil0")} announced for a nonprofit, {fv("gt_year_nopfa_share", "pct0")} is dated in that year. '
            'Floors: lobbying after Sept. 30, lobbyists’ gifts after June 30 not yet filed.')
    if SQUARE:
        g_ = _reg(mk(F1["gt_pfa"] + F1["gt_lobbying"]), "sum", "gt_pfa+gt_lobbying", "mk")
        return (f'<div class="dek" style="margin-top:3px">{sub_}</div>'
                f'<div style="display:grid;grid-template-columns:1fr 0.9fr 0.8fr 0.75fr 1.9fr 1fr;column-gap:7px;margin-top:6px">'
                f'<div class="sh" style="grid-column:1/5;margin:0">Gifts to candidates, parties and committees: {fv("gt_gifts", "mk")}</div><div class="sh" style="grid-column:5/7;margin:0">The company’s other money: {g_}</div>'
                + ''.join(tile(*x) for x in gifts) + tile(*other[0], keep_b=True, span=True) + tile(*other[1], span=True)
                # v7: the not-counted people's line sits under the four gift tiles (moved from the foot, which had no room)
                + f'<div style="grid-column:1/5;grid-row:3;font-size:8.6px;line-height:1.25;color:#4A4843;margin-top:3px">{nc_line()}</div></div>')
    return (f'<div class="dek" style="margin-top:4px">{sub_}</div>'
            f'<div class="sh" style="margin-top:7px">Gifts to candidates, parties and committees: {fv("gt_gifts", "mk")}</div><div style="display:grid;grid-template-columns:1.2fr 1fr 1fr 0.95fr;gap:6px">'
            + (''.join(tile(*x) for x in gifts) if not SHORT else
               # v7 (tall-short): the Texas PAC's line sits under the PAC and lobbyist tiles (moved from the foot, which had no room)
               ''.join(tile(*x, rows=True) for x in gifts[:2]) + ''.join(tile(*x) for x in gifts[2:])
               + f'<div style="grid-column:3/5;grid-row:2;font-size:8.6px;line-height:1.25;color:#4A4843;margin-top:-4px">{tx_line()}</div>') + '</div>'
            f'<div class="sh" style="margin-top:6px">The company’s other money, a nonprofit and lobbying: {_reg(mk(F1["gt_pfa"] + F1["gt_lobbying"]), "sum", "gt_pfa+gt_lobbying", "mk")}</div>'
            f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px">'
            + (tile(*other[0], keep_b=True) + tile(*other[1]) if not SHORT else
               # v8 (tall-short): Public First Action's onward money sits beside its tile, under the lobbying tile (moved from the Congress paragraph, for room)
               tile(*other[0], keep_b=True, rows=True) + tile(*other[1])
               + f'<div style="grid-column:2;grid-row:2;font-size:8.6px;line-height:1.25;color:#4A4843;margin-top:-4px">{pfa_line()}</div>') + '</div>')
def card1():
    CUR['card'] = 1; part('head')
    head = (f'{fv("grand_total", "mil1")} in political money from four kinds of giver (Anthropic, PACs in its name, its lobbyists, people who list it as employer): '
            f'{fv("gt_year_share", "pct0")} dated in the year to {fv("end_date", "dlong")}')
    dek = parts_grid()
    part('flow')
    defs2 = (f'<svg width="0" height="0" style="position:absolute"><defs><pattern id="hR2" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="3.2" height="3.2" fill="#FFFFFF"/><rect width="1.5" height="3.2" fill="{INK}"/></pattern>'
             f'<pattern id="hI2" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="3" fill="#FFFFFF"/><circle cx="1.5" cy="1.5" r="0.8" fill="{INK}"/></pattern></defs></svg>')
    svg = flow_svg()
    bs_ = (f'<div class="bs">Width = dollars, except bars with a break (drawn shorter). Gifts placed by the receiving committees’ reports (Congress: members’ own). {sw(INK)} Dem. {sw("url(#hR2)")} Rep. {sw("url(#hI2)")} ind. States: at least ({fv("state_full", "int")} states searchable by employer).</div>'
           if not SHORT else f'<div class="bs">Width = dollars, except bars with a break. Gifts placed by the receiving committees’ reports. {sw(INK)} D {sw("url(#hR2)")} R {sw("url(#hI2)")} I. States: at least ({fv("state_full", "int")} states searchable by employer).</div>')
    flow = (f'<div class="box">{defs2}<div class="bh">Who gave it, kept apart, and where it is now</div>{bs_}{svg}</div>')
    part('pair')
    left = (f'<div class="box" style="margin-top:0"><div class="bh" style="font-size:12.6px">In Congress, on two bases</div>'
            f'<div class="note" style="margin-top:2px"><b>All givers:</b> {fv("reach_any3", "int")} of 533 members ({fv("reach_any3_S", "int")} S, {fv("reach_any3_H", "int")} H).</div>'
            f'<div class="note"><b>The people alone:</b> {fv("givers_to_members", "int")} gave {fv("ct_members_sum", "mk")} to {fv("reach_all", "int")} members ({fv("reach_S", "int")} S, {fv("reach_H", "int")} H); {fv("reach_none", "int")} got none. Of the {fv("ct_members_sum", "mk")} to members, {fv("mem_own", "mk")} is on members’ own reports, {fv("mem_party", "mk")} passed on to party and other committees, {fv("mem_noreport", "mk")} in no report yet.</div>'
            # v7: the not-counted people (tall: here, where the box had room; the notes below had none)
            + ('' if SHORT else f'<div class="note" style="margin-top:2px">{nc_line()}</div>') + '</div>')
    right = (f'<div class="box" style="margin-top:0"><div class="bh" style="font-size:12.6px">The company’s other money</div>'
             f'<div class="note" style="margin-top:2px">The group names no donor but Anthropic; no filing shows whose money paid for any ad it funded. {pfa_line()}</div>'
             f'<div class="note">In 2023 a subcontractor’s {fv("lob_sub_2023", "mk")} is inside its firm’s income, not added.</div></div>')
    pair = f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px">{left}{right}</div>'
    if SHORT:
        pair = (f'<div class="note" style="margin-top:6px"><b>In Congress, two bases.</b> All givers: {fv("reach_any3", "int")} of 533 members ({fv("reach_any3_S", "int")} S, {fv("reach_any3_H", "int")} H). '
                f'The people alone: {fv("givers_to_members", "int")} gave {fv("ct_members_sum", "mk")} to {fv("reach_all", "int")} members, {fv("reach_none", "int")} got none; {fv("mem_own", "mk")} of it is on members’ own reports. {"" if SQUARE else nc_line(True)}</div>')
    part('time')
    tm = (f'<div class="box"><div class="bh">By month: the two {fv("pfa_each", "mil0")} announcements, then {fv("gt_top_month_nopfa", "monyr")}, {fv("gt_top_usd_nopfa", "mk")} of the rest</div>'
          f'<div class="bs" style="margin-bottom:2px">Every part of the {fv("grand_total", "mk")}, by the date of each dollar; lobbying spread over the days of the quarter reported. Not drawn: {fv("gt_before_2025", "mk")} before 2025. The year: {fv("win_year_start", "dlong")} to {fv("end_date", "dlong")}.{eday_note()}</div>{time_svg()}{tkey()}</div>')
    if SHORT:
        tm = (f'<div class="box" style="padding-bottom:5px"><div class="bh">By month: the two {fv("pfa_each", "mil0")} announcements, then {fv("gt_top_month_nopfa", "monyr")}, {fv("gt_top_usd_nopfa", "mk")} of the rest</div>'
              f'<div class="bs" style="margin-bottom:2px">By date of each dollar; lobbying spread over its quarter; {fv("gt_before_2025", "mk")} before 2025 not drawn.{eday_note()}</div>{time_svg()}{tkey()}</div>')
    part('notes')
    notes = ('' if SHORT else
             f'<div class="note" style="margin-top:6px"><b>The PACs.</b> AnthroPAC, Anthropic’s federal PAC, gave {fv("pac_total", "usd")} in {fv("pac_first", "mon")}–{fv("pac_last", "mon")} {lit("2026", "year")}, including {fv("pac_party_each", "usd")} to each of the four party committees for Senate and House races ({fv("pac_party_names", "str")}). '
             f'The Texas PAC is registered with the Texas Ethics Commission as “Anthropic PBC Political Action Committee - Texas”; its reports show {fv("tx_rep_in", "usd")} in through {fv("tx_rep_through", "dlong")}, {"all" if F1["tx_all_people"] == 1 else "not all"} from people who list Anthropic, and {fv("co_tx_pac", "usd")} out. Company state gifts incl. {fv("co_ownpacs", "mk")} into its own Georgia and Tennessee PACs. {"" if GA_IN_FLOW[0] else ga_line()} '
             f'<b>The people</b> are {fv("people_all_n", "int")} names as filed who gave to a member, {fv("cand_surnames", "str")} ({fv("people_names_pairs", "int")} pairs may each be one person, kept apart). Gifts to members count where they file Anthropic on other lines ({fv("emp_lines_blank_usd", "mk")}); other gifts only on lines filing Anthropic; their {fv("of_anthropac", "usd")} into AnthroPAC and {fv("state_into_ownpac", "usd")} into the Texas PAC are not counted twice. '
             f'<b>Lobbyists:</b> named on Anthropic’s reports for the quarter of the gift; gifts to members only. {{LIM}}</div>')
    part('limits')
    # v7: "Not seen" runs on in the notes paragraph (a whole block moved; its own box had no room left)
    lim = (f'<b>Not seen:</b> gifts of {lit("$200", "FEC itemisation threshold, saved page")} or less in an election cycle to one candidate (not itemized); most post-election reports due Dec. 3, 2026; people who list Anthropic but gave to no member or candidate, or only to other candidates.')
    notes = notes.replace('{LIM}', lim); lim = ''
    part('foot')
    foot = (f'<div class="foot" style="margin-top:7px"><b>A gift is the person’s own money. A record shows dates and amounts, not a motive. Lawful as filed unless a record shows otherwise; nothing shows the company directed any gift.</b> '
            f'Sources: FEC, state and lobbying filings on file Nov. 26–Dec. 6, 2026; Texas Ethics Commission; Anthropic’s announcements; FEC pages. Built {BUILT}.</div>')
    if SHORT:
        lim = ''
        # v7: in the square this goes under the flow figure (a whole block moved: the foot had no room)
        txnote = (tx_line() + ' ') if SQUARE else ''   # tall-short: under the PACs tile; square: here
        PIECES1['txnote'] = txnote
        foot = (f'<div class="foot" style="margin-top:7px"><b>A gift is the person’s own money. A record shows dates and amounts, not a motive. Lawful as filed unless a record shows otherwise; nothing shows the company directed any gift.</b> '
                f'Counted: people who gave to a member, {fv("cand_surnames", "str")}; PAC money once, as gifts out; †lobbyists named on its reports that quarter, gifts to members only. {txnote}{"" if GA_IN_FLOW[0] else ga_line(True)} Not seen: gifts of {lit("$200", "FEC itemisation threshold, saved page")} or less a cycle to a candidate; most reports due Dec. 3. Sources: filings on file Nov. 26–Dec. 6, 2026; Anthropic. Built {BUILT}.</div>')
    _tx = PIECES1.get('txnote', ''); PIECES1.clear(); PIECES1.update(txnote=_tx, head=head, dek=dek, flow=flow, pair=pair, tm=tm, foot=foot, left=left, right=right)
    return page('Anthropic and politics', 'The money on the record', '', head, dek, flow + pair + tm + notes + lim + foot, 'Anthropic political money'), head

# ------------------------------------------------------------------------------------------------ v3 card 2, redesigned (owner 2026-11-30: its own look, one composed picture)
INKB, PAPER, MUTB, HAIR, AMB, DIMB = '#13213A', '#F3EEE3', '#AEB8C8', '#3B4C6B', '#E3A84B', '#5F6F8C'
CSS2 = (f"html,body{{background:{INKB} !important;color:{PAPER}}} body{{padding:20px 20px 16px}} .k2{{font-size:8.6px;letter-spacing:1.6px;font-weight:700;color:{AMB};text-transform:uppercase}}"
        f".h2{{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:18.4px;line-height:1.16;color:{PAPER};margin:6px 0 0}}"
        f".d2{{font-size:9.6px;line-height:1.45;color:{MUTB};margin-top:7px}} .d2 b{{color:{PAPER}}}"
        f".s2{{font-size:8.6px;letter-spacing:1.3px;font-weight:700;color:{AMB};text-transform:uppercase;border-top:0.6px solid {HAIR};padding-top:6px;margin-top:10px}}"
        f".big{{font-family:'Noto Serif',Georgia,serif;font-weight:700;color:{PAPER};line-height:0.95}}"
        f".cap{{font-size:9.4px;line-height:1.35;color:{PAPER}}} .sub{{font-size:8.9px;line-height:1.35;color:{MUTB};margin-top:2px}}"
        f".g2{{display:grid;grid-template-columns:1fr 1fr;column-gap:14px;row-gap:9px;margin-top:7px}} .g2>div{{border-top:0.6px solid {HAIR};padding-top:6px}}"
        f".mrow{{display:grid;grid-template-columns:62px 1fr;column-gap:8px;padding:3px 0 3px 8px;border-left:2px solid {PAPER};margin-top:5px}} .mrow.ind{{border-left:2px dashed {MUTB}}}"
        f".sub svg,.cap svg{{display:inline-block !important;vertical-align:-1px}} .g4{{display:grid;grid-template-columns:repeat(4,1fr);column-gap:9px;margin-top:7px}} .g4>div{{border-top:0.6px solid {HAIR};padding-top:6px}}"
        f".fn2{{font-size:9px;line-height:1.42;color:#C9D1DE;margin-top:8px}} .ft2{{font-size:8.8px;line-height:1.42;color:{MUTB};margin-top:10px;border-top:0.6px solid {HAIR};padding-top:7px}} .ft2 b{{color:{PAPER}}}"
        f".mast2{{display:flex;justify-content:space-between;font-size:8.6px;letter-spacing:1.6px;font-weight:700;color:{MUTB};text-transform:uppercase;border-bottom:0.6px solid {HAIR};padding-bottom:6px}}"
        f".kb2{{display:grid;grid-template-columns:166px 1fr 92px;align-items:center;column-gap:6px;font-size:9.4px;color:{PAPER};padding:0.4px 0}} .kb2 .v{{text-align:right;font-weight:700}} .kb2 .v i{{font-style:normal;font-weight:400;color:{MUTB};font-size:8.6px}}")
def c2_head():
    head = (f'Anthropic’s network: {fv("grants_txt", "mtxt")} in grants for AI, biosecurity and related work; {fv("people_to_hill", "int")} fellows placed on the Hill by a fellowship it helps fund; '
            f'{fv("wit_appearances", "int")} appearances before Congress by {fv("wit_people", "int")} witnesses from network groups')
    NETDEF = f"<b>{'Network' if SHORT else 'The network'}:</b> Anthropic, its leaders and PACs; people who led or joined a big Anthropic funding round and the main AI-safety funders, or their foundations (not firms like Amazon or Google); the grantmakers they fund; and groups those fund that work on Congress. "
    if SHORT:
        dek = (NETDEF +
               f'<b>Tie:</b> a confirmed record linking a member to it. <b>Indirect:</b> a tie through a third party’s own act: a lobbyist’s own gift, or spending by a super PAC that took network money.')
    else:
        dek = (NETDEF + f'<b>A tie:</b> a confirmed record linking a member to any of it. '
               f'<b>Indirect:</b> a tie through a third party’s own act: the own gift of a lobbyist at a firm with a network client, or outside spending by a super PAC that took network money.')
    return head, dek
def c2_reservoir(W):
    GR = rd('c2_grantees.tsv'); tot = float(F2['ai_usd']); k = (W - 2) / tot
    nshow = 18
    SVH = 60 if SHORT else 82
    out = [f'<svg width="{W}" height="{SVH}" viewBox="0 0 {W} {SVH}" role="img" aria-label="grants to scale">']
    out.append(f'<rect x="0.5" y="6" width="{W - 1}" height="28" fill="none" stroke="{PAPER}" stroke-width="0.8"/>')
    x = 1.0; marks = []
    for i, g in enumerate(GR[:nshow]):
        w = float(g['usd']) * k; hz = g['grantee'].upper().startswith('HORIZON')
        out.append(f'<rect x="{x:.2f}" y="7" width="{max(w - 0.6, 0.6):.2f}" height="26" fill="{AMB if hz else PAPER}" fill-opacity="{1 if hz else max(0.22, 0.85 - i * 0.04):.2f}"/>')
        if i < 3 or hz: marks.append((x + w / 2, g, hz))
        x += w
    ow = float(F2['others_1526_usd']) * k
    out.append(f'<rect x="{x:.2f}" y="7" width="{ow:.2f}" height="26" fill="{PAPER}" fill-opacity="0.10"/>'
               f'<text x="{W - 4}" y="18" font-size="8.6" text-anchor="end" fill="{PAPER}">{fv("others_1526_n", "int")} others</text><text x="{W - 4}" y="29" font-size="8.6" text-anchor="end" fill="{PAPER}">{fv("others_1526_usd", "mk")}</text>')
    for j, (cx, g, hz) in enumerate(marks):
        nm = esc(re.sub(r'(?i)horizon.*', 'Horizon Institute', g['grantee'].replace('Center for Security and Emerging Technology', 'CSET').replace(' Corporation', '')))
        val = cell("c2_grantees.tsv", {"grantee": g["grantee"]}, "usd_txt", "str")
        if not hz:
            out.append(f'<text x="{cx:.1f}" y="18" font-size="8.6" font-weight="700" text-anchor="middle" fill="{INKB}">{nm}</text><text x="{cx:.1f}" y="29" font-size="8.6" text-anchor="middle" fill="{INKB}">{val}</text>')
        else:
            out.append(f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="34" y2="45" stroke="{AMB}" stroke-width="0.8"/>'
                       f'<text x="0" y="54" font-size="8.6" fill="{AMB}">Horizon {val}: general and project support; it runs the fellowships, has other funders</text>')
    mfw = float(F2['mf_usd']) * k
    if not SHORT: out.append(f'<rect x="0.5" y="64" width="{mfw:.2f}" height="12" fill="none" stroke="{PAPER}" stroke-width="1"/>'
               f'<text x="{mfw + 6:.1f}" y="73.5" font-size="8.6" fill="{PAPER}">same scale: {fv("mf_rows", "int")} grants, {fv("mf_usd", "mk")}, to {fv("mf_orgs", "int")} member-facing groups (any cause; not Horizon)</text>')
    out.append('</svg>')
    return (f'<div class="k2" style="margin-top:14px">Funders in the network granted</div>'
            f'<div style="display:flex;align-items:baseline;gap:10px;margin-top:2px"><span class="big" style="font-size:{44 if SHORT else 52}px">{fv("grants_txt", "str")}</span>'
            f'<span class="cap">for AI, biosecurity and related work, 2015–2026, by its {fv("funders_n", "int")} largest funders{"*" if SHORT else ""}: the funders’ money, to {fv("grantees_1526", "int")} grantees</span></div>'
            + (f'<div class="sub">Coefficient Giving · SFF (Tallinn) · Good Ventures · FLI · Action Fund* · Schmidt funds · SFF round co-funders. Each block below is one grantee, drawn to scale.</div>' if not SHORT else '<div class="sub">Each block is one grantee, drawn to scale.</div>')
            + ''.join(out)
            + ('' if SHORT else f'<div class="sub">Largest member-facing grantee: CAIS Action Fund, {fv("mf_cais_usd", "mk")} in {fv("mf_cais_n", "int")} grants from {fv("mf_cais_payers", "str")}, {fv("mf_cais_first", "str")}–{fv("mf_cais_last", "str")}.</div>'))
def c2_split():
    return (f'<div style="margin-top:12px;font-family:\'Noto Serif\',Georgia,serif;font-style:italic;font-size:11.2px;line-height:1.35;color:{AMB}">No grant in the record reaches a member’s office. Below are separate channels, each with its own payer; none is shown paid from the grants.</div>')
def c2_acts():
    A = [(fv('people_to_hill', 'int'), 'fellows placed on the Hill by Horizon, a network-funded fellowship', 'in member offices, committees, a commission and GAO; fellow and office choose each other'),
         (fv('wit_appearances', 'int'), f'appearances before committees by {fv("wit_people", "int")} witnesses', f'{fv("wit_first_year", "str")}–{fv("wit_last_year", "str")}: {fv("witk_funded", "int")} for funded groups, {fv("witk_anthropic", "int")} Anthropic, {fv("witk_schmidt", "int")} Schmidt groups'),
         (fv('bills_members', 'int'), 'members whose own bill a network lobbying report names', 'a report names a bill, not a position'),
         (fv('travel_members', 'int'), 'members with travel or events tied to the network', f'sponsors on travel filings ({fv("travel_filing", "int")}) or event pages ({fv("travel_page", "int")})')]
    if SHORT:
        A = [(a_[0], a_[1], s_) for a_, s_ in zip(A, ['offices, committees, a commission, GAO; both sides choose', f'{fv("witk_funded", "int")} for funded groups, {fv("witk_anthropic", "int")} Anthropic, {fv("witk_schmidt", "int")} Schmidt', 'names a bill, not a position', f'filings {fv("travel_filing", "int")}, event pages {fv("travel_page", "int")}'])]
        A[0] = (A[0][0], 'fellows placed by Horizon, a network-funded fellowship', A[0][2])
        A[1] = (A[1][0], f'appearances by {fv("wit_people", "int")} witnesses', A[1][2]); A[2] = (A[2][0], 'members whose bill a network lobbying report names', A[2][2]); A[3] = (A[3][0], 'members with network travel or events', A[3][2])
    return (f'<div class="s2">On the Hill: what network groups and people do</div><div class="g4">'
            + ''.join(f'<div><div class="big" style="font-size:28px">{b_}</div><div class="cap" style="margin-top:3px;font-size:9.2px">{c_}</div><div class="sub">{s_}</div></div>' for b_, c_, s_ in A) + '</div>')
def c2_money():
    OUT3 = rd('c2_v3_outside.tsv'); nm = {'LCV VICTORY FUND': 'LCV Victory Fund', 'MOVEON.ORG POLITICAL ACTION': 'MoveOn', 'HOUSE MAJORITY PAC': 'House Majority PAC'}
    top_c = ', '.join(lit(nm.get(r['committee'], r['committee']), 'c2_v3_outside.tsv, top three by members (checked N12)') for r in OUT3[:3])
    R = [(fv('direct_nonanth_usd', 'mk'), 'from network people other than those who list Anthropic as employer',
          f'their own money, {fv("direct_nonanth_first_year", "str")}–2026, incl. {fv("hastings_usd", "mk")} from Reed Hastings, an Anthropic director since May 2025 ({fv("hastings_pre_board", "mk")} of it given before); gifts before a giver’s tie count ({fv("direct_nonanth_pre2021", "mk")} predates 2021)', False),
         (fv('pac_ari_pac_usd', 'mk'), 'from Americans for Responsible Innovation’s PAC', f'to {fv("pac_ari_pac_members", "int")} members, from the PAC’s own receipts', False),
         (fv('lob_usd', 'mk'), f'lobbyists’ own gifts, to {fv("lob_members", "int")} members (firm rule)', f'{fv("lob_strict_txt", "str")} to {fv("lob_strict_members", "int")} counting only lobbyists named for a network client; indirect', True),
         (fv('sup_members', 'int'), 'members in outside spending by super PACs that took network money', f'most members: {top_c}; the network’s share is not stated; indirect, under correction', True)]
    if SHORT:
        R = [(r_[0], r_[1], s_, r_[3]) for r_, s_ in zip(R, [f'{fv("direct_nonanth_first_year", "str")}–2026; {fv("hastings_usd", "mk")} from Reed Hastings, director since May 2025 ({fv("hastings_pre_board", "mk")} before); pre-tie gifts count', f'to {fv("pac_ari_pac_members", "int")} members; its own receipts', f'named for a client: {fv("lob_strict_txt", "str")} to {fv("lob_strict_members", "int")}; indirect', f'most: {top_c}; network share not stated; indirect, under correction'])]
        R[0] = (R[0][0], 'from network people not listing Anthropic as employer', R[0][2], False)
        R[1] = (R[1][0], 'from the PAC of Americans for Responsible Innovation', R[1][2], False)
        R[2] = (R[2][0], f'lobbyists’ own gifts, {fv("lob_members", "int")} members (firm rule)', R[2][2], True)
        R[3] = (R[3][0], 'members in spending by super PACs that took network money', R[3][2], True)
    return (f'<div class="s2">Money to members: other payers, their own money</div>'
            + (''.join(f'<div class="mrow{" ind" if ind else ""}"><div class="big" style="font-size:19px">{b_}</div><div><div class="cap">{c_}</div><div class="sub">{s_}</div></div></div>' for b_, c_, s_, ind in R) if not SHORT else
               '<div style="display:grid;grid-template-columns:1fr 1fr;column-gap:12px">'
               + ''.join(f'<div class="mrow{" ind" if ind else ""}" style="display:block;margin-top:4px;padding:2px 0 2px 7px"><div class="big" style="font-size:18px">{b_}</div><div class="cap" style="margin-top:1px">{c_}</div><div class="sub">{s_}</div></div>' for b_, c_, s_, ind in R) + '</div>'))
def c2_matrix(W):
    MM = rd('c2_v3_members.tsv'); order = {'direct': 0, 'indirect': 1, 'none': 2}
    cols = (70 if SHORT else 53) if W > 300 else 27; pitch = (W - 2) / cols; r_ = pitch * 0.36
    out = []; y = 4
    for ch, lab in (('Senate', 'Senate'), ('House', 'House')):
        ms = sorted([m for m in MM if m['chamber'] == ch], key=lambda m: (order[m['status']], -int(m['kinds'])))
        out.append(f'<text x="0" y="{y + 8}" font-size="8.6" letter-spacing="1" font-weight="700" fill="{MUTB}">{lab.upper()} · {lit(str(len(ms)), "members in chamber (c2_v3_members.tsv)")}</text>'); y += 13
        for i, m in enumerate(ms):
            cx = 1 + pitch * (i % cols) + pitch / 2; cy = y + pitch * (i // cols) + pitch / 2
            if m['status'] == 'direct': out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_:.2f}" fill="{PAPER}"/>')
            elif m['status'] == 'indirect': out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_ - 0.5:.2f}" fill="none" stroke="{PAPER}" stroke-width="1"/>')
            else: out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.1" fill="{DIMB}"/>')
        y += pitch * ((len(ms) + cols - 1) // cols) + 6
    svg = f'<svg width="{W}" height="{y:.0f}" viewBox="0 0 {W} {y:.0f}" role="img" aria-label="533 members by tie">' + ''.join(out) + '</svg>'
    leg = (f'<div class="sub" style="margin-top:3px"><svg width="9" height="9"><circle cx="4.5" cy="4.5" r="3.6" fill="{PAPER}"/></svg> direct tie {fv("mx_direct", "int")} · '
           f'<svg width="9" height="9"><circle cx="4.5" cy="4.5" r="3.2" fill="none" stroke="{PAPER}" stroke-width="1"/></svg> only indirect {fv("mx_indirect", "int")} · '
           f'<svg width="9" height="9"><circle cx="4.5" cy="4.5" r="1.1" fill="{DIMB}"/></svg> none {fv("mx_none", "int")}.{"" if SHORT else " One mark per member, by chamber."}</div>')
    return (f'<div class="s2">Congress</div><div style="display:flex;align-items:baseline;gap:8px;margin:4px 0 6px"><span class="big" style="font-size:{30 if SHORT else 40}px">{fv("any", "int")}</span>'
            f'<span class="cap">of {fv("members", "int")} members have at least one tie; {fv("direct_any", "int")} a direct one</span></div>{svg}{leg}')
def c2_kinds(full=True):
    KD = rd('c2_kinds.tsv'); rows_ = KD if full else [r for r in KD if int(r['n']) >= 30]
    if not full:
        SL = {'Lobbyists’ own gifts': 'lobbyists’ gifts', 'Gifts from network people': 'network people’s gifts', 'Gifts from network PACs': 'network PACs', 'Outside spending': 'outside spending', 'Public statements': 'statements', 'Travel and events': 'travel', 'Lobbying on the member’s bill': 'bills in lobbying', 'Staff and fellows': 'staff and fellows'}
        line = ' · '.join(f'{esc(SL.get(r["label"], r["label"]))}{"†" if r["indirect"] == "yes" else ""} <b style="color:#F3EEE3">{cell("c2_kinds.tsv", {"key": r["key"]}, "n", "int")}</b>' for r in rows_)
        return f'<div class="sub" style="margin-top:6px"><b style="color:#F3EEE3">By kind, the {lit(str(len(rows_)), "kinds shown")} largest of {lit(str(len(KD)), "kinds in all")} kinds:</b> {line} (†indirect).</div>'
    def krow(r):
        n = int(r['n']); w = 100 * n / F2['members']; ind = r['indirect'] == 'yes'
        bar = (f'<span style="height:0;border-top:{"1.6px dashed " + MUTB if ind else "2.4px solid " + PAPER};width:{w:.1f}%;display:block"></span>')
        return (f'<div class="kb2"><span>{esc(r["label"])}{" (indirect)" if ind else ""}</span><span>{bar}</span><span class="v">{cell("c2_kinds.tsv", {"key": r["key"]}, "n", "int")}'
                f' <i>{cell("c2_kinds.tsv", {"key": r["key"]}, "D", "int")} D · {cell("c2_kinds.tsv", {"key": r["key"]}, "R", "int")} R</i></span></div>')
    sub = (f'Members reached, by kind of tie' + ('' if full else f': the {lit(str(len(rows_)), "kinds shown")} largest of {lit(str(len(KD)), "kinds in all")} kinds') + '; dashed = indirect; party splits leave out independents.')
    return f'<div class="s2">By kind of tie</div><div class="sub" style="margin-bottom:3px">{sub}</div>' + ''.join(krow(r) for r in rows_)
def c2_notes():
    if SHORT:
        fn = (f'<div class="fn2">*Coefficient Giving, SFF (Tallinn), Good Ventures, FLI, its Action Fund, Schmidt funds, SFF co-funders. Incl. {fv("ai_rec_usd", "mk")} SFF recommended with no payment record (open; without it {fv("ai_norec_usd", "mk")}); 2025–26 floors; a grant to a group is not money to a member; {fv("mf_rows", "int")} grants, {fv("mf_usd", "mk")}, to {fv("mf_orgs", "int")} member-facing groups (any cause, year). '
              f'Dollar figures omit gifts of people listing Anthropic as employer, AnthroPAC, its lobbying; member counts include them.</div>')
        st = (f'<div class="fn2"><b>Checked</b> rows only. <b>Under correction:</b> outside-spending sums. Pack tables of {fv("built_utc", "utcday")}, member table {fv("join_mtime_utc", "str")}; members serving Nov. 26, 2026.</div>')
        ft = (f'<div class="ft2"><b>A gift is the person’s own money; a grant is the funder’s. A tie is stated as the document states it; nothing here shows coordination or a motive. A record shows dates and amounts, not a motive.</b> '
              f'Sources: 990s, grant lists; FEC, lobbying, travel filings; witness lists. Built {BUILT2}.</div>')
        return fn, st, ft
    fn = (f'<div class="fn2">*The Open Philanthropy Action Fund, Coefficient Giving’s advocacy arm. Grants are awarded, paid or recommended; the {fv("grants_txt", "str")} includes {fv("ai_rec_usd", "mk")} that SFF recommended with no payment record on file (an open question; without it {fv("ai_norec_usd", "mk")}). Tax filings lag, so 2025–2026 are floors. A grant to a group is not money to a member. '
          f'The dollar figures leave out the gifts of people who list Anthropic as employer, AnthroPAC and Anthropic’s lobbying spend; the member counts include them, and Anthropic’s witnesses. People who list Anthropic as employer, here: the pack’s gated count.</div>')
    st = (f'<div class="fn2"><b>Checked:</b> a member counts only on a row confirmed against the original document' + ('' if SHORT else f' ({fv("record_confirmed", "intc")} rows; {fv("record_held", "intc")} held and not counted; pack tables of {fv("built_utc", "utc")})')
          + f'. <b>Under correction:</b> outside-spending sums, so no dollar figure is printed for it. Pack tables of {fv("built_utc", "utcday")}, member table {fv("join_mtime_utc", "str")}; members serving Nov. 26, 2026.</div>')
    ft = (f'<div class="ft2"><b>A gift is the person’s own money; a grant is the funder’s. A tie is stated as the document states it; nothing here shows coordination or a motive. A record shows dates and amounts, not a motive.</b> '
          f'Sources: IRS 990s and funders’ grant lists; FEC, lobbying and travel filings; hearing witness lists; staff and fellowship pages. Built {BUILT2}.</div>')
    return fn, st, ft
def page2(title, body_html, width=430, square=False):
    extra = '' if not square else f'html,body{{width:{SQ}px !important}} body{{height:{SQ}px;padding:20px 24px 14px;display:flex;flex-direction:column}} body>*{{flex-shrink:0}} .ft2{{margin-top:auto}} .s2{{margin-top:8px;padding-top:5px}} .big{{font-size:85% }} .mrow{{margin-top:4px;padding:3px 0 3px 7px}}'
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{esc(title)}</title><style>{CSS}{EXTRA}{CSS2}{extra}</style></head><body class="card">'
            f'<div class="mast2"><span>Anthropic’s network &amp; Congress</span>{"<span>Funders, groups, Congress</span>" if square else ""}</div>{body_html}</body></html>')
def card2():
    CUR['card'] = 2; part('head'); head, dek = c2_head()
    part('mech'); res = c2_reservoir(390); spl = c2_split(); acts = c2_acts(); money = c2_money()
    part('kinds'); mx = c2_matrix(390); kd = c2_kinds(full=not SHORT)
    part('foot'); fn, st, ft = c2_notes()
    if SHORT:
        res = res.replace('font-size:44px', 'font-size:36px').replace('<div class="sub">Each block is one grantee, drawn to scale.</div>', '').replace(' grantees</span></div>', ' grantees; each block below is one grantee, to scale</span></div>')
        st = ''; fn = fn.replace('member counts include them.</div>', f'member counts include them. <b>Under correction:</b> outside-spending sums. Pack tables of {fv("built_utc", "utcday")}, member table {fv("join_mtime_utc", "str")}; members serving Nov. 26, 2026.</div>')
        mx = mx.replace('<div class="s2">Congress</div><div style="display:flex;align-items:baseline;gap:8px;margin:4px 0 6px">', '<div style="display:flex;align-items:baseline;gap:8px;margin:10px 0 6px;border-top:0.6px solid #3B4C6B;padding-top:6px">')
    body = f'<h1 class="h2"{" style=\"font-size:15.6px;line-height:1.14\"" if SHORT else ""}>{head}</h1><div class="d2"{" style=\"font-size:9.2px;margin-top:5px\"" if SHORT else ""}>{dek}</div>{res}{spl}{acts}{money}{mx}{kd}{fn}{st}{ft}'
    if SHORT: body = body.replace('margin-top:12px;font-family', 'margin-top:8px;font-family').replace('font-size:11.2px;line-height:1.35', 'font-size:10.6px;line-height:1.3')
    if SHORT: body = '<style>.s2{margin-top:6px !important;padding-top:5px}.fn2{margin-top:5px}.ft2{margin-top:6px;padding-top:5px}.g4{margin-top:4px}</style>' + body
    return page2('Anthropic network, Congress', body), head
def card2_square():
    global SHORT
    SHORT = True; CUR['card'] = 2; part('square'); head, dek = c2_head()
    res = c2_reservoir(672); spl = c2_split(); acts = c2_acts().replace('class="g4"', 'class="g2"'); money = c2_money(); mx = c2_matrix(196).replace('font-size:30px', 'font-size:26px'); fn, st, ft = c2_notes()
    money = money.replace('grid-template-columns:1fr 1fr;column-gap:12px', 'grid-template-columns:1fr;column-gap:0')
    res = res.replace('font-size:44px', 'font-size:38px').replace('margin-top:14px', 'margin-top:8px').replace('<div class="sub">Each block is one grantee, drawn to scale.</div>', '').replace(' grantees</span></div>', ' grantees; each block below is one grantee, to scale</span></div>'); spl = spl.replace('margin-top:12px', 'margin-top:6px').replace('font-size:11.2px', 'font-size:10.4px')
    body = (f'<h1 class="h2" style="font-size:18.5px">{head}</h1><div class="d2">{dek}</div>{res}{spl}'
            f'<div style="display:grid;grid-template-columns:0.82fr 1.18fr 196px;column-gap:16px;margin-top:0"><div>{acts}</div><div>{money}</div><div>{mx}</div></div>'
            + fn.replace('</div>', ' ' + re.sub(r'^<div class="fn2">|</div>$', '', st) + '</div>', 1) + ft)
    return page2('Anthropic network, Congress', body, square=True), head

def square_page(title, mast_l, mast_r, head, top, left, right, foot, extra_css=''):
    css = (f'html,body{{width:{SQ}px !important}} body{{height:{SQ}px;padding:18px 22px 14px}} h1.hd{{font-size:23px;line-height:1.14}} .sqg{{display:grid;grid-template-columns:1.22fr 1fr;gap:12px;margin-top:8px;align-items:start}}'
           '.sqg svg{max-width:100%;height:auto} .sqg .box{margin-top:0} .sqr>*+*{margin-top:8px} .foot{margin-top:auto !important;font-size:9.8px !important} body>*{flex-shrink:0}' + extra_css)
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{esc(title)}</title><style>{CSS}{EXTRA}{css}</style></head><body class="card">'
            f'<div class="mast"><span>{esc(mast_l)}</span><span class="pg">{esc(mast_r)}</span></div><h1 class="hd" style="margin-top:6px">{head}</h1>{top}'
            f'<div class="sqg"><div>{left}</div><div class="sqr">{right}</div></div>{foot}</body></html>')
def card1_square():
    global SHORT
    global SQUARE
    SHORT = True; SQUARE = True; CUR['part'] = 'square'; card1(); P = dict(PIECES1); SQUARE = False
    return square_page('Anthropic political money', 'Anthropic and politics', 'The money on the record', P['head'], P['dek'], P['flow'], P['left'] + P['tm'] + f'<div class="note" style="margin-top:6px">Anthropic calls the {fv("pfa_announced", "mil0")} donations. The group names no donor but Anthropic; no filing shows whose money paid for any ad it funded. {pfa_line()}</div>', P['foot']), P['head']

SQUARES = [(1, card1_square), (2, card2_square)]
if __name__ == '__main__':
    jobs = []; heads = []
    for short in (False, True):
        SHORT = short; suf = '-short' if short else ''
        for n, fn in ((1, card1), (2, card2)):
            CUR['card'] = n; h, head = fn(); NUMS[:] = [x if len(x) == 7 else x + (suf or 'full',) for x in NUMS]
            p = OUT / f'card-{n}{suf}.html'; p.write_text(h, encoding='utf-8')
            if not short: heads.append((n, re.sub('<[^>]+>', '', head)))
            jobs.append({'id': f'card-{n}{suf}.png', 'html': f'build/card-{n}{suf}.html', 'png': PUBLIC[f'card-{n}{suf}'], 'width': 430, 'height': None, 'scale': 3})
    for n, fn in SQUARES:
        CUR['card'] = n; h, head = fn(); NUMS[:] = [x if len(x) == 7 else x + ('-square',) for x in NUMS]
        p = OUT / f'card-{n}-square.html'; p.write_text(h, encoding='utf-8')
        jobs.append({'id': f'card-{n}-square.png', 'html': f'build/card-{n}-square.html', 'png': PUBLIC[f'card-{n}-square'], 'width': SQ, 'height': SQ, 'scale': 3})
    SHORT = False
    (OUT / 'jobs.json').write_text(json.dumps(jobs, indent=1))
    with open(OUT / 'card_numbers.tsv', 'w', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['card', 'part', 'printed', 'kind', 'ref', 'fmt', 'variant']); w.writerows(NUMS)
    with open(OUT / 'headlines.tsv', 'w', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['card', 'headline']); w.writerows(heads)
    print('\n'.join(f'{a}: {b}' for a, b in heads)); print(len(NUMS), 'numbers registered')
