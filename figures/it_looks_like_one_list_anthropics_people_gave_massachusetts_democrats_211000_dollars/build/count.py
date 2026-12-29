"""Check the list, the split, every table, the page and all image pixels."""
import argparse
import hashlib
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import ROOT, T, rows, table, digest, require
from recount import everybody, recount

FUNDS = ('Committee for a Democratic Senate Pol Action Comm.', 'House Victory Fund Political Action Committee')
PARTY = 'Democratic State Committee'


def equal(a, b, what):
    require(a == b, what + ' differs: ' + str(a)[:80] + ' / ' + str(b)[:80])


def check(args):
    g, a, b, s, x, m, k, e = [table(n) for n in ('every_gift_since_july_31', 'the_list', 'who_got_it', 'the_negotiators', 'the_sixteen_and_everybody_else',
                                                'the_legal_maximum', 'leaders_and_chairs', 'before_july_31')]
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    names = list(a[0])[1:20]
    sixteen, lawmakers = names[:16], [n for n in names[:16] if n not in FUNDS]
    equal((len(g), len({r['giver'] for r in g}), len({r['receiver'] for r in g}), sum(D(r['dollars']) for r in g)), (219, 18, 21, D('211357.14')), 'the count')
    require(all('2026-07-31' <= r['day_of_deposit'] <= '2026-12-28' for r in g), 'days')
    why = Counter(r['why_it_counts'] for r in g)
    equal((sorted(why.values()), sum(D(r['dollars']) for r in g if r['why_it_counts'].startswith('same name'))), ([2, 8, 209], D('6598.22')), 'why it counts')
    require({r['receiver'] for r in g if r['why_it_counts'].startswith('same name')} == {"James O'Day"}, 'inferred gifts only at one campaign')
    # the legal maximum
    limit = {r['receiver']: D(r['most_that_one_person_may_give_in_a_year']) for r in m}
    equal(limit, {n: D(5000) if n == PARTY else D(500) if n in FUNDS else D(1000) for n in names}, 'maximum')
    equal([sum(limit[n] for n in names[p:q]) for p, q in ((0, 6), (6, 11), (11, 16), (16, 19), (0, 19))], [5000, 5000, 5000, 7000, 22000], 'maximum of the blocks')
    # the list, built again from the gifts
    per = defaultdict(list)
    for r in g:
        per[r['giver']].append(r)
    equal({r['giver'] for r in a}, {c for c in per if any(r['receiver'] in names for r in per[c])}, 'people on the list')
    kinds = Counter()
    left = []
    for r in a:
        first, rest = {}, []
        for q in sorted(per[r['giver']], key=lambda q: q['day_of_deposit']):
            if q['receiver'] in names and q['receiver'] not in first:
                first[q['receiver']] = D(q['dollars'])
            else:
                rest.append(q)
        left += rest
        for n in names:
            equal(D(r[n]), first.get(n, D(0)), 'cell')
        equal((int(r['names']), D(r['dollars_to_these'])), (len(first), sum(first.values())), 'row')
        blocks = tuple(any(n in first for n in names[p:q]) for p, q in ((0, 6), (6, 11), (11, 16), (16, 19)))
        gaps = [n for p, q in ((0, 6), (6, 11), (11, 16), (16, 19)) if any(n in first for n in names[p:q]) for n in names[p:q] if n not in first]
        kinds[blocks, int(r['names']), str(sum(first.values())), len(gaps), all(v == limit[n] for n, v in first.items())] += 1
    equal(kinds, Counter({((True,)*4, 19, '22000.00', 0, True): 5, ((True, True, True, False), 16, '10000.00', 0, False): 2,
                          ((True, True, True, False), 16, '5000.00', 0, False): 1, ((True, True, True, False), 15, '9357.14', 1, False): 1,
                          ((True, True, False, False), 11, '10000.00', 0, True): 2, ((True, False, False, True), 9, '12000.00', 0, True): 1,
                          ((True, False, False, False), 6, '5000.00', 0, True): 3, ((False, False, False, True), 3, '7000.00', 0, True): 2}), 'whole blocks')
    left += [q for c in per if c not in {r['giver'] for r in a} for q in per[c]]
    equal(Counter((q['receiver'], q['dollars']) for q in left), Counter({('Carole Fiola', '1000.00'): 4, ('Burhan Azeem', '1000.00'): 1, ('Karen Spilka', '1000.00'): 1}), 'outside the list')
    # the split, done again
    equal(D(5000)/16, D('312.5'), 'split of 5,000')
    low, extra = divmod((10000-2*500)*100, 14)
    parts = Counter({f'{(low+1)/100:.2f}': extra, f'{low/100:.2f}': 14-extra, '500.00': 2})
    equal(parts, Counter({'642.86': 10, '642.85': 4, '500.00': 2}), 'split of 10,000')
    equal(sum(Counter(r[n] for n in sixteen) == parts for r in a), 2, 'two people with that split')
    less = [tuple(n for n in sixteen if r[n] == '642.85') for r in a if '642.85' in r.values()]
    equal((len(less), set(less)), (3, {('Michael Rush', 'William N. Brownsberger', 'Mark James Cusack', 'Nicholas P. Collins')}), 'the same four names with a cent less')
    equal(sum(all(r[n] == '312.50' for n in sixteen) for r in a), 1, 'one person with the other')
    # receivers, negotiators, reach, posts
    for r in b:
        v = [q for q in g if q['receiver'] == r['receiver']]
        equal((len(v), len({q['giver'] for q in v}), sum(D(q['dollars']) for q in v), min(q['day_of_deposit'] for q in v), max(q['day_of_deposit'] for q in v)),
              (int(r['gifts']), int(r['givers']), D(r['dollars']), r['first_day'], r['last_day']), r['receiver'])
    equal({r['receiver'] for r in b}, {q['receiver'] for q in g}, 'receivers')
    company = [c for c in s[0] if c.startswith('people_at_')]
    for r in s:
        equal(D(r[company[0]]), sum((D(q['dollars']) for q in g if q['receiver'] == r['negotiator']), D(0)), r['negotiator'])
        require(all(D(r[c]) == 0 for c in company[1:]) and len(company) == 6, 'five other companies')
    equal(sum(D(r[company[0]]) for r in s), D('39723.24'), 'the six')
    require(not {r['receiver'] for r in e} & {r['negotiator'] for r in s} and max(r['day'] for r in e) < '2026-07-31', 'before July 31')
    own = Counter(sum(D(r[n]) > 0 for n in sixteen) for r in a)
    col = list(x[0])
    for r in x:
        equal(int(r[col[1]]), own[int(r[col[0]])], 'reach')
    equal((sum(int(r[col[2]]) for r in x), max(int(r[col[0]]) for r in x if int(r[col[2]]))), (2294, 5), 'everybody else')
    equal([(int(r[col[0]]), int(r[col[3]])) for r in x if int(r[col[3]])][:2], [(12, 1), (11, 7)], 'earlier in the year')
    equal((len(k), Counter((r['party'], r['on_the_list']) for r in k)), (96, Counter({('Democrat', 'yes'): 14, ('Democrat', 'no'): 72, ('Republican', 'no'): 10})), 'posts')
    equal([r['lawmaker'] for r in k if r['on_the_list'] == 'no' and r['money_from_people_at_anthropic_since_july_31'] == 'yes'], ['Carole Fiola'], 'one other')
    require(all(r['in_the_leadership'] == 'yes' or r['chair_of_a_committee'] == 'yes' for r in k), 'a post')
    last = lambda n: re.sub('[^a-z]', '', n.split()[-1].lower())
    equal({last(n) for n in lawmakers}, {last(r['lawmaker']) for r in k if r['on_the_list'] == 'yes'}, 'the 14')
    v = [q for q in g if q['day_of_deposit'] == '2026-08-12']
    equal((len(v), len({q['giver'] for q in v}), sum(D(q['dollars']) for q in v)), (93, 10, D('73357.10')), 'August 12')
    print('219 gifts, 18 people, 21 receivers, $211,357.14. 17 people in whole blocks of one list, one gift missing.')
    # the day, everybody else's gifts, the workplaces
    q, p = table('every_deposit_day'), table('workplaces_that_gave_like_this')
    ours = Counter()
    for r in g:
        if r['receiver'] in names:
            ours[r['receiver'], r['day_of_deposit']] += D(r['dollars'])
    equal({(r['receiver'], r['day_of_deposit']): D(r['dollars_from_people_at_anthropic']) for r in q if int(r['gifts_from_people_at_anthropic'])}, dict(ours), 'days of deposit')
    equal([(int(r['gifts_from_people_at_anthropic']), int(r['all_gifts_from_individuals'])) for n in names[:6] for r in q if (r['receiver'], r['day_of_deposit']) == (n, '2026-08-12')].count((10, 10)), 5, 'ten of ten')
    equal([(r['workplace_as_printed'], r['people'], r['same_names']) for r in p if r['days'] == '1'][1:], [('Smith, Costello & Crawford', '3', '3'), ('Kearney, Donovan & McGee, P.C.', '3', '3'), ('Bulfinch Strategies Group', '3', '3')], 'workplaces, one day')
    equal([(r['people'], r['same_names']) for r in p if r['days'] == '14' and r['workplace_as_printed'] == 'Anthropic'], [('6', '13')], 'Anthropic within 14 days')
    equal(max(int(r['same_names']) for r in p if r['days'] == '14' and r['workplace_as_printed'] != 'Anthropic'), 7, 'the others within 14 days')
    before = [r for r in q if r['day_of_deposit'] <= '2026-07-30']
    require(before and all(int(r['gifts_from_people_at_anthropic']) == 0 for r in before), 'nothing in July')
    listed = [r for r in g if r['receiver'] in names]
    four = ('Michael Rush', 'William N. Brownsberger', 'John Lawn', 'Nicholas P. Collins')
    equal((sum(D(r['dollars']) for r in listed), sum(D(r['dollars']) for r in listed if r['receiver'] in four), sum(D(r['dollars']) for r in listed if r['day_of_deposit'] > '2026-09-01')), (D('206357.14'), D('32964.23'), D('64928.58')), 'the primary')
    equal([sum(int(r['gifts_from_people_at_anthropic']) for r in q if r['day_of_deposit'] == d) for d in ('2026-08-07', '2026-08-10', '2026-08-12')], [3, 12, 93], 'first days')
    equal(sum(all(D(r[n]) > 0 for n in names[u:w]) or not any(D(r[n]) > 0 for n in names[u:w]) for r in a for u, w in ((0, 6), (6, 11), (11, 16), (16, 19))), 67, '67 of 68')
    equal((sum(any(D(r[n]) > 0 for n in names[:16]) for r in a), sum(all(D(r[n]) > 0 for n in names[u:w]) or not any(D(r[n]) > 0 for n in names[u:w]) for r in a if any(D(r[n]) > 0 for n in names[:16]) for u, w in ((0, 6), (6, 11), (11, 16)))), (15, 44), '44 of 45')
    # the letters, the newcomers, who handled the rules
    lt, hand, steps = table('the_letters'), table('who_handled_the_ai_rules'), table('the_ai_rules_step_by_step')
    equal([r['letter'] for r in lt], list('ABCDEFGHIJKLMNOPQR'), 'letters')
    for r in lt:
        v = [q for q in g if q['giver'] == r['giver'] and q['receiver'] in names]
        equal((len(v), len({q['receiver'] for q in v}), sum((D(q['dollars']) for q in v), D(0)), min((q['day_of_deposit'] for q in v), default='none')),
              (int(r['gifts_to_them']), int(r['names_on_the_list']), D(r['dollars_to_them']), r['first_deposit_for_a_name_on_the_list']), 'letter ' + r['letter'])
    new = [r for r in lt if r['new_in_september'] == 'yes']
    equal(([r['letter'] for r in new], sum(int(r['gifts_to_them']) for r in new), sum(D(r['dollars_to_them']) for r in new), sorted(int(r['names_on_the_list']) for r in new)), (list('MNOPQ'), 55, D(49000), [3, 6, 11, 16, 19]), 'five new people')
    require(all('2026-09-02' <= r['first_deposit_for_a_name_on_the_list'] <= '2026-09-16' for r in new), 'their first days')
    m1 = [q for q in g if q['giver'] == lt[12]['giver'] and q['day_of_deposit'] == '2026-09-02']
    equal((len(m1), {q['dollars'] for q in m1}, min(q['day_of_deposit'] for q in g if 'Rodrigues' in q['receiver'])), (11, {'312.50'}, '2026-09-14'), 'M on September 2, and no gift to Rodrigues yet')
    for r in hand:
        v = [q for q in g if q['receiver'] == r['lawmaker']]
        equal((len(v), sum((D(q['dollars']) for q in v), D(0))), (int(r['gifts_from_people_at_anthropic']), D(r['dollars'])), r['lawmaker'])
    sheet = {(r['giver'], n): D(r[n]) for r in a for n in names if D(r[n])}
    drawn = {(q['giver'], q['receiver']): D(q['dollars']) for q in g if q['receiver'] in names and q['day_of_deposit'] <= '2026-11-14'}
    equal((len(sheet), sum(sheet.values()), drawn), (213, D('205357.14'), sheet), 'every cell of the order sheet')
    equal(len([q for q in g if q['receiver'] != 'Burhan Azeem']), 218, 'every dot of card 2')
    dem = [r for r in hand if r['party'] == 'Democrat']
    paid = {r['lawmaker'] for r in dem if D(r['dollars'])}
    equal((len(dem), len(paid), sum(D(r['dollars']) for r in dem), len(hand)), (20, 12, D('116651.79'), 24), 'who handled the rules')
    equal({last(n) for n in lawmakers + ['Carole Fiola']} - {last(n) for n in paid}, {'brownsberger', 'lawn', 'oday'}, 'the three others')
    for r in rows(ROOT/'sources.tsv'):
        if r['file'].endswith('.tsv'):
            equal(digest(T/r['file']), r['sha256'], r['file'])
        elif args.papers and r['file'] and not r['file'].endswith('.zip'):
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
        elif args.archive and r['file'].endswith('.zip'):
            equal(digest(args.archive), r['sha256'], r['file'])
    equal({r['file'] for r in rows(ROOT/'sources.tsv') if r['file'].endswith('.tsv')}, {p.name for p in T.glob('*.tsv')}, 'table list')
    if args.papers:
        read = lambda n: ' '.join(re.sub('<[^>]*>', ' ', (args.papers/n).read_text(encoding='utf-8', errors='replace')).split())
        for n, words in {'mgl55_10A.html': ['any person charged with the responsibility of delivering individual contributions from a group of officers or employees'], 'mgl55_7A.html': ['shall not exceed the sum of $1,000 in a calendar year', 'the sum of five thousand dollars', 'the sum of five hundred dollars'],
                         'fec_ao.html': ['divided equally among all of the committees listed on the form'], 'ocpf_970cmr1.txt': ['deemed to take place on the day the funds are received', 'are not subject to the provisions of M.G.L. c. 55, § 10A unless the', 'within ten days thereafter, the original report shall be filed'],
                         'h5576_history.html': ['148 YEAS to 2 NAYS', 'House NON-concurred in the Senate amendment'],
                         'globe_20260828.html': ['for his seat in Tuesday’s primary election', 'facing a challenge from the Boston Mayor', 'including Brownsberger and Rush', 'the same amounts on the same days to the same candidates', 'are personal and not company-directed'],
                         'senate_journal_july_23.txt': ['Messrs. Rush, Moore, Lewis, Mark, Montigny and Collins and Ms. Edwards moved 471']}.items():
            for w in words:
                require(w in read(n), n + ': ' + w)
        house, senate = [' '.join((args.papers/n).read_text(encoding='utf-8', errors='replace').lower().split()) for n in ('h5576_text.txt', 's3228_text.txt')]
        require(all(house.count(w) == 0 and senate.count(w) > 30 for w in ('frontier', 'catastrophic')), "no safety rules in the House's bill, a chapter in the Senate's")
        flat = lambda n: ' '.join((args.papers/n).read_text(encoding='utf-8', errors='replace').split())
        for n, f, words in (('S.2630', 's2630_text.txt', ['Michael O. Moore']), ('H.5527', 'h5527_text.txt', ['CAROLE A. FIOLA', 'a large frontier developer shall annually retain a third party to', 'less frequently than once every one-hundred-eighty (180) days']),
                            ('H.5562', 'h5562_text.txt', ['AARON MICHLEWITZ', 'substituting therefor the accompanying bill']), ('H.5576', 'h5576_text.txt', []),
                            ('S.3178', 's3178_text.txt', ['Michael J. Rodrigues', 'There shall be a special commission to review and assess emerging']), ('S.3224', 'rush_amendment_471_s3224.txt', []), ('S.3228', 's3228_text.txt', [])):
            text = flat(f)
            for r in steps:
                if r['bill'] == n and r['the_word_frontier'] and not r['signed_or_recorded'].startswith('amendments 166'):
                    equal((text.lower().count('frontier'), text.lower().count('catastrophic')), (int(r['the_word_frontier']), int(r['the_word_catastrophic'])), n)
            for w in words:
                require(w in text, n + ': ' + w)
        for n, w in (('52', 'Messrs. Keenan and Montigny move'), ('53', 'Messrs. Keenan, Eldridge and Montigny move'), ('353', "Messrs. Tarr and O'Connor move")):
            require(w in read(f'senate_amendment_{n}_s3178.html'), 'amendment ' + n)
        one = read('house_amendment_166_h5562.html')
        require('Mr. Cusack of Braintree moves to amend' in one and 'Representative: Francisco E. Paulino' in one and one.lower().count('frontier') == 197 and 'annually retain a third party' in one, 'amendment 166')
        require('166' in read('house_amendment_D_h5562.html') and 'frontier' not in read('house_amendment_D_h5562.html').lower(), 'consolidated amendment D')
        require('7/2/2026' in read('h5527_history.html') and 'referred to the committee on Bonding, Capital Expenditures and State Assets' in read('h5527_history.html'), 'the history of H.5527')
        require('Rodrigues' not in read('globe_20260828.html'), 'the Globe without Rodrigues')
        people = {}
        for n in ('maHouse.html', 'maSenate.html'):
            for tr in re.findall(r'<tr\b.*?</tr>', (args.papers/n).read_text(encoding='utf-8', errors='replace'), re.S):
                i = re.search(r'/Legislators/Profile/(\w+)', tr)
                if i:
                    people[i[1].upper()] = 'Democrat' in re.sub('<[^>]+>', ' ', tr)
        ring = {x.upper() for n in ('J33', 'J12', 'J32', 'H34', 'S30') for x in re.findall(r'/Legislators/Profile/(\w+)', (args.papers/f'committee_{n}.html').read_text(encoding='utf-8', errors='replace'))}
        equal((sum(people.values()), sum(people.values())-len(dem), len({x for x in ring if people.get(x)})), (166, 146, 68), 'Democrats in the legislature')
        print('Papers match.')
    if args.archive:
        recount(args.archive, g, set(sixteen), x, require)
        everybody(args.archive, g, names, q, p, require)
        print("The state's file gives the same people, gifts, days of deposit and everybody else.")
    import draw_boxes
    import draw_card
    import draw_list
    equal(page.splitlines()[0], '# ' + ' '.join(draw_card.title), 'headline')
    require('It looks coordinated' in page and 'No record found says who made a list' in page, 'the conclusion and its limit')
    require(len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1800 and limits.startswith('# What this page does not show\n'), 'ALT or limits')
    require('leading part in the rules | 20 | **12** |' in page and '| 146 | 3 |' in page and '55 gifts, $49,000' in page, 'the two shares and the newcomers on the page')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page + limits):
        require((ROOT/link).is_file(), 'local link ' + link)
    for name, im in {**draw_card.render(), **draw_boxes.render(), **draw_list.render()}.items():
        with Image.open(ROOT/name) as saved:
            require(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: ' + name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        equal(hashlib.sha256((ROOT/n).read_bytes()).hexdigest(), h, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    p.add_argument('--archive', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, ArithmeticError) as exc:
        sys.exit('count: FAIL — ' + str(exc))
