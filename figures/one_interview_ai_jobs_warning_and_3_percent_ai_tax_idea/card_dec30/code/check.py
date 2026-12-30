"""Checks the picture against the papers. Second way of counting everywhere; planted faults must be refused. Ends with check: PASS."""
import copy, csv, datetime as dt, hashlib, html, re, subprocess, sys
from collections import Counter
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R/'build')); sys.dont_write_bytecode = True
import draw
flat = lambda s: re.sub(r'[^a-z0-9%.]', '', html.unescape(s).lower().replace('–', '-'))
def text(p):
    p = R/p
    if p.suffix != '.pdf': return p.read_text(encoding='utf8', errors='replace')
    return subprocess.run(['pdftotext', '-layout', str(p), '-'], check=True, capture_output=True).stdout.decode('utf8', 'replace')
T = {}
def has(p, w): T.setdefault(p, flat(text(p))); return flat(w) in T[p]
def bbox(p, first):
    """the rate by the place of the words on the page: month at the left, first number to its right on the same line"""
    raw = subprocess.run(['pdftotext', '-bbox', '-f', '14', '-l', '14', str(R/p), '-'], check=True, capture_output=True).stdout.decode('utf8', 'replace')
    w = [(float(a), float(b), html.unescape(c)) for a, b, c in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>(.*?)</word>', raw)]
    out, y = [], first
    for m in sorted([z for z in w if re.sub(r'\W', '', z[2]).startswith(tuple(draw_months)) and z[0] < 90 and z[1] > 540], key=lambda z: z[1]):
        out.append(sorted((z[0], z[2]) for z in w if abs(z[1]-m[1]) < 2.5 and 105 < z[0] < 130 and re.fullmatch(r'\d+\.\d', z[2]))[:1])
    return [z[0][1] if z else '' for z in out]
draw_months = MONTHS = 'Jan Feb Mar Apr May June July Aug Sept Oct Nov Dec'.split()
A = bbox('papers/ECONI-2026-05.pdf', 0); B = bbox('papers/ECONI-2026-11.pdf', 0)
def judge(D):
    bad = []; J, U, Q, O = D['J'], D['U'], D['Q'], D['O']
    if not (len(A) == len(B) == 13 and [r['percent'] for r in J] == A[:6]+B): bad.append('unemployment differs from the printed tables')
    if not all(4.0 <= float(r['percent']) <= 4.5 for r in J if r['percent']): bad.append('not between 4.0 and 4.5')
    if [r['month'] for r in J if not r['percent']] != ['2025-10']: bad.append('the empty month')
    for r in U:
        for w in r['the exact words'].split('[...]'):
            if not has('papers/'+r['saved file'], w): bad.append('words not in the paper: '+r['day']+' '+r['member'])
        if not re.fullmatch(r'\d{4}-\d\d-\d\d', r['day']) or r['saved file'][:8] != r['day'].replace('-', ''): bad.append('day: '+r['day'])
        if r['member'].split()[-1].lower() not in r['saved file']: bad.append('member: '+r['member'])
        if (r['what it uses'] == 'the half') != bool(re.search(r'\b(half|50 percent)\b', r['the exact words'])): bad.append('half or not: '+r['day'])
    if not (len(U) == 15 and Counter(r['what it uses'] for r in U) == {'the half': 12, 'only the unemployment': 3} and Counter({r['member']: r['party'] for r in U}.values()) == {'D': 5, 'R': 2, 'I': 1}): bad.append('15, 8, 12 and 3')
    for k in USED:
        if not has('papers/'+Q[k]['saved file'], Q[k]['words']): bad.append('quotation: '+k)
    if Counter(r['whose forecast'] for r in O) != {'Elon Musk': 6, 'Bill Gates': 6}: bad.append('Musk and Gates')
    return bad
USED = ['interview 161', 'interview 169', 'interview 169 interest', 'not visibly', 'bill revenue', 'bill tokens', 'bill greater', 'bill higher', 'bill U-4', 'sponsor', 'release', 'gates', 'reasons', 'first-time', 'junior', 'likely not']
D = {'J': draw.table('unemployment_monthly'), 'U': draw.table('the_15_uses'), 'Q': {r['key']: r for r in draw.table('the_words')}, 'O': draw.table('musk_and_gates_in_hearings_speeches_and_bills')}
bad = judge(D); print('tables against papers:', bad or 'all agree')
def plant(name, f):
    d = copy.deepcopy(D); f(d); b = [x for x in judge(d) if x not in bad]; print(('caught' if b else 'MISSED'), name, '->', b[:1]); return bool(b)
ok = all([plant('a changed rate', lambda d: d['J'][-1].update(percent='4.1')), plant('October filled in', lambda d: d['J'][5].update(percent='4.4')),
  plant('a day moved', lambda d: d['U'][3].update(day='2025-09-18')), plant('a wrong member', lambda d: d['U'][0].update(member='Eli Crane')),
  plant('one word changed', lambda d: d['Q']['not visibly'].update(words='AI has not affected unemployment or wages.')), plant('a use left out', lambda d: d['U'].pop()),
  plant('half for unemployment', lambda d: d['U'][7].update(**{'what it uses': 'the half'}))])
def dots(png):
    """the middles of all rust dots of panel 2, found on the pixels: patches of the dot's color, 40 by 40, below the legend"""
    a = png.convert('RGB'); W, y0 = a.width, 1700; a = a.crop((0, y0, W, 2500)); H = a.height; px = a.tobytes(); rust = (0xc8, 0x60, 0x3f)
    on = {i for i in range(W*H) if px[3*i] == rust[0] and px[3*i+1] == rust[1] and px[3*i+2] == rust[2]}; out = []
    while on:
        heap = [on.pop()]; xs, ys = [], []
        while heap:
            i = heap.pop(); xs.append(i % W); ys.append(i//W)
            for j in (i-1, i+1, i-W, i+W):
                if j in on: on.remove(j); heap.append(j)
        if max(xs)-min(xs) > 30: out.append(((min(xs)+max(xs))/2, (min(ys)+max(ys))/2+y0))
    return sorted(out)
def places(png, U):
    """the day of every dot, read back from its place: the axis runs from May 1, 2025 at 100 to Dec. 1, 2026 at 2750"""
    a, b = dt.date(2025, 5, 1), dt.date(2026, 12, 1); got = [(x-100)*(b-a).days/2650 for x, y in dots(png)]
    want = sorted((dt.date.fromisoformat(r['day'])-a).days for r in U)
    return len(got) == len(want) == 15 and all(abs(g-w) < 0.5 for g, w in zip(sorted(got), want)), [f'{(a+dt.timedelta(days=round(g))).isoformat()}' for g in sorted(got)]
png = Image.open(R/'out/2_PICTURE_1.png'); at, days = places(png, D['U']); print('every dot on its own day, measured on the picture:', at, days)
old = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if old: print('the picture before the mend, same measure:', places(Image.open(old), D['U']))
z = png.convert('RGB'); x, y = [d for d in dots(png)][-1]; box = tuple(int(v) for v in (x-25, y-25, x+26, y+26)); c = z.crop(box); z.paste('#faf9f5', box); z.paste(c, (box[0]+44, box[1])); moved = not places(z, D['U'])[0]
print('caught' if moved else 'MISSED', 'a dot pushed 44 pixels to the right'); ok = ok and moved
im, E = draw.draw(); same = im.tobytes() == Image.open(R/'out/2_PICTURE_1.png').convert('RGB').tobytes()
rows = [tuple(r) for r in csv.reader((R/'ELEMENTS.tsv').open(encoding='utf8'), delimiter='\t')][1:]; listed = rows == [tuple(e) for e in E]
files = [f.strip() for r in rows for f in re.split(r' ; | and ', r[3]) if f.strip()]; there = all((R/(f if '/' in f else 'papers/'+f)).is_file() for f in files)
# what stands on the bill's own page, the PDF
b = subprocess.run(['pdftotext', '-layout', '-f', '6', '-l', '6', str(R/'papers/BILLS-119hr10044ih.pdf'), '-'], capture_output=True, text=True).stdout; b2 = all(w in re.sub(r'\W*\s\d{1,2}\s{2,}|\s+', ' ', b) for w in ('does not exceed 5 percent, 3 percent', 'U-4 defined')) and 'exceeds 5 percent' in re.sub(r'\s+', ' ', b)
NEVER = ['scared', 'planted', 'made up', 'admitted', 'congress found', 'came out of', 'bought', 'hid ', 'lied', 'no reasons', '/mnt/', '.tsv', '.txt']
clean = not [n for n in NEVER for e in E if n in e[0].lower()]
print('picture drawn again is the same:', same, '| ELEMENTS.tsv lists every mark:', listed, len(rows), '| every named file is here:', there, '| 3 percent on page 6 of the bill:', b2, '| no forbidden word:', clean)
print('sha256', hashlib.sha256((R/'out/2_PICTURE_1.png').read_bytes()).hexdigest())
good = not bad and ok and at and same and listed and there and b2 and clean; print('check:', 'PASS' if good else 'FAIL'); sys.exit(not good)
