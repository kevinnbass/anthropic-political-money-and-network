"""Draws CARD.png and three previews out of tables/ and the cut-outs in crops/."""
import csv
import re
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR, X2 = 3600, 5000, 100, 3500, 2330
LW = 2110
PAPER, INK, SEC, MUTE, RULE, RUST, PALE = '#faf9f5', '#141413', '#4a4843', '#77736a', '#d8d2c4', '#b23a14', '#e3b7a4'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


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

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 44, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.26, serif=True, mark=''):
        f, line = font(size, w, serif), ''

        def put(line, y):
            w = mark.split()
            m = [mark] if mark and mark in line else []
            for i in range(1, len(w)):  # the marked words run over the end of a line
                m += [k for k, ok in ((' '.join(w[:i]), line.endswith(' '+' '.join(w[:i]))), (' '.join(w[i:]), line.startswith(' '.join(w[i:])+' '))) if ok]
            if m:
                a = x+d.textlength(line[:line.index(m[0])], font=f)
                d.rectangle((a-6, y-size*.8, a+d.textlength(m[0], font=f)+6, y+size*.26), fill='#ffe88f')
            d.text((x, y), line, fill=c, font=f, anchor='ls')
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                put(line, y)
                line, y = z, y+size*lh
            else:
                line = (line+' '+z).strip()
        put(line, y)
        return y

    Q = {(r['document'], r['what']): r['exact words'] for r in table('quotations')}
    N = [(r['words'], int(r['in the ad'])) for r in table('word_counts')]
    ads = [r for r in table('the_ads') if r['company'] == 'Anthropic']
    pay = [[int(v.strip('$').replace(',', '')) for v in r['pay a year'].split(' to ')] for r in ads]
    need([r['day'] for r in ads] == ['2025-11-04', '2026-09-29'], 'the two ads')
    n = dict(N)

    t(L, 208, 'Anthropic is hiring its own pollster,', 206, 600, serif=True, width=RR-L)
    t(L, 424, f'for up to ${pay[1][1]:,} a year', 206, 600, RUST, serif=True)
    t(L, 540, 'The job ad of September 29, 2026, open on December 30: its own words, how often it says them, and the ad before it.', 60, 450, SEC, width=RR-L)
    d.line((L, 590, RR, 590), fill=INK, width=4)
    top = 690

    # left: the ad
    t(L, top, '1  In the ad you are “the general public”', 78, 780, width=LW)
    y = top+44
    x0, y0 = L, y
    parts = (('head', None), ('you', None), ('feeds', 'Where your answers go'), ('tests', 'What is tested on you'), ('rapid', 'When something happens'))
    crops = {}
    for k, _ in parts:
        with Image.open(ROOT/'build/crops'/(k+'.png')) as z:
            crops[k] = z.convert('RGB')
    total = 40
    for k, lab in parts:
        total += crops[k].height+(126 if lab else 34)
    total += 150
    d.rectangle((x0, y0, x0+LW, y0+total), fill='#bdb6a6')
    d.rectangle((x0+3, y0+3, x0+LW-3, y0+total-3), fill='#ffffff')
    y += 34
    for k, lab in parts:
        if lab:
            d.line((x0+32, y+6, x0+LW-32, y+6), fill=RULE, width=3)
            t(x0+32, y+78, lab, 54, 750, RUST)
            y += 96
        im.paste(crops[k], (x0+32, int(y)))
        y += crops[k].height+(30 if lab else 34)
        if k == 'head':
            y -= 6
    d.line((x0+32, y+6, x0+LW-32, y+6), fill=RULE, width=3)
    z = t(x0+32, y+112, 'The pay', 54, 750, RUST)
    t(x0+32+z+40, y+118, f'${pay[1][0]:,} to ${pay[1][1]:,} a year', 104, 700, serif=True)
    left_end = y0+total

    # right: three findings
    w2 = RR-X2
    t(X2, top, f'2  “Poll” {n["poll or polling"]} times,', 78, 780, width=w2)
    t(X2, top+92, f'“safe” {["zero", "one", "two", "three"][n["safe or safety"]]} times', 78, 780, width=w2)
    y = top+192
    k = (w2-110)/max(v for _, v in N)
    for lab, v in N:
        rust = lab.startswith('poll')
        t(X2, y, lab, 58, 600, INK)
        d.rectangle((X2, y+22, X2+v*k, y+84), fill=RUST if rust else '#8c877b')
        t(X2+v*k+22, y+76, str(v), 72, 750, RUST if rust else INK)
        y += 172
    t(X2, y-6, 'In the job description, down to the line on pay', 50, 450, SEC, width=w2)
    y += 56
    d.line((X2, y, RR, y), fill=INK, width=4)

    y += 98
    t(X2, y, '3  The second ad in a year', 78, 780, width=w2)
    y += 88
    k = w2/300000
    for r, (a, b) in zip(ads, pay):
        t(X2, y, {'2025-11-04': 'November 2025', '2026-09-29': 'September 2026'}[r['day']], 58, 600)
        t(RR, y, f'${a:,} to ${b:,}', 58, 600, a='r')
        d.rectangle((X2, y+22, X2+b*k, y+76), fill=PALE)
        d.rectangle((X2, y+22, X2+a*k, y+76), fill=RUST)
        y += 160
    t(X2, y-6, 'Dark: the lowest pay. Light: up to the highest.', 50, 450, SEC, width=w2)
    s = Q[('Job ad, Public Policy, Political Research', 'what the findings are for')]
    t(X2, y+104, 'The first ad said that the findings', 58, 600, width=w2)
    y = para(X2, y+186, '“'+s[s.index('inform'):]+'”', 70, w2, 480, lh=1.24, mark='paid media')+52
    d.line((X2, y, RR, y), fill=INK, width=4)

    y += 98
    t(X2, y, '4  If AI can’t be made safe,', 78, 780, width=w2)
    t(X2, y+92, 'it will “sound the alarm”', 78, 780, width=w2)
    t(X2, y+170, 'Anthropic, March 8, 2023', 50, 450, SEC, width=w2)
    y += 180
    s = Q[('Core Views on AI Safety: When, Why, What, and How', 'the alarm')]
    y = para(X2, y+90, '“'+s+'”', 64, w2, 480, lh=1.24, mark='to sound the alarm')
    y = para(X2, y+78, '“Pessimistic” is one of three scenarios.', 50, w2, 450, SEC, serif=False)
    print('left', left_end, 'right', y) if '--write' in sys.argv else None
    y = max(left_end, y+20)+50
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('Google and OpenAI have advertised jobs like it, in February and July 2025. An ad doesn’t show who was hired, which polls were made or what was asked.', SEC),
                   ('The ad also wants to know how people see the brand, and asks for “alignment with Anthropic’s safety mission”.', SEC),
                   ('Sources: Anthropic’s job board, read December 30, 2026; “Core Views on AI Safety”, March 8, 2023. Every address is on the page.', MUTE)):
        y += 70
        t(L, y, s, 50, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for name, p in pictures():
        p.save(ROOT/name)
        print(name, p.size)
