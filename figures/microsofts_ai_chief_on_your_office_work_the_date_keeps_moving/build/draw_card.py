"""Draws CARD.png and two previews: eight dated answers on office work, each with the day it was given and the day it is due."""
import csv
import datetime
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, SAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#1f4e6b', '#b9b2a2'
COL = {'tasks': RUST, 'jobs': BLUE}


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


def curly(s):
    return s.replace(" '", ' ’').replace("'", '’').replace(' - ', ' – ')


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=470, c=SEC, lh=1.24, serif=False):
        f, line = font(size, w, serif), ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                d.text((x, y), line, fill=c, font=f, anchor='ls')
                y, line = y+size*lh, ''
            line = (line+' '+z).strip()
        d.text((x, y), line, fill=c, font=f, anchor='ls')
        return y+size*lh

    R, C = table('the_eight_answers'), table('two_older_forecasts')
    need(len(R) == 8 and len(C) == 4, 'the tables')
    day = datetime.date.fromisoformat
    a, b = day('2023-07-01'), day('2046-07-01')
    pos = lambda s: L+(RR-L)*(day(s)-a).days/(b-a).days

    t(L, 236, 'Microsoft’s AI chief on your office work:', 200, 600, serif=True, width=RR-L)
    t(L, 470, 'the date keeps moving.', 262, 600, RUST, serif=True, width=RR-L)
    n = sum(r['whose forecast'] != 'Suleyman' for r in R)
    need(n == 1, 'one is borrowed')
    t(L, 598, 'Eight dated answers from Mustafa Suleyman, 2023 to 2026. Seven are his own, one he shared.', 66, 520, SEC, width=RR-L)
    d.line((L, 642, RR, 642), fill=INK, width=4)

    # the key
    y = 742
    x = L
    d.ellipse((x, y-38, x+36, y-2), fill=INK)
    x += 56+t(x+52, y, 'the day he said it', 56, 560)+50
    d.line((x, y-20, x+120, y-20), fill=SAND, width=10)
    d.rectangle((x+120, y-46, x+166, y+6), fill=INK)
    x += 186+t(x+186, y, 'when it’s due', 56, 560)+130
    for k, s in (('tasks', 'what AI can do: tasks'), ('jobs', 'what happens to people: jobs')):
        d.rectangle((x, y-44, x+48, y+4), fill=COL[k])
        x += 66+t(x+66, y, s, 56, 740, COL[k])+90

    # the years
    top = y+120
    years = range(2024, 2047, 2)
    for yr in years:
        t(pos(f'{yr}-01-01'), top, str(yr), 54, 620, SEC, a='m')
    lines = len(R)
    grid0, y = top+26, top+26
    spots = []
    # measure first, so that the lines of the years lie under the words
    rows = []
    for r in R:
        x = pos(r['day drawn'])
        q = '“'+curly(r['words on the card'])+'”'
        rows.append((r, x, q))
    height = {r['number']: 246 for r in R}
    for k in '235':
        height[k] = 326
    end = grid0+sum(height.values())+20
    for yr in years:
        z = pos(f'{yr}-01-01')
        d.line((z, grid0, z, end), fill=RULE, width=3)
    now = pos('2026-12-29')
    for z in range(int(grid0), int(end), 26):
        d.line((now, z, now, min(z+13, end)), fill=MUTE, width=4)
    for r, x, q in rows:
        col = COL[r['about']]
        own = r['whose forecast'] == 'Suleyman'
        h = height[r['number']]
        base = y+h-62
        ty = y+92

        def word(tx, yy, s, size, w, c, serif=False, width=None):
            while width and d.textlength(s, font=font(size, w, serif)) > width:
                size -= 1
            need(size >= 56, 'small words: '+s)
            box = d.textbbox((tx, yy), s, font=font(size, w, serif), anchor='ls')
            d.rectangle((box[0]-6, yy-size*.82, box[2]+8, yy+size*.26), fill=PAPER)
            d.text((tx, yy), s, fill=c, font=font(size, w, serif), anchor='ls')
            return box[2]
        x1 = word(x-18, ty, r['day in words'], 58, 760, INK)
        if r['number'] == '3':
            one, two = q.split(' more capable than ')
            word(x1+30, ty, one, 76, 520, INK, True, RR-x1-30)
            rest = 'more capable than '+two
            word(x1+30, ty+84, rest, 76, 520, INK, True, RR-x1-30)
        elif r['number'] == '2':
            need('an open question' in r['the longer passage'], 'open question')
            word(x1+30, ty, q, 76, 520, INK, True, RR-x1-30)
            word(x1+30, ty+78, 'What comes after that is “an open question”.', 56, 620, col, False, RR-x1-30)
        elif r['number'] == '5':
            word(x1+30, ty, q+' in 10 years', 76, 520, INK, True, RR-x1-30)
            word(x1+30, ty+78, 'The number is economist Daron Acemoglu’s. Suleyman shared it.', 56, 620, col, False, RR-x1-30)
        elif r['number'] == '6':
            word(x1+30, ty, 'At many, if not most, office tasks: '+q, 76, 520, INK, True, RR-x1-30)
        elif r['number'] == '7':
            word(x1+30, ty, 'Most tasks at a computer, by August 2027: '+q, 76, 520, INK, True, RR-x1-30)
        else:
            word(x1+30, ty, q, 76, 520, INK, True, RR-x1-30)
        u, v = pos(r['due from']), pos(r['due to'])
        goes = r['goes on'] == 'yes'
        off = v > RR
        v = min(v, RR-40)
        d.line((x, base, u, base), fill=col, width=10)
        half = max(20, (v-u)/2)
        m = (u+v)/2
        x0, x9 = m-half, m+half
        if off:
            x0, x9 = min(u, RR-70), RR-34
        if own:
            d.rectangle((x0, base-32, x9, base+32), fill=col)
        else:
            d.rectangle((x0, base-32, x9, base+32), fill=PAPER, outline=col, width=10)
        if goes:
            d.polygon([(x9+4, base-32), (x9+38, base), (x9+4, base+32)], fill=col)
        d.ellipse((x-22, base-22, x+22, base+22), fill=INK)
        s = r['due in words']
        w = d.textlength(s, font=font(66, 800))
        lx = x9+(58 if goes else 26)
        if lx+w > RR:
            lx = x0-26-w
        d.rectangle((lx-8, base-30, lx+w+8, base+32), fill=PAPER)
        t(lx, base+24, s, 66, 800, col)
        spots.append((r['number'], round(u), round(pos(r['due to']))))
        y += h
    need(len(spots) == lines, 'all drawn')
    t(now, end+50, 'Dec. 29, 2026', 48, 600, SEC, a='m')
    y = end+92
    d.line((L, y, RR, y), fill=INK, width=4)

    # two older forecasts, one scale
    y += 88
    t(L, y, 'Where he was off, AI mostly came faster than he expected', 70, 780)
    y += 92
    mid, per = 1840, 430
    for k, x, head, sub in (('talking AI', L, 'An AI you can talk with', 'His guess in December 2021, and ChatGPT'),
                            ('open models', mid, 'How far open models trail the best', 'His guess in 2023 for at least five years, and his number now')):
        t(x, y, head, 62, 740)
        t(x, y+66, sub, 50, 480, SEC, width=1640)
        for i, r in enumerate(z for z in C if z['forecast'] == k):
            yy = y+110+i*108
            guess = r['which'] == 'his guess'
            lo, hi = float(r['years from'])*per, float(r['years to'])*per
            d.rectangle((x, yy, x+lo, yy+76), fill=SAND if guess else INK)
            if guess:
                d.rectangle((x+lo, yy, x+hi, yy+76), fill='#ddd7c9')
                t(x+24, yy+57, r['in words'], 56, 700)
            else:
                t(x+lo+24, yy+57, r['in words'], 56, 760)
    d.line((mid-60, y-50, mid-60, y+300), fill=RULE, width=4)
    y += 350
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 6
    for s, col, n in (('Tasks aren’t jobs, and he says so himself, so some of these answers fit together. The numbers don’t prove that he changed his mind on jobs. '
                       'The 60 days are on benchmarks. He says that in use the open model is further behind. Tasks or jobs: my sorting.', SEC, 56),
                      ('Sources: mustafa-suleyman.ai; Fortune; Bloomberg; Financial Times by way of Windows Central; Business Today; 80,000 Hours; his post of Dec. 29, 2026. All words and addresses are on the page.', MUTE, 47)):
        y = para(L, y+n*1.16, s, n, RR-L, 470, col)-n*1.24+16
    return im.crop((0, 0, W, int(y+52)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
