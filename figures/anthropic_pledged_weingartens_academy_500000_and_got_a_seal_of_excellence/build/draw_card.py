"""Draws CARD.png and three previews: the money, the seal cut out of the agreement, the praise, and two passages on who pays for research."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14'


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
        need(size >= 46, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def cut(name, width):
        with Image.open(ROOT/'build/crops'/(name+'.png')) as z:
            z = z.convert('RGB')
            return z.resize((width, round(z.height*width/z.width)), Image.Resampling.LANCZOS)

    def box(x, y, w, parts, pad=30, gap=26):
        """the cut-outs, one under the other, in one white frame"""
        h = sum(p.height for p in parts)+gap*(len(parts)-1)+2*pad
        d.rectangle((x, y, x+w, y+h), fill='#ffffff', outline='#bdb6a6', width=3)
        yy = y+pad
        for p in parts:
            im.paste(p, (x+pad, yy))
            yy += p.height+gap
        return y+h

    M = {r['company']: r['sum'] for r in table('the_money')}
    C = {(r['where'][:9], r['letters searched']): int(r['times']) for r in table('what_was_counted')}
    Q = {r['id']: r for r in table('quotations')}
    n_ac = C["Anthropic", 'academy']
    n_mo = sum(C["Anthropic", k] for k in ('500,000', 'million', '$', 'fund', 'pledge'))
    need(list(M) == ['Microsoft', 'OpenAI', 'Anthropic'], 'the money')
    full = RR-L-60

    t(L, 190, 'Anthropic pledged Weingarten’s academy '+M['Anthropic']+'.', 170, 600, serif=True, width=RR-L)
    t(L, 424, 'It got “a seal of excellence”.', 250, 600, RUST, serif=True, width=RR-L)
    t(L, 566, 'Randi Weingarten leads the American Federation of Teachers. The union’s AI academy trains teachers.', 68, 450, SEC, width=RR-L)
    d.line((L, 612, RR, 612), fill=INK, width=4)

    # 1 the money and the seal
    t(L, 716, '1  The money, and then the seal', 84, 780)
    head = cut('head', 900)
    im.paste(head, (RR-900, 660))
    d.rectangle((RR-901, 659, RR, 660+head.height), outline='#bdb6a6', width=3)
    y = 660+head.height
    t(L-12, 1096, M['Anthropic'], 416, 640, RUST, serif=True)
    t(L, 1232, 'pledged by Anthropic for the academy’s first year', 74, 600, width=2380)
    t(L, 1326, f'July 2025. Microsoft pledged {M["Microsoft"]}, OpenAI {M["OpenAI"]}.', 66, 450, SEC, width=2380)
    y = max(y, 1350)+36
    t(L, y+62, f'Page 1 of the agreement between the academy and Anthropic, {Q["seal"]["day"]}', 60, 600, SEC, width=RR-L)
    a = cut('seal_1', round(full*3315/3596))
    y = box(L, y+92, RR-L, [a, cut('seal_2', full)])+44
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2 the praise
    t(L, y+100, '2  Weingarten praises Claude on Anthropic’s page', 84, 780)
    t(L, y+176, f'Claude for Teachers, {Q["praise"]["day"]}', 60, 600, SEC)
    top = y+206
    y = box(L, top, 2330, [cut('praise', 2270)], 26)
    x = 2520
    t(x, top+58, 'On the same page:', 60, 600, SEC)
    for k, (n, s) in enumerate(((n_ac, 'the academy'), (n_mo, 'the money'))):
        yy = top+240+k*200
        z = t(x, yy, str(n), 210, 640, RUST, serif=True)
        t(x+z+34, yy-10, ('mention of ' if n == 1 else 'mentions of ')+s, 70, 600, width=RR-x-z-34)
    y += 44
    d.line((L, y, RR, y), fill=INK, width=4)

    # 3 who pays for research
    t(L, y+100, '3  Who should pay for research on AI in schools?', 84, 780)
    t(L, y+196, 'May 2026', 68, 800, RUST)
    t(L+390, y+196, 'Weingarten’s speech, point 8', 60, 600, SEC)
    y = box(L, y+226, RR-L, [cut('speech', full)], 26)+20
    t(L, y+70, 'October 2026', 68, 800, RUST)
    t(L+520, y+70, 'The agreement, page 15. The “AI Provider” is Anthropic.', 60, 600, SEC)
    r3 = Image.open(ROOT/'build/crops/research_3.png').width
    y = box(L, y+100, RR-L, [cut('research_1', full), cut('research_2', full), cut('research_3', round(full*r3/4521))], 26, 14)+44
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, c in (('The money was pledged. No document here shows that it was paid, or that the seal depended on it.', SEC),
                 ('The agreement has good rules: Anthropic can’t sell students’ data, and it may not pick the researchers.', SEC),
                 ('Microsoft had pledged money, too, and got the same standard in September 2026.', SEC),
                 ('Her speech was about a research consortium, page 15 is one study. This copy is signed only for the academy.', SEC),
                 ('Sources: Entrepreneur, July 8, 2025; American Federation of Teachers; Anthropic. Yellow marks are ours.', MUTE)):
        y += 78
        t(L, y, s, 62, 450, c, width=RR-L)
    return im.crop((0, 0, W, int(y+60)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
