"""Draws CARD.png out of the tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from decimal import Decimal
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT = '#faf9f5', '#141413', '#4a4843', '#77736a'
GREEN, RED = '#2f6b4a', '#9a3e20'
W, H, mx = 3000, 2860, 110
HEAD = ('Anthropic\u2019s people gave Republicans', '$0 before 2025. Since then: {}.')
LEFT = ('2021 to 2024', '$118,000 to all others')
RIGHT = ('2025 and 2026', 'to November 23')
FOOT = 'Gifts to Republican candidates, their funds and the party, from people who list Anthropic as their employer. It\u2019s their own money, not the company\u2019s.'
MORE = 'Democrats got {} since 2025.'
SOURCES = 'Source: Federal Election Commission, every itemized gift.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x, strict=True)) for x in lines[1:]]


def total(name, side):
    return sum((Decimal(r['dollars']) for r in table(name) if r['side'] == side), Decimal(0))


def million(x):
    return f'${x / 10**6:.1f} million'


def numbers():
    """the three numbers on the card, out of the tables"""
    before = total('gifts_before_2025.tsv', 'Republican')
    if before != 0 or any(r['side'] == 'Republican' for r in table('gifts_before_2025.tsv')):
        raise ValueError('a Republican line before 2025')
    return '$0', million(total('gifts_since_2025.tsv', 'Republican')), million(total('gifts_since_2025.tsv', 'Democratic'))


def draw():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)
    cache = {}

    def font(name, size, weight):
        if (name, size, weight) not in cache:
            f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
            v = []
            for q in f.get_variation_axes():
                n = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
                v.append(weight if 'eight' in n else min(max(size, q['minimum']), q['maximum']))
            f.set_variation_by_axes(v)
            cache[name, size, weight] = f
        return cache[name, size, weight]

    serif = lambda s, w=640: font('newsreader.woff2', s, w)
    sans = lambda s, w: font('inter.woff2', s, w)

    def para(x, y, t, f, width, fill, lh):
        cur = ''
        for z in t.split() + [None]:
            k = (cur + ' ' + z).strip() if z else None
            if k is None or D.textlength(k, font=f) > width:
                D.text((x, y), cur, font=f, fill=fill)
                y += lh
                cur = z
            else:
                cur = k
        return y

    zero, since, dem = numbers()
    head = (HEAD[0], HEAD[1].format(since))
    s = 240
    while max(D.textlength(t, font=serif(s)) for t in head) > W - 2 * mx:
        s -= 2
    D.text((mx, 70), head[0], font=serif(s), fill=INK)
    y = 70 + round(s * 1.14)
    D.text((mx, y), head[1], font=serif(s), fill=RED)
    y += round(s * 1.14) + 90

    # two columns on one ground line
    base, cw = 2150, 1150
    x1, x2 = mx + 110, W - mx - 110 - cw
    D.rectangle((x2, y, x2 + cw, base), fill=RED)
    D.text((x2 + cw // 2, (y + base) // 2 - 70), since.split()[0], font=serif(420, 700), fill='#ffffff', anchor='mm')
    D.text((x2 + cw // 2, (y + base) // 2 + 190), since.split()[1], font=serif(210, 640), fill='#ffffff', anchor='mm')
    D.text((x1 + cw // 2, base - 95), zero, font=serif(560, 700), fill=INK, anchor='ms')
    D.line((mx, base, W - mx, base), fill=INK, width=10)
    for x, (a, b) in ((x1, LEFT), (x2, RIGHT)):
        D.text((x + cw // 2, base + 85), a, font=sans(104, 750), fill=INK, anchor='mm')
        D.text((x + cw // 2, base + 190), b, font=sans(74, 550), fill=SEC, anchor='mm')
    y = base + 290
    y = para(mx, y, FOOT, sans(68, 550), W - 2 * mx, SEC, 90)
    y = para(mx, y, MORE.format(dem), sans(68, 700), W - 2 * mx, INK, 90) + 14
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, MUT, 60)
    if y + 45 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 45))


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
        print('card written', card.size)
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
