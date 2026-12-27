"""Draws CARD.png out of the tables in ../tables and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, ACC2, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#e5a78f', '#cfc9ba'
COLOR = {'Anthropic': ACC, 'AI safety world': ACC2, 'everybody else': GREY}
W, H = 3600, 4300
mx = 110
KICK = "THE WEEK BEFORE ANTHROPIC'S ANSWER WAS DUE"
HEAD = ('Casar wanted Anthropic investigated.', 'Eight of its people maxed out to Casar.')
SUB = '$3,500 each, the most the law allows for one election, August 17 to 23, 2026.'
DAYS = (('Aug. 10', 'Rep. Greg Casar writes to Anthropic: "a full investigation"'), ('Aug. 21', 'eleven gifts of $3,500 start coming in, one after the other'), ('Aug. 24', "Anthropic's answer is due"), ('Sept. 3', 'Casar and Bernie Sanders announce a bill that would ban superintelligence'))
FOOT = ("What is fair: it's their own money, and it's legal. A company can't give to a campaign. No paper that we have says that anybody was asked to give or knew of the bill. Nine of the 14 gave to Daniel Biss of Illinois "
        "just before. On Sept. 2 Casar wrote to Anthropic again: \"Your response was insufficient.\" OpenAI got a letter, too. AI safety world: people who have worked at Anthropic or one of the field's groups, or paid one of its PACs. "
        "An hour: by the numbers that ActBlue gives its gifts, at that day's average pace.")
SOURCES = "Sources: Casar's report 2022695 and ActBlue's report 2034271 to the Federal Election Commission; the letters of Aug. 10, 2026; Sanders, Sept. 3, 2026."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    g = table('the_receipts.tsv')
    big = [i for i, r in enumerate(g) if float(r['dollars']) == 3500]
    run = 1
    while big[run] == big[0] + run:
        run += 1
    fri = sum(r['day'] == '2026-08-21' and float(r['dollars']) == 3500 for r in g)
    n = [int(r['actblue_number']) for r in table('the_actblue_numbers.tsv')]
    w = table('the_weeks.tsv')
    it = next(r for r in w if r['first_day'] == '2026-08-17')
    rest = [r for r in w if r is not it]
    s = table('the_signers.tsv')
    k = lambda rows, c: sum(int(r[c]) for r in rows)
    a, b = 'gifts_of_1000_or_more', 'from_the_AI_safety_world'
    d = dict(g=g, big=big, run=run, friday=fri, seven=(n[6] - n[0]) / 284258 * 24, weeks=w, week=(int(it[b]), int(it[a])), rest=(k(rest, b), k(rest, a), len(rest)),
             others=(k(s[1:], b), k(s[1:], a), len(s) - 1), matsui=(int(s[1][b]), int(s[1][a]), s[1]['member']), eight=sum(r['from'] == 'Anthropic' for r in table('the_14.tsv')))
    if (d['run'], d['friday'], d['week'], d['rest'], d['others'], d['matsui'], d['eight']) != (11, 10, (12, 14), (6, 229, 90), (2, 103, 23), (0, 22, 'Doris Matsui'), 8) or not .8 < d['seven'] < 1:
        raise ValueError(('the numbers of the card', {x: d[x] for x in d if x not in ('g', 'weeks')}))
    return d


def draw():
    from PIL import Image, ImageDraw, ImageFont
    d = numbers()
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
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > width:
                D.text((x, y), cur, font=f, fill=fill)
                y += lh
                cur = z
            else:
                cur = k
        D.text((x, y), cur, font=f, fill=fill)
        return y + lh

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    def bracket(x1, x2, y, t, fill):
        D.line((x1, y + 26, x1, y, x2, y, x2, y + 26), fill=fill, width=7)
        f = sans(56, 700)
        D.text((min((x1 + x2) / 2 - D.textlength(t, font=f) / 2, W - mx - D.textlength(t, font=f)), y - 78), t, font=f, fill=fill)

    D.text((mx, 80), KICK, font=sans(58, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    D.text((mx, 206), HEAD[0], font=serif(184), fill=INK)
    D.text((mx, 402), HEAD[1], font=serif(184), fill=ACCT)
    D.text((mx, 650), SUB, font=sans(64, 400), fill=SEC)
    # ---- the four days
    y = 790
    cw = (W - 2 * mx) / 4
    D.line((mx, y + 14, W - mx, y + 14), fill=INK, width=5)
    for i, (a, b) in enumerate(DAYS):
        x = mx + i * cw
        hot = i == 1
        D.ellipse((x, y, x + 28, y + 28), fill=ACC if hot else INK)
        D.text((x, y + 48), a, font=sans(60, 700), fill=ACCT if hot else INK)
        para(x, y + 126, b, sans(48, 400), cw - 60, SEC, 60)
    # ---- panel 1: the campaign's own receipts, in their order
    top = 1130
    title(top, "1  Casar's campaign numbers its gifts as they come in. Every one that it names, August 20 to 23")
    g = d['g']
    n = len(g)
    gap = 14
    bw = (W - 2 * mx - (n - 1) * gap) / n
    base, tall = 2060, 560
    for i, r in enumerate(g):
        x = mx + i * (bw + gap)
        h = max(8, round(float(r['dollars']) / 3500 * tall))
        D.rectangle((x, base - h, x + bw, base), fill=COLOR[r['from']])
    X = lambda i: mx + i * (bw + gap)
    a = d['big'][0]
    bracket(X(a), X(a + d['run'] - 1) + bw, base - tall - 176, f"{'eleven' if d['run'] == 11 else d['run']} people in a row, $3,500 each", ACCT)
    bracket(X(a), X(a + 6) + bw, base - tall - 44, 'seven in about an hour', INK)
    D.line((mx, base, W - mx, base), fill=INK, width=4)
    seen = {}
    for i, r in enumerate(g):
        seen.setdefault(r['day'], []).append(i)
    for q, ii in seen.items():
        x1, x2 = X(ii[0]), X(ii[-1]) + bw
        D.line((x1, base + 20, x2, base + 20), fill=MUT, width=5)
        t = {'20': 'Thu, Aug. 20', '21': 'Fri, Aug. 21', '22': 'Sat, Aug. 22', '23': 'Sun, Aug. 23'}[q[-2:]]
        f = sans(50, 600)
        D.text(((x1 + x2) / 2 - D.textlength(t, font=f) / 2, base + 36), t, font=f, fill=SEC)
    x = mx
    y = base + 126
    for c, t in ((ACC, 'Anthropic employees'), (ACC2, 'others from the AI safety world'), (GREY, 'everybody else')):
        D.rectangle((x, y + 4, x + 44, y + 48), fill=c)
        D.text((x + 62, y), t, font=sans(50, 600 if c != GREY else 400), fill=INK)
        x += 62 + D.textlength(t, font=sans(50, 600)) + 90
    # ---- panel 2: his 91 weeks
    top = 2360
    x2 = mx + 1900
    title(top, '2  Just a good week? No.', mx, x2)
    D.text((mx, top + 116), 'Gifts of $1,000 or more to Casar, week by week since January 2025', font=sans(50, 400), fill=SEC)
    w = d['weeks']
    base, tall = 2970, 330
    m = max(int(r['gifts_of_1000_or_more']) for r in w)
    hit = False
    bw2 = (x2 - mx) / len(w)
    for i, r in enumerate(w):
        x = mx + i * bw2
        v, s = int(r['gifts_of_1000_or_more']), int(r['from_the_AI_safety_world'])
        D.rectangle((x, base - v / m * tall, x + bw2 - 4, base), fill=GREY) if v else None
        D.rectangle((x, base - s / m * tall, x + bw2 - 4, base), fill=ACC) if s else None
        if r['first_day'] == '2026-08-17':
            hit = True
    if not hit:
        raise ValueError('the week')
    D.line((mx, base, x2, base), fill=INK, width=4)
    D.text((mx, base + 14), 'January 2025', font=sans(46, 400), fill=MUT)
    D.text((x2 - D.textlength('September 2026', font=sans(46, 400)), base + 14), 'September 2026', font=sans(46, 400), fill=MUT)
    f = sans(46, 700)
    D.text((x2 - D.textlength('Aug. 17 to 23', font=f), base - tall * 14 / m - 66), 'Aug. 17 to 23', font=f, fill=ACCT)
    y = base + 104
    D.text((mx, y), f"{d['week'][0]} of {d['week'][1]}", font=serif(170), fill=ACCT)
    para(mx, y + 196, 'that week, from the AI safety world', sans(52, 600), 860, INK, 62)
    D.text((mx + 1040, y), f"{d['rest'][0]} of {d['rest'][1]}", font=serif(170), fill=INK)
    para(mx + 1040, y + 196, f"in the {d['rest'][2]} other weeks", sans(52, 600), 860, INK, 62)
    # ---- panel 3: the others who signed
    x3 = x2 + 110
    title(top, '3  Did they just like the letter?', x3)
    y = para(x3, top + 116, f"Gifts of $1,000 or more to the {d['others'][2]} others on the letter, same week. Red: from the AI safety world.", sans(50, 400), W - mx - x3, SEC, 62) + 30
    k, r0, sp = d['others'][1], 21, 62
    per = int((W - mx - x3 + 20) // sp)
    for i in range(k):
        cx, cy = x3 + r0 + (i % per) * sp, y + r0 + (i // per) * 58
        D.ellipse((cx - r0, cy - r0, cx + r0, cy + r0), fill=ACC if i < d['others'][0] else GREY)
    y = base + 104
    D.text((x3, y + 14), f"{d['matsui'][0]} of {d['matsui'][1]}", font=serif(150), fill=ACCT)
    para(x3, y + 196, 'Doris Matsui, who led it with Casar', sans(52, 600), 600, INK, 62)
    D.text((x3 + 650, y + 14), f"{d['others'][0]} of 100+", font=serif(150), fill=INK)
    para(x3 + 650, y + 196, f"all {d['others'][2]} who signed with Casar", sans(52, 600), 640, INK, 62)
    # ---- the foot
    y = base + 460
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
