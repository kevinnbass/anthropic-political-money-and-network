"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5200
mx = 110
KICK = "ANTHROPIC'S BOARD, ANTHROPIC'S TRUST AND THE THINK TANK RAND, 2023 TO 2025"
HEAD = ('An Anthropic director recommended', "$10.5 million for a trustee's think tank.")
FOOT = ("The money went to RAND, and it wasn't Anthropic's. The board chose the trustees, and no paper that we have says how Luke Muehlhauser voted. The first papers that we have are of April 17, 2023 for the seat and of July 17, 2023 for the trustee. Muehlhauser says that the seat was unpaid and came without shares. Trustees got no shares, either. "
        "RAND's spokesperson spoke of initial recommendations for some provisions of the order, by the same letter. We found no answer to the senator. President Trump ended the order on January 20, 2025.")
SOURCES = "Sources: Coefficient Giving's archive of Open Philanthropy's award pages and its list of grants; Vox, July 17, 2023; Anthropic, May 28, 2021 and September 19, 2023; Luke Muehlhauser, April 17, 2023 and June 12, 2024; Senator Ted Cruz to RAND, September 13, 2024, page 3."
MONTHS = 'January February March April May June July August September October November December'.split()


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def gifts():
    v = lambda t: int(t.strip('$').replace(',', ''))
    return [(r['day'], v(r['dollars']), r['muehlhauser_and_anthropic'] == 'on the board') for r in table('the_gifts.tsv')]


def numbers():
    G = gifts()
    if [(d, m) for d, m, _ in G] != [('2023-04-06', 5500000), ('2023-10-02', 10500000), ('2024-04-05', 2500000), ('2024-07-01', 5000000), ('2025-05-31', 2500000)] or sum(m for _, m, b in G if b) != 13000000:
        raise ValueError('the gifts')


def draw():
    from PIL import Image, ImageDraw, ImageFont
    numbers()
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

    def wrap(t, f, width):
        out, cur = [], ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > width:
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

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    def mid(x, y, t, f, fill):
        D.text((x - D.textlength(t, font=f) / 2, y), t, font=f, fill=fill)

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 226
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.14)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y += round(s * 1.14) + 74

    full = W - 2 * mx

    def photo(x, y, name, w):
        with Image.open(O / 'build' / 'crops' / name) as f:
            p = f.convert('RGB')
        p = p.resize((round(w - 60), round((w - 60) * p.size[1] / p.size[0])), Image.LANCZOS)
        D.rectangle((x, y, x + w, y + p.size[1] + 60), fill=p.getpixel((2, p.size[1] - 3)), outline=HAIR, width=4)
        im.paste(p, (x + 30, y + 30))
        return y + p.size[1] + 60

    def arrow(x0, y0, x1, y1, col, w=16):
        import math
        t = math.atan2(y1 - y0, x1 - x0)
        D.line((x0, y0, x1 - 40 * math.cos(t), y1 - 40 * math.sin(t)), fill=col, width=w)
        D.polygon([(x1, y1), (x1 - 62 * math.cos(t - .45), y1 - 62 * math.sin(t - .45)), (x1 - 62 * math.cos(t + .45), y1 - 62 * math.sin(t + .45))], fill=col)

    # panel 1: the circle
    title(y, '1  The circle: who picked whom, and who recommended the money')
    y += 150
    bw, bh = 1180, 850
    xr = W - mx - bw
    for x, role, name, lines in ((mx, "On Anthropic's board", 'Luke Muehlhauser', ('Vox: \u201crepresents Series A', 'shareholders\u201d', '', 'Day job: AI policy money at', 'Open Philanthropy, the donor', 'group of Series A investor', 'Dustin Moskovitz')),
                                 (xr, 'Trustee of Anthropic', 'Jason Matheny', ('The trust was to fill most', "of the board's seats,", "Muehlhauser's among them", '', 'Day job: president of RAND,', 'which got the money \u201cto be', 'spent at the discretion of\u201d', 'its president'))):
        D.rectangle((x, y, x + bw, y + bh), fill='#ffffff', outline=HAIR, width=5)
        D.rectangle((x, y, x + bw, y + 112), fill=ACCT)
        D.text((x + 44, y + 20), role, font=sans(60, 700), fill='#ffffff')
        D.text((x + 44, y + 138), name, font=serif(118), fill=INK)
        yy = y + 306
        for l in lines:
            D.text((x + 44, yy), l, font=sans(56, 600), fill=SEC)
            yy += 72 if l else 26
    cx = (mx + bw + xr) / 2
    a, b = mx + bw + 30, xr - 30
    mid(cx, y + 4, 'The board chose the', sans(54, 700), INK)
    mid(cx, y + 68, 'first five trustees', sans(54, 700), INK)
    arrow(a, y + 164, b, y + 164, INK, 16)
    mid(cx, y + 208, 'The trust was to fill', sans(54, 700), INK)
    mid(cx, y + 272, "Muehlhauser's seat", sans(54, 700), INK)
    arrow(b, y + 368, a, y + 368, INK, 16)
    mid(cx, y + 432, '$10.5 million', serif(134), ACCT)
    mid(cx, y + 596, 'for RAND, October 2, 2023', sans(54, 700), INK)
    arrow(a, y + 694, b, y + 694, ACCT, 24)
    mid(cx, y + 734, '\u201crecommended by', sans(50, 600), SEC)
    mid(cx, y + 792, 'Luke Muehlhauser\u201d', sans(50, 600), SEC)
    y += bh + 66

    # panel 2: the gifts in time
    title(y, '2  Muehlhauser recommended $13 million for RAND while on the board, and more around it')
    y += 150
    import datetime
    d0 = datetime.date(2023, 3, 1)
    d1 = datetime.date(2025, 7, 1)
    px = lambda d: mx + 640 + (datetime.date.fromisoformat(d) - d0).days / (d1 - d0).days * (full - 640)
    for i, (lab, a, b, col) in enumerate((("Muehlhauser on the board", '2023-04-17', '2024-05-28', INK), ("Matheny in Anthropic's trust", '2023-07-17', '2023-12-15', GREY))):
        yy = y + i * 92
        D.text((mx, yy + 4), lab, font=sans(48, 600), fill=SEC)
        D.rectangle((px(a), yy, px(b), yy + 62), fill=col)
    base = y + 660
    for d, m, on in gifts():
        x = px(d)
        h = 300 * m / 10500000
        D.rectangle((x - 62, base - h, x + 62, base), fill=ACCT if on else '#dcb7a4')
        lab = f'${m / 10 ** 6:.1f}'.replace('.0', '') + 'M'
        mid(x - (52 if m == 10500000 else 0), base - h - 74, lab, sans(58, 700), INK)
        mid(x, base + 20, datetime.date.fromisoformat(d).strftime('%b ') + str(int(d[8:])), sans(48, 600), SEC)
        mid(x, base + 76, d[:4], sans(48, 600), MUT)
    D.text((mx, base - 190), 'For RAND, recommended', font=sans(48, 600), fill=SEC)
    D.text((mx, base - 126), 'by Muehlhauser', font=sans(48, 600), fill=SEC)
    D.text((mx, base - 62), 'dark: on the board that day', font=sans(44, 600), fill=ACCT)
    D.line((mx, base, W - mx, base), fill=GREY, width=5)
    e = px('2023-10-30')
    D.line((e, y + 210, e, base), fill=INK, width=7)
    D.text((e + 24, y + 210), "October 30, 2023: Biden's order on AI", font=sans(50, 700), fill=INK)
    y = base + 184

    # panel 3: the senator
    title(y, '3  Senator Ted Cruz to Matheny, September 13, 2024')
    y = photo(mx, y + 134, 'cruz_order.png', full) + 26
    y = photo(mx, y, 'cruz_money.png', full) + 24
    y = para(mx, y, 'The letter names the trust and the $16 million. It doesn\'t name the director who had recommended it.', sans(56, 600), full, SEC, 74) + 40
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(48, 400), W - 2 * mx, MUT, 62) + 8
    y = para(mx, y, SOURCES, sans(48, 600), W - 2 * mx, SEC, 62)
    print('the last line ends at', round(y), 'of', H)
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
