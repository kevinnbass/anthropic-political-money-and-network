"""Draws CARD.png and three previews: Dario Amodei's sentence on slowing down, cut out of the essay, above the job ads of Anthropic, with their pay."""
import csv
import re
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b4a6f', '#f6df8e'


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
    said = [r['exact words'] for r in table('quotations')]

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        for q in re.findall('“([^”]+)”', s):
            need(any(q.replace('’', "'") in k for k in said), 'not in the table: '+q)
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def crop(name, y, x2):
        """a cut-out of a saved page, in a frame from the left edge to x2"""
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            k = (x2-L-60)/z.width
            z = z.resize((round(z.width*k), round(z.height*k)), Image.Resampling.LANCZOS)
        h = z.height+52
        d.rectangle((L, y, x2, y+h), fill='#bdb6a6')
        d.rectangle((L+3, y+3, x2-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (L+30, y+26))
        return y+h

    bars = {r['what']: r for r in table('bars_on_the_card')}
    need(list(bars) == ['the energy', 'the builders', 'the engineers', 'the towns', 'the pacing'] and bars['the towns']['ads'] == '5', 'the bars')
    money = lambda v: f'${int(v):,}'

    t(L, 208, 'Anthropic’s CEO says slow AI down.', 216, 600, serif=True, width=RR-L)
    t(L, 428, 'His job ads say build faster.', 216, 600, RUST, serif=True)
    t(L, 540, 'What Dario Amodei wrote, and the words of jobs on Anthropic’s board. All jobs were open on December 30, 2026.', 60, 450, SEC, width=RR-L)
    d.line((L, 584, RR, 584), fill=INK, width=4)

    t(L, 672, 'Dario Amodei, September 2026', 62, 750, BLUE)
    y = crop('slow.png', 704, RR)
    t(L, y+104, 'Anthropic’s job ad for a Data Center Energy Lead, November 2026', 62, 750, RUST)
    y += 136
    x2, top = 2370, y
    y = crop('speed.png', y, x2)
    x, e, m = x2+70, bars['the energy'], (top+y)//2
    t(x, m-230, 'The job pays', 62, 550, SEC)
    t(x, m-35, money(e['low']), 200, 700, serif=True, width=RR-x)
    t(x, m+165, 'to '+money(e['high']), 200, 700, serif=True, width=RR-x)
    t(x, m+253, 'a year', 62, 550, SEC)
    t(L, y+84, 'One of its tasks', 54, 650, SEC)
    y = crop('approval.png', y+112, RR)

    y += 50
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+94, 'More of Anthropic’s open jobs, and what they pay a year', 76, 780, width=RR-L)
    y += 128
    x0, lo, hi = 2130, 250000, 450000
    X = lambda v: x0+(int(v)-lo)*(RR-110-x0)/(hi-lo)
    rows = (('the builders', 'Manager for getting data centers built, up since February', ('“on the fastest possible schedule while', 'maintaining a safe construction site”')),
            ('the engineers', 'Two engineers, electrical and mechanical', ('“faster than the industry normally does”',)),
            ('the towns', 'Five jobs talking with the neighbors, in America', ('“surface concerns before they escalate”,', '“move quickly and responsibly”')),
            ('the pacing', 'And one job for slowing down, called Pacing', ('“enough time and effort goes into making them safe”',)))
    for key, job, words in rows:
        r = bars[key]
        c = BLUE if key == 'the pacing' else RUST
        h = 114+82*len(words)+20
        for v in range(250000, 450001, 50000):
            d.line((X(v), y, X(v), y+h), fill=RULE, width=3)
        t(L, y+66, job, 60, 700, c, width=x0-L-60)
        joined = ' '.join(words)
        for q in re.findall('“([^”]+)”', joined):
            need(any(q in k for k in said), 'not in the table: '+q)
        for i, s in enumerate(words):
            d.text((L, y+146+82*i), s, fill=INK, font=font(82, 480, True), anchor='ls')
            need(d.textlength(s, font=font(82, 480, True)) <= x0-L-30, 'too wide: '+s)
        mid = y+h//2+34
        d.rectangle((X(r['low']), mid-28, X(r['high']), mid+28), fill=c)
        t((X(r['low'])+X(r['high']))/2, mid-48, money(r['low'])+' to '+money(r['high']), 56, 700, c, a='m')
        y += h
        d.line((L, y, RR, y), fill=RULE, width=3)
    for v in range(250000, 450001, 50000):
        t(X(v), y+54, f'${v//1000},000', 44, 500, MUTE, a='m')
    y += 88
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('Amodei means the AI models, not the buildings, and says Anthropic put off training its next model by at least six weeks.', SEC),
                   ('The law Amodei wants would bind Anthropic, too. The jobs with the neighbors also bring “community input” into the planning.', SEC),
                   ('The energy job asks for at least 15 years of experience. In February 2026 Anthropic said openly that the country needs data centers quickly.', SEC),
                   ('Sources: darioamodei.com, September and November 2026; Anthropic’s job board, all 735 ads searched, December 30, 2026. Marks are ours.', MUTE)):
        y += 68
        t(L, y, s, 52, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
