"""Draws CARD.png and two previews: the seven people who gave to Cotton, Maloy and Blackburn in 2026, one row a person, by day."""
import csv
import sys
from datetime import date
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

    def dash(x, y1, y2, c=INK):
        y = y1
        while y < y2:
            d.line((x, y, x, min(y+22, y2)), fill=c, width=6)
            y += 38
    G, P, N, A = table('every_gift_of_the_seven_2026'), table('the_seven_people'), table('how_many_people_gave_to_the_three'), table('the_ads')
    need((len(G), len(P), sum(float(r['dollars']) for r in G)) == (22, 7, 117300), 'the seven')
    C = {'Tom Cotton': (RUST, '#f3e6dc'), 'Celeste Maloy': (BLUE, '#e3ebef'), 'Marsha Blackburn': (INK, '#e8e5dc')}
    need([r['order'] for r in P if r['employer'] == 'Anthropic'] == ['Cotton, Maloy, Blackburn']*5, 'the order')
    n = {r['gave_500_dollars_or_more_in_2026_to']: int(r['people']) for r in N}
    everybody, two = sum(n.values()), n['Cotton and Maloy']+n['Cotton and Blackburn']+n['Maloy and Blackburn']
    need((everybody, two, n['all three']) == (3143, 38, 7), 'the country')
    t(L, 190, 'Seven people funded Cotton, Maloy, Blackburn.', 196, 600, serif=True, width=RR-L)
    t(L, 386, 'All seven work in AI.', 196, 600, RUST, serif=True, width=RR-L)
    t(L, 480, f'In 2026 {everybody:,} people gave $500 or more to at least one of the three. Only seven gave to all three. None of them lives in the three states.', 58, 450, SEC, width=RR-L)
    d.line((L, 526, RR, 526), fill=INK, width=4)
    a0, a1 = date(2026, 4, 24), date(2026, 7, 1)
    x0, x1 = 1130, 2860
    pos = lambda s: x0+(x1-x0)*(date.fromisoformat(s)-a0).days/(a1-a0).days
    top, rh = 960, 196
    end = top+7*rh
    for who, a, b, s1, s2 in (('Tom Cotton', '2026-04-29', '2026-05-20', 'April 29-May 20', 'Senate, Arkansas'), ('Celeste Maloy', '2026-06-10', '2026-06-18', 'June 10-18', 'House, Utah'), ('Marsha Blackburn', '2026-06-23', '2026-06-29', 'June 23-29', 'for governor, Tennessee')):
        c, soft = C[who]
        xa, xb = pos(a)-52, pos(b)+52
        d.rectangle((xa, top, xb, end), fill=soft)
        cx, al = (xa+xb)/2, 'm'
        if who == 'Celeste Maloy':
            cx, al = xb-20, 'r'
        if who == 'Marsha Blackburn':
            cx, al = xa+20, 'l'
        t(cx, 640, {'Tom Cotton': '1', 'Celeste Maloy': '2', 'Marsha Blackburn': '3'}[who], 72, 800, c, al)
        t(cx, 726, who, 70, 760, c, al)
        t(cx, 788, s2, 50, 560, SEC, al)
        t(cx, 846, s1, 50, 680, INK, al)
        d.rectangle((xa, 880, xb, 892), fill=c)
    t(L, 726, 'One row is one person.', 56, 720)
    t(L, 788, 'Employer as printed.', 50, 500, SEC)
    t(L, 846, 'One dot is a day’s gift.', 50, 500, SEC)
    t(RR, 846, 'together', 50, 500, SEC, 'r')
    y = top
    for r in P:
        d.line((L, y, RR, y), fill=RULE, width=3)
        hot = r['employer'] == 'Anthropic'
        m = y+rh/2+10
        d.ellipse((L, m-40, L+80, m+40), fill=INK)
        t(L+40, m+1, r['person'], 48, 780, '#ffffff', 'm', an='m')
        t(L+110, m-2, r['employer'], 60, 740 if hot else 620, width=620)
        t(L+110, m+50, r['state'], 42, 500, SEC)
        g = [x for x in G if x['person'] == r['person']]
        inside = [x for x in g if a0 <= date.fromisoformat(x['day']) <= a1]
        xs = [pos(x['day']) for x in inside]+[x0-150 for x in g if date.fromisoformat(x['day']) < a0]+[3110 for x in g if date.fromisoformat(x['day']) > a1]
        d.line((min(xs), m, max(xs), m), fill=GRAY, width=8)
        for x in inside:
            q = pos(x['day'])
            c = C[x['politician']][0]
            d.ellipse((q-34, m-34, q+34, m+34), fill=c)
            s = f'${float(x["dollars"]):,.0f}'
            if x['politician'] == 'Marsha Blackburn' and r['person'] in 'EG':
                t(q+(34 if r['person'] == 'G' else 0), m-52, s, 46, 700, c, 'm')
            elif x['politician'] == 'Marsha Blackburn':
                t(q+50, m+17, s, 50, 700, c)
            else:
                t(q, m-52, s, 46, 700, c, 'm')
        for x in g:
            if x in inside:
                continue
            c = C[x['politician']][0]
            e = date.fromisoformat(x['day'])
            word = f'{e:%B} {e.day}'
            if e < a0:
                q = x0-150
                d.ellipse((q-34, m-34, q+34, m+34), fill=c)
                t(q, m-52, f'${float(x["dollars"]):,.0f}', 46, 700, c, 'm')
                t(q, m+80, word, 38, 560, SEC, 'm')
        late = [x for x in g if date.fromisoformat(x['day']) > a1]
        if late:
            need({x['politician'] for x in late} == {'Tom Cotton'}, 'late gifts')
            for i, x in enumerate(late):
                q = 3110+(i-(len(late)-1)/2)*150
                d.ellipse((q-34, m-34, q+34, m+34), fill=RUST)
                t(q, m-52, f'${float(x["dollars"]):,.0f}', 40, 700, RUST, 'm')
                e = date.fromisoformat(x['day'])
                t(q, m+80, f'{e:%B} {e.day}', 38, 560, SEC, 'm')
        t(RR, m+20, f'${sum(float(x["dollars"]) for x in g):,.0f}', 58, 740, INK, 'r')
        y += rh
    d.line((L, end, RR, end), fill=INK, width=4)
    y = end+96
    t(L, y, 'All five at Anthropic: first Cotton, then Maloy, then Blackburn.', 66, 760, RUST, width=1700)
    t(L, y+66, 'Everybody in America who gave $500 or more to one of the three:', 48, 500, SEC, width=1700)
    yy = y+150
    for k, name, m in ((n['all three'], 'to all three', 7), (two, 'to two', 0), (n['Cotton only']+n['Maloy only']+n['Blackburn only'], 'to one', 0)):
        t(L+250, yy+17, name, 50, 660, INK, 'r')
        if k < 40:
            for i in range(k):
                cx = L+300+i*30
                d.ellipse((cx-13, yy-13, cx+13, yy+13), fill=RUST if m else GRAY)
            t(L+300+k*30, yy+17, f'{k} people'+(', all at AI companies and groups' if m else ''), 48, 700 if m else 560, RUST if m else SEC, width=1700-300-k*30)
        else:
            d.rectangle((L+287, yy-26, L+287+1390, yy+26), fill=GRAY)
            t(L+310, yy+17, f'{k:,} people', 48, 680, INK)
        yy += 82
    q = 1930
    d.line((q-60, end+40, q-60, yy+10), fill=RULE, width=3)
    t(q, y, 'Public First’s groups ran ads for the same three.', 66, 760, INK, width=RR-q)
    zz = y+76
    for r, s in zip(A, ('its very first ad, February 12', f'${float(A[1]["dollars"]):,.0f} of ads and mailers, May and June', 'TV ads in July')):
        t(q, zz, r['politician'], 50, 740, C[r['politician']][0])
        t(q+450, zz, s, 48, 520, SEC, width=RR-q-450)
        zz += 62
    zz += 8
    for s in ('Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and', 'another $20 million on July 21. It says that this money can’t be used to influence', 'elections. No filing says whose money paid for the ads.'):
        t(q, zz, s, 42, 480, SEC, width=RR-q)
        zz += 52
    y = max(yy, zz)-6
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+64, 'Nothing here says who asked the seven, or that anybody did. We came to the three politicians through these gifts. Cotton with joint funds. E’s gift of July 4 went there.', 46, 500, SEC, width=RR-L)
    t(L, y+124, 'Sources   Federal Election Commission, reports to November 23, 2026; Tennessee Registry of Election Finance, gifts to October 24, 2026; Public First Action.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+164)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
