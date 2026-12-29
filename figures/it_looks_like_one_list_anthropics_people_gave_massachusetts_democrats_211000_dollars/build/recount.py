"""Repeat the whole count from the state's file (OCPF, 2026 reports). No name leaves this program."""
import csv
import difflib
import io
import re
import zipfile
from collections import Counter, defaultdict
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
