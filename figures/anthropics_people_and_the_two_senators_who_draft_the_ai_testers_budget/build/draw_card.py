"""Draws CARD.png out of the tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 4700
mx = 110
KICK = "THE OFFICE THAT TESTS AI FOR THE GOVERNMENT, AND THE MONEY OF ANTHROPIC'S PEOPLE"
HEAD = ("Two senators draft the tester's budget.", "Anthropic's people gave them $114,000.")
SUB = 'Jerry Moran and Chris Van Hollen are the two heads of the Senate panel that drafts the budget for the testing office. Gifts of people to the two, by the employer that the reports print, January 2025 to September 2026.'
BARS = ('Anthropic', 'Southwest Airlines', 'Oracle', 'AMD', 'Apple', 'Amazon', 'Meta', 'Microsoft', 'Google', 'OpenAI', 'Nvidia')
NOTE = {'Anthropic': 'number one of all companies', 'Southwest Airlines': 'number two of all companies'}
FOOT = ("It's their own money, and it's legal. Nothing shows that a gift had to do with the budget. The White House asked for $27 million, more than the panel's draft, and OpenAI wants more for the office, too. The firm's reports don't say which office the lobbying was about, and none of Anthropic's own three reports of 2026 names it. The letter of May 2025 went to two more senators, too. "
        "The draft isn't a law yet. Neither senator was up for election in 2026, and 35 others who weren't up got money from Anthropic's people, too. PACs of Amazon, Microsoft and Google gave the two $21,500.")
SOURCES = "Sources: 63 reports to the Federal Election Commission; lobbying reports of 2026; the panel's statement of November 2026; Nextgov, December 17, 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def dollars(t):
    return int(t.strip('$').replace(',', ''))


def numbers():
    co, ten, top = {r['company']: r for r in table('by_company.tsv')}, table('the_ten_gifts.tsv'), table('the_first_eight.tsv')
    a = co['Anthropic']
    by = {s: sum(dollars(r['dollars']) for r in ten if r['senator'] == s) for s in ('Jerry Moran', 'Chris Van Hollen')}
    if (a['together'], a['people'], by) != ('$114,000', '8', {'Jerry Moran': 30000, 'Chris Van Hollen': 84000}) or len(ten) != 10 or [top[0]['dollars'], top[1]['dollars']] != ['$114,000', '$63,250']:
        raise ValueError('the numbers of the card')
    return co


def draw():
    from PIL import Image, ImageDraw, ImageFont
    co = numbers()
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

    def title(y, t):
        D.line((mx, y, W - mx, y), fill=INK, width=5)
        D.text((mx, y + 26), t, font=sans(62, 700), fill=INK)

    def box(x, y, x2, y2, head, body, fill, ink, edge=None):
        D.rectangle((x, y, x2, y2), fill=fill, outline=edge, width=5 if edge else 0)
        yy = para(x + 34, y + 26, head, sans(56, 700), x2 - x - 60, ink, 68) + 4
        return para(x + 34, yy, body, sans(48, 400), x2 - x - 60, ink, 60)

    def arrow(pts, fill, w=12):
        D.line(pts, fill=fill, width=w, joint='curve')
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        s = 28
        if xa == xb:
            q = 1 if yb > ya else -1
            D.polygon((xb - s, yb - q * 6, xb + s, yb - q * 6, xb, yb + q * 40), fill=fill)
        else:
            q = 1 if xb > xa else -1
            D.polygon((xb - q * 6, yb - s, xb - q * 6, yb + s, xb + q * 40, yb), fill=fill)

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 200
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.12)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y = para(mx, y + round(s * 1.4), SUB, sans(54, 400), W - 2 * mx, SEC, 72) + 40

    # panel 1: who gave to the two
    title(y, '1  What the people of each company gave to the two')
    yy = y + 134
    xb, full = mx + 700, W - 2 * mx - 700 - 1180
    for n in BARS:
        r = co[n]
        v, hot = dollars(r['together']), n == 'Anthropic'
        big = n in NOTE
        D.text((mx, yy), n, font=sans(54, 700 if big else 500), fill=ACCT if hot else INK)
        b = round(v / 114000 * full)
        if v:
            D.rectangle((xb, yy + 6, xb + max(b, 5), yy + 60), fill=ACC if hot else GREY)
        t = r['together'] if v else '$0'
        D.text((xb + b + 24, yy), t, font=sans(54, 700), fill=ACCT if hot else INK)
        x = xb + b + 24 + D.textlength(t, font=sans(54, 700)) + 26
        if v:
            p = 'one person' if r['people'] == '1' else r['people'] + ' people'
            D.text((x, yy + 3), p + (', ' + NOTE[n] if big else ''), font=sans(48, 400), fill=SEC)
        yy += 82
    y = yy + 34

    # panel 2: who gives, who drafts, who tests
    title(y, '2  Who gives, who drafts, who tests')
    t0 = y + 150
    w1, w2, w3 = 960, 1010, 900
    x1, x2, x3 = mx, mx + w1 + 255, W - mx - w3
    hb = 330
    box(x1, t0, x1 + w1, t0 + hb, "Anthropic's people", 'Eight of them, their own money, all of it from April 15 to September 30, 2026.', ACC, '#ffffff')
    box(x2, t0, x2 + w2, t0 + hb, 'The two senators', 'Moran chairs the panel, a Republican. Van Hollen is the top Democrat and will probably chair it from January.', INK, '#ffffff')
    box(x3, t0, x3 + w3, t0 + hb, 'The testing office', 'CAISI, since September 2026 CAISSI. It has $11 million a year now.', SOFT, INK, ACC)
    m = t0 + 165
    arrow(((x1 + w1 + 12, m), (x2 - 52, m)), ACC)
    arrow(((x2 + w2 + 12, m), (x3 - 52, m)), INK)
    middle = (x2 + w2 + x3) / 2 - 20
    D.text((middle - D.textlength('budget', font=sans(46, 600)) / 2, m - 80), 'budget', font=sans(46, 600), fill=INK)
    f = sans(46, 700)
    for k, t in enumerate(('$30,000', '$84,000')):
        D.text(((x1 + w1 + x2) / 2 - D.textlength(t, font=f) / 2, m - 146 + k * 170), t, font=f, fill=ACCT)
    for k, t in enumerate(('Moran', 'Van Hollen')):
        g = sans(40, 500)
        D.text(((x1 + w1 + x2) / 2 - D.textlength(t, font=g) / 2, m - 92 + k * 170), t, font=g, fill=SEC)
    t1, hc = t0 + hb + 190, 400
    box(x1, t1, x1 + w1, t1 + hc, 'Anthropic, the company', 'May 2025: signs a letter to the two, with 23 others, for more money for the office\'s agency. 2026: pays a lobbying firm $60,000 a quarter.', '#ffffff', INK, GREY)
    box(x2, t1, x2 + w2, t1 + hc, "The panel's draft, November 2026", 'The office would get "no less than $25,000,000" for 2027, more than twice what it has.', '#ffffff', INK, GREY)
    m1 = t1 + 165
    lab = 'lobbies the Senate on "artificial intelligence" in the budget for 2027, no senator named'
    arrow(((x1 + w1 / 2, t1 - 6), (x1 + w1 / 2, t1 - 95), (x2 + 130, t1 - 95), (x2 + 130, t0 + hb + 52)), GREY, 9)
    D.text((x1 + w1 / 2 + 30, t1 - 80), lab, font=sans(42, 500), fill=SEC)
    arrow(((x2 + w2 + 12, m1), (x3 + w3 / 2, m1), (x3 + w3 / 2, t0 + hb + 52)), INK, 9)
    para(x3 + w3 / 2 + 34, t0 + hb + 74, 'would be more money', sans(46, 600), 400, INK, 56)
    yb = t1 + hc + 95
    arrow(((x3 + w3 - 70, t0 + hb + 8), (x3 + w3 - 70, yb), (x1 + w1 / 2, yb), (x1 + w1 / 2, t1 + hc + 52)), ACC, 9)
    t = "tests Anthropic's AI before it comes out"
    D.text((x2 + 60, yb + 16), t, font=sans(50, 700), fill=ACCT)
    y = yb + 120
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
