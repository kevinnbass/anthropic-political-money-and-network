"""Check every table, the page and all pixels. --papers finds each quotation in its paper; --state FOLDER counts again out of the state's two files."""
import argparse
import csv
import datetime as dt
import hashlib
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
table = draw_card.table
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
flat = lambda s: re.sub(r'\s+', ' ', s.replace('’', "'").replace('“', '"').replace('”', '"')).strip()
QUOTES = {'gazette_elect.txt': ['I want to crack down on Big Tech on abuses like the social media concerns I have or AI concerns like surveillance pricing', "We're going to be much more aggressive and hold them accountable."],
          'interim_cover_letter.txt': ['while the interim draft rules reflect significant, substantive changes from the initial set of draft rules, the interim rules are not final', 'After careful review and consideration of all stakeholder input received through September 4, 2026', 'the DOL will consider all input received throughout the rulemaking period'],
          'ksut.txt': ["Weiser is heavily favored to win the governor's office this fall"],
          'limit_decision.txt': ['governor from accepting more than $1,450 total from any single donor for the primary and general election'],
          'notice.txt': ['during the comment period between August 11, 2026, and October 26, 2026', 'to clarify the obligations of operators of Conversational Artificial Intelligence Services'],
          'co_sb26-189_act.txt': ['EMPLOYMENT OR AN EMPLOYMENT OPPORTUNITY', 'A FINANCIAL OR LENDING SERVICE', 'THE LEASE OR PURCHASE OF RESIDENTIAL REAL ESTATE', 'ENFORCEABLE EXCLUSIVELY BY THE ATTORNEY'],
          'final_cover.txt': ['more than 300 written stakeholder comments'],
          'ma_s2630.txt': ['The committee on Advanced Information Technology, the Internet and Cybersecurity to whom was referred', 'of Barry R. Finegold for legislation to promote economic development with emerging artificial intelligence models and safety'],
          'ma_committee_J33.txt': ['Michael O. Moore Chair', 'Tricia Farley-Bouvier Chair'],
          'capitol_news_illinois.txt': ['Jennifer Gong-Gershowitz, D-Glenview, the leader of the House Democrats\' AI working group'],
          'elected.txt': ['Tuesday, Nov. 3, 2026']}
SPELL = {'Xcel Energy': 'XCEL', 'Wachtell Lipton': 'WACHTELL', 'Pinnacol Assurance': 'PINNACOL', 'University of Colorado': r"UNIV[^\"]* COLO|U\.? (?:OF )?COLORADO|CU\b|UC ANSCHUTZ|ANSCHUTZ\"|VA AND CU\b|COLORADO SCHOOL OF PUBLIC HEALTH CU", 'State of Colorado': r'(?:[^\"]*)STATE OF (?:COLORADO|CO)\"', 'OpenAI': 'OPEN ?AI', 'Andreessen Horowitz': 'ANDREE?SS?EN|A16Z'}


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:90]} / {str(b)[:90]}')


def again(folder):
    """a second way: raw lines, no csv reader; no name leaves this program"""
    v = []
    for y in ('2025', '2026'):
        z = zipfile.ZipFile(folder/f'{y}_ContributionData.csv.zip')
        for line in z.read(z.namelist()[0]).decode('cp1252', 'replace').split('\n'):
            if line.startswith('"20255047944"'):
                c = line.strip().strip('"').split('","')
                v.append((c[2][:10], float(c[1]), c[3].upper(), (c[4].upper().split() or [''])[0], line))
    given = [q for q in v if '","Other Receipts","' not in q[4]]  # a voided refund check comes back as 'Other Receipts': no gift
    anth = [q for q in v if re.search(r'"ANTHROPIC(,? PBC)?"', q[4])]
    equal(Counter((q[0], int(q[1])) for q in anth), Counter((r['day'], int(r['dollars'])) for r in table('the_18_gifts')), 'gifts in the state file')
    equal(len({q[2:4] for q in anth}), 18, 'different people')
    for r in table('people_of_one_employer_in_14_days'):
        # the employer is the first field after the candidate's name, five fields before the end
        e = [q for q in given if q[1] > 0 and re.match(SPELL.get(r['employer'], r['employer'].upper()), q[4].strip().split('","')[22].strip().upper()+'"') and '","Individual"' in q[4]]
        for floor, col in ((500, 'people with $500 or more'), (0, 'people with gifts of any size, busiest 14 days')):
            w = [q for q in e if q[1] >= floor]
            most = max((len({q[2:4] for q in w if a <= q[0] <= str(dt.date.fromisoformat(a)+dt.timedelta(13))}) for a in {q[0] for q in w}), default=0)
            equal(most, int(r[col]), 'employer '+r['employer']+', '+col)
    two = [q for q in given if '2026-08-21' <= q[0] <= '2026-09-03' and q[1] > 0 and '","CA","' in q[4] and '","Individual"' in q[4]]
    for r in table('californians_in_the_two_weeks'):
        w = [q for q in two if q[1] >= int(r['gifts from this many dollars up'])]
        equal((len({q[2:4] for q in w}), len({q[2:4] for q in w if '"ANTHROPIC' in q[4]})), (int(r['people with an address in California']), int(r['of them list Anthropic'])), 'California')
    w = [q for q in given if '2026-08-21' <= q[0] <= '2026-09-03' and q[1] >= 1400 and '","Individual"' in q[4]]
    equal((len(w), sum('"ANTHROPIC' in q[4] for q in w)), (67, 16), 'gifts of $1,400 or more')
    m = {r['what']: r['number'] for r in table('the_whole_campaign')}
    equal((len(v), max(q[0] for q in v), f'{sum(q[1] for q in given if q[1] > 0):.2f}'), (int(m['entries in the file for this campaign']), m['last day with an entry in the file'], m['all money in, Jan. 2, 2025 to Dec. 3, 2026, before returns']), 'the whole campaign')
    w = [q for q in given if '2026-08-21' <= q[0] <= '2026-09-03' and q[1] > 0 and '","Individual"' in q[4]]
    equal((len(w), f'{sum(q[1] for q in w):.2f}'), (int(m['gifts of individuals, Aug. 21 to Sept. 3, 2026']), m['their dollars']), 'the 14 days')
    void = [q for q in v if '","Other Receipts","' in q[4]]
    equal((len(void), all('VOIDED REFUND' in q[4] for q in void), f'{sum(q[1] for q in void):.2f}'), (20, True, m['dollars of all 20 voided refunds of the campaign, not counted as money in']), 'voided refunds')
    w = [q for q in void if '2026-08-21' <= q[0] <= '2026-09-03']
    equal((len(w), {q[0] for q in w}, f'{sum(q[1] for q in w):.2f}'), (int(m['voided refund checks of Sept. 3, 2026, not counted as gifts']), {'2026-09-03'}, m['dollars of these five checks']), 'voided refunds of Sept. 3')
    others(given)
    print(f"The state's files, {len(v):,} lines of this campaign, give the same gifts, people, employers and Californians.")
    return {q[2:4] for q in anth if '2026-08-21' <= q[0] <= '2026-09-03'}


def others(given):
    """everybody else at Weiser on the map: a refund up to Sept. 20 is taken off that person's newest gifts first"""
    left, first = defaultdict(list), Counter()
    for q in sorted((q for q in given if '","Individual"' in q[4] and not re.search(r'"(ANTHROPIC|OPEN ?AI)', q[4].upper())), key=lambda q: (q[0], q[1] < 0)):
        if q[1] > 0:
            left[q[2:4]].append([q[1], q[0]])
            if '2026-08-21' <= q[0] <= '2026-09-03':
                first[q[2:4]] += q[1]
        elif q[0] <= '2026-09-20':
            back = -q[1]
            for g in reversed(left[q[2:4]]):
                t = min(back, g[0])
                g[0], back = g[0]-t, back-t
    rest = {k: sum(g[0] for g in x if '2026-08-21' <= g[1] <= '2026-09-03') for k, x in left.items()}
    kept = [x for x in rest.values() if x > .005]
    with open(ROOT/'map/tables/who_got_it.tsv', encoding='utf-8', newline='') as f:
        r = next(csv.DictReader(f, delimiter='\t'))
    equal((r['receiver'], len(kept), round(sum(kept))), ('Phil Weiser', int(r['other_people_same_days']), int(r['their_dollars'])), 'everybody else on the map')
    says = (ROOT/'map/LIMITS.md').read_text(encoding='utf-8')
    for s in (f'{len(first):,} other people gave ${sum(first.values()):,.0f}', f'${sum(first.values())-sum(kept):,.0f} of it was paid back', f'leaves {len(kept):,} people and ${sum(kept):,.0f}'):
        equal(s in says, True, 'limits of the map: '+s)


def two_states(people, ma, il):
    """the same people in the raw lines of Massachusetts and Illinois"""
    got = defaultdict(set)
    z = zipfile.ZipFile(ma)
    who = {}
    for line in z.read('reports.txt').decode('utf-8', 'replace').split('\n'):
        for n in ('Michael Moore', 'Tricia Farley-Bouvier', 'Barry R. Finegold'):
            if '"'+n+'"' in line:
                who[line.split('\t')[0]] = n.split()[-1]
    for line in z.read('report-items.txt').decode('utf-8', 'replace').split('\n'):
        c = line.replace('"', '').split('\t')
        if len(c) > 14 and c[1] in who and c[2] == '201' and 'ANTHROPIC' in c[14].upper():
            m, d, y = (int(q) for q in c[3].split(' ')[0].split('/'))
            k = (c[5].upper().strip(), (c[6].upper().split() or [''])[0])
            if '2026-08-21' <= f'{y}-{m:02d}-{d:02d}' <= '2026-09-03' and k in people:
                got[who[c[1]]].add((k, f'{y}-{m:02d}-{d:02d}', float(c[4])))
    with open(il, 'rb') as f:
        for line in f:
            if b'\t34008\t' in line and b'nthropic' in line:
                c = line.decode('cp1252').split('\t')
                k = (c[4].upper().strip(), (c[5].upper().split() or [''])[0])
                if c[1] == '34008' and '2026-08-21' <= c[6][:10] <= '2026-09-03' and k in people:
                    got['Gong-Gershowitz'].add((k, c[6][:10], float(c[7])))
    rows = table('gifts_to_ai_lawmakers_in_two_other_states')
    for r in rows[:-1]:
        g = got[r['lawmaker'].split()[-1]]
        equal((len({q[0] for q in g}), {q[1] for q in g}, f'{sum(q[2] for q in g):.2f}'), (int(r['people of the 17']), {r['day']}, r['their dollars']), r['lawmaker'])
    equal(len({q[0] for g in got.values() for q in g}), int(rows[-1]['people of the 17']), 'people in two other states')
    print('Massachusetts and Illinois give the same', rows[-1]['people of the 17'], 'people.')


def check(args):
    g = table('the_18_gifts')
    w = [r for r in g if '2026-08-21' <= r['day'] <= '2026-09-03']
    equal((len(g), len({r['letter'] for r in g}), len(w), sum(int(r['dollars']) for r in w), sum(int(r['dollars']) for r in g)), (18, 18, 17, 23400, 23900), 'gifts')
    equal(Counter(r['dollars'] for r in w), {'1450': 8, '1400': 8, '600': 1}, 'dollars')
    equal(sorted(Counter(r['day'] for r in w).items()), [('2026-08-21', 4), ('2026-08-22', 4), ('2026-08-26', 4), ('2026-08-27', 1), ('2026-08-28', 1), ('2026-09-03', 3)], 'days')
    p = {r['employer']: r for r in table('people_of_one_employer_in_14_days')}
    equal([p[n]['people with $500 or more'] for n in ('Anthropic', 'DraftKings', 'Xcel Energy', 'Comcast', 'Pinnacol Assurance', 'Wachtell Lipton', 'Google', 'OpenAI', 'Andreessen Horowitz')], ['17', '13', '11', '9', '9', '9', '1', '1', '0'], 'employers')
    equal([n for n in p if int(p[n]['people with gifts of any size, busiest 14 days']) > 17], ['Xcel Energy', 'University of Colorado', 'State of Colorado'], 'more than 17 with small gifts')
    equal(p['Xcel Energy']['people with gifts of any size, busiest 14 days'], '36', 'Xcel, any size')
    c = {r['gifts from this many dollars up']: list(r.values())[1:] for r in table('californians_in_the_two_weeks')}
    equal((c['500'], c['1']), (['17', '14'], ['34', '14']), 'California')
    equal([r['people of the 17'] for r in table('gifts_to_ai_lawmakers_in_two_other_states')], ['4', '5', '1', '3', '8'], 'two other states')
    m = {r['what']: r['number'] for r in table('the_whole_campaign')}
    equal((m['their dollars'], m['of it from the 17'], m['gifts of individuals, Aug. 21 to Sept. 3, 2026']), ('272534.80', '23400', '1465'), 'the 14 days')
    equal([r['number'] for r in table('what_else_the_17_gave')], ['17', '14', '1', '50'], 'fourteen of the 17')
    page = (ROOT/'README.md').read_text(encoding='utf-8')
    for s in (f"14 of {c['1'][0]}.", f"Individuals gave ${float(m['their dollars']):,.0f} in those 14 days, in {int(m['gifts of individuals, Aug. 21 to Sept. 3, 2026']):,} gifts"):
        equal(s in page, True, 'the page: '+s)
    equal(f"9% of ${float(m['their dollars']):,.0f}" in (ROOT/'ALT.txt').read_text(encoding='utf-8'), True, 'the card in words')
    print('18 people, 17 of them in 14 days, $23,400.')
    n = 0
    if args.papers:
        quotes = {k: list(v) for k, v in QUOTES.items()}
        for r in table('events'):
            quotes.setdefault(r['paper'], []).append(r['exact words'])
        for f, qs in quotes.items():
            text = flat((args.papers/f).read_text(encoding='utf-8', errors='replace'))
            text = re.sub(r' \d+ (?=[A-Z(])', ' ', text) if f.startswith('co_') else text
            for q in qs:
                if not q or flat(q) not in text or flat(q)+'zz' in text:
                    raise ValueError(f+': '+q[:60])
                n += 1
        print(n, 'quotations found in their papers.')
    with open(ROOT/'sources.tsv', encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['address'].startswith('tables/'):
                equal(digest(ROOT/r['address']), r['sha256'], r['file'])
            elif args.papers and r['file']:
                equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.state:
        people = again(args.state)
        if args.ma and args.il:
            two_states(people, args.ma, args.il)
    for f in ('README.md', 'LIMITS.md'):
        for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', (ROOT/f).read_text(encoding='utf-8')):
            equal((ROOT/link).is_file(), True, 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            equal((saved.size, ImageChops.difference(saved.convert('RGB'), im).getbbox()), (im.size, None), 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, f = line.split('  ', 1)
        equal(digest(ROOT/f), a, f)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    for q in ('--state', '--ma', '--il'):
        p.add_argument(q, type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError, AssertionError) as exc:
        sys.exit('count: FAIL — '+str(exc))
