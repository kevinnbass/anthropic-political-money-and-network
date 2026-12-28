"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = "WHO SITS ON THE TASK FORCE ON AI OF THE NATIONAL CONFERENCE OF STATE LEGISLATURES"
HEAD = ('Anthropic and its people gave', 'to 13 of these 81 lawmakers.')
FOOT = ("It's legal. Counted: gifts to a lawmaker's own campaign from Anthropic or from people who list Anthropic as their employer. Bores ran for Congress, the sum is after refunds. The other 12 have $77,082, all since June 2026. Google, Amazon, Meta and Microsoft are sponsors, too. "
        "The list doesn't say since when Anthropic is one: not on Aug. 8, 2024, on it by Sept. 22, 2026. In November 2025 somebody from its policy team was on the program of a task force meeting as a speaker. The conference says that a sponsorship doesn't dictate what the task force discusses. Twelve States have no line in our table, so a gift there can be missing.")
SOURCES = "Sources: page of the task force, saved Nov. 25, 2026; registers of California, Georgia, Illinois, Massachusetts, South Carolina, Utah and Washington; reports of Alex Bores for NY to the Federal Election Commission."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: float(t.strip('$').replace(',', ''))
    A, T, C = table('the_81.tsv'), table('the_13.tsv'), table('five_sponsors_in_three_states.tsv')
    if len(A) != 81 or len({r['state'] for r in A}) != 34 or sum(r['money_from_anthropic_or_its_people'] == 'yes' for r in A) != 13 or len(T) != 13:
        raise ValueError('the 81 or the 13')
    if T[0]['lawmaker'] != 'Alex Bores' or T[0]['together'] != '$154,500' or round(sum(v(r['together']) for r in T[1:]), 2) != 77082.16 or sum(v(r['from_the_company']) > 0 for r in T) != 8 or sum(v(r['from_the_company']) for r in T) != 26000:
        raise ValueError('the sums')
    if [(r['company'], r['together']) for r in C] != [('Google', '$55,200'), ('Amazon', '$40,300'), ('Meta', '$24,000'), ('Anthropic', '$21,700'), ('Microsoft', '$1,450')]:
        raise ValueError('the five sponsors')
    return A, T, C


def draw():
    from PIL import Image, ImageDraw, ImageFont
    everybody, thirteen, five = numbers()
    val = lambda t: float(t.strip('$').replace(',', ''))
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

    # panel 1: a dot for every lawmaker, the thirteen with their sums
    NAVY = '#1f3b57'
    title(y, '1  One dot for each of the 81 state lawmakers, and what the 13 got for their campaigns')
    top = y + 150
    step, rad = 104, 40
    red = sum(val(r['from_the_company']) > 0 for r in thirteen)
    for k in range(81):
        cx, cy = mx + 44 + step * (k % 9), top + 44 + step * (k // 9)
        D.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=ACC if k < red else NAVY if k < 13 else '#d6d1c4')
    x0, xb, row = 1190, 2010, 74
    unit = (W - mx - 290 - xb) / 154500
    short = {'California': 'CA', 'Georgia': 'GA', 'Illinois': 'IL', 'Massachusetts': 'MA', 'New York': 'NY', 'South Carolina': 'SC', 'Utah': 'UT', 'Washington': 'WA'}
    for k, r in enumerate(thirteen):
        yy = top + row * k
        D.text((x0, yy), r['lawmaker'] + ', ' + short[r['state']] + (', co-chair' if r['lawmaker'] in ('Doug Fiefia', 'Cristina Castro') else ''), font=sans(52, 600), fill=INK)
        a, b = val(r['from_the_company']), val(r['from_people_who_work_there'])
        x = xb
        for q, col in ((a, ACC), (b, NAVY)):
            if q:
                D.rectangle((x, yy + 8, x + max(unit * q, 6), yy + 56), fill=col)
                x += max(unit * q, 6)
        D.text((x + 20, yy), f'${a + b:,.0f}', font=sans(52, 700), fill=INK)
    ky = top + row * 9 + 10
    for i, (col, t) in enumerate(((ACC, 'from the company, to eight of the 13'), (NAVY, 'from people who work there, only from them to five'))):
        D.rectangle((xb + 480, ky + 86 * i + 6, xb + 536, ky + 86 * i + 56), fill=col)
        para(xb + 560, ky + 86 * i, t, sans(48, 600), W - mx - xb - 540, SEC, 60)
    y = top + row * 13 + 54

    # panel 2: what a sponsor gets
    title(y, "2  What a sponsor gets, by the programs of 2026. Anthropic was one by September.")
    y += 128
    for name, label in (('table.png', 'Chicago, July 26, "Rapid Roundtables"'), ('round.png', 'San Diego, January 16')):
        D.text((mx, y), label, font=sans(50, 700), fill=ACCT)
        y += 74
        with Image.open(O / 'build' / 'crops' / name) as f:
            c = f.convert('RGB')
        w = full - 50
        k = min(w / c.size[0], 1.12)
        c = c.resize((round(c.size[0] * k), round(c.size[1] * k)), Image.LANCZOS)
        D.rectangle((mx, y, W - mx, y + c.size[1] + 40), fill='#ffffff', outline=HAIR, width=4)
        im.paste(c, (mx + 25, y + 20))
        y += c.size[1] + 40 + 34
    y += 20

    # panel 3: the other sponsors
    title(y, '3  What five sponsors themselves gave members from California, Illinois and Washington since 2025')
    y += 138
    u3 = 2300 / 55200
    for r in five:
        q = val(r['together'])
        own = r['company'] == 'Anthropic'
        D.text((mx, y), r['company'], font=sans(54, 700 if own else 500), fill=ACCT if own else INK)
        D.rectangle((mx + 420, y + 6, mx + 420 + max(u3 * q, 6), y + 60), fill=ACC if own else '#b9b3a4')
        D.text((mx + 420 + u3 * q + 24, y), r['together'], font=sans(54, 700), fill=ACCT if own else INK)
        y += 80
    y += 26
    y += 14
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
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
