"""Draws CARD.png and three previews: one sentence out of a job ad of Anthropic's, the 22 job boards that were searched, and what other companies' ads say."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4320, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BAR, MARK = '#faf9f5', '#141413', '#4a4843', '#6d695f', '#e1dcd0', '#b23a14', '#cfc8b8', '#f6df8e'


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

    def para(x, y, s, size, width, mark):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, 480, True), [], []
        m = mark.split()
        hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
        need(len(hits) == 1, 'mark: '+mark)
        for i in range(len(words)):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if hits[0] <= i < hits[0]+len(m)]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.84, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=INK, font=f, anchor='ls')
            y += size*1.2
        return y

    B, Q = table('boards'), {r['what']: r['exact words'] for r in table('quotations')}
    n, k = [int(r['ads']) for r in B], [int(r['ads in which critics are people who criticize the company']) for r in B]
    total = sum(n)
    need(len(B) == 22 and total == 9374 and sum(k) == 1, 'the boards')

    def said(key, words):
        need(words in Q[key], 'quotation: '+words)
        return '“'+words.replace("'", '’')+'”'

    size = 206
    while max(d.textlength(s, font=font(size, 600, True)) for s in (f'{total:,} tech job ads. One plans for', '“right-of-center critics”: Anthropic’s.')) > RR-L:
        size -= 1
    t(L, 206, f'{total:,} tech job ads. One plans for', size, 600, serif=True)
    t(L, 418, '“right-of-center critics”: Anthropic’s.', size, 600, RUST, serif=True)
    t(L, 532, f'Every ad on the job boards of {len(B)} tech companies, searched for the word “critics” on December 30, 2026', 62, 450, SEC, width=RR-L)
    d.line((L, 580, RR, 580), fill=INK, width=4)

    t(L, 682, '1  The task, cut out of Anthropic’s ad', 72, 780)
    with Image.open(ROOT/'build/crops/critics.png') as z:
        z = z.convert('RGB')
        z = z.resize((RR-L-80, round(z.height*(RR-L-80)/z.width)), Image.Resampling.LANCZOS)
    y, y2 = 724, 724+z.height+72
    d.rectangle((L, y, RR, y2), fill='#bdb6a6')
    d.rectangle((L+3, y+3, RR-3, y2-3), fill=z.getpixel((2, 2)))
    im.paste(z, (L+40, y+36))
    y = y2+168
    x = L+t(L, y, 'The job pays', 66, 550, SEC)+34
    x += t(x, y, '$265,000 to $295,000', 156, 700, serif=True)+34
    t(x, y, 'a year, in Washington', 66, 550, SEC, width=RR-x)
    y += 66
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+104, f'2  Ads in which the “critics” are the company’s own critics: {sum(k)} of {total:,}', 72, 780, width=RR-L)
    y += 184
    colw = 1640
    for c in range(2):
        x = L+c*(RR-L-colw)
        t(x+430, y, 'open job ads', 46, 550, MUTE)
        t(x+colw, y, 'such ads', 46, 550, MUTE, a='r')
    top = y+24
    step = 104
    for i, r in enumerate(B):
        x, y = L+(i//11)*(RR-L-colw), top+(i % 11)*step
        hot = k[i] > 0
        c = RUST if hot else INK
        if hot:
            d.rectangle((x-20, y+4, x+colw+20, y+step-4), fill='#f5e0d6')
        if i % 11:
            d.line((x, y, x+colw, y), fill=RULE, width=3)
        t(x, y+74, r['company'], 64, 800 if hot else 600, c)
        b = max(4, round(n[i]*760/max(n)))
        d.rectangle((x+430, y+28, x+430+b, y+step-28), fill=RUST if hot else BAR)
        t(x+430+b+22, y+72, f'{n[i]:,}', 56, 600, c)
        if r['company'] == 'Waymo':
            t(x+colw-92, y+72, 'the word twice, for computer programs', 44, 500, MUTE, a='r')
        t(x+colw, y+80, str(k[i]), 92 if hot else 76, 800 if hot else 600, c, a='r', serif=True)
    y = top+11*step+40
    d.line((L, y, RR, y), fill=INK, width=4)

    t(L, y+104, '3  Others name a side, too, for somebody who talks with it', 72, 780, width=RR-L)
    y += 150
    CELLS = ((('Waymo', 'now', 'Democrats', 'with a focus on House Democrats', 'House Democrats”'),
              ('Waymo', 'August 2025', 'Republicans', 'with a focus on Congressional Republicans', 'Congressional Republicans”')),
             (('Google', '2016, quoted by Fortune', 'conservatives', 'liaison to conservative, libertarian and free market groups', 'conservative, libertarian'),
              ('Anthropic', 'now, in the same ad, as a wish', 'the media, a wish', 'relationships with right-of-center media, audiences, or institutions', 'right-of-center media,')))
    for j, row in enumerate(CELLS):
        low = y
        for x, (who, when, key, words, mark) in zip((L, RR-colw), row):
            z = t(x, y+68, who, 64, 800)
            t(x+z+24, y+68, when, 48, 500, MUTE)
            low = max(low, para(x, y+148, said(key, words), 66, colw, mark))
        y = low-30
        if not j:
            d.line((L, y, RR, y), fill=RULE, width=3)
            y += 10
    y += 14
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 6
    for s, col in ((f'One word was searched. Two ads of OpenAI want to {said("opposition, Texas", "reduce risk of opposition")} to its building sites, one of Meta speaks of {said("opposition, Meta", "local opposition")}.', INK),
                   (f'Anthropic’s ad also wants {said("its own aim", "credibility across the political spectrum")}. OpenAI’s wants the trust of groups {said("skeptical groups", "skeptical of OpenAI")}.', SEC),
                   ('Not in the count: Google and Amazon, whose own search finds three ads, on computer programs and film critics; Microsoft; Apple.', SEC),
                   ('Sources: the 22 job boards and the ads, Dec. 30, 2026; pac.org, Aug. 29, 2025; Fortune, Dec. 6, 2016. Every ad with its address is on the page.', MUTE)):
        y += 68
        t(L, y, s, 50, 500 if col == INK else 450, col, width=RR-L)
    need(y+56 <= H, 'too tall')
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for name, pic in pictures():
        pic.save(ROOT/name)
