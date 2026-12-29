"""Draws CARD.png out of the official portraits, the tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
RED, GREY = '#9a3e20', '#8b877d'
W, mx, gap = 3000, 90, 70
CW = (W - 2 * mx - gap) // 2
HEAD = ('Three of Congress\u2019s four leaders', 'have a former aide', 'working with Anthropic')
FOOT = 'Sources: Anthropic, Dec. 28, 2026; its lobbying report, Oct. 20, 2026; pay records of Congress.'


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def cells():
    """the four boxes, out of the table of leaders"""
    return [(r['portrait'], r['post_on_the_card'], r['leader'], r['old_job_on_the_card'], r['today_on_the_card'], r['tie_found'] == 'yes') for r in table('the_four_leaders.tsv')]


def draw():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (W, 3750), PAPER)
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

    s = 260
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    y = 50
    for t, c in zip(HEAD, (INK, INK, RED)):
        D.text((mx, y), t, font=serif(s), fill=c)
        y += round(s * 1.06)
    y += 90
    pw, ph, band = 600, 750, 270
    for i, (pic, post, who, job, now, tie) in enumerate(cells()):
        x = mx + (i % 2) * (CW + gap)
        top = y + (i // 2) * (ph + band + gap)
        c = RED if tie else GREY
        D.rectangle((x, top, x + CW, top + ph + band), fill='#ffffff')
        with Image.open(O / 'build' / 'portraits' / (pic + '.png')) as f:
            im.paste(f.convert('RGB'), (x, top))
        tx, tw = x + pw + 45, CW - pw - 75
        yy = para(tx, top + 150, post, sans(70, 650), tw, MUT, 86) + 20
        para(tx, yy, who, serif(158), tw, INK, 158)
        D.rectangle((x, top + ph, x + CW, top + ph + band), fill=c)
        z = 72
        while D.textlength(job, font=sans(z, 700)) > CW - 60:
            z -= 1
        D.text((x + CW // 2, top + ph + 76), job, font=sans(z, 700), fill='#ffffff', anchor='mm')
        D.text((x + CW // 2, top + ph + 182), now, font=sans(106, 800), fill='#ffffff', anchor='mm')
        D.rectangle((x, top, x + CW, top + ph + band), outline=c, width=8)
    y += 2 * (ph + band) + gap + 50
    y = para(mx, y, FOOT, sans(52, 600), W - 2 * mx, MUT, 66)
    if y + 40 > 3750:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 40))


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
