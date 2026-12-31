"""Draws CARD.png and two previews: the changed paragraph of a candidate's AI plan, before and after, and the day the ads began."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, R = 3000, 120, 2880
paper, ink, sec, rule = '#faf9f5', '#141413', '#4a4843', '#d9d3c5'
rust, yellow = '#9a3e20', '#ffe27a'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(n, w, serif):
    f = ImageFont.truetype(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2'), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    im = Image.new('RGB', (W, 3600), paper)
    g = ImageDraw.Draw(im)
    para = {r['version']: r['words'] for r in table('the_paragraph')}
    ads = table('the_ads')[:2]
    dollars = sum(int(r['dollars']) for r in ads)
    need({r['first_shown'] for r in ads} == {'2026-02-26'}, 'first day')

    def text(y, s, n, w, c=ink, serif=False):
        f = font(n, w, serif)
        need(L+g.textlength(s, font=f) <= R, 'too wide: '+s)
        g.text((L, y), s, font=f, anchor='ls', fill=c)

    def passage(y, s, n, marks, gap=1.36):
        """the whole paragraph, word for word from the table, the key words on yellow"""
        f = font(n, 500, True)
        hot = [(s.index(m), s.index(m)+len(m)) for m in marks]
        lines, at, cur, sp = [[]], 0, 0, g.textlength(' ', font=f)
        for w in s.split(' '):
            i = s.index(w, at)
            at = i+len(w)
            z = g.textlength(w, font=f)
            if cur and cur+z > R-L:
                lines.append([])
                cur = 0
            lines[-1].append((w, cur, z, any(a <= i < b for a, b in hot)))
            cur += z+sp
        for k, l in enumerate(lines):
            yy = y+round(k*n*gap)
            for a, (w, x, z, h) in enumerate(l):
                if h:
                    to = l[a+1][1] if a+1 < len(l) and l[a+1][3] else x+z+8
                    g.rectangle((L+x-8, yy-round(n*.86), L+to, yy+round(n*.32)), fill=yellow)
            for w, x, z, h in l:
                g.text((L+x, yy), w, font=f, anchor='ls', fill=ink)
        return y+round((len(lines)-1)*n*gap)

    text(230, 'A candidate’s AI plan changed.', 170, 650, serif=True)
    text(430, 'Super PAC ads came two days later.', 170, 650, rust, True)
    text(560, 'Colin Allred, a Democrat, ran for Congress in Dallas. One paragraph of the plan is different.', 60, 500, sec)
    y = 745
    text(y, 'The file dated February 18, 2026', 66, 700)
    y = passage(y+130, para['February 18, 2026'], 98, ('creating confusion for companies', 'uniform and fair standards.'))
    y += 110
    g.line((L, y, R, y), fill=rule, width=5)
    y += 130
    text(y, 'The file dated February 24, 2026', 66, 700)
    y = passage(y+130, para['February 24, 2026'], 98, ('Any federal framework should add to these measures, not pre-empt them.',))
    y += 110
    g.line((L, y, R, y), fill=rule, width=5)
    y += 135
    text(y, 'February 26, 2026: a super PAC’s ads for Allred begin', 86, 740, rust)
    text(y+95, f'${dollars:,} from Jobs and Democracy PAC, which wants AI regulated', 60, 560)
    y += 230
    text(y, 'No document shows that anybody asked for the change. The dates are the server’s dates of the two PDFs. Set in our type.', 46, 450, sec)
    text(y+64, 'Sources: the campaign’s “A Roadmap for AI and Emerging Technologies,” page 1, both files; FEC report 1950951.', 46, 450, sec)
    return im.crop((0, 0, W, y+150))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    for n, i in pictures():
        if '--write' in sys.argv:
            i.save(ROOT/n)
        print(n, i.size)
