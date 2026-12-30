"""Draws CARD.png and two previews: a sentence of Anthropic's CEO, 45 days, and a line cut out of its job ad."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RUST, MARK, GREEN = '#faf9f5', '#141413', '#4a4843', '#77736a', '#b23a14', '#f6df8e', '#2f6b4a'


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


def nice(day):
    d = date.fromisoformat(day)
    return f'{d:%B} {d.day}'


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    R = {r['key']: r for r in table('the_words')}
    A = table('all_736_ads')
    hits = [r['title'] for r in A if r['critics'] == 'yes']
    need(hits == ['Policy Communications Manager, DC'], 'one ad with critics')

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 44, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=500, c=INK, lh=1.2, mark=''):
        words, f, line, lines = s.split(), font(size, w, True), [], []
        m = mark.split()
        at = [i for i in range(len(words)) if m and words[i:i+len(m)] == m]
        need(len(at) == (1 if m else 0), 'mark: '+mark)
        for i in range(len(words)):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if at and at[0] <= i < at[0]+len(m)]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-10, y-size*.8, x2+10, y+size*.26), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return int(y)

    d0, d1, d2 = [date.fromisoformat(R[k]['day']) for k in ('october', 'statement', 'ad')]
    days = (d2-d0).days
    t(L, 205, 'Anthropic’s CEO thanked a critic.', 206, 600, serif=True, width=RR-L)
    t(L, 417, 'Critics on the right get “rapid-response”.', 206, 600, RUST, serif=True, width=RR-L)
    t(L, 531, f'Two sentences from Anthropic, {days} days apart. The first went to a critic from the AI safety side.', 62, 450, SEC, width=RR-L)
    d.line((L, 580, RR, 580), fill=INK, width=4)

    # the sentence of October
    x = L+330                      # everything that is said hangs right of the line of days
    rail = L+60
    y = 690
    top = y-22
    z = t(x, y, nice(R['october']['day']), 76, 800, GREEN)
    t(x+z+34, y, 'Dario Amodei, the CEO, answers a critic on X', 60, 550, SEC)
    y = para(x, y+166, '“'+R['october']['exact words']+'”', 136, RR-x, 520, lh=1.17, mark='harshly criticized basically every day;')
    y = y-136+100
    t(x, y+20, 'The critic is Nathan Calvin of Encode, an AI safety group. Amodei thanked Calvin, agreed that some', 56, 480, SEC, width=RR-x)
    t(x, y+94, 'of the examples were mistakes, and wrote: “'+R['disagree']['exact words']+'”', 56, 480, SEC, width=RR-x)
    start = y+94

    # the days between: one scale from the first mark to the last
    step = 15.0
    bottom = top+0
    span_top = start+130
    yd = lambda n: span_top+n*step
    ys = yd((d1-d0).days)
    yb = yd(days)
    d.line((rail, top, rail, span_top), fill=GREEN, width=12)
    d.line((rail, span_top, rail, yb), fill=MUTE, width=6)
    for n in range(days+1):
        q = yd(n)
        d.line((rail, q, rail+(46 if n in (0, days) else 26), q), fill=MUTE, width=4)
    t(x, yd(10), f'{days} days', 120, 700, serif=True)
    t(x+470, yd(10), 'One small line on the left is one day.', 48, 450, MUTE)
    d.ellipse((rail-24, ys-24, rail+24, ys+24), fill=INK)
    d.line((rail+24, ys, x-30, ys), fill=INK, width=5)
    z = t(x, ys+26, nice(R['statement']['day']), 76, 800)
    t(x+z+34, ys+26, f'A statement with {R["names"]["exact words"].split()[2]} names at the start: “{R["statement"]["exact words"]}”', 60, 550, INK, width=RR-x-z-34)
    t(x, ys+106, 'Signed by AI safety researchers, AI ethicists and people who want AI to go faster', 52, 450, SEC, width=RR-x)

    # the line of the ad
    y = int(yb)+90
    z = t(x, y, nice(R['ad']['day']), 76, 800, RUST)
    t(x+z+34, y, 'Anthropic posts a job in Washington. One of the tasks, cut out of the ad:', 60, 550, SEC, width=RR-x-z-34)
    y += 50
    with Image.open(ROOT/'build/crops/critics.png') as c:
        c = c.convert('RGB')
        k = (RR-x-80)/c.width
        c = c.resize((round(c.width*k), round(c.height*k)), Image.Resampling.LANCZOS)
    d.rectangle((x, y, RR, y+c.height+80), fill='#bdb6a6')
    d.rectangle((x+4, y+4, RR-4, y+c.height+76), fill=c.getpixel((2, 2)))
    im.paste(c, (x+40, y+40))
    y += c.height+80
    y += 96
    t(x, y, f'The word critics is in {len(hits)} of its {len(A)} open job ads, this one.', 72, 750, width=RR-x)
    y += 78
    t(x, y, 'It says it twice, and both times it means the right. The ad asks for “timely, accurate responses”.', 56, 480, SEC, width=RR-x)
    d.line((rail, yb, rail, y+16), fill=RUST, width=12)

    y += 80
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    t(L, y, 'And in May, at the Vatican, its co-founder Chris Olah said:', 56, 550, SEC)
    y = para(L, y+122, '“'+R['olah']['exact words']+'”', 104, RR-L, 600, lh=1.1)
    y -= 48
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('Amodei isn’t named in the ad, and the ad doesn’t say why it was written. The ad also covers “politics”, which can mean any side.', SEC),
                   ('Amodei has had hard words for the safety side, too, and in August he thanked an investor who had argued against him on AI rules.', SEC),
                   ('Sources, all 2026: Amodei on X and his essay of January; Center for AI Safety; Fortune, Nov. 28; Anthropic’s job board, Dec. 29, and website. Days in Central time.', MUTE)):
        y += 68
        t(L, y, s, 50, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+58)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
