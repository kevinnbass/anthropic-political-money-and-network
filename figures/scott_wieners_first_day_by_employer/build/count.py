"""python3 -IB build/count.py --check   adds up the tables and holds README.md and LIMITS.md against them.
python3 -IB build/count.py --fec     does the same and also loads the campaign's report from the Federal Election Commission and compares every gift of the day."""
import collections, csv, re, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); A = R + L; m = lambda v: '{:,.0f}'.format(v); D = lambda r: float(r['dollars'])
def on(t, w='README', x=None): ok(t in (R if x is None else x), 'not on the page as counted: ' + t[:110])
ok('PICTURE LINE' not in R and R.splitlines()[2].startswith('![') and R.splitlines()[2].endswith('](CARD.png)'), 'the picture line')
LAB, SAF = 'AI lab', 'AI safety world'
# the day
G = rd('tables/gifts_of_the_day.tsv'); who = lambda r: (r['last_name'].upper(), r['first_name'].upper().split(' ')[0]); ok(len(G) == len({r['transaction'] for r in G}) and {r['date'] for r in G} == {'2025-10-22'}, 'one row a gift, one day'); tot = sum(map(D, G)); ppl = len({who(r) for r in G})
B = collections.defaultdict(list)
for r in G: B[(r['employer'], r['counts_as'])].append(r)
ok(sum(len({who(r) for r in q}) for q in B.values()) == ppl, 'one employer a person'); ok({k[1] for k in B} == {LAB, SAF, 'other', 'no employer'}, 'the four kinds')
pp = lambda k: len({who(r) for r in B[k]}); dd = lambda k: sum(map(D, B[k])); E = rd('tables/by_employer.tsv'); ok(len(E) == len(B), 'every employer once')
for e in E:
    k = (e['employer'], e['counts_as']); ok((e['people'], e['gifts'], e['dollars'], e['percent_of_the_day'], e['employer_as_filed']) == (str(pp(k)), str(len(B[k])), '%.0f' % dd(k), '%.2f' % (100 * dd(k) / tot), '; '.join(sorted({r['employer_as_filed'].strip() for r in B[k]}))), 'the row of ' + e['employer'])
o = [(e['counts_as'] == 'no employer', -float(e['dollars']), -int(e['people']), e['employer'].upper()) for e in E]; ok(o == sorted(o), 'the order'); ok([e['employer'] for e in E][:7] == ['Open Philanthropy', 'Anthropic', 'OpenAI', 'METR', '80,000 Hours', 'Redwood Research', 'Google'], 'the first seven')
C = [k for k in ((e['employer'], e['counts_as']) for e in E) if k[1] in (LAB, SAF)]; cp, cs = sum(map(pp, C)), sum(map(dd, C)); lp, ls = sum(pp(k) for k in C if k[1] == LAB), sum(dd(k) for k in C if k[1] == LAB)
ok(R.splitlines()[0] == "# Almost half of the money on Scott Wiener's first day running for Congress came from {} people at AI labs and in the AI safety world".format(cp) and 0.45 < cs / tot < 0.5, 'the title')
on('lists {} gifts of that day, from {} people, ${}. {} of these people name an AI lab or an organization of the AI safety world as their employer. They gave ${}, {:.1f} percent.'.format(len(G), ppl, m(tot), cp, m(cs), 100 * cs / tot)); on('| **All {}** | | **{}** | **{}** | |'.format(len(C), cp, m(cs))); on('the {} employers that are counted'.format(len(C)))
# the grants
F = rd('tables/open_philanthropy_grants_by_that_day.tsv'); ok(len({f['record'] for f in F}) == len(F) and all('2012' <= f['award_date'][:4] and f['award_date'] <= '2025-10-22' for f in F), 'grants up to that day'); W = {w['employer']: w for w in rd('tables/employers_counted.tsv')}; ok(set(W) == {k[0] for k in C}, 'the employers in their own words'); S = collections.defaultdict(list)
for f in F: S[f['employer']].append(int(f['dollars']))
sec = R[R.index('## The day by employer'):R.index('## The rest of the day')]; ok(len(re.findall(r'(?m)^\| [^-*E]|^\| E[pn]', sec)) == len(C), 'one line each')
for k in C:
    g = 'the charity itself' if k[0] == 'Open Philanthropy' else 'none on the list' if k[0] not in S else '{} grant{}, ${}'.format(len(S[k[0]]), '' if len(S[k[0]]) == 1 else 's', m(sum(S[k[0]]))); on('| {} | {} | {} | {} | {} |'.format(k[0], k[1], pp(k), m(dd(k)), g), x=sec)
    w = W[k[0]]; ok(w['counts_as'] == k[1] and w['own_words'] and w['address'].startswith('https://') and (k[0] == 'Open Philanthropy' or (w['grants_from_open_philanthropy_by_oct_22_2025'], w['dollars_of_these_grants']) == (str(len(S[k[0]])) if k[0] in S else '0', str(sum(S[k[0]])) if k[0] in S else '0')), 'the words or grants of ' + k[0])
oth = [k for k in C if k[1] == SAF and k[0] != 'Open Philanthropy']; paid = [k for k in oth if k[0] in S]; op = ('Open Philanthropy', SAF); z = dd(op) + sum(map(dd, paid))
on('it had awarded money to {} of the other {} organizations of the AI safety world in this table before that day. Its own {} people and the {} people at those {} gave ${}, {:.1f} percent of the day.'.format(len(paid), len(oth), pp(op), sum(map(pp, paid)), len(paid), m(z), 100 * z / tot))
# the rest
O = [k for k in B if k[1] == 'other']; s7 = [k for k in O if dd(k) == 7000]; sm = [k for k in O if dd(k) < 7000]; ok(sorted(k[0] for k in O if dd(k) > 7000) == ['Abundance Network', 'Google', 'Jane Street'], 'the larger ones'); no = ('none named', 'no employer'); goo, dm = ('Google', 'other'), ('Google DeepMind', LAB)
for a, q in (('None named: not employed or retired', [no]), ('Google, without DeepMind', [goo]), ('Jane Street', [('Jane Street', 'other')]), ('Abundance Network', [('Abundance Network', 'other')]), ('{} employers or own businesses with one giver and $7,000 each'.format(len(s7)), s7), ('{} employers or own businesses with less'.format(len(sm)), sm)): on('| {} | {} | {} |'.format(a, sum(map(pp, q)), m(sum(map(dd, q)))))
ok(all(pp(k) == 1 for k in s7), 'one giver each'); on('| **All of these** | **{}** | **{}** |'.format(ppl - cp, m(tot - cs))); on('**More than half came from others:** {} people, ${}.'.format(ppl - cp, m(tot - cs))); on('the first employer that is not counted is Google, in seventh place.'); on('compares all {} gifts.'.format(len(G))); on('and {} gifts are dated on this day'.format(len(G)))
cal = [r for r in G if r['last_name'] == 'Calvin']; ok(len(cal) == 1 and cal[0]['employer'] == 'Encode AI' and cal[0]['job_as_filed'] == 'General Counsel', 'Calvin'); on('the report has a gift of ${} from Calvin on the first day.'.format(m(D(cal[0]))))
# LIMITS
w3 = [k for k in C if k[0] in ('Centre for Effective Altruism', 'SecureBio', 'Manifund')]; a, b = cp - sum(map(pp, w3)), cs - sum(map(dd, w3)); on('{} of them are wider than AI: the Centre for Effective Altruism, SecureBio and Manifund. Without these {} it is {} people and ${}, {:.1f} percent.'.format(len(w3), len(w3), a, m(b), 100 * b / tot), x=L)
on('{} of the {} people name an AI lab, ${}. The other {} name an organization of the AI safety world, ${}.'.format(lp, cp, m(ls), cp - lp, m(cs - ls)), x=L); on('Its {} people gave ${} and are counted as an AI lab, because they name DeepMind. The {} people who name only Google are not counted. Together all {} gave ${}, and with them as one employer Google would be fourth and not seventh.'.format(pp(dm), m(dd(dm)), pp(goo), pp(dm) + pp(goo), m(dd(dm) + dd(goo))), x=L)
ok(sorted((dd(k) for k in B if k != no and k not in (goo, dm)), reverse=True)[2] > dd(dm) + dd(goo) > sorted((dd(k) for k in B if k != no and k not in (goo, dm)), reverse=True)[3], 'fourth')
kr = [r for r in G if r['last_name'] == 'Krieger']; ok(len({who(r) for r in kr}) == 2 and all(r['counts_as'] == 'no employer' for r in kr), 'the Kriegers'); on('Michel and Kaitlyn Krieger, ${}, are listed as not employed.'.format(m(sum(map(D, kr)))), x=L); on('Of $730,000 the ${} are {:.1f} percent.'.format(m(cs), 100 * cs / 730000), x=L)
# people at Anthropic
N = rd('tables/gifts_from_people_at_anthropic.tsv'); ns = sum(map(D, N)); T = rd('tables/most_from_people_at_anthropic.tsv'); n22 = [r for r in N if r['date'] == '2025-10-22']; ant = ('Anthropic', LAB); n21 = [r for r in N if r['date'] == '2025-10-21']
np = int(re.search(r'gifts from (\d+) people\. No campaign', R)[1]); ok(np <= len({re.sub(r'[^A-Z,]', '', r['name'].upper()) for r in N}) <= np + 3, 'the number of people'); on("have given Wiener's campaign ${}, in {} gifts from {} people.".format(m(ns), len(N), np)); on('[the {} gifts](tables/gifts_from_people_at_anthropic.tsv)'.format(len(N)))
on('On October 22 the report has {} people and ${} with Anthropic as the employer. The table of all gifts has {} gifts and ${} for that day, because it counts Michel Krieger.'.format(pp(ant), m(dd(ant)), len(n22), m(sum(map(D, n22)))), x=L); ok(sum(map(D, n22)) - dd(ant) == sum(D(r) for r in kr if r['first_name'] == 'Michel'), 'the difference is Michel Krieger'); on('Two gifts of October 21 from one person at Anthropic, ${} together'.format(m(sum(map(D, n21)))), x=L); ok(len(n21) == 2 and len({r['name'] for r in n21}) == 1, 'October 21')
J = collections.defaultdict(float)
for r in rd('tables/gifts_to_joint_funds.tsv'): J[r['for']] += D(r)
f = lambda t, k: float(t[k]); ok(len(T) == 5 and T[0]['name'] == 'Scott Wiener' and f(T[0], 'to_the_campaign') == ns and all(f(T[0], 'together') > f(t, 'together') for t in T[1:]), 'who is first')
for t in T: a, b, c, d = (f(t, k) for k in ('to_the_campaign', 'to_joint_funds_whole', 'the_most_the_law_lets_joint_funds_pass_on', 'together')); ok(a + c == d and c <= b and b == round(J.get(t['name'], 0), 2), 'the row of ' + t['name']); on('| {}, {} | {} | {} | {} | {} |'.format(t['name'], t['seat'], m(a), m(b), m(c), m(d)))
af = [r for r in N if r['date'] > '2026-11-03']; on('$7,000 each are gifts of one person on November 13, 2026, for the elections of 2028.', x=L); ok(sum(map(D, af)) == 7000 and {r['date'] for r in af} == {'2026-11-13'}, 'after the election'); on('Rutinel it is close at that limit'); on('among them is one person at Anthropic, with $3,500.'); on('$3,500 for each election'); on('$7,000 for the primary and the general election of 2026'); on('$234,500', x=L)
# the words
Q = rd('tables/quotations.tsv'); K = {x['id']: x for x in Q}; ok(len(Q) == 16, 'sixteen passages'); rest = re.sub(r'!\[[^\]]*\]', '', A); on('> {} {} {}'.format(K['Q02']['words'], K['Q03']['words'], K['Q04']['words']))
for x in sorted(Q, key=lambda x: -len(x['words'])):
    if x['id'] in ('Q02', 'Q03', 'Q04', 'Q15'): continue
    ok('"' + x['words'] + '"' in A, x['id'] + ' is not on the page'); rest = rest.replace('"' + x['words'] + '"', '')
for t in re.findall(r'"([^"]+)"', rest): ok(t in (LAB, SAF), 'words that the table has not: ' + t[:60])
Z = {z['source_id']: z for z in rd('sources.tsv')}
for x in Q: ok(x['address'] == Z[x['source']]['address'] and '](' + x['address'] + ')' in R, 'the address of ' + x['id'])
for d, t in (('February 8, 2024', 'Wiener introduces SB 1047'), ('September 29, 2024', 'Governor Newsom vetoes SB 1047'), ('September 29, 2025', "Governor Newsom signs SB 53, Wiener's second AI safety bill"), ('October 21, 2025', 'Lawfare publishes the podcast'), ('October 22, 2025', 'Wiener announces the run for Congress'), ('November 3, 2026', 'Wiener is elected')): on('| {} | {} ('.format(d, t))
for t in ('**It is their own money, and it is legal.** No employer gave anything.', 'On October 22, 2025 Scott Wiener,', 'since November 18, 2025.', 'on October 21, 2025, one day before the announcement', 'Wiener does not name anybody from these dinners, and the list of gifts does not say who was there.', 'Wiener in May 2024:', 'The first bill is of February 2024. The gifts are of October 2025, 20 months later.', 'In 2024: "SB 1047 is', 'In 2025: "SB 53 is', 'In the release of 2024', 'In October 2025 Calvin was', 'received through December 9, 2026', 'more than $730,000', 'needs Python 3 and nothing else', 'addresses and SHA-256.', 'The first day sorted by employer was not found anywhere.', 'python3 -IB build/count.py --check\npython3 -IB build/count.py --fec', 'Mission Local writes that SB 1047 was'): on(t)
for t in ('A date beside a date shows no cause.', 'Nothing here says that a person on this list was there.', 'No company and no charity gave this money.', 'version of November 2, 2026', 'read on December 23, 2026', 'METR is not on it. Until December 2023', 'October 21 is the day on which it was published.', 'more than $730,000', 'July to September and for October 15 to November 23, 2026'): on(t, x=L)
for x in re.findall(r'\]\((?!http)([^)#]+)\)', A): ok(x == 'CARD.png' or (P / x).exists(), 'link ' + x)
if '--fec' in sys.argv:
    import urllib.request
    q = urllib.request.Request(Z['S1']['address'], headers={'User-Agent': 'Mozilla/5.0 count'}); X = [l.rstrip('\r').split('\x1c') for l in urllib.request.urlopen(q, timeout=120).read().decode('latin1').split('\n')]
    day = [r for r in X if r[0] == 'SA11AI' and r[19] == '20251022' and not any(len(r) > i and r[i].strip().upper() == 'X' for i in (38, 42))]; key = lambda t: (t[0], t[1], t[2], float(t[3]), t[4], t[5])
    ok(sorted(key((r[2], r[7], r[8], r[20], r[23], r[24])) for r in day) == sorted(key((r['transaction'], r['last_name'], r['first_name'], r['dollars'], r['employer_as_filed'], r['job_as_filed'])) for r in G), 'the report at the commission has other gifts'); print('the report at the Federal Election Commission has the same', len(day), 'gifts')
print('{} gifts, {} people, ${}; counted {} people, ${}, {:.1f} percent; {} employers, {} grants, {} passages'.format(len(G), ppl, m(tot), cp, m(cs), 100 * cs / tot, len(C), len(F), len(Q))); print('count: PASS')
