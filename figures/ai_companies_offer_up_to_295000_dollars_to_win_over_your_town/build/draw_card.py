"""Draws CARD.png and three previews: two sentences out of job ads of OpenAI's and Anthropic's with their pay, and the officials that five American ads name."""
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
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]).rstrip(','), font=f)
                d.rectangle((x1-8, y-size*.86, x2+1, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    Q, F, B = table('quotations'), table('five_american_jobs'), table('whole_set')
    n = {(r['what was searched'].split(',')[0], r['words']): int(r['ads that have them']) for r in B}
    need((n['Anthropic', 'Community Engagement'], n['OpenAI', 'Community Engagement'], n['Anthropic', 'opposition'], len(F)) == (8, 2, 0, 5), 'the ads')
    pay = {k: {r['pay a year'] for r in s} for k, s in (('OpenAI', [r for r in Q if r['company'] == 'OpenAI']), ('Anthropic', F))}
    need(all(len(v) == 1 for v in pay.values()), 'one pay each')

    t(L, 200, 'AI companies offer up to $295,000', 214, 600, serif=True, width=RR-L)
    t(L, 412, 'to win over your town', 214, 600, RUST, serif=True)
    t(L, 526, 'Jobs around data centers. OpenAI has two open, Anthropic eight, five of them in America. Read on December 30, 2026.', 58, 450, SEC, width=RR-L)
    d.line((L, 566, RR, 566), fill=INK, width=4)

    # panel 1: two sentences out of the ads, side by side
    gap, y0 = 80, 594
    w1 = (RR-L-gap)//2
    ends = []
    for x, name, who, where, p in ((L, 'openai.png', 'OpenAI', 'Texas, and the same for the Southeast', *pay['OpenAI']),
                                   (L+w1+gap, 'anthropic.png', 'Anthropic', 'five American jobs, this one in Ohio', *pay['Anthropic'])):
        z = t(x, y0+92, who, 88, 800, RUST)
        t(x+z+28, y0+92, where, 54, 550, SEC, width=w1-z-28)
        z = t(x, y0+226, p, 138, 700, serif=True, width=w1-190)
        t(x+z+24, y0+226, 'a year', 54, 550, SEC)
        with Image.open(ROOT/'build/crops'/name) as c:
            c = c.convert('RGB')
            k = (w1-46)/c.width
            c = c.resize((round(c.width*k), round(c.height*k)), Image.Resampling.LANCZOS)
        ends.append((x, y0+272, c))
    hh = max(c.height for _, _, c in ends)+48
    for x, y, c in ends:
        d.rectangle((x, y, x+w1, y+hh), fill='#bdb6a6')
        d.rectangle((x+3, y+3, x+w1-3, y+hh-3), fill='#ffffff')
        im.paste(c, (x+23, y+24))
    y = ends[0][1]+hh+76
    t(L, y, 'Two sentences out of the two ads. The marks and the bold type are ours.', 48, 450, MUTE)
    y += 48
    d.line((L, y, RR, y), fill=INK, width=4)

    # panel 2: the five American jobs and the officials they name
    t(L, y+98, 'The officials whose trust Anthropic wants, state by state', 84, 780, width=RR-L)
    y += 130
    MARKS = {'Ohio': 'township trustees,', 'Indiana and Kentucky': 'fiscal courts and judge-executives,', 'Louisiana': 'police juries,',
             'Montana and Utah': 'Tribal governments', 'West Texas': 'local elected officials,'}
    for i, r in enumerate(F):
        t(L, y+78, r['place'], 68, 800, RUST, width=800)
        words = r['officials named, word for word'].replace("'", '’')
        words = '“'+words.replace(' … ', '” and “')+'”'
        m = MARKS[r['place']]
        m = '“'+m if '“'+m in words else m
        y = para(L+840, y+78, words, 66, RR-L-840, 480, lh=1.2, mark=m)-30
        if i < len(F)-1:
            d.line((L, y, RR, y), fill=RULE, width=3)
        y += 8
    y += 26
    d.line((L, y, RR, y), fill=INK, width=4)
    need(any(r['exact words'].startswith('We will pay for 100% of the grid upgrades needed to interconnect our data centers') for r in Q), 'the promise')
    t(L, y+92, 'Anthropic promised: “We will pay for 100% of the grid upgrades needed to interconnect our data centers”.', 66, 700, width=RR-L)
    y += 104
    for s, col in (('Both companies’ ads also want the town’s wishes in the plans. “Reduce risk of opposition” is only in OpenAI’s ads. None of Anthropic’s 735 ads has “opposition”.', SEC),
                   ('The job isn’t new: Anthropic prefers people who did it for data centers, utilities, energy or big industrial projects. “Win over” is our wording.', SEC),
                   ('Sources: OpenAI’s and Anthropic’s job boards, Dec. 30, 2026; Anthropic, Feb. 11, 2026. Every ad with its address is on the page.', MUTE)):
        y += 66
        t(L, y, s, 48, 450, col, width=RR-L)
    need(y+56 <= 1.2*W, 'too tall')
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
