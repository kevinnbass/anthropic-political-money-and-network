"""Draws CARD.png: one dot is one person's gift. Every number comes out of tables/."""
import collections
import csv
import datetime as dt
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, RR = 3600, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY, BAND, YEL = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#b8b3a6', '#f3e6dc', '#ffe98a'
F = str(ROOT/'build/fonts')+'/'


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(F+('newsreader.woff2' if serif else 'inter.woff2'), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def table(n):
    with open(ROOT/'tables'/(n+'.tsv'), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def draw():
    im = Image.new('RGB', (W, 5000), PAPER)
    d = ImageDraw.Draw(im)
    tl = lambda s, z, w=550, serif=False: d.textlength(s, font=font(z, w, serif))

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, an='s'):
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return tl(s, size, w, serif)

    def dash(x, y1, y2):
        while y1 < y2:
            d.line((x, y1, x, min(y1+22, y2)), fill=INK, width=6)
            y1 += 38

    def dot(x, y, v, r=38):
        """full: $1,450; ring: $1,400; smaller sums: a small dot with its dollars"""
        v = int(v)
        if v < 1400:
            r = 24
            t(x, y-42, f'${v:,}', 50, 700, a='m')
        d.ellipse((x-r, y-r, x+r, y+r), fill=RUST)
        if v == 1400:
            d.ellipse((x-r+13, y-r+13, x+r-13, y+r-13), fill=PAPER)
    G, EV, P, M = table('the_18_gifts'), table('events'), table('people_of_one_employer_in_14_days'), {r['what']: r['number'] for r in table('the_whole_campaign')}
    main = [r for r in G if '2026-08-11' <= r['day'] <= '2026-09-04']
    before = [r for r in G if r['day'] < '2026-08-11']
    after = [r for r in G if r['day'] > '2026-09-04']
    money = lambda v: f"${sum(int(r['dollars']) for r in v):,}"
    ev = {r['day']: r['on the card'] for r in EV}
    # title
    a, b = 'Colorado’s attorney general was writing AI rules.', 'Anthropic’s people sent money.'
    z = 204
    while tl(a, z, 600, True) > RR-L:
        z -= 1
    t(L, 168, a, z, 600, serif=True)
    t(L, 350, b, 204, 600, RUST, serif=True)
    t(L, 462, 'Phil Weiser was also running for governor. These are all gifts to that campaign from people who list Anthropic as their employer.', 57, 450, SEC)
    x = L+t(L, 546, 'One dot is one person’s gift:', 57, 450, SEC)+66
    dot(x, 527, 1450)
    x += 60+t(x+60, 546, '$1,450, the most that the law allows', 57, 620)+66+60
    dot(x, 527, 1400)
    t(x+60, 546, '$1,400', 57, 620)
    d.line((L, 600, RR, 600), fill=INK, width=4)
    # panel 1
    x0, u = 640, 84
    X = lambda day: x0+u*(dt.date.fromisoformat(day)-dt.date(2026, 8, 11)).days
    xa, xs, top, bot, rowh = x0-u//2, X('2026-09-04')+u//2, 900, 1590, 100  # whole days, the last one to its end
    d.rectangle((xa, top, xs, bot), fill=BAND)
    w = t(xa+22, 686, 'August 11', 60, 740)
    t(xa+22+w+20, 686, ev['2026-08-11'], 58, 480, SEC)
    w = tl(ev['2026-09-04'], 58, 480)
    t(xs-22, 816, ev['2026-09-04'], 58, 480, SEC, 'r')
    t(xs-22-w-20, 816, 'September 4', 60, 740, a='r')
    later = [('2026-10-06', 'October 6', 'new draft', 2985), ('2026-10-26', 'October 26', 'comments close', 3150), ('2026-11-03', 'November 3', 'Weiser is elected', 3320), ('2026-11-19', 'November 19', 'rules adopted', 3490)]
    assert [r['day'] for r in EV if r['day'] > '2026-09-04'] == [q[0] for q in later]
    for i, (day, lab, what, x) in enumerate(later):
        dash(x, 1136, bot)
    for i, (day, lab, what, x) in enumerate(later):
        y, x2 = 1182+i*112, x-16
        wid = max(tl(lab, 50, 740), tl(what, 48, 480))
        d.rectangle((x2-wid-(8 if i == 0 else 26), y-46, x2+4, y+66), fill=PAPER)
        t(x2, y, lab, 50, 740, a='r')
        t(x2, y+52, what, 48, 480, SEC, 'r')
    # heads of the three spans
    t(L, 960, 'Before', 60, 720)
    t(L, 1022, 'from January 2025', 48, 500, SEC)
    t(L, 1100, f'{len(before)} person', 60, 740, RUST)
    t(L, 1170, money(before), 60, 740, RUST)
    t(xa+40, 1080, f'{len(main)} people', 168, 740, RUST)
    t(xa+40, 1260, money(main), 168, 740, RUST)
    t(xa+40, 1346, 'August 21 to September 3', 58, 560, SEC)
    t(xs+34, 960, 'After', 60, 720)
    t(xs+34, 1022, 'to December 3, 2026', 48, 500, SEC)
    t(xs+34, 1100, f'{len(after)} people, {money(after)}', 60, 740, RUST)
    dash(xa, 636, bot)
    dash(xs, 766, bot)
    c = collections.Counter()
    for g in sorted(main, key=lambda g: (g['day'], -int(g['dollars']))):
        dot(X(g['day']), bot-58-c[g['day']]*rowh, g['dollars'])
        c[g['day']] += 1
    dot(300, bot-50, before[0]['dollars'])
    d.line((L, bot, RR, bot), fill=INK, width=4)
    for x in (470, xs+70):  # the scale is broken here
        d.polygon(((x-26, bot+26), (x+6, bot-26), (x+40, bot-26), (x+8, bot+26)), fill=PAPER)
        d.line((x-26, bot+26, x+6, bot-26), fill=INK, width=5)
        d.line((x+8, bot+26, x+40, bot-26), fill=INK, width=5)
    t(300, bot+62, 'February 4', 50, 700, a='m')
    for k in range(25):
        day = dt.date(2026, 8, 11)+dt.timedelta(k)
        on = str(day) in c
        t(x0+u*k, bot+62, str(day.day), 50, 760 if on else 480, RUST if on else MUTE, 'm')
    t(x0, bot+122, 'August', 50, 560, SEC, 'm')
    t(X('2026-09-01'), bot+122, 'September', 50, 560, SEC, 'm')
    t(RR, bot+122, 'days not to scale', 48, 480, MUTE, 'r')
    # panel 2: the notice
    y = bot+166
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+82, 'The state’s notice of August 11: what comes by September 4 counts for the next draft', 72, 700)
    crop = Image.open(ROOT/'build/crops/notice_page_9.png').convert('RGB')
    mark = Image.new('RGB', crop.size, '#ffffff')
    md = ImageDraw.Draw(mark)
    s = 600/72
    for bx in ((427, 320.4, 504.5, 333.8), (71, 336.4, 525, 349.8), (71, 352.4, 206.5, 365.8)):
        md.rectangle(tuple(int(v*s)-o for v, o in zip(bx, (565, 2659, 565, 2651))), fill=YEL)
    crop = ImageChops.multiply(crop, mark)
    k = (RR-L-80)/crop.width
    crop = crop.resize((RR-L-80, round(crop.height*k)), Image.Resampling.LANCZOS)
    d.rectangle((L, y+122, RR, y+122+crop.height+50), fill='#ffffff', outline=RULE, width=4)
    im.paste(crop, (L+40, y+147))
    y += 122+crop.height+50+64
    # panel 3: employers
    d.line((L, y, RR, y), fill=INK, width=4)
    xm, y0 = 2230, y
    t(L, y+86, 'No other named employer had so many', 72, 700)
    t(L, y+154, 'People who gave Weiser $500 or more, busiest 14 days, 2025 and 2026', 52, 480, SEC)
    y1 = y+246
    rows = [q for q in P if int(q['people with $500 or more']) > 8]+[next(q for q in P if q['employer'] == n) for n in ('Google', 'OpenAI', 'Andreessen Horowitz')]
    for i, q in enumerate(rows):
        n = int(q['people with $500 or more'])
        yy = y1+i*86+(26 if i > 5 else 0)
        if i == 6:
            d.line((L, yy-58, xm-120, yy-58), fill=RULE, width=3)
        t(L, yy+18, q['employer'], 56, 700 if i == 0 else 560, RUST if i == 0 else INK)
        for j in range(n):
            d.ellipse((730+j*70, yy-29, 788+j*70, yy+29), fill=RUST if i == 0 else GRAY)
        t(730+n*70+14, yy+21, str(n), 60, 740, RUST if i == 0 else INK)
    bottom = y1+8*86+26+70
    # panel 4: California
    ca = next(r for r in table('californians_in_the_two_weeks') if r['gifts from this many dollars up'] == '500')
    al = next(r for r in table('californians_in_the_two_weeks') if r['gifts from this many dollars up'] == '1')
    n, m = (int(ca[k]) for k in ('people with an address in California', 'of them list Anthropic'))
    t(xm, y+86, f'{m} of these {n} Californians', 72, 700)
    t(xm, y+162, 'list Anthropic', 72, 700)
    t(xm, y+230, 'Gave $500 or more, August 21 to September 3', 52, 480, SEC)
    for j in range(n):
        d.ellipse((xm+j*74, y+266, xm+60+j*74, y+326), fill=RUST if j < m else GRAY)
    t(xm, y+396, f"Small gifts counted, too: {al['of them list Anthropic']} of {al['people with an address in California']}", 54, 560)
    d.line((xm, y+462, RR, y+462), fill=INK, width=4)
    # panel 5: the money
    y += 50
    t(xm, y+530, 'A small part of the money', 72, 700)
    tot, part = float(M['their dollars']), int(M['of it from the 17'])
    t(xm, y+598, 'What individuals gave Weiser in those 14 days', 52, 480, SEC)
    d.rectangle((xm, y+638, RR, y+708), fill=GRAY)
    d.rectangle((xm, y+638, xm+(RR-xm)*part/tot, y+708), fill=RUST)
    t(xm, y+784, f'${part:,}', 60, 740, RUST)
    t(RR, y+784, f'of ${tot:,.0f}, {part/tot:.0%}', 60, 700, a='r')
    d.line((xm-60, y0+36, xm-60, bottom-30), fill=RULE, width=4)
    # panel 6: the act, and what Weiser says
    y = bottom
    d.line((L, y, RR, y), fill=INK, width=4)
    xm = 1880
    d.line((xm-60, y+36, xm-60, y+470), fill=RULE, width=4)
    t(L, y+86, 'Only this office can enforce the AI law', 72, 700)
    t(L, y+154, 'Senate Bill 26-189, on AI in decisions on jobs, loans and homes', 52, 480, SEC)
    for i, r in enumerate(('“ENFORCEABLE EXCLUSIVELY', 'BY THE ATTORNEY GENERAL”')):
        w = tl(r[1:] if i == 0 else r[:-1], 90, 560, True)
        o = tl('“', 90, 560, True) if i == 0 else 0
        d.rectangle((L+o, y+218+i*114, L+o+w+8, y+218+i*114+100), fill=YEL)
        t(L, y+298+i*114, r, 90, 560, serif=True)
    t(xm, y+86, 'Weiser promises to be tougher than Polis', 72, 700)
    t(xm, y+154, 'On Big Tech. Jared Polis is the governor whom Weiser follows.', 52, 480, SEC)
    for i, r in enumerate(('“We’re going to be much more', 'aggressive and hold them', 'accountable.”')):
        t(xm, y+256+i*88, r, 82, 500, serif=True)
    t(xm+tl('accountable.”', 82, 500, True)+40, y+256+2*88, 'The Gazette, December 29, 2026', 48, 480, MUTE)
    y += 506
    d.line((L, y, RR, y), fill=INK, width=4)
    x8 = table('gifts_to_ai_lawmakers_in_two_other_states')[-1]['people of the 17']
    other = {r['what']: r['number'] for r in table('what_else_the_17_gave')}
    some = next(v for k, v in other.items() if k.startswith('with a gift'))
    xc = next(q for q in P if q['employer'] == 'Xcel Energy')['people with gifts of any size, busiest 14 days']
    for i, r in enumerate(('Each gift is personal. Nothing here ties them to the rules, or says that anybody asked for them. Weiser was heavily favored to win.',
                           'The office was to weigh all comments made by October 26 for the final rules, not only those made by September 4.',
                           f'From August 21 to September 3 at least {some} of the 17 gave to others, too, {x8} of the 17 to AI lawmakers in Massachusetts or Illinois.',
                           f'With small gifts counted, Xcel Energy had {xc} people. The State of Colorado and the University of Colorado also had more than 17.')):
        assert tl(r, 57, 500) < RR-L, r
        t(L, y+80+i*76, r, 57, 500, SEC)
    t(L, y+80+4*76+4, 'Sources: contribution files of Colorado, Massachusetts and Illinois, December 2026; Colorado Department of Law; The Gazette.', 50, 450, MUTE)
    y += 80+4*76+4-74-3*64
    return im.crop((0, 0, W, y+74+3*64+50))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
