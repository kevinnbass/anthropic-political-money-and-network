"""Draws CARD.png and three previews: 28 squares, the 13 stories that name Anthropic ten times or more, words of 2023."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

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

    R = table('the_28_stories')
    S = {r['key']: r['the words'] for r in table('the_sentences')}
    N, V = 'times Anthropic is named', 'what the reader is told'
    full, half, none = [[r for r in R if r[V] == v] for v in ('Salesforce is an investor in Anthropic', 'only that the owner runs Salesforce', 'nothing')]
    need((len(R), len(full), len(half), len(none)) == (28, 8, 1, 19), 'the 28')
    big, deal = table('anthropic_ten_times_or_more'), table('openai_ten_times_or_more')
    need((len(big), sum(r['told or not'] == 'told' for r in big), len(deal), sum(r['the deal with OpenAI: told or not'] == 'told' for r in deal)) == (13, 5, 20, 5), 'ten times or more')
    t(L, 224, 'TIME left its owner out', 220, 600, serif=True, width=RR-L)
    t(L, 440, 'of 19 of 28 stories on Anthropic.', 220, 600, RUST, serif=True, width=RR-L)
    y = para(L, 568, 'Marc Benioff owns TIME and runs Salesforce, an investor in Anthropic. The 28 are TIME’s stories of 2026 with Anthropic, Claude or Amodei in the web address.', 80, RR-L, 520, SEC, 1.24, serif=False)
    y -= 34
    d.line((L, y, RR, y), fill=INK, width=4)

    # 1: one square a story
    y += 110
    t(L, y, '1  What TIME told its readers about its owner', 100, 780, width=RR-L)
    y += 50
    g, q = 22, (RR-L-13*22)/14
    for i in range(28):
        x, yy = L+(i % 14)*(q+g), y+(i//14)*(q*.62+g)
        d.rectangle((round(x), round(yy), round(x+q), round(yy+q*.62)), fill=RUST if i < 19 else SAND if i == 19 else GREEN)
    y = round(y+2*q*.62+g)+106
    x = L
    for s, c in (('19 nothing', RUST), ('1 only that the owner runs Salesforce', '#a8673f'), ('8 the investment', GREEN)):
        x += t(x, y, s, 88, 760, c)+90
    need(x-90 <= RR, 'the key is too wide')
    y += 50
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2: the stories that name Anthropic most
    y += 112
    t(L, y, '2  Of 13 stories that name Anthropic ten times or more, 8 don’t tell you', 100, 780, width=RR-L)
    t(L, y+92, 'The number is how often. Two of the 13 aren’t among the 28: I opened 548 TIME pages in all.', 80, 520, SEC, width=RR-L)
    y += 122
    for r in big:
        ok = r['told or not'] == 'told'
        c = GREEN if ok else RUST
        d.line((L, y, RR, y), fill=RULE, width=4)
        t(L+150, y+99, r[N], 92, 740, INK, a='r')
        t(L+200, y+96, r['headline'].replace("'", '’'), 90, 600, INK, width=2720)
        t(RR, y+97, 'told' if ok else 'not told', 88, 780, c, a='r')
        y += 130
    y += 6
    d.line((L, y, RR, y), fill=INK, width=4)

    # 3: its own rule
    y += 112
    t(L, y, '3  TIME in 2023, on AI investments of its owners and of Salesforce', 100, 780, width=RR-L)
    y = para(L, y+144, '“'+S['rule']+'”', 128, RR-L, 560, INK, 1.2, mark='where relevant.”')
    y -= 66
    d.line((L, y, RR, y), fill=INK, width=4)
    y = para(L, y+98, 'Some of the 19 are hard on Anthropic, and six name it only once or twice. TIME does no better on its own deal with OpenAI: 5 of 20 stories that name OpenAI ten times or more tell you about it. No document I have shows that Benioff touched a story.', 80, RR-L, 580, INK, 1.24, serif=False)
    y = para(L, y+2, 'Sources: time.com, all 6,302 addresses from January 1 to December 30, 2026, pages read December 30; Salesforce Ventures. Lynne Benioff is co-owner.', 58, RR-L, 480, MUTE, 1.24, serif=False)
    return im.crop((0, 0, W, int(y+6)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
