"""python3 -IB build/draw_map.py OUT.png : draws this map again and writes two small ones beside it. Reads build/map/.
Draws the map of one circle of givers from the tables in FOLDER/map/ (people, rows, gifts, events, words: README.md), in the style of the
Illinois and Massachusetts pictures. One letter is one person, its color the group, one dot one gift. FOLDER/private/ holds the givers'
names, only to compare: a name in any table stops the program. Exit 0: drawn. Exit 1: REFUSED, with every reason, nothing written."""
import collections
import csv
import datetime as dt
import math
import re
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, L, RR, MAXH = 3600, 100, 3500, 4500                 # MAXH: 1.25 times W
PAPER, INK, SEC, MUTE, RULE, RUST, BAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#f3e6dc'
# color of the dot, color of its letter, name in the key. Told apart by color-blind readers: tests/test_map.py computes it.
GROUPS = {'Anthropic': (RUST, '#fff', 'Anthropic'), 'AI safety group': ('#1d4e6b', '#fff', 'AI safety group'), 'AI company': ('#3f9fc4', INK, 'AI company'),
          'grant giver': ('#e0a82e', INK, 'Grant giver'), 'other or none': (INK, '#fff', 'Other or none')}
COLS = {'people': ['letter', 'group', 'employer_printed', 'job_printed', 'city_state'], 'rows': ['row', 'role', 'party', 'total_from_circle', 'others_same_days', 'others_counted_on'],
        'gifts': ['row', 'day', 'letter', 'dollars', 'report', 'line'], 'events': ['day', 'text', 'source_address'], 'words': ['key', 'text']}
KEYS = {'title_1', 'title_2', 'subtitle', 'foot_1', 'foot_2', 'foot_3', 'foot_4', 'sources', 'breaks', 'before_1', 'before_2', 'key_note', 'shade'}
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
NUM = 'no one two three four five six seven eight nine ten'.split()
GRID_OVER, MAXROWS, RMIN = 30, 14, 24
F = Path(__file__).resolve().parent / 'fonts'


class Refused(Exception):
    pass


# ---------------------------------------------------------------- small things
@lru_cache(None)
def font(size, w=550, serif=False):
    f = ImageFont.truetype(str(F / ('newsreader.woff2' if serif else 'inter.woff2')), size)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


@lru_cache(None)
def tw(s, size, w=550, serif=False):
    return font(size, w, serif).getlength(s)


def money(v):
    return f'${v:,.0f}' if abs(v - round(v)) < .005 else f'${v:,.2f}'


def number(s):
    return float(re.sub(r'[$,\s]', '', s))


def day_text(d, year=False):
    return f'{MON[d.month - 1]} {d.day}' + (f', {d.year}' if year else '')


def span_text(a, b, year=False):
    if a == b:
        return day_text(a, year)
    if a.year == b.year and a.month == b.month:
        return f'{MON[a.month - 1]} {a.day}-{b.day}' + (f', {a.year}' if year else '')
    return day_text(a, year and a.year != b.year) + '-' + day_text(b, year)


def others_when(days, counted, why, row):
    """The days on which the others of a row are counted, as the picture says it. counted: 'days with gifts' (only the days with a dot in the row) or 'first to last day'"""
    if counted not in ('days with gifts', 'first to last day'):
        why.append(f'rows.tsv, {row}: others_counted_on must be "days with gifts" or "first to last day": "{counted}"'); return ''
    if not days:
        return ''
    a, b = min(days), max(days)
    if a == b:
        return ' that day'
    if counted == 'days with gifts' or len(days) == (b - a).days + 1:
        return f' on these {len(days)} days'
    y = a.year != b.year
    return f', {day_text(a, y)} to ' + (str(b.day) if not y and a.month == b.month else day_text(b, y))


def people_text(n):
    return (NUM[n] if n <= 10 else str(n)) + (' person' if n == 1 else ' people')


KEEP = {'AI', 'METR', 'MIRI', 'SSI', 'AVERI', 'RAND', 'MIT', 'UC', 'US', 'USA', 'UK', 'IBM', 'NYU', 'MATS', 'IAPS', 'FAR', 'ARC', 'CEA', 'ARI', 'AMD', 'II', 'III', 'CAISI', 'AISI', 'LLC', 'LLP', 'PBC'}
FIX = {'OPENAI': 'OpenAI', 'DEEPMIND': 'DeepMind', 'GIVEWELL': 'GiveWell', 'LINKEDIN': 'LinkedIn', 'YOUTUBE': 'YouTube', 'OF': 'of', 'FOR': 'for', 'AND': 'and', 'THE': 'the', 'IN': 'in', 'AT': 'at'}


def employer(s):
    """The employer as the picture shows it: the printed words without 'Inc.' or 'PBC', capitals set as in a paper, 'none' where the line says so."""
    s = ' '.join(s.split())
    if not s or s in '-':
        return 'line left empty'
    if re.fullmatch(r'(none|n/?a|not[ -]employed|unemployed)\.?', s, re.I):
        return 'none'
    s = re.sub(r'(?:,?\s+(?:PBC|P\.B\.C\.|Inc\.?|LLC|L\.L\.C\.|Ltd\.?|Corp\.?|LP|LLP))+$', '', s, flags=re.I)
    s = re.sub(r'\bAi\b', 'AI', s)
    if s.isupper() and not (' ' not in s and len(s) <= 5 and s not in FIX):
        s = ' '.join(FIX.get(p, p if p in KEEP or not p.isalpha() else p.capitalize()) for p in s.split())
        s = s[0].upper() + s[1:]
    return s


# ---------------------------------------------------------------- tables and refusals
def table(p, name, why):
    f = p / f'{name}.tsv'
    if not f.is_file():
        why.append(f'{name}.tsv is missing in {p}'); return []
    raw = [r for r in csv.reader(f.read_text(encoding='utf-8-sig').splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE) if any(c.strip() for c in r) and not r[0].startswith('#')]
    if not raw:
        why.append(f'{name}.tsv is empty'); return []
    head = [c.strip() for c in raw[0]]; lack = [c for c in COLS[name] if c not in head]
    if name == 'rows' and lack == ['others_same_days'] and {'others_same_days_people', 'others_same_days_dollars'} <= set(head):
        lack = []
    if lack:
        why.append(f'{name}.tsv has no column {", ".join(lack)}; its header is: {", ".join(head)}'); return []
    out = []
    for i, r in enumerate(raw[1:], 2):
        if len(r) > len(head):
            why.append(f'{name}.tsv line {i} has {len(r)} cells, the header has {len(head)}'); continue
        d = dict(zip(head, [c.strip().strip('"').replace('""', '"') for c in r] + [''] * len(head))); d['_line'] = i; out.append(d)
    return out


def the_day(s):
    """'2026-07-14', '2026-07-14..2026-07-15' or '2026-05-13,2026-05-26' -> its days and the words for the picture"""
    if '..' in s:
        a, b = (dt.date.fromisoformat(x.strip()) for x in s.split('..')); return [a, b]
    return [dt.date.fromisoformat(x.strip()) for x in s.split(',')]


def event_label(s, year):
    d = the_day(s)
    if '..' in s:
        return span_text(d[0], d[1], year)
    if len(d) == 2 and d[0].month == d[1].month and d[0].year == d[1].year:
        return f'{MON[d[0].month - 1]} {d[0].day} and {d[1].day}' + (f', {d[0].year}' if year else '')
    return ' and '.join(day_text(x, year) for x in d)


SUF = {'jr', 'sr', 'ii', 'iii', 'iv', 'dr', 'mr', 'ms', 'mrs', 'phd', 'md'}


def private_of(folder):
    """FOLDER/private, or the one beside FOLDER when several maps share it"""
    return next((p for p in (folder / 'private', folder.parent / 'private') if p.is_dir()), folder / 'private')


def private_names(folder, why, notes):
    """The givers' names in private/: every .tsv, .csv or .txt there. A column whose header holds name, giver, donor, contributor or person
    (or a last and a first column); in a .txt one name a line. private/NO_NAMES.txt with a written reason stands for tables that never had one."""
    p = private_of(folder); got = set(); skipped = []
    if not p.is_dir():
        why.append('no private/ with the givers\' names beside map/: nobody can say that no name stands in the tables. Put names.tsv there (letter, name)'); return got, False
    none = p / 'NO_NAMES.txt'
    for f in sorted(x for x in p.iterdir() if x.is_file()):
        if f.name in ('NO_NAMES.txt', 'words_that_are_no_names.txt'):
            continue
        if f.suffix.lower() not in ('.tsv', '.csv', '.txt'):
            skipped.append(f.name); continue
        lines = [x for x in f.read_text(encoding='utf-8', errors='replace').lstrip('\ufeff').splitlines() if x.strip()]
        if not lines:
            continue
        sep = '\t' if '\t' in lines[0] else ',' if f.suffix.lower() == '.csv' else None
        if sep is None:
            got |= {x.strip() for x in lines if len(x.split()) in (2, 3, 4, 5)}; continue
        rows = list(csv.reader(lines, delimiter=sep)); h = [c.strip().lower() for c in rows[0]]
        la = [i for i, c in enumerate(h) if re.search(r'last|surname|family', c)]; fi = [i for i, c in enumerate(h) if re.search(r'first|given', c)]
        full = [i for i, c in enumerate(h) if re.search(r'name|giver|donor|contributor|person', c) and i not in la + fi and not re.search(r'committee|receiver|candidate|politician|file|employer|count|number|id$', c)]
        if not full and not (la and fi):
            skipped.append(f'{f.name} (no column of names)'); continue
        for r in rows[1:]:
            r += [''] * (len(h) - len(r))
            if la and fi and r[la[0]].strip():
                got.add(f'{r[la[0]]}, {r[fi[0]]}')
            for i in full:
                got |= {x.strip() for x in re.split(r'[;|]', r[i]) if len(x.split()) >= 2}
    if skipped:
        notes.append('not read in private/: ' + ', '.join(skipped))
    if none.is_file() and none.read_text().strip() and not got:
        notes.append('NAMES NOT COMPARED, private/NO_NAMES.txt says: ' + ' '.join(none.read_text().split())); return got, True
    return got, False


def find_names(names, tables, ok, politicians):
    """Cells that hold a giver's name: first and last name side by side in either order, or a last name of 4 letters and more alone."""
    N = {}
    for n in names:
        n = re.sub(r'\([^)]*\)', ' ', n)
        if ',' in n:
            last, first = n.split(',', 1)
        else:
            w = [x for x in n.split() if x.strip('.').lower() not in SUF]
            if len(w) < 2:
                continue
            last, first = w[-1], ' '.join(w[:-1])
        words = lambda s: [x for x in re.findall(r"[^\W\d_]+", s.lower()) if x not in SUF]
        la, fi = words(last), words(first)
        if la and fi:
            N[tuple(la), fi[0]] = ''.join(x[0].upper() + '.' for x in (fi[0], la[0]))
    out = []
    for where, cell, is_row in tables:
        toks = re.findall(r"[^\W\d_]+", cell); low = [t.lower() for t in toks]
        for (la, fi), ini in N.items():
            k = len(la)
            for i in range(len(low) - k + 1):
                if tuple(low[i:i + k]) != la:
                    continue
                near = low[max(0, i - 2):i] + low[i + k:i + k + 2]
                if fi in near and not is_row:
                    out.append(f'{where}: the full name of a giver ({ini})'); break
                if fi in near and is_row:
                    out.append(f'{where}: a giver and a politician have the same name ({ini})'); break
                if not is_row and len(''.join(la)) >= 4 and toks[i][0].isupper() and ' '.join(la) not in ok and ' '.join(la) not in politicians:
                    out.append(f'{where}: the last name of a giver ({ini}). If that word means something else there, write it in private/words_that_are_no_names.txt'); break
    return sorted(set(out))


def load(folder):
    folder = Path(folder).resolve(); m = folder / 'map'; why, notes = [], []
    T = {n: table(m, n, why) for n in COLS}
    if why:
        raise Refused(why)
    words = {}
    for w in T['words']:
        if w['key'] in words:
            why.append(f'words.tsv: the key {w["key"]} stands twice')
        if w['key'] not in KEYS and not re.fullmatch(r'caption_\d{4}-\d\d-\d\d|group_.+', w['key']):
            why.append(f'words.tsv: no such key: {w["key"]}. Known: {", ".join(sorted(KEYS))}, caption_YYYY-MM-DD')
        words[w['key']] = w['text']
        if w['key'].startswith('group_') and w['key'][6:] in GROUPS:      # words.tsv may name a group otherwise on this map (law, Dec. 30, 2026: "AI safety group" is wrong for a research institute)
            GROUPS[w['key'][6:]] = (*GROUPS[w['key'][6:]][:2], w['text'])
    for k in ('title_1', 'subtitle', 'sources'):
        if not words.get(k):
            why.append(f'words.tsv: {k} is missing')
    # people
    P = {}
    for p in T['people']:
        l = p['letter']
        if not l:
            why.append(f'people.tsv line {p["_line"]}: no letter'); continue
        if l in P:
            why.append(f'people.tsv: the letter {l} stands twice')
        if p['group'] not in GROUPS:
            why.append(f'people.tsv, {l}: no such group "{p["group"]}". Groups: {" | ".join(GROUPS)}'); continue
        e = employer(p['employer_printed'])
        if (p['group'] == 'Anthropic') != ('anthropic' in e.lower()):
            if p['group'] == 'Anthropic':
                notes.append(f'{l} is in the group Anthropic, but the line prints "{p["employer_printed"]}"')
            else:
                why.append(f'people.tsv, {l}: the employer is {e}, the group "{p["group"]}"')
        P[l] = dict(letter=l, group=p['group'], employer=e)
    # rows
    rows = []
    for r in T['rows']:
        q = dict(row=r['row'], role=r['role'], party=r['party'], others=None, counted_on=r['others_counted_on'], two=False)
        if r['row'] in [x['row'] for x in rows]:
            why.append(f'rows.tsv: {r["row"]} stands twice')
        try:
            q['total'] = number(r['total_from_circle'])
        except ValueError:
            why.append(f'rows.tsv, {r["row"]}: total_from_circle is no number: "{r["total_from_circle"]}"'); q['total'] = None
        o = r.get('others_same_days') or ', '.join(x for x in (r.get('others_same_days_people', ''), r.get('others_same_days_dollars', '')) if x)
        if o:
            z = re.findall(r'\d[\d,]*(?:\.\d+)?', o); z = [x.rstrip(',') for x in z]
            if len(z) != 2:
                why.append(f'rows.tsv, {r["row"]}: others_same_days must hold people and dollars, like "41 people, $31,200": "{o}"')
            else:
                q['others'] = (int(float(number(z[0]))), number(z[1]))
        else:
            notes.append(f'{r["row"]}: others_same_days is empty, so the picture does not show how many others gave')
        if len(r['role'].split()) > 6:
            notes.append(f'{r["row"]}: the role has {len(r["role"].split())} words, at most 6 were asked')
        rows.append(q)
    if not 1 <= len(rows) <= MAXROWS:
        why.append(f'rows.tsv has {len(rows)} rows, the map holds 1 to {MAXROWS}')
    # gifts
    G, seen, names = [], {}, {r['row'] for r in rows}
    for g in T['gifts']:
        at = f'gifts.tsv line {g["_line"]}'
        if g['letter'] not in {p['letter'] for p in T['people']}:
            why.append(f'{at}: the letter {g["letter"] or "(empty)"} has no person in people.tsv')
        if g['row'] not in names:
            why.append(f'{at}: "{g["row"]}" is no row in rows.tsv')
        try:
            d = dt.date.fromisoformat(g['day']); v = number(g['dollars'])
        except ValueError:
            why.append(f'{at}: day or dollars cannot be read: "{g["day"]}", "{g["dollars"]}"'); continue
        if v <= 0:
            why.append(f'{at}: {g["dollars"]} dollars. Money paid back is no gift')
        k = (g['report'], g['line'])
        if all(k) and k in seen:
            why.append(f'{at}: report {k[0]}, line {k[1]} stands already in line {seen[k]}')
        seen[k] = g['_line']; G.append((g['row'], d, g['letter'], v))
    if not G:
        why.append('gifts.tsv has no gift')
    for r in rows:
        r['when'] = others_when({d for n, d, _, _ in G if n == r['row']}, r['counted_on'], why, r['row'])
        s = sum(v for n, _, _, v in G if n == r['row'])
        if r['total'] is not None and abs(s - r['total']) > .004:
            why.append(f'{r["row"]}: rows.tsv says {money(r["total"])}, the dots add up to {money(s)}')
    for l in P:
        if l not in {g[2] for g in G}:
            why.append(f'people.tsv: {l} has no gift, the key would name a letter that is not on the map')
    # events
    E = []
    for e in T['events']:
        try:
            d = the_day(e['day'])
        except ValueError:
            why.append(f'events.tsv line {e["_line"]}: the day cannot be read: "{e["day"]}"'); continue
        if len(e['text'].split()) > 12:
            notes.append(f'event {e["day"]}: {len(e["text"].split())} words, at most 12 were asked')
        E.append((d[0], e['day'], e['text']))
    E.sort(key=lambda e: e[0])
    n = len(re.findall(r"[\w$%'’.,-]+", words.get('title_1', '') + ' ' + words.get('title_2', '')))
    if n > 12:
        notes.append(f'the title has {n} words, at most 12 were asked')
    sums = {round(sum(g[3] for g in G if f(g)), 2) for f in [lambda g: True] + [lambda g, x=x: x in (g[0], g[1], g[2]) for x in {y for g in G for y in g[:3]}] + [lambda g, x=x: P.get(g[2], {}).get('group') == x for x in GROUPS]}
    for z in re.findall(r'\$(\d[\d,]*(?:\.\d+)?)', words.get('title_1', '') + ' ' + words.get('title_2', '')):
        if round(number(z.rstrip(',.')), 2) not in sums | {g[3] for g in G}:
            notes.append(f'${z} in the title is not the sum of all dots, of a row, a day, a person or a group: check it')
    # names
    got, excused = private_names(folder, why, notes)
    if not excused and private_of(folder).is_dir():
        if len(got) < len(P):
            why.append(f'private/ gives {len(got)} names for {len(P)} letters: the comparison would miss some. Put names.tsv there (letter, name)')
        okf = private_of(folder) / 'words_that_are_no_names.txt'; ok = {x.strip().lower() for x in okf.read_text().splitlines() if x.strip()} if okf.is_file() else set()
        cells = [(f'{t}.tsv line {r["_line"]}, {c}', v, t in ('rows', 'gifts') and c == 'row') for t in T for r in T[t] for c, v in r.items() if c != '_line' and v]
        pol = {w.lower() for r in rows for w in re.findall(r'[^\W\d_]+', r['row'])}
        why += find_names(got, cells, ok, pol)
        notes.append(f'{len(got)} names compared with {len(cells)} cells')
    if why:
        raise Refused(why)
    yr = len({d.year for _, d, _, _ in G} | {e[0].year for e in E}) > 1
    big = max(len({l for n, _, l, _ in G if n == r['row']}) for r in rows)
    if big <= GRID_OVER:
        for l in P:
            if len(l) > 2:
                raise Refused([f'people.tsv: "{l}" is too long for a dot, at most two characters'])
    n = len(rows); D = dict(rows=rows, words=words); D['t0'] = 1.3 if n <= 4 else 1.15 if n <= 7 else 1.0; two_lines(D, D['t0']); D['lw'] = max(700, min(1000, math.ceil(left_sizes(D, D['t0'])[5])))
    return dict(D, P=P, G=G, E=E, notes=notes, year=yr, grid=big > GRID_OVER, big=big)


# ---------------------------------------------------------------- the sheet: draws, and remembers what stands where
class Sheet:
    def __init__(self):
        self.im = Image.new('RGB', (W, 6000), PAPER); self.d = ImageDraw.Draw(self.im); self.boxes = []; self.dots = []; self.why = []; self.quiet = []

    def text(self, x, y, s, size, w=550, c=INK, a='l', serif=False, width=None, least=None, what=''):
        """One line. Shrinks from size to least; what is still wider than its box is a reason to refuse."""
        if not s:
            return 0
        least = least or size; full = size
        while width and size > least and tw(s, size, w, serif) > width:
            size -= 1
        n = tw(s, size, w, serif)
        if width and n > width + .5:
            self.why.append(f'{what or "text"} runs out of its box: {len(s)} characters, room for about {int(len(s) * width / n)}: "{s}"')
        self.d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a + 's')
        b = self.d.textbbox((x, y), s, font=font(size, w, serif), anchor=a + 's')
        b = (*b[:3], y) if serif else b          # the two lines of the title stand close, as in the model
        self.boxes.append(([(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])], what or s)); return n

    def dot(self, x, y, r, group, letter=''):
        fill, ink, _ = GROUPS[group]; k = 4; z = int(2 * r * k) + 2 * k; m = Image.new('L', (z, z), 0)
        ImageDraw.Draw(m).ellipse((k, k, k + 2 * r * k, k + 2 * r * k), fill=255); m = m.resize((z // k, z // k), Image.LANCZOS)
        self.im.paste(Image.new('RGB', m.size, fill), (round(x - r - 1), round(y - r - 1)), m)
        if letter:
            size = int(r * (1.25 if len(letter) == 1 else 1.0)); self.d.text((x, y + 1), letter, fill=ink, font=font(size, 760), anchor='mm')
        self.dots.append((x, y, r, letter))

    def slant(self, x, y, s, size):
        f = font(size, 600); w = int(f.getlength(s)) + 6; h = int(size * 1.35); g = Image.new('L', (w, h), 0)
        ImageDraw.Draw(g).text((2, h // 2), s, fill=255, font=f, anchor='lm'); q = g.rotate(45, expand=True, resample=Image.BICUBIC); k = h / 2 * .7071
        self.im.paste(Image.new('RGB', q.size, INK), (int(x - k), int(y - q.height + k)), q)
        u, v, t = (w - 4) * .7071, .40 * size * .7071, (x + 2, y - 2)
        self.boxes.append(([(t[0] - v, t[1] - v), (t[0] + u - v, t[1] - u - v), (t[0] + u + v, t[1] - u + v), (t[0] + v, t[1] + v)], s))

    def dash(self, x, y1, y2, c=INK, w=6):
        """A dashed line that gives way to every word and every dot"""
        near = [b for b in [b for b, _ in self.boxes] + self.quiet if min(p[0] for p in b) - 10 < x < max(p[0] for p in b) + 10]; dn = [q for q in self.dots if abs(q[0] - x) < q[2] + 8]; y = y1
        while y < y2:
            z = min(y + 22, y2); seg = [(x - 9, y - 4), (x + 9, y - 4), (x + 9, z + 4), (x - 9, z + 4)]
            if not any(cross(seg, b) for b in near) and not any(q[1] - q[2] - 6 < z and q[1] + q[2] + 6 > y for q in dn):
                self.d.line((x, y, x, z), fill=c, width=w)
            y += 38

    def collisions(self, end):
        """What touches or leaves the sheet, found by geometry, not by eye"""
        out = []; B = sorted((min(p[0] for p in b), max(p[0] for p in b), min(p[1] for p in b), max(p[1] for p in b), b, s) for b, s in self.boxes)
        for x0, x1, y0, y1, _, s in B:
            if x0 < 40 or x1 > W - 40 or y0 < 0 or y1 > end:
                out.append(f'"{s}" leaves the sheet')
        for i, a in enumerate(B):
            for b in B[i + 1:]:
                if b[0] > a[1]:
                    break
                if b[2] < a[3] and b[3] > a[2] and cross(a[4], b[4]):
                    out.append(f'"{a[5]}" runs into "{b[5]}"')
        D = sorted(self.dots)
        for i, p in enumerate(D):
            if p[0] - p[2] < 40 or p[0] + p[2] > W - 40:
                out.append(f'the dot {p[3]} leaves the sheet')
            for q in D[i + 1:]:
                if q[0] - p[0] > 2 * 80:
                    break
                if math.hypot(p[0] - q[0], p[1] - q[1]) < p[2] + q[2] + 1:
                    out.append(f'the dots {p[3]} and {q[3]} touch')
            for x0, x1, y0, y1, b, s in B:
                if x0 < p[0] + p[2] and x1 > p[0] - p[2] and y0 < p[1] + p[2] and y1 > p[1] - p[2] and gap(p, b) < p[2] - 1:
                    out.append(f'"{s}" runs into the dot {p[3]}')
        return out


def cross(a, b):
    for poly in (a, b):
        for i in range(len(poly)):
            nx, ny = poly[i][1] - poly[i - 1][1], poly[i - 1][0] - poly[i][0]
            A = [nx * x + ny * y for x, y in a]; B = [nx * x + ny * y for x, y in b]
            if max(A) <= min(B) or max(B) <= min(A):
                return False
    return True


def gap(p, b):
    s, best = [], 1e9
    for i in range(4):
        (x1, y1), (x2, y2) = b[i - 1], b[i]; dx, dy = x2 - x1, y2 - y1; k = max(0, min(1, ((p[0] - x1) * dx + (p[1] - y1) * dy) / ((dx * dx + dy * dy) or 1)))
        best = min(best, math.hypot(p[0] - x1 - k * dx, p[1] - y1 - k * dy)); s.append((p[0] - x1) * dy - (p[1] - y1) * dx > 0)
    return 0 if len(set(s)) == 1 else best


# ---------------------------------------------------------------- the time line
def blocks_of(days, g):
    out = [[days[0]]]
    for a, b in zip(days, days[1:]):
        out[-1].append(b) if (b - a).days <= g else out.append([b])
    return out


def split_at(parts, cuts):
    out = []
    for b in parts:
        out.append([])
        for d in b:
            if out[-1] and any(out[-1][-1] < c <= d for c in cuts):
                out.append([])
            out[-1].append(d)
    return out


def columns(D, g, mode, how, s):
    """Blocks of days (the headings), in each block columns: every day one ('day'), or the days between two events together ('flow')."""
    days = sorted({x[1] for x in D['G']}); B = []; order = list(D['P']); parts = blocks_of(days, g)
    if D['words'].get('breaks'):                        # days on which a new block begins, asked for by the writer (2026-06-10,2026-06-18)
        parts = split_at(parts, [type(days[0]).fromisoformat(x.strip()) for x in D['words']['breaks'].split(',')])
    if mode == 'flow':                                  # no days are printed: in more than two weeks an event starts a new block with its own heading
        parts = [q for p in parts for q in (split_at([p], [e[0] for e in D['E']]) if (p[-1] - p[0]).days > 14 else [p])]
    for bl in parts:
        cols = [[d] for d in bl] if mode == 'day' else [[]]
        if mode == 'flow':
            cuts = [e[0] for e in D['E'] if bl[0] < e[0] <= bl[-1]]
            cols = split_at([bl], cuts)
        C = []
        for ds in cols:
            per = {r['row']: sorted((x for x in D['G'] if x[0] == r['row'] and x[1] in ds), key=lambda x: (x[1], order.index(x[2]))) for r in D['rows']}
            if how == 'slots':     # a person stands in the same place in every row
                first, mult = {}, collections.Counter()
                for q in per.values():
                    for l, n in collections.Counter(x[2] for x in q).items():
                        mult[l] = max(mult[l], n)
                    for x in q:
                        first[x[2]] = min(first.get(x[2], x[1]), x[1])
                place, n = {}, 0
                for l in sorted(first, key=lambda l: (first[l], order.index(l))):
                    place[l] = n; n += mult[l]
                piles = {}
                for r, q in per.items():
                    c = collections.Counter(); piles[r] = []
                    for x in q:
                        piles[r].append((place[x[2]] + c[x[2]], [x])); c[x[2]] += 1
            else:                  # equal sums stand in a pile of at most s
                piles = {}
                for r, q in per.items():
                    z = collections.OrderedDict(); run = 0; prev = None
                    for x in q:
                        run += prev is not None and x[3] != prev; prev = x[3]
                        z.setdefault((x[1] if mode == 'day' else 0, run) if s > 1 else (x[1], x[2], x[3], len(z)), []).append(x)
                    piles[r] = list(enumerate(v[i:i + s] for v in z.values() for i in range(0, len(v), s)))
                n = max([len(v) for v in piles.values()] or [1])
            C.append(dict(days=ds, n=n, piles=piles))
        B.append(dict(days=bl, cols=C, who={x[2] for x in D['G'] if x[1] in bl}))
    return B


def label_of(pile):
    return money(pile[0][3]) + (' each' if len(pile) > 1 else '')


def place(D, B, r, mode, hs, spare=0):
    """x of everything for the radius r; returns the right end. All widths come from the words and dots themselves."""
    pitch = 2.3 * r; sz = int(max(36, min(60, 1.15 * r))); ev = [e for e in D['E']]; used = set(); X = D['lw'] + 134; lines = []
    pre = [i for i, e in enumerate(ev) if e[0] <= B[0]['days'][0]]
    for j, i in enumerate(pre):
        lines.append((i, X + 50 * j)); used.add(i)
    x = X + 50 * (len(pre) - 1) + 66 if pre else X + 16
    for k, b in enumerate(B):
        if k:
            mid = [i for i, e in enumerate(ev) if i not in used and e[0] <= b['days'][0]]
            x += spare
            if mid:
                x += 40
                for i in mid:
                    lines.append((i, x)); used.add(i); x += 50
            else:
                x += 34
        b['a'] = x; x += 18; ext = x
        for j, c in enumerate(b['cols']):
            if j:
                inside = [i for i, e in enumerate(ev) if i not in used and e[0] <= c['days'][0]]
                for q in inside:
                    x += 74; lines.append((q, x)); used.add(q)
                x += 30 if inside else .55 * r if mode == 'day' else 0
            tick = tw(day_text(c['days'][0]) if c['days'][0].month != b['days'][0].month else str(c['days'][0].day), 46, 600) + 14 if mode == 'day' and len(b['cols']) > 1 else 0
            wide = max(c['n'] * pitch, tick); c['x0'] = x + (wide - c['n'] * pitch) / 2; c['a'], c['b'] = x, x + wide; x += wide
            for ps in c['piles'].values():
                for n, p in ps:
                    ext = max(ext, c['x0'] + (n + .5) * pitch + .45 * r + (tw(label_of(p), sz, 600) + .5 * sz) * .7071)
        end = max(x, ext - 30); need = max(tw(b['head'], int((60 if b['shade'] else 52) * hs), 720), tw(b['cap'], 40, 560)) + 12
        if end - b['a'] < need:
            shift = (need - (end - b['a'])) / 2
            for c in b['cols']:
                c['x0'] += shift; c['a'] += shift; c['b'] += shift
            lines = [(i, q + shift) if q > b['a'] else (i, q) for i, q in lines]; end = b['a'] + need
        b['b'] = end; x = end
    for i, e in enumerate(ev):
        if i not in used:
            x += 60; lines.append((i, x)); x += 16
    return max(x, ext + 4), dict(lines=sorted(lines), pitch=pitch, sz=sz)


def head_words(D, B):
    words = D['words']; top = max(len(b['who']) for b in B); before = []
    want = [the_day(x.strip()) for x in re.split(r'[;,]', words.get('shade', '')) if x.strip()]
    for b in B:
        n = len(b['who']); b['head'] = span_text(b['days'][0], b['days'][-1], D['year'] and (b is B[0] or before and B[before.index(before[-1])]['days'][0].year != b['days'][0].year))
        same = b['who'] in before; new = before and not b['who'] & set().union(*before)
        cap = f'the same {people_text(n).split()[0]}' if same and n > 1 else f'{people_text(n).split()[0]} more' if new else people_text(n)
        b['cap'] = words.get('caption_' + b['days'][0].isoformat(), cap)
        b['shade'] = any(z[0] <= d <= z[-1] for z in want for d in b['days']) if want else (n >= max(3, .6 * top) and len(B) > 1)
        before.append(b['who'])
    if not want and 2 * sum(b['shade'] for b in B) > len(B):          # shade on most of the picture says nothing
        for b in B:
            b['shade'] = False
    if len(B) == 1:                                    # one block: the busiest days in it
        c = [len({x[2] for p in q['piles'].values() for _, z in p for x in z}) for q in B[0]['cols']]
        for q, n in zip(B[0]['cols'], c):
            q['shade'] = (any(z[0] <= d <= z[-1] for z in want for d in q['days']) if want else n >= max(3, .6 * max(c)) and len(c) > 1)
        if not want and 2 * sum(q['shade'] for q in B[0]['cols']) > len(c):
            for q in B[0]['cols']:
                q['shade'] = False
        if want:
            B[0]['shade'] = False


def row_heights(D, B, r, sz, s, t):
    H = []
    for q in D['rows']:
        lab = [tw(label_of(p), sz, 600) for b in B for c in b['cols'] for _, p in c['piles'][q['row']]]; deep = max([len(p) for b in B for c in b['cols'] for _, p in c['piles'][q['row']]] or [1])
        up = 10 + ((max(lab or [0]) + .5 * sz) * .7071 + 1.12 * r); H.append((max(up + (deep - 1) * 2.2 * r + r + 16, left_height(q, t)), up, deep))
    return H


def left_height(q, t):
    return 56 * t + 48 * t + 46 * t * len(others_lines(q)) + 26


def solve(D, least_r=RMIN):
    """The largest dots that fit, tried in this order: every day its own column; days together as in the Illinois picture; piles of equal sums."""
    tries = [('day', 'slots', 1, 28), ('day', 'flat', 1, 34), ('flow', 'flat', 1, 27 if least_r == RMIN else least_r)]
    piles = [(m, 'flat', s, least_r) for s in range(2, 8) for m in ('day', 'flow')]
    for g in (7, 14, 31, 62, 400):
        found = []
        for hs in (1, .86):
            for mode, how, s, least in tries + piles:
                if found and s > 1 and hs < 1:
                    continue
                B = columns(D, g, mode, how, s); head_words(D, B)
                lo, hi = least_r - 1, 64
                if place(D, B, lo, mode, hs)[0] > RR:
                    continue
                for _ in range(12):
                    m = (lo + hi) / 2
                    lo, hi = (m, hi) if place(D, B, m, mode, hs)[0] <= RR else (lo, m)
                t0 = D['t0']
                levels = [(t0, 86), (1.0, 86), (.92, 84), (.86, 80), (.82, 76), (.8, 72)]; r = lo; ok = None
                while r >= least and not ok:
                    end, geo = place(D, B, r, mode, hs)
                    for t, K in levels:
                        H = row_heights(D, B, r, geo['sz'], s, t)
                        if total_height(D, B, mode, sum(h[0] for h in H), K) <= MAXH:
                            ok = dict(g=g, mode=mode, how=how, s=s, r=r, hs=hs, t=t, K=K); break
                    r *= .96
                if ok and s == 1:
                    return ok
                if ok:
                    found.append((ok['r'] * (1.15 if mode == 'day' else 1) * .93 ** s * ok['K'] / 86, -s, len(found), ok))
        if found:
            return max(found)[3]
        if least_r == RMIN and g == 400:
            return solve(D, 19)
    raise Refused([f'the dots do not fit: {len(D["rows"])} rows, {len(D["P"])} people, {len({x[1] for x in D["G"]})} days, {len(D["G"])} gifts. Leave out rows or days, or make two maps'])


# ---------------------------------------------------------------- key and foot
def key_tokens(D, K):
    """Lines of the key: for each group its name, then the letters with their employer"""
    out = []; r = .60 * K; size = lambda s: tw(s, K, 620); col = max(tw(GROUPS[g][2], K, 760) for g in GROUPS if any(p['group'] == g for p in D['P'].values())) + 60
    for g in GROUPS:
        E = collections.OrderedDict()
        for p in D['P'].values():
            if p['group'] == g:
                E.setdefault(p['employer'], []).append(p['letter'])
        if not E:
            continue
        toks = []
        if D['grid']:
            tail = [e for e in E if len(E[e]) == 1]
            for e in sorted(E, key=lambda e: -len(E[e])):
                if len(tail) <= 6 or e not in tail:
                    toks.append(('', f'{len(E[e])} {e}'))
            if len(tail) > 6:
                toks.append(('', f'{len(tail)} with one person each'))
            if g == 'Anthropic' and len(E) == 1:
                toks = [('', people_text(len(next(iter(E.values())))))]
            toks = toks[:1] + [(None, x[1]) for x in toks[1:]]      # one dot for the color, then words
        else:
            for e in sorted(E, key=lambda e: (-len(E[e]), e in ('none', 'line left empty'))):
                toks += [(l, '') for l in E[e][:-1]] + [(E[e][-1], '' if g == 'Anthropic' and len(E) == 1 else e)]
        lines, x = [[]], L + col
        for l, s in toks:
            w = size(s) + 64 if l is None else 2 * r + (18 + size(s) + 56 if s else 14)
            if x + w - 50 > RR and lines[-1]:
                lines.append([]); x = L + col + (2 * r + 18 if l is None else 0)
            lines[-1].append((x, l, s)); x += w
        out.append((g, lines))
    return out, r, col


def key_height(D, K):
    return sum(len(l) for _, l in key_tokens(D, K)[0]) * 1.42 * K + 40 + (66 if D['words'].get('key_note') else 0)


def foot_height(D):
    n = sum(1 for k in ('foot_2', 'foot_3', 'foot_4') if D['words'].get(k)); return 46 + (84 if D['words'].get('foot_1') else 14) + 62 * n + 66


def tops(D, B, mode):
    head = 612 + 68 * max(0, len(D['E']) - 1) + (150 if D['E'] else 30); tick = mode == 'day' and any(len(b['cols']) > 1 for b in B)
    return head, head + 60 + (62 if tick else 0) + 44, tick


def total_height(D, B, mode, rows, K):
    return tops(D, B, mode)[1] + rows + key_height(D, K) + foot_height(D)


def draw_key(S, D, K, y):
    out, r, col = key_tokens(D, K); y += 30
    for g, lines in out:
        for i, ln in enumerate(lines):
            c = y + .71 * K; b = c + .36 * K
            if i == 0:
                S.text(L, b, GROUPS[g][2], K, 760, RUST if g == 'Anthropic' else INK, what='key')
            for x, l, s in ln:
                if l is not None:
                    S.dot(x + r, c, r, g, l); x += 2 * r + 18
                if s:
                    S.text(x, b, s, K, 620, width=RR - x, what=f'the employer of {l or g}')
            y += 1.42 * K
    if D['words'].get('key_note'):
        S.text(L, y + 50, D['words']['key_note'], 50, 500, SEC, width=RR - L, least=42, what='key_note'); y += 66
    return y + 10


def draw_foot(S, D, y):
    w = D['words']; S.d.line((L, y, RR, y), fill=INK, width=4)
    if w.get('foot_1'):
        y += 84; S.text(L, y, w['foot_1'], 66, 700, width=RR - L, least=50, what='foot_1')
    else:
        y += 14
    for k in ('foot_2', 'foot_3', 'foot_4'):
        if w.get(k):
            y += 62; S.text(L, y + 12, w[k], 50, 500, SEC, width=RR - L, least=43, what=k)
    y += 66; S.text(L, y + 12, 'Sources   ' + w['sources'], 46, 450, MUTE, width=RR - L, least=39, what='sources'); return y + 46


def draw_top(S, D, B, lines, mode, bot):
    w = D['words']; head, top, tick = tops(D, B, mode)
    S.text(L, 190, w['title_1'], 204, 600, serif=True, width=RR - L, least=130, what='title_1')
    S.text(L, 378, w.get('title_2', ''), 204, 600, RUST, serif=True, width=RR - L, least=130, what='title_2')
    S.text(L, 486, w['subtitle'], 58, 450, SEC, width=RR - L, least=46, what='subtitle'); S.d.line((L, 530, RR, 530), fill=INK, width=4)
    for i, (n, x) in enumerate(lines):
        _, d, s = D['E'][n]; a = event_label(d, D['year']); y = 612 + 68 * i
        for size in range(54, 43, -1):
            full = tw(a, size, 740) + 18 + tw(s, size, 480); right, left = x + 20 + full <= RR, x - 20 - full >= L
            if right or left:
                break
        else:
            S.why.append(f'event {d} runs out of its box: "{s}"')
        x0 = x + 20 if right or not left else x - 20 - full
        S.quiet.append([(x0, y - size), (x0 + full, y - size), (x0 + full, y + 12), (x0, y + 12)]); S.text(x0, y, a, size, 740, what=f'event {d}'); S.text(x0 + tw(a, size, 740) + 18, y, s, size, 480, SEC, what=f'event {d}, text')
    S.text(L, head, w.get('before_1', ''), 52, 560, SEC, width=D['lw'], least=42, what='before_1'); S.text(L, head + 60, w.get('before_2', ''), 56, 740, RUST, width=D['lw'], least=42, what='before_2')
    return head, top, tick


def left_sizes(D, t, box=1000):
    """One size for all names, one for all roles, one for all sums; and the width they need"""
    R = D['rows']; fit = lambda f, z, w, box, least: next((k for k in range(z, least - 1, -1) if max(tw(f(q), k, w) for q in R) <= box), least)
    for zs in range(int(60 * t), 45, -2):
        sw = max(tw(money(q['total']), zs, 740) for q in R); room = box - sw - 34
        zn = fit(row_name, int(56 * t), 680, room, 40); zr = fit(lambda q: q['role'], int(42 * t), 560, room, 34)
        if zn >= min(50, int(56 * t)) and zr >= min(38, int(42 * t)) and all(tw(row_name(q), zn, 680) <= room and tw(q['role'], zr, 560) <= room for q in R):
            break
    zo = fit(others_text, int(40 * t), 500, box, 34)
    zo = min(zo, max(zr, 36)); zn = min(zn, max(50, int(1.5 * zr)))
    need = max([max(tw(row_name(q), zn, 680), tw(q['role'], zr, 560)) + sw + 40 for q in R] + [tw(others_text(q), zo, 500) for q in R] + [tw(D['words'].get(k, ''), z, w) for k, z, w in (('before_1', 52, 560), ('before_2', 56, 740))])
    return zs, sw, zn, zr, zo, need


def two_lines(D, t):
    """Two lines for the others in every row, if one line would need smaller letters than the sheet gives them"""
    _, _, _, zr, zo, _ = left_sizes(D, t)
    if zo < min(int(40 * t), max(zr, 36)):
        for q in D['rows']:
            q['two'] = True


def row_name(q):
    return q['row'] + (f' ({q["party"][0].upper()})' if q['party'] else '')


def others_lines(q):
    """Who else gave, with the days named: one line, or two where one would need smaller letters"""
    if not q['others']:
        return []
    n, v = q['others']; a, b = "others" + q['when'] + ':', f'{n:,} {"person" if n == 1 else "people"}, {money(v)}' if n else 'nobody listed'
    return [a, b] if q['two'] else [a + ' ' + b]


def others_text(q):
    return max(others_lines(q), key=len, default='')


def draw_left(S, D, tops_, H, t):
    R = D['rows']; lw = D['lw']; zs, sw, zn, zr, zo, _ = left_sizes(D, t, lw)
    for q, y0, (h, up, deep) in zip(R, tops_, H):
        S.d.line((L, y0, RR, y0), fill=RULE, width=2); th = left_height(q, t); y = y0 + (h - th) / 2 if h > 1.7 * th else y0 + h - th
        S.text(L, y + 8 + 52 * t, row_name(q), zn, 680, width=lw - sw - 34, what=f'row {q["row"]}'); S.text(L, y + 8 + 100 * t, q['role'], zr, 560, RUST, width=lw - sw - 34, what=f'role of {q["row"]}')
        S.text(L + lw, y + 8 + 76 * t, money(q['total']), zs, 740, RUST, 'r', what='sum')
        for i, s in enumerate(others_lines(q)):
            S.text(L, y + 8 + (145 + 46 * i) * t, s, zo, 500, SEC, width=lw, what=f'others of {q["row"]}, line {i + 1}')


def draw_dots(D):
    A = solve(D); B = columns(D, A['g'], A['mode'], A['how'], A['s']); head_words(D, B); r, mode = A['r'], A['mode']
    end, geo = place(D, B, r, mode, A['hs']); lo = 0
    if len(B) > 1 and end < RR:                         # what is left over goes between the blocks
        end, geo = place(D, B, r, mode, A['hs'], min(170, (RR - end) / (len(B) - 1)))
    S = Sheet(); H = row_heights(D, B, r, geo['sz'], A['s'], A['t']); top = tops(D, B, mode)[1]; ys = [top + sum(h[0] for h in H[:i]) for i in range(len(H))]; bot = top + sum(h[0] for h in H)
    for b in B:
        if b['shade']:
            S.d.rectangle((b['a'], top - 10, b['b'], bot), fill=BAND)
        for c in b['cols']:
            if c.get('shade') and not b['shade']:
                S.d.rectangle((c['a'] - .25 * r, top - 10, c['b'] + .25 * r, bot), fill=BAND)
    head, top, tick = draw_top(S, D, B, geo['lines'], mode, bot); draw_left(S, D, ys, H, A['t'])
    for b in B:
        m = (b['a'] + b['b']) / 2; c = RUST if b['shade'] else INK; z = b['b'] - b['a']
        S.text(m, head, b['head'], int((60 if b['shade'] else 52) * A['hs']), 720, c, 'm', what='heading ' + b['head']); S.text(m, head + 60, b['cap'], 46, 560, c if b['shade'] else SEC, 'm', width=z, least=36, what='caption ' + b['cap'])
        if tick:
            for q in b['cols'] if len(b['cols']) > 1 else []:
                d = q['days'][0]; S.text((q['a'] + q['b']) / 2, head + 122, day_text(d) if d.month != b['days'][0].month else str(d.day), 46, 600, RUST if q.get('shade') or b['shade'] else SEC, 'm', what='day')
        for q in b['cols']:
            for (h, up, deep), y0, row in zip(H, ys, D['rows']):
                y1 = y0 + h - 16 - r - (deep - 1) * 2.2 * r
                for n, pile in q['piles'][row['row']]:
                    x = q['x0'] + (n + .5) * geo['pitch']
                    for j, g in enumerate(pile):
                        S.dot(x, y1 + j * 2.2 * r, r, D['P'][g[2]]['group'], g[2])
                    S.slant(x + .45 * r, y1 - 1.12 * r, label_of(pile), geo['sz'])
    if r < RMIN:
        D['notes'].append(f'the dots are small (radius {r:.0f}, in the Illinois picture 27): fewer rows or days would make them larger')
    drawn = len(S.dots); assert drawn == len(D['G']), (drawn, len(D['G']))
    for i, (n, x) in enumerate(geo['lines']):
        S.dash(x, 612 + 68 * i - 44, bot)
    return S, draw_foot(S, D, draw_key(S, D, A['K'], bot)), f'{A["mode"]}, {A["how"]}, piles of {A["s"]}, radius {r:.0f}, key {A["K"]} px'


# ---------------------------------------------------------------- more than 30 people in a row: a counted grid by employer
def draw_grid(D):
    for named in (True, False):                         # rather fewer blocks of days than employers without their names
        for most in (4, 3, 2, 1) if len(D['rows']) == 1 else (3, 2, 1):
            try:
                return grid(D, most, named)
            except Refused as e:
                why = e
    raise why


def grid(D, most, named):
    days = sorted({x[1] for x in D['G']}); R = D['rows']
    gaps = sorted(((b - a).days, b) for a, b in zip(days, days[1:]))[::-1]; ev = split_at([days], [e[0] for e in D['E']])[1:]
    starts = set(); at = {b[0] for b in ev}            # a new block at an event, then at the longest pauses
    for n, b in [x for x in gaps if x[1] in at]:
        if len(starts) < most - 1:
            starts.add(b)
    for n, b in gaps:
        if len(starts) < most - 1 and n > 7:
            starts.add(b)
    bl = split_at([days], sorted(starts))
    B = [dict(days=b, cols=[dict(days=b, piles={r['row']: [(0, [x]) for x in D['G'] if x[0] == r['row'] and x[1] in b] for r in R})], who={x[2] for x in D['G'] if x[1] in b}) for b in bl]; head_words(D, B); B[0]['shade'] &= len(B) > 1
    pre = [i for i, e in enumerate(D['E']) if e[0] <= bl[0][0]]; x0 = D['lw'] + 134 + 50 * (len(pre) - 1) + 66 if pre else D['lw'] + 150; w = (RR - x0 - 60 * (len(B) - 1)) / len(B); lines = [(i, D['lw'] + 134 + 50 * j) for j, i in enumerate(pre)]; loose_notes = []
    for k, b in enumerate(B):
        b['a'] = x0 + k * (w + 60); b['b'] = b['a'] + w
        mid = [i for i, e in enumerate(D['E']) if i not in pre and (k == 0 or e[0] > B[k - 1]['days'][-1]) and e[0] <= b['days'][0]] if k else []
        lines += [(i, b['a'] - 30 + 16 * (j - (len(mid) - 1) / 2)) for j, i in enumerate(mid)]
    done = {i for i, _ in lines}; loose = [i for i in range(len(D['E'])) if i not in done]
    for k, b in enumerate(B):
        inside = [i for i in loose if b['days'][0] < D['E'][i][0] <= b['days'][-1]]; loose_notes += [f'event {D["E"][i][1]} lies inside a block of days: its line ends above the rows' for i in inside]
        lines += [(i, b['a'] + w * (j + 1) / (len(inside) + 1)) for j, i in enumerate(inside)]
    lines += [(i, RR) for i in loose if D['E'][i][0] > B[-1]['days'][-1]]
    lines.sort(); short = {i for i in loose if any(b['days'][0] < D['E'][i][0] <= b['days'][-1] for b in B)}
    ways = [(1, 14), (1, 11), (1, 9), (2, 14), (2, 11), (2, 9), (1, 7), (2, 7), (2, 5), (1, 5), (2, 3), (1, 3)] if named else [(1, 2), (1, 1)]      # columns of employers beside each other, employers named

    def cells(cap):
        out = {}
        for r in R:
            for k, b in enumerate(B):
                E = collections.defaultdict(lambda: [set(), 0])
                for _, d, l, v in (x for x in D['G'] if x[0] == r['row'] and x[1] in b['days']):
                    p = D['P'][l]; E[p['group'], p['employer']][0].add(l); E[p['group'], p['employer']][1] += v
                order = sorted(E, key=lambda e: (e[0] != 'Anthropic', -len(E[e][0]), list(GROUPS).index(e[0]), e[1])); keep = order[:cap]; rest = collections.OrderedDict()
                for e in sorted(order[cap:], key=lambda e: list(GROUPS).index(e[0])):
                    rest.setdefault(e[0], []).append(e)
                ln = [(e[0], e[1], len(E[e][0]), E[e][1]) for e in keep]
                many = {'AI company': 'AI companies', 'AI safety group': 'AI safety groups', 'grant giver': 'grant givers', 'other or none': 'employers or none', 'Anthropic': 'Anthropic'}
                for g, es in rest.items():
                    other = 'other ' if any(e[0] == g for e in keep) or g == 'other or none' else ''
                    ln.append((g, es[0][1] if len(es) == 1 else f'{len(es)} {other}{many[g]}', sum(len(E[e][0]) for e in es), sum(E[e][1] for e in es)))
                out[r['row'], k] = ln
        return out
    for K, nc, cap, rad, z in [(K, nc, cap, rad, z) for nc, cap in ways for K in (86, 80, 76, 72) for rad, z in ((25, 56), (21, 50), (18, 46))]:
        cw = (w - 20) / nc
        if nc == 2 and cw < 900:
            continue
        C = cells(cap); pitch = 2.3 * rad; t = D['t0'] if len(R) <= 9 else .85;
        allc = [x for c in C.values() for x in c]; nw = max(tw(x[1], z, 600) for x in allc) + 26; ew = max(tw(f'{x[2]}  {money(x[3])}', z, 700) for x in allc) + 30
        wide = int((cw - 20 - ew - nw) / pitch) >= 8     # the employer beside the dots, or above them
        per = int((cw - 20 - ew - (nw if wide else 0)) / pitch)
        if per < 5 or not wide and max(tw(x[1], 34, 600) for x in allc) > cw - 20:
            continue
        lh = lambda x: max(z + 16, math.ceil(x[2] / per) * pitch + 12) + (0 if wide else z + 14)
        def cols(ln):                                   # one or two columns of about the same height
            if nc == 1:
                return [ln]
            h = [lh(x) for x in ln]; i = min(range(1, len(ln) + 1), key=lambda i: max(sum(h[:i]), sum(h[i:]))); return [ln[:i], ln[i:]]
        H = [(max([max(sum(lh(x) for x in c) for c in cols(C[r['row'], k])) + 36 for k in range(len(B))] + [left_height(r, t)]), 0, 1) for r in R]
        if total_height(D, B, 'flow', sum(h[0] for h in H), K) + 70 <= MAXH:
            break
    else:
        raise Refused([f'the counted grid does not fit: {len(R)} rows, {len({p["employer"] for p in D["P"].values()})} employers, {len(B)} blocks of days. Leave out rows, or shorten employers'])
    S = Sheet(); top = tops(D, B, 'flow')[1]; ys = [top + sum(h[0] for h in H[:i]) for i in range(len(H))]; bot = top + sum(h[0] for h in H)
    for b in B:
        if b['shade']:
            S.d.rectangle((b['a'], top - 10, b['b'], bot), fill=BAND)
    head, top, _ = draw_top(S, D, B, lines, 'flow', bot); draw_left(S, D, ys, H, t); n = 0
    for k, b in enumerate(B):
        m = (b['a'] + b['b']) / 2; c = RUST if b['shade'] else INK
        S.text(m, head, b['head'], 60 if b['shade'] else 52, 720, c, 'm', width=w, least=40, what='heading'); S.text(m, head + 60, b['cap'], 46, 560, c if b['shade'] else SEC, 'm', width=w, least=36, what='caption')
        for r, y0 in zip(R, ys):
            for i, c in enumerate(cols(C[r['row'], k])):
                y = y0 + 18; left = b['a'] + 20 + i * cw
                for x in c:
                    g, e, num, v = x; xa = left + (nw if wide else 0); yb = y + (0 if wide else z + 14); mid = (z + 16) / 2
                    S.text(left, y + (mid if wide else z / 2 + 4) + .36 * z, e, z, 600, RUST if g == 'Anthropic' else INK, width=cw - 20, least=34, what=e)
                    for j in range(num):
                        S.dot(xa + rad + (j % per) * pitch, yb + mid + (j // per) * pitch, rad, g); n += 1
                    S.text(xa + min(num, per) * pitch + 14, yb + mid + .36 * z, f'{num}  {money(v)}', z, 700, SEC, what=f'count of {e}'); y += lh(x)
    assert n == sum(len({x[2] for x in D['G'] if x[0] == r['row'] and x[1] in b['days']}) for r in R for b in B)
    for i, (q, x) in enumerate(lines):
        S.dash(x, 612 + 68 * i - 44, head - 90 if q in short else bot)
    D['notes'] += loose_notes; y = draw_key(S, D, K, bot); S.text(L, y + 44, 'Here one dot is one person in these days, sorted by the employer on the line; beside it their number and dollars.', 50, 500, SEC, width=RR - L, least=42, what='grid note')
    return S, draw_foot(S, D, y + 70), f'counted grid, {len(B)} blocks, up to {cap} employers each, key {K} px'


def draw(folder):
    D = load(folder); S, end, how = (draw_grid if D['grid'] else draw_dots)(D); end = math.ceil(end); bad = list(dict.fromkeys(S.why)) or S.collisions(end)
    if end > MAXH:
        bad.append(f'the picture would be {end / W:.2f} times as tall as wide, at most 1.25')
    if bad:
        raise Refused(bad)
    return S.im.crop((0, 0, W, end)), D, how


def main(argv):
    a = [str(Path(__file__).resolve().parent)] + [x for x in argv if not x.startswith('--')]
    if len(a) != 2 or set(argv) - set(a) - {'--previews'}:
        print(__doc__); return 2
    out = Path(a[1])
    try:
        im, D, how = draw(a[0])
    except Refused as e:
        for x in e.args[0]:
            print('REFUSED:', x)
        if out.exists():
            print(f'{out} is an older picture, not of these tables')
        return 1
    im.save(out); print(f'DRAWN {out} {im.width}x{im.height}, {im.height / im.width:.2f} times as tall as wide; {len(D["rows"])} rows, {len(D["P"])} people, {len(D["G"])} gifts, {money(sum(g[3] for g in D["G"]))}; {how}')
    if True:
        for w in (390, 430):
            im.resize((w, round(im.height * w / W)), Image.Resampling.LANCZOS).save(out.with_name(f'{out.stem}_{w}.png'))
    for n in D['notes']:
        print('note:', n)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
