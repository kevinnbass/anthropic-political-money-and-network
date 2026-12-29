"""Draws CARD.png out of tables/ and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import math, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
RED, EMPTY = '#9a3e20', '#cfc9ba'
W, H, mx = 3000, 3700, 100


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    """every number on the card, out of the tables"""
    s = table('the_100_senators.tsv')
    n = lambda c: sum(int(r[c]) > 0 for r in s)
    return dict(seats=len(s), tech=n('aides_tech'), ai=n('aides_seven_ai'), drug=n('aides_drug'),
                nt=sum(r['industry'] == 'tech' and r['counted'] == 'yes' for r in table('companies.tsv')))


def words(k):
    return dict(head=(f"{k['tech']} of {k['seats']} senators have", 'an ex-aide lobbying for AI or tech.'),
                big=f"{k['tech']}", under='of 100', drug=f"Drugmakers, counted the same way: {k['drug']} of 100.",
                foot=f"Senate of December 2026. Lobbying reports, July to September 2026: the {k['nt']} biggest spenders on lobbying in each industry. Without interns and fellows.")


def seats(cx, cy, r0, r1, rows, n):
    """n seats in a half circle, from left to right"""
    rad = [r0 + (r1 - r0) * i / (rows - 1) for i in range(rows)]
    per = [round(n * r / sum(rad)) for r in rad]
    per[-1] += n - sum(per)
    pts = [(math.pi - math.pi * j / (m - 1), r) for r, m in zip(rad, per) for j in range(m)]
    pts.sort(key=lambda t: (-t[0], t[1]))
    return [(cx + r * math.cos(a), cy - r * math.sin(a)) for a, r in pts]


def draw():
    from PIL import Image, ImageDraw, ImageFont
    k = numbers(); t = words(k)
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)

    def font(name, size, weight):
        f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
        v = []
        for q in f.get_variation_axes():
            a = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
            v.append(weight if 'eight' in a else min(max(size, q['minimum']), q['maximum']))
        f.set_variation_by_axes(v)
        return f
    serif = lambda s, w=640: font('newsreader.woff2', s, w)
    sans = lambda s, w: font('inter.woff2', s, w)

    def para(x, y, s, f, width, fill, lh):
        cur = ''
        for z in s.split() + [None]:
            q = (cur + ' ' + z).strip() if z else None
            if q is None or D.textlength(q, font=f) > width:
                D.text((x, y), cur, font=f, fill=fill); y += lh; cur = z
            else:
                cur = q
        return y
    s = 260
    while max(D.textlength(x, font=serif(s)) for x in t['head']) > W - 2 * mx:
        s -= 2
    y = 60
    for i, x in enumerate(t['head']):
        D.text((mx, y), x, font=serif(s), fill=RED if i == 0 else INK); y += round(s * 1.1)
    R = 66
    cy = y + 90 + 1250 + R
    # a big circle drawn four times too large and made smaller, so that the edges are smooth
    q = 4
    disc = {}
    for c in (RED, EMPTY):
        m = Image.new('L', (2 * R * q, 2 * R * q), 0); E = ImageDraw.Draw(m)
        E.ellipse((0, 0, 2 * R * q - 1, 2 * R * q - 1), fill=255)
        if c == EMPTY:
            E.ellipse((11 * q, 11 * q, 2 * R * q - 1 - 11 * q, 2 * R * q - 1 - 11 * q), fill=0)
        disc[c] = m.resize((2 * R, 2 * R), Image.LANCZOS)
    for i, (x, yy) in enumerate(seats(W // 2, cy, 590, 1250, 5, k['seats'])):
        c = RED if i < k['tech'] else EMPTY
        im.paste(c, (round(x) - R, round(yy) - R), disc[c])
    D.text((W // 2, cy - 100), t['big'], font=serif(400), fill=RED, anchor='ms')
    D.text((W // 2, cy + 20), t['under'], font=sans(110, 700), fill=INK, anchor='ms')
    y = cy + R + 80
    D.line((mx, y, W - mx, y), fill=INK, width=5); y += 45
    s = 130
    while D.textlength(t['drug'], font=sans(s, 700)) > W - 2 * mx:
        s -= 2
    D.text((mx, y), t['drug'], font=sans(s, 700), fill=INK); y += round(s * 1.5)
    y = para(mx, y, t['foot'], sans(62, 550), W - 2 * mx, SEC, 84)
    if y + 50 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 50))


def difference(im):
    """how many pixels of CARD.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return im.size[0] * im.size[1]
    r, g, b = ImageChops.difference(old, im).split()
    return im.size[0] * im.size[1] - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]


if __name__ == '__main__':
    card = draw()
    if '--write' in sys.argv:
        card.save(O / 'CARD.png', optimize=True); print('card written', card.size)
    else:
        n = difference(card); print(n, 'pixels differ'); print('card: FAIL' if n else 'card: PASS'); sys.exit(1 if n else 0)
