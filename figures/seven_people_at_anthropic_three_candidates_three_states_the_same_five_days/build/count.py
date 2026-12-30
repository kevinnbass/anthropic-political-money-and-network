"""Check tables, page, card and all pixels. --papers FOLDER finds every quotation in its paper and counts the gifts, the votes, October 20 and the employer test again."""
import argparse
import collections
import csv
import hashlib      # Dec. 30, 2026: 50 people at Dreher. The lines "SMALL CONTRIBUTIONS" and "MISCELLANEOUS RECEIPTS" are no person, --papers takes them off
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
NAMES = draw_card.NAMES


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(re.sub(r'<[^>]+>', '', s)).lower())


def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def check(args):
    t = draw_card.table
    G, S, B, X, Q, E = [t(n) for n in ('the_36_gifts', 'the_sums', 'bores_the_twelve', 'the_three_candidates', 'the_words', 'the_employer_test')]
    M = {(r['person'], r['candidate']): (r['day'], int(r['dollars']), r['lists_Anthropic']) for r in G}
    need(len(G) == len(M) == 36, '36 gifts')
    for r in S:
        g = [v for (p, c), v in M.items() if c == r['candidate']]
        need((sum(v[1] for v in g if v[2] == 'yes'), sum(v[1] for v in g)) == (int(r['from_the_seven']), int(r['from_all_twelve'])), 'sum of '+r['candidate'])
    page, limits = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')]
    need(page.startswith('# Seven people at Anthropic. Three candidates, three states. The same five days.\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    for r in S:
        for k in ('from_the_seven', 'from_all_twelve', 'people_who_gave_April_28_to_May_3'):
            need((f'${int(r[k]):,}' if 'from' in k else r[k]+' people') in page, 'not on the page: '+r['candidate']+' '+k)
    for r in X:
        need(f'{int(r["votes"]):,}' in page and (not r['next'] or f'{int(r["next"]):,}' in page), 'votes of '+r['candidate'])
    need(all(s in page for s in ('$61,100', '$100,600', '154,888', '$175,340', '176 people', '12 percent', '19 percent', '159 of them')), 'a number of the page')
    need(int(E[-1]['names']) == sum(int(r['names']) for r in E[:-1]) == 154888 and [r['biggest_group'] for r in E[:3]] == ['7', '3', '2 or fewer'], 'the test')
    left = {r['what_the_person_lists']: r for r in t('the_words_left_out')}
    for r in left.values():
        need(f"| {int(r['gifts_of_500_and_more']):,} | {r['most_people_same_three_five_days']} | {r['separate_times']} |" in page, 'left out on the page: '+r['what_the_person_lists'])
    need(page.count('159 of them') == 2 and ' it is 156. ' in page and t('other_counts')[5]['number'] == '156', 'the 159 on the page')
    n = sum(int(r['gifts_of_500_and_more']) for r in left.values())
    need(f'{n:,} of 891,318' in limits, 'gifts left out')
    alt = (ROOT/'ALT.txt').read_text(encoding='utf-8')
    need(all(z in alt for z in ('154,888', 'up to 159', '12 percent', '$61,100', '$100,600')) and not re.search(r'156,432|only these seven', page+limits+alt), 'the numbers of ALT, or an old number')
    U = {r['what']: float(r['dollars']) for r in t('siffert_until_primary_day')}
    u = list(U.values())
    need((round(100*u[1]/u[0]), round(100*u[2]/u[0]), round(u[0]), round(u[3])) == (12, 19, 175340, 175000), 'shares at Siffert')
    whole = page+limits+''.join(p.read_text(encoding='utf-8') for p in (ROOT/'tables').glob('*.tsv'))
    need(not re.search(r'docquery|e9ss-239a|kv7h-kjye|filing_trans|/[h]ome/|/[m]nt/', whole), 'a link to a register line')
    for r in rows(ROOT/'sources.tsv'):
        if r['address'] == 'tables/'+r['file']:
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        P = args.papers
        for r in Q:
            need(flat(r['exact_words']) in flat((P/r['saved_file']).read_text(encoding='utf-8', errors='replace')), r['saved_file']+': '+r['exact_words'])
        L = rows(P/'gifts_to_the_three_without_names.tsv')
        a, who = collections.Counter(), collections.defaultdict(set)
        for r in L:
            if '2026-04-28' <= r['day'] <= '2026-05-03':
                who[r['candidate']].add(r['person'])
                if len(r['person']) == 1:
                    a[r['person'], r['candidate'], r['day']] += float(r['dollars'])
        need(a == {(p, c, v[0]): v[1] for (p, c), v in M.items()}, 'the gifts counted again')
        need(all(len(who[r['candidate']])-2*(r['candidate'] == 'Will Dreher') == int(r['people_who_gave_April_28_to_May_3']) for r in S), 'how many gave')
        every = set.intersection(*[{r['person'] for r in L if r['candidate'] == c and r['lists_Anthropic'] and '2026-04-29' <= r['day'] <= '2026-05-03'} for c in NAMES])
        need(every == set('ABCDEFG') == {p for (p, c), v in M.items() if v[2] == 'yes'}, 'the word Anthropic finds the same seven')
        o = collections.Counter()
        for r in rows(P/'bores_gifts_without_names.tsv'):
            o[r['person'], r['day'], r['what']] += float(r['dollars'])
        need({k: v for k, v in o.items() if len(k[0]) == 1} == {(r['person'], r['day'], r['what'].split()[0].replace('paid', 'refund')): float(r['dollars']) for r in B}, 'the gifts to Bores')
        need(sum(v == 7000 for k, v in o.items() if k[1] == '2025-10-20') == int(t('other_counts')[0]['number']), 'the 176')
        k = collections.Counter()
        with (P/'kc_house46_position1.csv').open(encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                if r['CounterGroup'] == 'Total':
                    k[r['CounterType']] += int(r['SumOfCount'])
        need((k['Will Dreher'], k['Gerry Pollet']) == (int(X[3]['votes']), int(X[3]['next'])), 'the votes of Dreher')
        need(re.search(r'17172\s+'+X[0]['votes']+r'\s+2238\s+610\s+3641\s+'+X[0]['next'], (P/'ad66_count.txt').read_text()), 'the votes of Siffert')
        c = (P/'ad66_general_recap.csv').read_text(encoding='utf-8')
        need(set(re.findall(r'"([^"]+ \([A-Z][a-z]+\))","?[\d,]+', c)) == {'David Siffert (Democratic)'} and f'{int(X[1]["votes"]):,}' in c, 'Siffert in November')
        w = flat((P/'wiki_az01.html').read_text(encoding='utf-8'))
        need('amishshah'+X[2]['votes'] in w and 'jayfeely'+X[2]['next'] in w, 'the votes of Shah')
        need('<namelist>Shah, Amish' in (P/'unofficial-120-member-elect-data.xml').read_text(encoding='utf-8'), 'Shah on the list of the Clerk')
        two = {}
        for way in ('way1', 'way2'):
            x = (P/f'employer_test_named_{way}.txt').read_text()
            need(f'named employers {E[-1]["names"]} ' in x, 'number of named employers, '+way)
            for z in x.split('## ')[1:]:
                two[way, z.split('\n')[0]] = {e: int(m) for e, m in re.findall(r'^   (.+?) \| sets \d+ \| most people (\d+)', z, re.M)}
        for (way, k), v in two.items():
            need(v == two['way1', k] and v['PLANTED'] == 7, 'two ways and the planted group: '+k)
            if k.startswith('7 people') and '3 states' in k:
                need(v == {'ANTHROPIC': 7, 'PLANTED': 7}, 'one case: '+k)
        k = two['way1', '3 people 5 days 3 states']
        need((k['ANTHROPIC'], sum(z == 3 for z in k.values()), len(k)) == (int(E[0]['biggest_group']), int(E[1]['names']), 7), 'the biggest groups')
        x = (P/'employer_test_no_job.txt').read_text()
        for g, r in left.items():
            for way in ('way1', 'way2'):
                m = re.search(rf'^{way} {g} all \| gifts (\d+) \| most people (\d+) \| from (\S*) .*?7 or more (\d+) \| separate times (\d+)$', x, re.M)
                need([m[1], m[2] if int(m[2]) >= 7 else 'under 7', m[3], m[4], m[5]] == list(r.values())[1:6], 'left out, '+way+': '+g)
        need('from 20260401 to 20260701 | signed 20260709' in (P/'shah_report_first_line.txt').read_text(), 'the day of the report of Shah')
        sec = {(r['candidate'], r['day']) for r in L if r['person'] == 'second organizer'}
        need(sec == {('David Siffert', '2025-12-19'), ('David Siffert', '2026-02-24'), ('Amish Shah', '2026-04-22'), ('Will Dreher', '2026-04-28')}, 'the second organizer')
        print(len(Q), 'passages, 36 gifts, 24 lines to Bores, four results and the employer test found in the papers.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
