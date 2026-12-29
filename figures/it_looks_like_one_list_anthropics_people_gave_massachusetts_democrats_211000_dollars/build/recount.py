"""Repeat the whole count from the state's file (OCPF, 2026 reports). No name leaves this program."""
import csv
import difflib
import io
import re
import zipfile
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from decimal import Decimal as D

PATTERNS = {'anthropic': r'(?<![a-z])an?thropic', 'openai': r'^open ?ai', 'google': r'google|deepmind',
            'microsoft': r'microsoft', 'amazon': r'amazon', 'meta': r'^meta$|^meta platforms|facebook'}


def day(s):
    m = re.match(r'(\d+)/(\d+)/(\d{4})', s or '')
    return f'{m[3]}-{int(m[1]):02d}-{int(m[2]):02d}' if m else ''


def letters(s):
    return re.sub('[^a-z]', '', s.lower())


def house(x):
    m = re.match(r'\D*(\d+)', x['Street_Address'])
    return m[1] if m else ''


def same(a, b):
    """one person: last names alike, first names alike or the short form, and the same house number or ZIP"""
    la, lb, fa, fb = letters(a['Name']), letters(b['Name']), letters(a['First_Name']), letters(b['First_Name'])
    alike = difflib.SequenceMatcher
    if fa[:1] != fb[:1] or alike(None, la, lb).ratio() < .8:
        return False
    if fa[:3] != fb[:3] and alike(None, fa, fb).ratio() < .6:
        return False
    if (la, fa) == (lb, fb) and letters(a['City']) == letters(b['City']) != '':
        return True
    return house(a) == house(b) != '' or a['Zip'][:5] == b['Zip'][:5] != ''


def recount(archive, gifts, sixteen, reach, check):
    with zipfile.ZipFile(archive) as z:
        def read(name):
            return list(csv.DictReader(io.TextIOWrapper(z.open(name), encoding='utf-8', errors='replace'), delimiter='\t'))
        reports = {r['Report_ID']: r for r in read('reports.txt')}
        items = [x for x in read('report-items.txt') if x['Record_Type_ID'] == '201']
    receiver = lambda x: reports[x['Report_ID']]['OCPF_Full_Name']
    money = lambda x: D(re.sub(r'[^\d.-]', '', x['Amount']) or 0).quantize(D('.01'))
    now = [x for x in items if '2026-07-31' <= day(x['Date']) <= '2026-12-28']
    listed = [x for x in now if re.search(PATTERNS['anthropic'], (x['Employer'] + ' ' + x['Occupation']).lower())]
    groups = []
    for x in listed:
        hit = [g for g in groups if any(same(x, y) for y in g)]
        groups = [g for g in groups if g not in hit] + [[x] + [y for g in hit for y in g]]
    ids = {x['Item_ID'] for x in listed}
    for x in now:
        if x['Item_ID'] not in ids and receiver(x) == "James O'Day":
            for g in groups:
                if any(same(x, y) for y in g):
                    g.append(x)
                    break
    for g in groups:
        for x in g:
            check(day(reports[x['Report_ID']]['End_Date']) == day(x['Date']) and
                  reports[x['Report_ID']]['Report_Type_Description'] == 'Deposit Report', 'day of deposit')
    counted = Counter(frozenset(Counter((day(x['Date']), receiver(x), str(money(x)), x['Report_ID']) for x in g).items()) for g in groups)
    table = defaultdict(Counter)
    for r in gifts:
        table[r['giver']][r['day_of_deposit'], r['receiver'], r['dollars'], r['report_number_at_the_state']] += 1
    check(counted == Counter(frozenset(c.items()) for c in table.values()), 'people and gifts')
    mine = {(letters(x['Name']), letters(x['First_Name'])[:3]) for g in groups for x in g}
    for column, first, last, leave in (('everybody_else_july_31_to_december_28', '2026-07-31', '2026-12-28', mine),
                                       ('everybody_january_1_to_july_30', '2026-01-01', '2026-07-30', set())):
        names = defaultdict(set)
        for x in items:
            if first <= day(x['Date']) <= last and receiver(x) in sixteen and letters(x['Name']):
                names[letters(x['Name']), letters(x['First_Name'])[:3]].add(receiver(x))
        c = Counter(len(v) for k, v in names.items() if k not in leave)
        for r in reach:
            check(c[int(r['how_many_of_the_16_a_person_gave_to'])] == int(r[column]), column)


    party = ('Democratic State Committee', 'Maura T. Healey', 'Kimberley Driscoll')
    for first, people in (('2026-07-01', 46), ('2026-01-01', 127)):
        gave = defaultdict(Counter)
        for x in items:
            if receiver(x) in party and first <= day(x['Date']) <= '2026-12-28':
                gave[letters(x['Name']), letters(x['First_Name'])[:3]][receiver(x)] += money(x)
        block = {k for k, c in gave.items() if c[party[0]] >= 4000 and c[party[1]] >= 1000 and c[party[2]] >= 1000}
        check((len(block), len(block & mine)) == (people, 8), f'the ordinary package {len(block)} {len(block & mine)}')


LEAVE = re.compile(r'^(retired|selfemploy|self$|none|na$|notemploy|homemaker|unemploy|informationreq|requested|student|disabled|attorney$|commonwealthma|statema|city|town)')


def everybody(archive, gifts, names, days, places, check):
    """the days of deposit of everybody else, and every workplace whose people gave to the same names within 1, 7 or 14 days"""
    with zipfile.ZipFile(archive) as z:
        def read(name):
            return list(csv.DictReader(io.TextIOWrapper(z.open(name), encoding='utf-8', errors='replace'), delimiter='\t'))
        reports = {r['Report_ID']: r['OCPF_Full_Name'] for r in read('reports.txt')}
        items = [x for x in read('report-items.txt') if x['Record_Type_ID'] == '201' and day(x['Date'])[:4] == '2026']
    left = Counter((r['day_of_deposit'], r['receiver'], r['dollars'], r['report_number_at_the_state']) for r in gifts)
    codes = defaultdict(list)
    for r in gifts:
        codes[r['day_of_deposit'], r['receiver'], r['dollars'], r['report_number_at_the_state']].append(r['giver'])
    all_days, work, n = Counter(), defaultdict(list), 0
    for x in items:
        dollars = D(re.sub(r'[^\d.-]', '', x['Amount']) or 0).quantize(D('.01'))
        if dollars <= 0:
            continue
        n += 1
        who, when = reports[x['Report_ID']], day(x['Date'])
        if who in names and '2026-07-01' <= when <= '2026-12-28':
            all_days[who, when] += 1
        listed = re.search(PATTERNS['anthropic'], (x['Employer']+' '+x['Occupation']).lower())
        key = (when, who, str(dollars), x['Report_ID'])
        if when >= '2026-07-31' and codes.get(key) and (listed or who == "James O'Day"):
            work['anthropic'].append((date.fromisoformat(when).toordinal(), codes[key].pop(), who))
            continue
        e = re.sub(r'\b(the|of|and|inc|llc|llp|pc|pa)\b', '', re.sub('[^a-z ]', '', x['Employer'].lower().replace('&', ' and '))).replace(' ', '')
        if len(e) > 2 and not LEAVE.match(e):
            work[e[:7]].append((date.fromisoformat(when).toordinal(), (letters(x['Name']), x['First_Name'][:1].lower()), who))
    check(n == 446950, 'gifts of individuals '+str(n))
    check(all_days == {(r['receiver'], r['day_of_deposit']): int(r['all_gifts_from_individuals']) for r in days}, 'everybody else by day')
    for window in (1, 7, 14):
        found = Counter()
        for place, v in work.items():
            best = (0, 0, 0)
            if len({p for _, p, _ in v}) < 3:
                continue
            for start in {t for t, _, _ in v}:
                by = defaultdict(set)
                for t, p, r in v:
                    if start <= t < start+window:
                        by[p].add(r)
                by = {p: r for p, r in by.items() if len(r) > 2}
                if len(by) < 3:
                    continue
                for a, b in combinations(by, 2):
                    c = by[a] & by[b]
                    m = sum(c <= r for r in by.values())
                    if len(c) > 2 and m > 2:
                        best = max(best, (m*len(c), m, len(c)))
            if best[0]:
                found[place == 'anthropic', best[1], best[2]] += 1
        check(found == Counter((r['workplace_as_printed'] == 'Anthropic', int(r['people']), int(r['same_names'])) for r in places if int(r['days']) == window), f'workplaces, {window} days {found}')
