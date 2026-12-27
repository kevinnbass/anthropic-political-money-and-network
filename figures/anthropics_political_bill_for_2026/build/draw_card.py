"""Draws CARD.png out of tables/the_bill.tsv, by_state_and_party.tsv, lobbying_washington.tsv, four_companies_lobbying_2026.tsv, left_out.tsv and who_runs_the_state.tsv, with the fonts in build/fonts.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from collections import defaultdict
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#cfc9ba'
BLUE, RED, SLATE = '#275a82', '#b04130', '#7d8b99'
W, H = 3600, 3220
mx, split, rx = 110, 2270, 2410
ONE = 100000
FIXED = "Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that its money can't be used to influence elections."
NATIONAL = "The parties' national groups for state elections"
usd = lambda v: f'${v:,.0f}'
tenth = lambda v: f'${int(v / 100000) / 10:g} million'      # cut, never rounded up


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    n = {}
    bill = {r['what']: float(r['dollars']) for r in table('the_bill.tsv')}
    n['pfa'], n['states'], n['lobby'] = (bill[k] for k in ('Announced for Public First Action', 'Parties, candidates and party groups in the states', 'Lobbying Washington'))
    n['other'] = bill['Ballot measures in California'] + bill['Other groups in the states']
    n['all'] = bill['Together']
    if abs(n['pfa'] + n['states'] + n['lobby'] + n['other'] - n['all']) > .01:
        raise ValueError('the four piles are not the sum')
    p = {r['place']: (float(r['democratic']), float(r['republican']), float(r['party_not_printed'])) for r in table('by_state_and_party.tsv')}
    if abs(sum(map(sum, p.values())) - n['states']) > .01:
        raise ValueError('the states are not the pile')
    run = {r['state']: r['who_runs_it'] for r in table('who_runs_the_state.tsv')}
    if run != {'California': 'Democrats', 'Tennessee': 'Republicans', 'Florida': 'Republicans'}:
        raise ValueError('who runs the state')
    tf = tuple(a + b for a, b in zip(p['Tennessee'], p['Florida']))
    rest = [v for k, v in p.items() if k not in (*run, NATIONAL)]
    n['places'] = [('California', 'Democrats run it', p['California'][:2]), ('Tennessee and Florida', 'Republicans run them', tf[:2]),
                   (f'{len(rest)} other states', '', (sum(v[0] for v in rest), sum(v[1] for v in rest))), ("The parties' national groups", 'for state elections', p[NATIONAL][:2])]
    w = 'no one two three four five six seven eight nine ten eleven twelve'.split()
    n['both'], n['rest'] = w[sum(v[0] > 0 and v[1] > 0 for v in rest)], w[len(rest)]
    y = defaultdict(float)
    for r in table('lobbying_washington.tsv'):
        y[r['year']] += float(r['dollars'])
    n['years'] = dict(y)
    if y['2026'] != n['lobby']:
        raise ValueError('the lobbying of 2026')
    n['firms'] = {r['company']: float(r['together']) for r in table('four_companies_lobbying_2026.tsv')}
    n['gopac'] = sum(float(r['dollars']) for r in table('left_out.tsv') if r['given_to_as_printed'] == 'GOPAC')
    n['squares'] = [round(n[k] / ONE) for k in ('pfa', 'states', 'lobby', 'other')]
    return n


def foot(n):
    return ("\"Announced\" isn't \"paid\". The gifts in the states are those in the registers up to the days on the page, with returned checks taken off, and the lobbying ends in September. "
            f"Four gifts of {usd(n['gopac'])} to the Republican group GOPAC, most likely Anthropic's, aren't in it. "
            f"It's legal, and other companies do it, too: for lobbying Washington in the same nine months Meta reported {usd(n['firms']['Meta'])} and Google {usd(n['firms']['Google'])}. "
            f"In {n['both']} of the {n['rest']} other states both parties got money.")


SOURCES = "Sources: Anthropic, Feb. 12 and July 21, 2026; lobbying reports at lda.gov; the campaign registers of 16 states; IRS Form 8872."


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

    def para(x, y, t, f, width, fill, lh):
        out, cur = [], ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if wide(k, f) > width:
                out.append(cur)
                cur = z
            else:
                cur = k
        for line in out + [cur]:
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    right = lambda x, y, t, f, fill: D.text((x - wide(t, f), y), t, font=f, fill=fill)
    D.text((mx, 85), 'WHAT ANTHROPIC PAID OR ANNOUNCED FOR POLITICS IN 2026', font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    D.text((mx, 207), "Anthropic's political bill for 2026:", font=serif(196), fill=INK)
    D.text((mx, 415), f"at least {tenth(n['all'])}.", font=serif(270), fill=ACCT)
    D.text((mx, 742), f"That's more than ${int(n['all'] / 365 / 1000)},000 a day. The company's own money, not that of the people who work there.", font=sans(64, 400), fill=SEC)
    top = 880
    D.line((mx, top, W - mx, top), fill=INK, width=5)
    # ---- panel 1, one square is $100,000
    D.text((mx, top + 28), '1  Where it goes', font=sans(66, 700), fill=INK)
    right(split, top + 44, 'One square is $100,000', sans(48, 400), MUT)
    cell = (split - mx) / 40
    y = top + 150
    piles = [(ACC, ACCT, tenth(n['pfa']), 'announced for Public First Action', FIXED), (SLATE, INK, tenth(n['states']), 'for parties, candidates and party groups in the states', ''),
             (SEC, INK, tenth(n['lobby']), 'for lobbying Washington, January to September', ''), (GREY, INK, tenth(n['other']), 'for ballot measures and other groups in the states', '')]
    for (fill, ink, big, what, more), k in zip(piles, n['squares']):
        for i in range(k):
            x0, y0 = mx + (i % 40) * cell, y + (i // 40) * cell
            D.rectangle((x0, y0, x0 + cell - 8, y0 + cell - 8), fill=fill)
        y += -(-k // 40) * cell + 20
        size = 150 if more else 104
        D.text((mx, y), big, font=serif(size), fill=ink)
        D.text((mx + wide(big, serif(size)) + 34, y + (66 if more else 38)), what, font=sans(60 if more else 54, 700), fill=INK)
        y += 190 if more else 148
        if more:
            y = para(mx, y, more, sans(52, 400), split - mx, SEC, 66)
        y += 40
    end1 = y
    # ---- panel 2, Democrats to the left, Republicans to the right
    rw = W - mx - rx
    D.text((rx, top + 28), '2  In its three biggest', font=sans(66, 700), fill=INK)
    D.text((rx + 71, top + 104), 'states it pays whoever', font=sans(66, 700), fill=INK)
    D.text((rx + 71, top + 180), 'runs them', font=sans(66, 700), fill=INK)
    mid = rx + rw / 2
    y = top + 290
    right(mid - 22, y, 'To Democrats', sans(50, 700), BLUE)
    D.text((mid + 22, y), 'To Republicans', font=sans(50, 700), fill=RED)
    y += 82
    y0, big = y, max(max(v) for *_, v in n['places'])
    for name, who, (a, b) in n['places']:
        D.text((rx, y), name, font=sans(50, 700), fill=INK)
        if who:
            D.text((rx + wide(name, sans(50, 700)) + 18, y + 3), who, font=sans(46, 400), fill=SEC)
        y += 66
        for v, s, c in ((a, -1, BLUE), (b, 1, RED)):
            if v:
                end = mid + s * (rw / 2) * v / big
                D.rectangle((min(mid, end), y, max(mid, end), y + 56), fill=c)
            t = usd(v)
            f = serif(66)
            (right(mid - 22, y + 72, t, f, c) if s < 0 else D.text((mid + 22, y + 72), t, font=f, fill=c)) if v else (right(mid - 22, y + 72, t, f, MUT) if s < 0 else D.text((mid + 22, y + 72), t, font=f, fill=MUT))
        y += 178
    # ---- panel 3, lobbying by year
    y += 14
    D.line((rx, y, W - mx, y), fill=INK, width=5)
    D.text((rx, y + 28), '3  Lobbying Washington', font=sans(66, 700), fill=INK)
    y += 136
    for yr, v in sorted(n['years'].items()):
        hot = yr == '2026'
        D.text((rx, y), yr, font=sans(54, 700), fill=ACCT if hot else SEC)
        if hot:
            D.text((rx + 160, y + 5), 'in nine months', font=sans(48, 400), fill=SEC)
        right(W - mx, y - 12, usd(v), serif(74), ACCT if hot else INK)
        D.rectangle((rx, y + 84, rx + rw * v / n['lobby'], y + 130), fill=ACC if hot else GREY)
        y += 166
    # ---- the foot
    y = max(end1, y) + 4
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, foot(n), sans(46, 400), W - 2 * mx, MUT, 60) + 8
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
