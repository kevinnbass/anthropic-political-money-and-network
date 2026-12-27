"""Draws CARD.png out of tables/the_19_gifts.tsv, its_filings.tsv and the_12_elsewhere_by_committee.tsv, with the fonts in build/fonts.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
W, H = 3600, 3937
mx = 110
ONE = 20000
MONTH = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
LABEL = {'AI FUTURES PROJECT': 'AI Futures Project', 'HADRIAN BIODEFENSE': 'Hadrian Biodefense', 'WAYMO': 'Waymo', 'ADVANCED RESEARCH & INVENTION AGENCY': 'Advanced Research & Invention Agency', 'TRAJECTORY LABS': 'Trajectory Labs', 'RETIRED': 'Retired', 'SELF-EMPLOYED': 'Self- employed'}
usd = lambda v: f'${int(v):,}'      # cut, never rounded up
tenth = lambda v: f'${int(v / 100000) / 10:g} million'
day = lambda s: f'{MONTH[int(s[5:7])]} {int(s[8:10])}, {s[:4]}'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    n = {}
    g = table('the_19_gifts.tsv')
    a = [r for r in g if r['prints_anthropic'] == 'yes']
    n['donors'], n['anth'] = len(g), len(a)
    n['all'], n['part'] = sum(float(r['dollars']) for r in g), sum(float(r['dollars']) for r in a)
    n['others'] = [LABEL[r['employer_as_printed']] for r in g if r['prints_anthropic'] == 'no']
    if any('ANTHROPIC' not in r['employer_as_printed'] for r in a) or (n['donors'], n['anth'], n['part']) != (19, 12, 60000):
        raise ValueError('the 19 gifts')
    first = min(r['day'] for r in g)
    f = [r for r in g if r['day'] == first]
    n['first'], n['four'] = first, len(f)
    if n['four'] != 4 or any(r['prints_anthropic'] != 'yes' for r in f):
        raise ValueError('the first four gifts')
    r = {x['form']: x for x in table('its_filings.tsv') if x['form'] in ('F1N', 'F1A')}
    n['old'], n['new'] = (r['F1N']['day_printed'], r['F1N']['name_of_the_pac']), (r['F1A']['day_printed'], r['F1A']['name_of_the_pac'])
    if n['old'][1] != 'AMERICANS FOR SAFE AI' or n['new'][1] != 'AMERICANS FOR AI ACCOUNTABILITY' or not n['old'][0] < first < n['new'][0]:
        raise ValueError('the two names')
    n['else'] = sum(float(x['net']) for x in table('the_12_elsewhere_by_committee.tsv'))
    n['squares'] = [round(n['part'] / ONE), int(n['else'] / ONE)]
    return n


FOOT = ("It's the givers' own money and not the company's. The PAC's reports show no money from Anthropic, the company. It's legal, and every name stands in those reports. "
        "Seven of the 19 print another employer or none. No filing says why the name changed. "
        "The $6.4 million: only gifts that print Anthropic as the employer, with money paid back taken off. Gifts after mid-October 2026 may still be missing from the government's file.")
SOURCES = "Sources: the PAC's eight filings and the file of individual gifts, Federal Election Commission, as of December 2026."


def draw():
    from PIL import Image, ImageDraw, ImageFont
    n = numbers()
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)

    def font(name, size, weight):
        f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
        v = []
        for q in f.get_variation_axes():
            k = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
            v.append(weight if 'eight' in k else min(max(size, q['minimum']), q['maximum']))
        f.set_variation_by_axes(v)
        return f

    serif = lambda s: font('newsreader.woff2', s, 640)
    sans = lambda s, w: font('inter.woff2', s, w)
    wide = lambda t, f: D.textlength(t, font=f)

    def wrap(t, f, width):
        out, cur = [], ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if cur and wide(k, f) > width:
                out.append(cur)
                cur = z
            else:
                cur = k
        return out + [cur]

    def para(x, y, t, f, width, fill, lh):
        for line in wrap(t, f, width):
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    def boxed(x, y, s, t, f, fill, lh):
        L = wrap(t, f, s - 30)
        if any(wide(z, f) > s - 16 for z in L):
            raise ValueError('a label is wider than its square: ' + t)
        y += (s - lh * len(L)) / 2
        for z in L:
            D.text((x + (s - wide(z, f)) / 2, y), z, font=f, fill=fill)
            y += lh

    D.text((mx, 85), f"A PAC AND ITS {n['donors']} DONORS", font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    one, two = '"Americans for AI Accountability":', f"{n['anth']} of its {n['donors']} donors work at Anthropic."
    size = 240
    while max(wide(one, serif(size)), wide(two, serif(size))) > W - 2 * mx:
        size -= 1
    D.text((mx, 200), one, font=serif(size), fill=INK)
    D.text((mx, 200 + size * 1.08), two, font=serif(size), fill=ACCT)
    y = 200 + size * 2.16 + 50
    D.text((mx, y), 'Every gift it reported to the Federal Election Commission, August to November 2026.', font=sans(64, 400), fill=SEC)
    # ---- panel 1, one big square for each donor
    y += 130
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    D.text((mx, y + 28), f"1  {n['donors']} people paid for it, and {n['anth']} of them work at Anthropic", font=sans(66, 700), fill=INK)
    y += 140
    s, gap = 326, 14
    for i in range(n['anth']):
        a, b = mx + (i % 6) * s, y + (i // 6) * s
        D.rectangle((a, b, a + s - gap, b + s - gap), fill=ACC)
        boxed(a, b, s - gap, 'Anthropic', sans(56, 700), '#ffffff', 60)
    x2 = W - mx - 4 * s + gap
    for i, t in enumerate(n['others']):
        a, b = x2 + (i % 4) * s, y + (i // 4) * s
        D.rectangle((a, b, a + s - gap, b + s - gap), fill=GREY)
        boxed(a, b, s - gap, t, sans(48, 600), INK, 56)
    y += 2 * s + 34
    big = f"{usd(n['part'])} of {usd(n['all'])}"
    D.text((mx, y), big, font=serif(170), fill=ACCT)
    D.text((mx + wide(big, serif(170)) + 40, y + 84), 'came from people at Anthropic.', font=sans(72, 700), fill=INK)
    # ---- panel 2, the three days
    y += 280
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    D.text((mx, y + 28), '2  First the money, then the name', font=sans(66, 700), fill=INK)
    y += 190
    cw = (W - 2 * mx) / 3
    D.line((mx, y, W - mx, y), fill=GREY, width=10)
    for i, d in enumerate((n['old'][0], n['first'], n['new'][0])):
        x = mx + i * cw
        D.ellipse((x, y - 24, x + 48, y + 24), fill=ACC if i == 1 else INK)
        D.text((x, y + 48), day(d), font=sans(64, 700), fill=ACCT if i == 1 else INK)
    ty = y + 140
    D.text((mx, ty), 'signs up as', font=sans(54, 400), fill=SEC)
    for i, z in enumerate(('"Americans for', 'Safe AI"')):
        D.text((mx, ty + 88 + i * 108), z, font=serif(104), fill=INK)
    x = mx + cw
    D.text((x, ty), 'first four gifts, $5,000 each', font=sans(54, 400), fill=SEC)
    for i in range(n['four']):
        D.rectangle((x + i * 170, ty + 90, x + i * 170 + 154, ty + 244), fill=ACC)
    D.text((x, ty + 262), 'all four from people at Anthropic', font=sans(54, 700), fill=ACCT)
    x = mx + 2 * cw
    D.text((x, ty), 'signs with a new name', font=sans(54, 400), fill=SEC)
    for i, z in enumerate(('"Americans for', 'AI Accountability"')):
        D.text((x, ty + 88 + i * 108), z, font=serif(104), fill=INK)
    y = ty + 392
    # ---- panel 3, one square is $20,000
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    D.text((mx, y + 28), '3  For the 12 together it\'s small change', font=sans(66, 700), fill=INK)
    t = f'One square is {usd(ONE)}'
    D.text((W - mx - wide(t, sans(50, 400)), y + 42), t, font=sans(50, 400), fill=MUT)
    y += 150
    left, cell = 960, 0
    cols = 40
    cell = (W - mx - (mx + left)) / cols
    for i in range(n['squares'][0]):
        D.rectangle((mx + i * cell, y, mx + (i + 1) * cell - 8, y + cell - 8), fill=ACC)
    for i in range(n['squares'][1]):
        a, b = mx + left + (i % cols) * cell, y + (i // cols) * cell
        D.rectangle((a, b, a + cell - 8, b + cell - 8), fill=ACC)
    D.text((mx, y + cell + 30), usd(n['part']), font=serif(170), fill=ACCT)
    para(mx, y + cell + 236, 'from the 12 to this PAC', sans(56, 700), left - 60, INK, 66)
    y += -(-n['squares'][1] // cols) * cell + 26
    big = 'At least ' + tenth(n['else'])
    D.text((mx + left, y), big, font=serif(170), fill=ACCT)
    x = mx + left + wide(big, serif(170)) + 40
    para(x, y + 40, 'from the same 12 to other federal committees in 2025 and 2026', sans(56, 700), W - mx - x, INK, 68)
    y += 276
    # ---- the foot
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 60) + 8
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 60)
    if not H - 110 < y < H - 25:
        raise ValueError(f'the card is too long or too short: {y}')
    return im


def difference(im):
    """how many pixels of CARD.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return im.size[0] * im.size[1]
    d = ImageChops.difference(old, im)
    if not d.getbbox():
        return 0
    r, g, b = d.split()
    return im.size[0] * im.size[1] - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]


if __name__ == '__main__':
    card = draw()
    if '--write' in sys.argv:
        card.save(O / 'CARD.png')
        print('card written')
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
