"""Draws CARD.png and two previews: four pairs of printed passages with the same words marked, shared passages by bill, and what happened when."""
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

    B, N = table('shared_passages_by_bill'), table('what_happened')
    runs = [int(r['passages of six words or more shared with Anthropic’s framework of June 2026 and not in the ten older texts']) for r in B]
    need(runs == [0, 16, 7, 15] and [r['day'] for r in N][1:4] == ['2026-06-10', '2026-06-22', '2026-06-26'] and len(table('the_16_passages_in_13378_bills_and_papers')) == 16, 'the tables')

    def crop(name, x, y, width, draw_it=True):
        with Image.open(ROOT/'build/crops'/name) as c:
            c = c.convert('RGB')
            h = round(c.height*width/c.width)
            if draw_it:
                im.paste(c.resize((width, h), Image.Resampling.LANCZOS), (x, y))
        return h

    t(L, 190, 'Anthropic’s words. A Massachusetts bill.', 196, 600, serif=True, width=RR-L)
    t(L, 384, '12 days apart.', 196, 600, RUST, serif=True)
    t(1420, 384, '16 passages are in both and in nothing older among 13,378 AI bills and papers.', 60, 500, SEC, width=RR-1420)
    d.line((L, 440, RR, 440), fill=INK, width=4)
    half, x2 = 1640, L+1640+120
    t(L, 526, 'Anthropic, “Advanced AI Framework”', 64, 780)
    t(L, 596, 'published June 10, 2026, pages 7 and 8', 52, 500, SEC)
    t(x2, 526, 'House bill H.5527, section 106', 64, 780, RUST)
    t(x2, 596, 'June 22, 2026, lines 1422 to 1467', 52, 500, SEC)
    y = 640
    PAIRS = (('1  Four steps to grow the outside testers, in the same order', 'f4.png', 'b4.png', 1560), ('2  What the tester may ask', 'f1.png', 'b1.png', 1560),
             ('3  What the tester writes about', 'f2.png', 'b2.png', 1560), ('4  The tester certifies its independence', 'f3.png', 'b3.png', 1560))
    for title, a, b, wd in PAIRS:
        d.line((L, y, RR, y), fill=RULE, width=4)
        t(L, y+76, title, 60, 760)
        h = max(crop(a, L, y+112, wd), crop(b, x2, y+112, half))
        y += 112+h+30
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 86
    t(L, y, '5  New in Anthropic’s paper, bill by bill', 64, 780)
    t(x2, y, '6  What happened', 64, 780)
    LAB = (('Oct. 16, 2025', 'the older bill, S.2630'), ('June 22, 2026', 'House bill, H.5527'), ('July 24, 2026', 'Senate bill, S.3228'), ('Dec. 14, 2026', 'Missouri, HB 539'))
    for k, (r, (day, nm)) in enumerate(zip(B, LAB)):
        yy = y+96+k*100
        need(r['day'][:4] == day[-4:], 'a day')
        t(L, yy, day, 52, 700)
        t(L+400, yy, nm, 52, 500, SEC)
        x = L+960
        if runs[k]:
            d.rectangle((x, yy-46, x+runs[k]*34, yy+12), fill=RUST if k == 1 else '#d08a6c')
        t(x+runs[k]*34+20, yy+4, str(runs[k]) if runs[k] else 'none of it', 64, 800, RUST)
    EV = (('June 10', 'Anthropic publishes its paper'), ('June 22', 'a committee backs a bill with the words, 18 to 0'), ('June 26', 'Anthropic endorses the bill'), ('July 8', 'the House passes its bill without the AI rules'), ('July 23', 'the Senate puts the testers back, reworded'), ('July 30', 'six negotiators; open until Jan. 5, 2027'))
    for k, (day, s) in enumerate(EV):
        yy = y+88+k*70
        t(x2, yy, day, 52, 760, RUST if k in (0, 1) else INK)
        t(x2+260, yy, s, 52, 500, width=RR-x2-260)
    y += 480
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, c in (('No paper found says who put the words into the bill. Anthropic’s paper is public and asks policymakers to tailor it, and a third text that both took them from is possible.', 480, SEC),
                     ('The rules would bind Anthropic, too. New: six words or more, in no older text. 7 older passages are in both, too, from California’s law of 2025. The bill isn’t law. The marks are ours.', 480, SEC),
                     ('Sources   Anthropic, Advanced AI Framework; malegislature.gov, H.5527, S.2630, S.3228; Missouri HB 539; Boston Globe, June 26, 2026.', 450, MUTE)):
        y += 66
        t(L, y, s, 48, wt, c, width=RR-L)
    return im.crop((0, 0, W, int(y+60)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
