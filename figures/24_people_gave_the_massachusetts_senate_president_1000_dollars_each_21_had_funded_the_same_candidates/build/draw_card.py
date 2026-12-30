"""Draws CARD.png and two previews: 24 people as columns, what the campaigns kept of their money, and every gift of $500 or more to Karen Spilka in 2026 as a dot."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4600, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, GRAY, BAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#1d4e6b', '#b9b4a8', '#f3e6dc'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 25, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return d.textlength(s, font=font(size, w, serif))

    def slant(x, y, s, size, c=INK, w=600):
        f = font(size, w)
        wide, high = int(d.textlength(s, font=f))+6, int(size*1.35)
        g = Image.new('L', (wide, high), 0)
        ImageDraw.Draw(g).text((2, high//2), s, fill=255, font=f, anchor='lm')
        q = g.rotate(45, expand=True, resample=Image.BICUBIC)
        k = high/2*.7071
        im.paste(Image.new('RGB', q.size, c), (int(x-k), int(y-q.height+k)), q)

    def dash(x, y1, y2):
        y = y1
        while y < y2:
            d.line((x, y, x, min(y+22, y2)), fill=INK, width=6)
            y += 38
    P, D = table('the_24_people'), table('spilka_every_day_of_deposit_2026')
    need(len(P) == 24 and all(r['to_Karen_Spilka'] == '1000' for r in P), '24 people')
    t(L, 190, '24 people, $1,000 each, one deposit.', 204, 600, serif=True, width=RR-L)
    t(L, 392, '21 had funded the same candidates.', 204, 600, RUST, serif=True, width=RR-L)
    t(L, 486, 'Karen Spilka leads the Massachusetts Senate, which wants AI rules in a law due by January 5. The deposit is of December 16, 2026.', 58, 450, SEC, width=RR-L)
    d.line((L, 530, RR, 530), fill=INK, width=4)
    x0 = 1090
    cw = (RR-x0-60)/24
    X = {r['person']: x0+cw*(i+.5) for i, r in enumerate(P)}
    top = 1080
    short = {'Guidelight AI Standards': 'Guidelight AI Standards', 'Center for American Continuity': 'Center for Am. Continuity', 'Centre for Effective Altruism': 'Centre for Eff. Altruism', 'EcoLogical Solutions': 'EcoLogical'}
    t(L, 842, 'One column is one person.', 54, 700)
    t(L, 906, 'Above it: the employer as typed.', 50, 500, SEC)
    t(L, 970, 'In the cell: dollars. Empty: no gift found.', 50, 500, SEC)
    for r in P:
        e = r['employer_as_typed']
        known = e not in ('Not Employed', 'own name')
        slant(X[r['person']]-4, top-118, short.get(e, e), 42, INK if known else MUTE, 640 if known else 480)
        full = sum(r[k+'_gave'] != '0' for k in ('Wiener', 'Bores', 'Rutinel'))
        d.ellipse((X[r['person']]-38, top-100, X[r['person']]+38, top-24), fill=RUST if full else GRAY)
        t(X[r['person']], top-61, r['person'], 46, 760, '#ffffff', 'm', an='m')
    y = top
    rh = 122

    def row(name, small, total, cells, c, box=False):
        nonlocal y
        t(L, y+rh/2+2, name, 58, 680, width=620)
        t(L, y+rh/2+48, small, 41, 560, RUST if not box else SEC, width=640)
        t(x0-36, y+rh/2+20, f'${total:,.0f}', 56, 740, c, 'r')
        for q, v in cells.items():
            a = (X[q]-cw/2+5, y+7, X[q]+cw/2-5, y+rh-7)
            if v:
                d.rounded_rectangle(a, 16, fill=c)
                t(X[q], y+rh/2+15, f'{v:,.0f}', 34, 700, '#ffffff', 'm', width=cw-20)
            else:
                d.rounded_rectangle(a, 16, outline=RULE, width=3)
        y += rh
    row('Karen Spilka', 'Massachusetts Senate president', 24000, {r['person']: 1000 for r in P}, INK, True)
    y += 16
    t(L, y+58, 'BEFORE THAT: THREE CANDIDATES FOR CONGRESS, EACH A LAWMAKER BEHIND A STATE’S AI LAW', 50, 760)
    y += 84
    for k, name, small in (('Wiener', 'Scott Wiener', 'California’s AI law of 2025'), ('Bores', 'Alex Bores', 'New York’s AI law of 2025'), ('Rutinel', 'Manny Rutinel', 'Colorado’s AI law of 2024')):
        cells = {r['person']: float(r[k+'_kept']) for r in P}
        row(name, small, sum(cells.values()), cells, RUST)
    n = [sum(float(r[k+'_gave']) > 0 for k in ('Wiener', 'Bores', 'Rutinel')) for r in P]
    need((n.count(3), n.count(2), n.count(1), n.count(0)) == (17, 4, 0, 3), 'three, two, one, none')
    N = {r['campaigns_a_person_gave_500_dollars_or_more_to']: int(r['people_in_the_country']) for r in table('how_many_people_gave_to_the_three')}
    t(L, y+76, f'17 gave to all three, four to two. In the whole country only about 125 people gave $500 or more to all three.', 62, 720, RUST, width=RR-L)
    y += 124
    d.line((L, y, RR, y), fill=INK, width=4)
    # every gift of $500 or more
    t(L, y+88, 'Karen Spilka in 2026: every gift of $500 or more', 72, 740)
    w = t(L, y+154, 'One dot is one gift, one column one day of deposit.', 50, 500, SEC)
    x = L+w+50
    for c, s in ((RUST, 'had given $500 or more to one of the three'), (GRAY, 'had not')):
        d.ellipse((x, y+118, x+40, y+158), fill=c)
        x += 56+t(x+56, y+154, s, 50, 640, c if c == RUST else SEC)+50
    base = y+1170
    step = (RR-L)/len(D)
    r0 = 17.5
    first = 0
    month = ''
    for i, r in enumerate(D):
        cx = L+step*(i+.5)
        a, b = int(r['gifts_of_500_dollars_or_more']), int(r['from_people_who_had_given_500_dollars_or_more_to_wiener_bores_or_rutinel'])
        for j in range(a):
            cy = base-24-j*38
            d.ellipse((cx-r0, cy-r0, cx+r0, cy+r0), fill=RUST if j < b else GRAY)
        m = r['day_of_deposit'][5:7]
        if m != month:
            month = m
            d.line((cx-step/2+4, base+6, cx-step/2+4, base+58), fill=MUTE, width=3)
            t(cx-step/2+16, base+50, ('', 'Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.')[int(m)], 44, 600, SEC)
        if r['day_of_deposit'] < '2026-08-01':
            first += a
            need(b == 0, 'a gift of theirs before August')
        if r['day_of_deposit'] in ('2026-08-12', '2026-12-16'):
            q, e = (cx-step/2+20, 'l') if a == 11 else (cx, 'm')
            t(q, base-24-(a-1)*38-40, f'{b} of {a}', 62, 760, RUST, e)
            t(q, base-24-(a-1)*38-104, 'Aug. 12' if a == 11 else 'Dec. 16', 50, 640, INK, e)
    need(first == 119, f'before August {first}')
    d.line((L, base+4, RR, base+4), fill=INK, width=4)
    k = [i for i, r in enumerate(D) if r['day_of_deposit'] > '2026-07-30'][0]
    xx = L+step*k
    dash(xx, y+230, base)
    t(xx-26, y+290, 'July 24: the Senate votes for the AI rules', 50, 600, SEC, 'r')
    t(xx-26, y+354, 'July 30: six lawmakers are named to settle the law', 50, 600, SEC, 'r')
    t(L, y+470, f'January to July: {first} gifts, none from anybody who had given that much to one of the three', 66, 740, INK, width=xx-L-40)
    y = base+100
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+66, 'The three campaigns, Rutinel with the joint fund: gifts after refunds, to November 23, 2026. No record found says who asked for these gifts. $1,000 is the most one person may give there in a year.', 46, 500, SEC, width=RR-L)
    t(L, y+124, 'Ten of the 11 gifts of August 12 came from people at Anthropic, on another page. A deposit gathers about a week of card gifts. One of the 24 lists Anthropic.', 46, 500, SEC, width=RR-L)
    t(L, y+182, 'Sources   Massachusetts campaign finance office (OCPF), to December 28, 2026; Federal Election Commission; Massachusetts legislature.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+222)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
