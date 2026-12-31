"""python3 -IB build/count_v2.py [--plant] : the second card, CARD__v2.png. Every sum on it comes out of tables/v2_*.tsv, agrees with the older table of the same money, and the card is drawn again, pixel for pixel."""
import csv, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops
H = Path(__file__).resolve().parent.parent; bad = []
def T(n): return list(csv.DictReader((H / 'tables' / n).read_text(encoding='utf-8').rstrip('\n').split('\n'), delimiter='\t', quoting=csv.QUOTE_NONE))
M, O, W, P = T('v2_the_money.tsv'), T('v2_the_20_others.tsv'), T('v2_where_the_140000_went.tsv'), T('v2_who_paid_the_pac.tsv'); num = lambda s: float(s)
if '--plant' in sys.argv: M[3]['dollars'] = '6000'
def ok(c, t): c or bad.append(t)
got = lambda a: sum(num(r['dollars']) for r in M if r['author'] == a and num(r['dollars']) > 0 and 'president' not in r['what'])
S = {a: got(a) for a in ('Don Beyer', 'Celeste Maloy', 'Sara Jacobs')}; ok(S == {'Don Beyer': 21000, 'Celeste Maloy': 5000, 'Sara Jacobs': 10000}, f'the three sums on the card: {S}')
old = {}
for r in T('the_lobby_pac_at_the_three.tsv'): a = r['author'].split(',')[0]; old[a] = old.get(a, 0) + num(r['dollars'])
ok(old == S, f'the older table has other sums: {old}'); ok(-sum(num(r['dollars']) for r in M if num(r['dollars']) < 0) == 1500, 'what Jacobs\'s campaign paid back')
n = {r['receiver'].upper() for r in O}; ok(len(n) == 20, f'{len(n)} other receivers, not 20'); ok(sum(num(r['dollars']) for r in O) == next(num(r['dollars']) for r in W if r['what'].startswith('20 other')), 'the sum of the 20 others')
ok(sum(int(r['people']) for r in P) == 27 and sum(num(r['dollars']) for r in P) == sum(num(r['dollars']) for r in W) == 140000, 'who paid the PAC and where it went'); ok(next(int(r['people']) for r in P if r['employer_as_listed'] == 'Anthropic') == 9, 'nine list Anthropic')
alt = (H / 'ALT_V2.txt').read_text(encoding='utf-8'); ok(set(re.findall(r'\$([\d,]+)', alt)) == {'21,000', '5,000', '10,000', '1,500'}, 'the sums in the words for the picture'); ok(T('v2_the_words.tsv')[0]['words'] in alt, 'the quotation in the words for the picture')
if '--plant' not in sys.argv:
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 'again.png'; r = subprocess.run([sys.executable, '-IB', str(H / 'build/v2/draw.py'), str(f)], capture_output=True, text=True); ok(r.returncode == 0, r.stderr[-300:])
        if r.returncode == 0: ok(ImageChops.difference(Image.open(f).convert('RGB'), Image.open(H / 'CARD__v2.png').convert('RGB')).getbbox() is None, 'the card drawn again is another picture')
print('\n'.join(bad) or 'count_v2: PASS'); sys.exit(bool(bad))
