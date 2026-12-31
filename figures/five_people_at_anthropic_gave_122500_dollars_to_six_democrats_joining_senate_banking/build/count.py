"""Check tables, page, card and all pixels. --papers FOLDER finds every quotation, --reports FOLDER counts every sum again out of the campaigns' own reports."""
import argparse
import collections
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "Five people at Anthropic gave $122,500 to six Democrats picked for Senate Banking in December 2026."
NEW = ['Chris Pappas', 'Peggy Flanagan', 'Abdul El-Sayed', 'Troy Jackson', 'James Talarico', 'Sherrod Brown']
# El-Sayed's three reports of Dec. 23, 2026 have the same lines for both companies as the versions before them.
SAME = {'2062202': '2058153', '2062215': '2058267', '2062217': '2059205'}
COLUMNS = (('Anthropic', draw_card.A, draw_card.AP), ('Nvidia', draw_card.N, draw_card.NP))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def lines(folder, report):
    f = folder/(report+'.fec')
    return (f if f.exists() else folder/(SAME.get(report, '')+'.fec')).read_bytes().split(b'\n')


def again(folder, M, O, reports):
    """Another way than the tables' program: per campaign and person, a refund counts only after that person's first counted gift."""
    net = {g: collections.defaultdict(collections.Counter) for g, _, _ in COLUMNS}
    dates = collections.defaultdict(list)
    everybody = collections.defaultdict(collections.Counter)
    lists = collections.defaultdict(set)
    for m in M+O:
        got = {g: collections.defaultdict(list) for g, _, _ in COLUMNS}
        back, all_back = [], []
        for r in reports:
            if r['campaign or fund of'] != m['senator']:
                continue
            for raw in lines(folder, r['report']):
                if raw[:4] not in (b'SA11', b'SA12', b'SB20'):
                    continue
                p = raw.decode('latin1').rstrip('\r').split('\x1c')
                if len(p) < 21:
                    continue
                who = p[7].upper().strip(), p[8].upper().strip()[:3]
                if raw.startswith(b'SB20A'):
                    back.append((who, p[19], float(p[20])))
                    all_back.append((*who, p[16][:5], float(p[20])))
                elif raw[:2] == b'SA' and p[5] == 'IND':
                    e = re.split(r'[^A-Z]+', p[23].upper())
                    if m['senator'] in NEW:
                        everybody[(*who, p[16][:5])][m['senator']] += float(p[20])
                        lists[(*who, p[16][:5])] |= set(e)
                    for g in got:
                        if g.upper() in e:
                            got[g][who].append((p[19], float(p[20])))
        for a, b, c, v in all_back:
            if (a, b, c) in everybody:
                everybody[a, b, c][m['senator']] -= v
        for g, dollars, people in COLUMNS:
            off = [(who, d, v) for who, d, v in back if who in got[g] and min(got[g][who])[0] <= d]
            s = sum(v for x in got[g].values() for _, v in x)-sum(v for _, _, v in off)
            need((f'{s:.2f}', str(len(got[g]))) == (m[dollars], m[people]), f'{m["senator"]}, {g}, in the reports: {s:.2f}')
            for who, x in got[g].items():
                net[g][who][m['senator']] = sum(v for _, v in x)-sum(v for w, _, v in off if w == who)
                if g == 'Anthropic':
                    dates[who] += [(m['senator'], d, v) for d, v in x]+[(m['senator'], d, -v) for w, d, v in off if w == who]
    print('The reports give the same 40 sums and numbers of people.')
    five = [w for w, x in net['Anthropic'].items() if sum(x[n] > 0 for n in NEW) >= 5]
    one = [w for w, x in net['Nvidia'].items() if sum(x[n] > 0 for n in NEW) >= 5]
    need(len(five) == 5 and len(one) == 1, 'five people, and one from Nvidia')
    need(sum(net['Anthropic'][w][n] for w in five for n in NEW) == 122500, 'the sum of the five')
    need(sum(net['Nvidia'][w][n] for w in one for n in NEW) == 22000, 'the one from Nvidia')
    for m in M+O:
        need(f"{sum(net['Anthropic'][w][m['senator']] for w in five):.2f}" == m[draw_card.FIVE], 'the five to '+m['senator'])
    raw = sorted(sorted((n, f'{d[:4]}-{d[4:6]}-{d[6:]}', f'{v:.2f}') for n, d, v in dates[w]) for w in five)
    t = collections.defaultdict(list)
    for x in draw_card.table('every_gift')+draw_card.table('the_five_to_other_new_democrats'):
        if x['person'] in list('ABCDE'):
            t[x['person']].append((x['to'], x['day'], x['dollars']))
    need(raw == sorted(sorted(v) for v in t.values()), 'the gifts of the five, one by one')
    alike = [k for k, v in everybody.items() if sum(z >= 3500 for z in v.values()) >= 5]
    k = draw_card.table('people_who_gave_3500_to_at_least_five')[0]
    need([str(len(alike)), str(sum('ANTHROPIC' in lists[w] for w in alike)), str(sum('NVIDIA' in lists[w] for w in alike))] == [k['people'], k['list Anthropic'], k['list Nvidia']], 'who gave like that')
    print('The five, each of their gifts and the count of all people are the same in the reports.')
    for j in draw_card.table('joint_funds'):
        s, who = 0, set()
        for r in reports:
            if r['campaign or fund of'] == j['fund']:
                for raw in lines(folder, r['report']):
                    if raw[:4] == b'SA11':
                        p = raw.decode('latin1').split('\x1c')
                        if p[5] == 'IND' and 'ANTHROPIC' in re.split(r'[^A-Z]+', p[23].upper()):
                            s += float(p[20])
                            who.add((p[7].upper().strip(), p[8].upper().strip()[:3]))
        need((f'{s:.2f}', str(len(who))) == (list(j.values())[2], j['people']), 'joint fund: '+j['fund'])
    print('So are the joint funds.')


def check(args):
    M, G, reports, others, words, funds, took, elsewhere, alike = [draw_card.table(n) for n in ('the_13_democrats', 'every_gift', 'the_reports', 'new_democrats_on_other_committees', 'the_words', 'joint_funds', 'what_two_campaigns_took_in', 'the_five_to_other_new_democrats', 'people_who_gave_3500_to_at_least_five')]
    need(len(M) == 13 and [m['senator'] for m in M if m['seat'] == 'joining'] == NEW, 'the six')
    for m in M:
        for g, dollars, people in COLUMNS:
            x = [r for r in G if r['to'] == m['senator'] and r['company listed'] == g]
            need((f"{sum(float(r['dollars']) for r in x):.2f}", str(len({r['person'] for r in x}))) == (m[dollars], m[people]), m['senator']+', '+g)
        need(m['reports to'] == max(r['to'] for r in reports if r['campaign or fund of'] == m['senator']), 'reports to')
    q = draw_card.numbers()
    need([round(v, 2) for v in q['Anthropic']] == [288300, 41] and [round(v, 2) for v in q['Nvidia']] == [213833.97, 106], 'the six, all people')
    need(q['five'] == 122500 and q['four days'] == (10, 35000, 4) and sum(float(g['dollars']) > 0 for g in q['dots']) == 36, 'the five and the four days')
    need(all(abs(float(g['dollars'])) == 3500 for g in q['dots']) and min(g['day'] for g in q['dots']) == '2026-04-30' and max(g['day'] for g in q['dots'] if float(g['dollars']) > 0) == '2026-10-09', 'the gifts and their days')
    for who in 'ABCDE':
        x = collections.Counter()
        for g in q['dots']:
            if g['person'] == who:
                x[g['to']] += float(g['dollars'])
        need(sum(v > 0 for v in x.values()) >= 5, who+' gave to at least five')
    for m in M:
        need(f"{sum(float(g['dollars']) for g in G if g['to'] == m['senator'] and g['person'] in list('ABCDE')):.2f}" == m[draw_card.FIVE], 'the five, '+m['senator'])
    for o in others:
        need(f"{sum(float(g['dollars']) for g in elsewhere if g['to'] == o['senator']):.2f}" == o[draw_card.FIVE], 'the five, '+o['senator'])
    need(sum(float(g['dollars']) for g in elsewhere) == 94500 and len(q['others']) == 6, 'the six others')
    f = [g for g in elsewhere if draw_card.FOUR[0] <= g['day'] <= draw_card.FOUR[1]]
    need(sum(float(g['dollars']) for g in f) == 21000 and {g['to'] for g in f} == {'Roy Cooper', 'Mary Peltola', 'Josh Turek'}, 'the four days, others')
    need(all(float(o[draw_card.N]) > 0 for o in others) and all(float(m[draw_card.A]) > 0 and float(m[draw_card.N]) > 0 for m in q['new']), 'all six have both')
    need([m['senator'] for m in q['new'] if float(m[draw_card.N]) > float(m[draw_card.A])] == ['Abdul El-Sayed', 'James Talarico', 'Sherrod Brown'], 'Nvidia more at three')
    need([list(a.values())[1:] for a in alike] == [['271', '5', '1', '2', '166'], ['302', '5', '1', '2', '153']], 'who gave like that')
    need(next(m for m in M if m['senator'] == 'Elizabeth Warren')[draw_card.A] == '0.00', 'Warren')
    need({m['senator'] for m in M if m['reports to'] == '2026-09-30'} == {'Chris Van Hollen', 'Catherine Cortez Masto', 'Elizabeth Warren', 'Ruben Gallego', 'Angela Alsobrooks'}, 'September 30')
    need(sorted((r['to'], r['company listed'], r['dollars']) for r in G if r['kind'] == 'sent back') == [('Chris Pappas', 'Anthropic', '-3500.00'), ('Mark Warner', 'Anthropic', '-3500.00'), ('Peggy Flanagan', 'Nvidia', '-3500.00')], 'refunds')
    for j in funds:
        v = list(j.values())
        share = sum(float(g['dollars']) for g in G if g['to'] == v[0] and g['company listed'] == 'Anthropic' and g['kind'] == 'share of a joint fund')
        need(float(v[4]) == share and float(v[2])-share == float(v[5]), 'joint fund: '+v[1])
    need([float(list(j.values())[5]) for j in funds[:2]] == [134300, 36000], 'the two joint funds')
    need(float(took[0]['contributions in this election, dollars']) == 164056939.95, 'what Talarico took in')
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# '+TITLE+'\n') and len(alt) <= 1000 and 'report' not in G[0], 'headline or ALT')
    for m in M:
        for dollars in (draw_card.A, draw_card.N, draw_card.FIVE):
            need(draw_card.usd(float(m[dollars])) in page and (m not in q['new'] or draw_card.usd(float(m[dollars])) in alt), 'a sum on the page: '+m['senator'])
    for s in ('$480,300', '$221,988', '$288,300', '$213,834', '$122,500', '$94,500', '$134,300', '$36,000', '$21,000'):
        need(s in page, s)
    # every dollar figure on the page has to come out of a table
    known = {draw_card.usd(float(v)) for n in ('the_13_democrats', 'new_democrats_on_other_committees', 'joint_funds', 'who_gave_to_how_many_of_the_six', 'what_two_campaigns_took_in') for r in draw_card.table(n) for c, v in r.items() if 'dollars' in c}
    known |= {'$122,500', '$94,500', '$288,300', '$213,834', '$480,300', '$221,988', '$35,000', '$21,000', '$3,500', '$2,500', draw_card.usd(sum(float(m[draw_card.FIVE]) for m in M))}
    known.add(draw_card.usd(sum(float(r['dollars']) for r in draw_card.table('the_ten_people_and_their_gifts'))))   # the newer card
    for n, body in (('README.md', page), ('LIMITS.md', limits), ('ALT.txt', alt)):
        for s in re.findall(r'\$\d[\d,]*\d', body):
            need(s in known, n+': a sum from no table: '+s)
    for g, _, _ in COLUMNS:
        x = collections.defaultdict(collections.Counter)
        for r in G:
            if r['company listed'] == g and r['to'] in NEW:
                x[r['person']][r['to']] += float(r['dollars'])
        for r in draw_card.table('who_gave_to_how_many_of_the_six'):
            if r['company listed'] == g:
                k = [v for v in x.values() if min(5, sum(z > 0 for z in v.values())) == int(r['number of the six'][0])]
                need((str(len(k)), f'{sum(sum(v.values()) for v in k):.2f}') == (r['people'], r['dollars']), 'to how many of the six: '+g)
    need('$134,300' in limits and '$36,000' in limits and '$94,500' in limits, 'LIMITS')
    for n in ('README.md', 'LIMITS.md', 'ALT.txt', 'sources.tsv', *('tables/'+p.name for p in (ROOT/'tables').iterdir())):
        need('docquery' not in (ROOT/n).read_text(encoding='utf-8'), 'a link to a raw report in '+n)
    for w in words:
        need(w['address'] in page, 'address: '+w['address'])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {}
        for w in words:
            f = w['saved file']
            if f not in text:
                text[f] = flat(re.sub(r'<[^>]+>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace')))
            need(flat(w['the words']) in text[f] and flat(w['the words'])+'zz' not in text[f], f+': '+w['the words'][:60])
        need(not any(flat(n) in text['committee_membership_page.html'] for n in ('Talarico', 'El-Sayed', 'Pappas', 'Flanagan', 'Troy Jackson', 'Sherrod Brown')), 'the six on the page of December 3')
        whole = flat(re.sub(r'<[^>]+>', ' ', (args.papers/'schumer_assignments_20261229.html').read_text(encoding='utf-8', errors='replace')))
        bank = flat(next(w['the words'] for w in words if w['the words'].startswith('Banking ')))
        need(all('senator'+flat(o['senator'].split()[-1])+'d' in whole and 'senator'+flat(o['senator'].split()[-1]) not in bank for o in others), 'the others go to other committees')
        need('republican' not in whole, 'only the Democrats')
        print(len(words), 'passages found in their papers.')
    if args.reports:
        again(args.reports, M, others, reports)
    for link in re.findall(r'\]\((?!<?https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Card, previews and manifest match.')
    import count_v2
    count_v2.check()
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    p.add_argument('--reports', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL: '+str(exc))
