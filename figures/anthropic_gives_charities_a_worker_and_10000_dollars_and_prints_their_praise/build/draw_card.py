"""Draws CARD.png and three previews: what the page with the praise says, what the page for charities that apply says, and all 16 charities."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, PALE, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b4a6f', '#d8d2c4', '#f6df8e'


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
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    Q, C = table('the_16_charities'), {r['words']: r for r in table('words_counted')}
    need(len(Q) == 16 and len({r['charity'] for r in Q}) == 16, '16 charities')
    N, A = 'times on the page with the praise', 'times on the page for charities that apply'
    title = (ROOT/'README.md').read_text(encoding='utf-8').splitlines()[0].removeprefix('# ')
    cut = title.index('$10,000, ')+8

    def crop(name, x, y, width):
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            k = (width-46)/z.width
            z = z.resize((width-46, round(z.height*k)), Image.Resampling.LANCZOS)
        h = z.height+40
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x+width-3, y+h-3), fill='#ffffff')
        im.paste(z, (x+23, y+20))
        return y+h

    x2, w1 = 1840, 1660
    t(L, 190, title[:cut], 168, 600, serif=True, width=RR-L)
    t(L, 372, title[cut:].strip(), 168, 600, RUST, serif=True, width=RR-L)
    t(L, 480, 'Claude Corps, Anthropic’s program for charities. It printed the praise on June 11, 2026, before the first workers were due in October.', 58, 450, SEC, width=RR-L)
    d.line((L, 526, RR, 526), fill=INK, width=4)
    t(L, 624, '1  The page with the praise', 72, 780)
    t(x2, 624, '2  The page for charities that apply', 72, 780)
    t(L, 704, 'A food bank in Texas, one of 16 charities on it', 50, 600, SEC)
    low = crop('praise.png', L, 740, w1)
    t(x2, 806, '$10,000', 172, 700, RUST, serif=True)
    z = d.textlength('$10,000', font=font(172, 700, True))
    t(x2+z+34, 806, 'for every charity', 72, 650)
    y = crop('grant.png', x2, 850, w1)
    t(x2, y+78, 'Only customers get in', 60, 700)
    y = crop('customer.png', x2, y+104, w1)
    t(x2, y+78, 'What Anthropic looks for', 60, 700)
    y = crop('enthusiasm.png', x2, y+104, w1)
    # the workers' pay, under the praise: this page does say it
    t(L, low+130, '$85,000', 118, 700, serif=True)
    z = d.textlength('$85,000', font=font(118, 700, True))
    t(L+z+30, low+130, 'a year for each worker. This page says so.', 56, 550, width=w1-z-30)
    y = max(y, low+150)+44
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+94, '3  The page with the praise leaves out the grant and the customer rule', 72, 780, width=RR-L)
    c1, c2 = 2150, 3130
    t(L, y+176, 'How often the words are on each page', 50, 550, SEC)
    t(c1, y+176, 'Page with the praise', 50, 650, SEC, 'm')
    t(c2, y+176, 'Page for charities that apply', 50, 650, SEC, 'm')
    y += 200
    for k, lab in (('$85,000', '“$85,000”, the worker’s pay'), ('$10,000', '“$10,000”, the grant'), ('customer', '“customer”')):
        d.line((L, y, RR, y), fill=RULE, width=3)
        t(L, y+76, lab, 60, 600)
        for x, col in ((c1, N), (c2, A)):
            n = C[k][col]
            t(x, y+82, n, 80, 750, RUST if n == '0' and k != '$85,000' else INK, 'm')
        y += 104
    y += 16
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+94, '4  All 16 charities, in their words', 72, 780)
    y += 128
    for i in range(8):
        for x, r in ((L, Q[i]), (x2, Q[i+8])):
            t(x, y+54, r['charity'], 50, 750, RUST)
            t(x, y+118, '“'+r['exact words'].replace("'", '’')+'”', 58, 480, serif=True, width=w1)
        y += 137
        if i < 7:
            d.line((L, y, RR, y), fill=RULE, width=3)
    y += 22
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, col in (('The page with the praise says that Anthropic funds the program, and it links to the program’s website for the rules. The grant is for the costs of hosting.', SEC),
                   ('The charities choose the projects, and what the worker builds belongs to them. No document here shows a payment for praise.', SEC),
                   ('Sources: Anthropic, “Introducing Claude Corps”, June 11, 2026, and its page for host organizations, both read on Dec. 30, 2026. The marks are ours.', MUTE)):
        y += 68
        t(L, y, s, 50, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
