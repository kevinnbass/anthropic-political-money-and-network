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

    A, F = table('all_736_ads'), table('the_ads_read_together')
    ads = {}
    for r in F:
        ads.setdefault(r['what'].split(',')[0], r)
    need(len(A) == 736 and [r['title'] for r in A if r['critics'] == 'yes'] == ['Policy Communications Manager, DC'] and len({r['id'] for r in F}) == 8, 'the ads')
    pay = {r['id']: [int(v.strip('$').replace(',', '')) for v in r['pay a year'].split(' to ')] for r in F}
    total = [sum(v[k] for v in pay.values()) for k in (0, 1)]

    def crop(name, x, y, scale):
        y = int(y)
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            z = z.resize((round(z.width*scale), round(z.height*scale)), Image.Resampling.LANCZOS)
        h = z.height+40
        d.rectangle((x, y, RR, y+h), fill='#bdb6a6')
        d.rectangle((x+3, y+3, RR-3, y+h-3), fill=z.getpixel((2, 2)))
        im.paste(z, (x+23, y+20))
        return y+h

    t(L, 200, 'Anthropic is hiring “rapid-response”', 206, 600, serif=True, width=RR-L)
    t(L, 412, 'for “right-of-center critics”.', 206, 600, RUST, serif=True)
    t(L, 526, 'Policy Communications Manager, Washington. $265,000 to $295,000 a year. Up since December 4, 2026, open on December 29.', 58, 450, SEC, width=RR-L)
    d.line((L, 572, RR, 572), fill=INK, width=4)
    t(L, 664, '1  Three lines of that job, cut out of the ad', 66, 780)
    with Image.open(ROOT/'build/crops/critics.png') as z:
        k = (RR-L-46)/z.width
    with Image.open(ROOT/'build/crops/voices.png') as z:
        k = min(k, (RR-L-46)/z.width)
    y = 706
    for lab, name in (('Two of the tasks', 'critics.png'), ('', 'voices.png'), ('And what “strong candidates may also have”', 'media.png')):
        if lab:
            t(L, y+52, lab, 50, 600, SEC)
            y += 74
        y = crop(name, L, y, k)+26
    t(L, y+56, 'A surrogate is somebody who speaks for you. The ad doesn’t say who the voices will be.', 56, 550, SEC, width=RR-L)
    y += 104
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+96, '2  Eight open jobs. One campaign.', 84, 780, width=RR-L)
    y += 150
    x2, w1 = 1840, 1660
    ROWS = ((('The idea', 'the idea', 'Policy Development, AI Governance', '“Develop novel policy proposals on pacing the frontier” and work on bills on “government authority to block dangerous models”', 'authority to block dangerous models”'),
             ('The polls', 'the polls', 'Political Research', '“research to test core messages, policy proposals, and campaign themes” and “rapid-response polling”', 'campaign themes”')),
            (('The ads', 'the ads', 'Copywriter, Policy', '“ads for newsletters read by key opinion formers”, and “plenty of room to guide the narrative around what we’re doing”', 'guide the narrative'),
             ('The money', 'the money', 'Compliance, Political Law', '“Maintain the corporate political giving log and vetting workflow for candidate, committee, 527 and c4 contributions”', 'corporate political giving')),
            (('The House', 'the House', 'External Affairs, US Federal', '“run campaigns across issue areas using communications, third-party groups, political engagement, and internal and external resources”', '“run campaigns'),
             ('The states', 'the states', 'State and Local Affairs, Midwest', '“Manage the outside advisors and registered lobbyists who support Anthropic’s work in your region”', 'registered lobbyists')),
            (('The bill', 'the bill', 'Policy Development, Safety', '“talking with a researcher about how loss of control monitoring works to talking with legislative staff about how to write it into a bill”', 'write it into a bill”'), None))
    for row in ROWS:
        low = y
        for x, cell in zip((L, x2), row):
            if cell is None:
                t(x, y+70, 'The voices and the critics', 72, 800, RUST, width=w1)
                para(x, y+148, 'The ad on top. All eight together pay', 66, w1, 480, lh=1.2)
                t(x, y+262, f'${total[0]:,} to ${total[1]:,}', 104, 700, serif=True, width=w1)
                t(x, y+326, 'a year, one person each', 50, 500, SEC)
                low = max(low, y+356)
                continue
            head, key, job, s, m = cell
            r = ads[key]
            z = t(x, y+70, head, 72, 800, RUST)
            t(x+z+26, y+70, job+', '+r['pay a year'].replace(' to ', '–'), 44, 500, MUTE, width=w1-z-26)
            low = max(low, para(x, y+148, s, 66, w1, 480, lh=1.2, mark=m))
        y = low-20
        if row is not ROWS[-1]:
            d.line((L, y, RR, y), fill=RULE, width=3)
        y += 14
    y += 20
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('The first ad also wants “credibility across the political spectrum”. No paper shows a voice that was prepared or paid. OpenAI looks for such voices, too.', 450, SEC),
                     ('These are eight separate ads, and reading them together is ours. The job on the money keeps the rules on giving. The safety bills would bind Anthropic, too.', 450, SEC),
                     ('Sources: Anthropic’s job board, all 736 ads in full text, read on Dec. 29, 2026, 6:29 PM Central; the eight ads opened again until 6:59 PM. Every ad with its address on the page.', 450, MUTE)):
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
