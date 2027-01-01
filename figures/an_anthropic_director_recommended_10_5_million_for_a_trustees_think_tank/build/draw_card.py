"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5200
mx = 110
KICK = "ANTHROPIC'S BOARD, ANTHROPIC'S TRUST AND THE THINK TANK RAND"
HEAD = ('An Anthropic director recommended', '$10.5 million. A trustee got to spend it.')
SUB = "It was for RAND, the think tank that the trustee ran. The director: Luke Muehlhauser, whose day job was at the donor. The trustee: Jason Matheny. The donor: Open Philanthropy, today Coefficient Giving, the group of early Anthropic investor Dustin Moskovitz and Cari Tuna."
FOOT = ("The money went to RAND, and it wasn't Anthropic's. The board chose the trustees, and Vox doesn't say how Luke Muehlhauser voted. The first papers here are of April 17, 2023 for the seat and of July 17, 2023 for the trustee. Both seats came without shares. Whether the senator got an answer isn't on record here.")
SOURCES = "Sources: Coefficient Giving's list of grants and archive of award pages; Good Ventures Foundation, tax return to June 30, 2023; Vox, July 17, 2023; Anthropic, Sept. 19, 2023; Luke Muehlhauser, April 17, 2023 and June 12, 2024; Senator Ted Cruz to RAND, Sept. 13, 2024, page 3."
QUOTES = (("The donor's page on the $10.5 million", ('Q1', 'Q2')), ("Anthropic on its first trustees", ('Q9',)), ("Vox on the seats that the trust was to fill", ('Q14',)))
MARKS = {'Q1': 'at the discretion of RAND president and CEO Jason Matheny', 'Q2': 'recommended by Luke Muehlhauser,', 'Q9': 'The Anthropic board chose these initial Trustees', 'Q14': 'and Muehlhauser will transition to the trust'}
MONTHS = 'January February March April May June July August September October November December'.split()


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def money(t):
    return int(t.strip('$').replace(',', ''))


def awards():
    return [(r['day_on_the_donors_list'], money(r['dollars']), r['title'], r['recommended_by'] == 'Luke Muehlhauser') for r in table('every_award_to_rand.tsv')]


def numbers():
    A, G = awards(), table('the_gifts.tsv')
    P = [money(r['paid_to_rand']) for r in table('paid_by_the_tax_returns.tsv') if r['year_to'] == '2023-06-30']
    if len(A) != 17 or sum(m for _, m, _, _ in A) != 86955751 or sum(m for _, m, _, l in A if l) != 26000000 or [money(r['dollars']) for r in G] != [m for _, m, _, l in A if l] or P.count(10500000) != 1:
        raise ValueError('the awards')
    return A


def shorten(t):
    """the long sentence on the trustees ends on the card after the interview process; dots show it"""
    a = ' to surface individuals'
    return t[:t.index(a)] + ' \u2026' if a in t else t


def draw():
    from PIL import Image, ImageDraw, ImageFont
    A = numbers()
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

    def quote(x, y, words, mark, width):
        """the words of a paper, cut at the end of a line of thought, with the marked words on yellow"""
        t = '\u201c' + shorten(words) + '\u201d'
        f, i, pos = serif(58, 500), t.index(mark), 0
        for line in wrap(t, f, width):
            j = t.index(line, pos)
            a, b = max(i, j), min(i + len(mark), j + len(line))
            if a < b:
                D.rectangle((x + D.textlength(line[:a - j], font=f) - 4, y + 4, x + D.textlength(line[:b - j], font=f) + 4, y + 66), fill='#ffe694')
            D.text((x, y), line, font=f, fill=INK)
            pos = j + len(line)
            y += 72
        return y

    y -= 40
    y = para(mx, y, SUB, sans(54, 500), full, SEC, 70) + 44

    # panel 1: every award
    title(y, '1  The 17 awards to RAND on the donor’s list: Muehlhauser recommended $26 million of $87 million')
    y += 124
    D.rectangle((mx, y + 8, mx + 48, y + 56), fill=ACCT)
    D.text((mx + 70, y), "recommended by Luke Muehlhauser, for RAND's president to spend", font=sans(52, 600), fill=ACCT)
    z = mx + 1880
    D.rectangle((z, y + 8, z + 48, y + 56), fill='#cfc9ba')
    D.text((z + 70, y), "by others, or the donor's older pages name nobody", font=sans(52, 600), fill=SEC)
    y += 92
    x0, k, rh, last = mx + 1620, 1330 / 16500000, 80, None
    for d, m, t, l in A:
        if d[:4] != last:
            D.line((mx, y, W - mx, y), fill=HAIR, width=3)
            D.text((mx, y + 9), d[:4], font=sans(54, 700), fill=INK)
            last = d[:4]
        D.text((mx + 180, y + 10), t, font=sans(52, 700 if l else 400), fill=ACCT if l else SEC)
        D.rectangle((x0, y + 13, x0 + max(6, round(m * k)), y + rh - 11), fill=ACCT if l else '#cfc9ba')
        lab = f'${m / 10 ** 6:.2f}'.rstrip('0').rstrip('.') + ' million' if m >= 1000000 else f'${m:,}'
        D.text((x0 + max(6, round(m * k)) + 24, y + 6), lab, font=sans(56, 700), fill=ACCT if l else INK)
        y += rh
    y += 44

    # panel 2: the year 2023
    import datetime
    title(y, '2  2023: the seat, the money and the trustee')
    y += 126
    d0, d1 = datetime.date(2023, 3, 1), datetime.date(2023, 12, 31)
    a0 = mx + 860
    px = lambda d: a0 + (datetime.date.fromisoformat(d) - d0).days / (d1 - d0).days * (W - mx - a0)
    top = y
    for i in range(3, 13):
        q = px(f'2023-{i:02d}-01')
        D.line((q, top, q, top + 372), fill=HAIR, width=3)
        D.text((q + 10, top + 376), MONTHS[i - 1][:4 if i == 9 else 3 if len(MONTHS[i - 1]) > 5 else 5], font=sans(48, 500), fill=MUT)
    row = lambda i: top + 12 + i * 122
    for i, (p, q) in enumerate((("Muehlhauser", "on Anthropic's board"), ("$10.5 million", 'for RAND'), ('Matheny, RAND\u2019s head,', "in Anthropic's trust"))):
        D.text((mx, row(i) - 6), p, font=sans(52, 700), fill=ACCT if i == 1 else INK)
        D.text((mx, row(i) + 48), q, font=sans(48, 500), fill=SEC)
    f = sans(48, 700)
    D.rectangle((px('2023-04-17'), row(0), W - mx, row(0) + 84), fill=INK)
    D.text((px('2023-04-17') + 26, row(0) + 13), 'by April 17, the first paper here, until May 2024', font=f, fill='#ffffff')
    D.rectangle((px('2023-04-06'), row(1), px('2023-06-30'), row(1) + 84), fill=ACCT)
    D.text((px('2023-04-06') + 22, row(1) + 13), 'paid by June 30: tax return', font=f, fill='#ffffff')
    q = px('2023-10-02')
    D.ellipse((q - 34, row(1) + 8, q + 34, row(1) + 76), outline=ACCT, width=12)
    D.text((q - 60 - D.textlength("October 2: the donor's list", font=f), row(1) + 13), "October 2: the donor's list", font=f, fill=ACCT)
    D.rectangle((px('2023-07-17'), row(2), px('2023-12-15'), row(2) + 84), fill=GREY)
    D.text((px('2023-07-17') + 26, row(2) + 13), 'named in Vox on July 17, left in December', font=f, fill='#ffffff')
    y = top + 372 + 104

    # panel 3: the papers
    title(y, '3  The board chose the trustees, and the trust was to fill the director\u2019s seat')
    y += 126
    Q = {r['id']: r['words'] for r in table('quotations.tsv')}
    cw, yy = (full - 120) // 3, y
    for c, (lab, ids) in enumerate(QUOTES):
        x, v = mx + c * (cw + 60), y
        D.text((x, v), lab, font=sans(48, 700), fill=INK)
        v += 78
        for n in ids:
            v = quote(x, v, Q[n], MARKS[n], cw) + 18
        yy = max(yy, v)
    y = yy + 26

    # panel 4: the senator
    title(y, '4  Senator Ted Cruz to Matheny in 2024: the letter doesn’t say who recommended it')
    y = photo(mx, y + 124, 'cruz_money.png', full) + 40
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
