"""Draws CARD.png and two previews: two tasks out of a job ad of Anthropic's, how many of its 736 ads speak of critics, and five ads read together."""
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

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    A, B, F = table('all_736_ads'), table('words_on_the_board'), table('the_five_ads')
    n = {r['words']: int(r['ads that have them']) for r in B}
    need(len(A) == 736 and [r['title'] for r in A if r['critics'] == 'yes'] == ['Policy Communications Manager, DC'] and n['right-of-center'] == 1 and n['left-of-center'] == 0, 'the board')

    def crop(name, x, y, width):
        y = int(y)
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            z = z.resize((width-46, round(z.height*(width-46)/z.width)), Image.Resampling.LANCZOS)
        h = z.height+40
        d.rectangle((x, y, x+width, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x+width-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (x+23, y+20))
        return y+h

    t(L, 200, 'Anthropic is hiring “rapid-response”', 206, 600, serif=True, width=RR-L)
    t(L, 412, 'for “right-of-center critics”.', 206, 600, RUST, serif=True)
    t(L, 526, 'Policy Communications Manager, Washington. $265,000 to $295,000 a year. Up since December 4, 2026, open on December 29.', 58, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)
    t(L, 664, '1  Two tasks of that job, cut out of the ad', 66, 780)
    y = crop('critics.png', L, 706, RR-L)
    y = crop('voices.png', L, y+34, RR-L)
    t(L, y+82, 'A surrogate is somebody who speaks for you. The ad doesn’t say who the voices will be.', 56, 550, SEC, width=RR-L)
    y += 134
    d.line((L, y, RR, y), fill=INK, width=4)
    top = y
    x, rw = 1610, RR-1610
    t(L, y+92, '2  “Critics” are in 1 of 736 ads', 66, 780, width=1400)
    y += 142
    cols, step = 28, 48.5
    k0 = [k for k, r in enumerate(A) if r['critics'] == 'yes'][0]
    for k in range(736):
        cx, cy = L+step*(k % cols)+step/2, y+step*(k//cols)+step/2
        q = 24 if k == k0 else 17
        d.ellipse((cx-q, cy-q, cx+q, cy+q), fill=RUST if k == k0 else '#b9b2a3')
    y += round(step*27)+76
    t(L, y, 'And they’re on the right.', 78, 600, RUST, serif=True)
    for a, b in (('“right-of-center”', '1 ad, the same one'), ('“left-of-center”', '0')):
        y += 74
        t(L, y, a, 52, 700)
        t(L+520, y, b, 52, 550, SEC)
    low = y+40
    y = top+92
    d.line((1550, top+40, 1550, low), fill=RULE, width=4)
    t(x, y, '3  Read the ads together. It’s a campaign.', 66, 780, width=rw)
    y += 44
    for a, job, s, m in (('The critics', 'Policy Communications Manager, DC', '“Rapid-response or war-room experience from a campaign, administration, or fast-moving corporate environment”', ''),
                         ('The polls', 'Policy Advocacy – Political Research', '“research to test core messages, policy proposals, and campaign themes” and “rapid-response polling”', ''),
                         ('The House', 'External Affairs, US Federal', '“run campaigns across issue areas using communications, third-party groups, political engagement, and internal and external resources”', ''),
                         ('The states', 'State and Local Affairs Lead, Midwest', '“engagement with state legislatures, governors’ offices, attorneys general, state agencies, and local governments”', ''),
                         ('The bill', 'Policy Development, Safety Practices', '“On a given day, you might go from talking with a researcher about how loss of control monitoring works to talking with legislative staff about how to write it into a bill.”', 'write it into a bill.”')):
        y += 74
        z = t(x, y, a, 58, 800, RUST)
        t(x+z+26, y, job, 44, 500, MUTE, width=rw-z-26)
        y = para(x, y+72, s, 60, rw, 480, lh=1.2, mark=m)-10
        d.line((x, y-22, RR, y-22), fill=RULE, width=3) if a != 'The bill' else None
    need(y-20 < low+40, 'right column too long: '+str(y-low))
    y = low+30
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('The ad also wants “credibility across the political spectrum”. No paper shows a voice that was prepared or paid. OpenAI looks for “credible third-party voices”, too.', 450, SEC),
                     ('Sources: Anthropic’s job board, all 736 ads in full text, read on Dec. 29, 2026, 6:29 PM Central; the ad opened again at 6:44 PM. Every ad with its address on the page.', 450, MUTE)):
        y += 66
        t(L, y, s, 48, wt, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
