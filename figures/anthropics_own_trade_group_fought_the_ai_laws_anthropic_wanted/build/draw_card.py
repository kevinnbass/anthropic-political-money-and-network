"""Draws CARD.png out of tables/the_four_bills.tsv and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#d8d2c2'
GREEN, RED = '#2f6b4a', '#9a3e20'
W, H, MX = 3000, 4200, 100
HEAD = ('Anthropic\u2019s own trade group', 'fought the AI laws', 'Anthropic wanted')
COLUMNS = (('Anthropic', '', GREEN), ('TechNet', 'its trade group', RED))
FOOT = 'TechNet announced Anthropic as a member in June 2024.'
SOURCES = 'Sources: state papers of California, Illinois and Nebraska; TechNet.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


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

    s = 280
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * MX:
        s -= 2
    y = 60
    for t, c in zip(HEAD, (INK, RED, GREEN)):
        D.text((MX, y), t, font=serif(s), fill=c)
        y += round(s * 1.04)
    y += 80

    # two columns of answers on the right, the bills on the left
    pw, ph, gap = 540, 270, 50
    xs = (W - MX - 2 * pw - gap, W - MX - pw)
    for x, (name, under, c) in zip(xs, COLUMNS):
        D.text((x + pw // 2, y + 50), name, font=sans(104, 800), fill=c, anchor='mm')
        D.text((x + pw // 2, y + 150), under, font=sans(68, 650), fill=SEC, anchor='mm')
    y += 215
    for r in table('the_four_bills.tsv'):
        D.line((MX, y, W - MX, y), fill=HAIR, width=5)
        m = y + 30 + ph // 2
        D.text((MX, m - 62), r['card_place'], font=sans(92, 800), fill=INK, anchor='lm')
        D.text((MX, m + 58), f"{r['card_bill']}, {r['bill']}", font=sans(78, 600), fill=SEC, anchor='lm')
        for x, word, under, c in zip(xs, (r['card_anthropic'], r['card_technet']), ('', r['card_technet_under']), (GREEN, RED)):
            D.rounded_rectangle((x, y + 30, x + pw, y + 30 + ph), radius=36, fill=c)
            D.text((x + pw // 2, m - (38 if under else 0)), word, font=sans(150, 850), fill='#ffffff', anchor='mm')
            if under:
                D.text((x + pw // 2, m + 80), under, font=sans(62, 700), fill='#ffffff', anchor='mm')
        y += ph + 60
    D.line((MX, y, W - MX, y), fill=INK, width=6)
    f = 100
    while D.textlength(FOOT, font=sans(f, 700)) > W - 2 * MX:
        f -= 1
    D.text((MX, y + 45), FOOT, font=sans(f, 700), fill=INK)
    y += 45 + round(f * 1.5)
    D.text((MX, y), SOURCES, font=sans(54, 600), fill=MUT)
    y += 80
    if y + 45 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, y + 45))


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
