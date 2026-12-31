"""Draws CARD__v2.png and three previews: the 100 senators of December 2026, with their sums, out of the tables beside it."""
import csv
import sys
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, RR = 3600, 90, 3510
PAPER, INK, SEC, RUST, NONE, GRAY = '#faf9f5', '#141413', '#4a4843', '#b23a14', '#eae7de', '#5f5b53'
LIGHT, DARK = (248, 226, 211), (150, 40, 10)
STAR = ('Marsha Blackburn', 'Amy Klobuchar', 'Michael Bennet', 'Tim Scott', 'Mike Lee', 'Angela Alsobrooks', 'Bernie Moreno', 'Bernie Sanders', 'Jim Banks')


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def usd(v):
    v = Decimal(v)
    return f'${v:,.0f}' if v == v.to_integral_value() else f'${v:,.2f}'


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def notes():
    n = {r['who']: Decimal(r['dollars']) for r in table('not_in_the_count')}
    return (f"* Not in the count: for governor, {usd(n['Marsha Blackburn'])} to Blackburn, {usd(n['Amy Klobuchar'])} to Klobuchar, {usd(n['Michael Bennet'])} to Bennet; "
            f"to joint funds, with no part listed yet, {usd(n['Tim Scott'])} for Tim Scott, {usd(n['Angela Alsobrooks'])} for Alsobrooks, {usd(n['Bernie Moreno'])} for Moreno and {usd(n['Mike Lee'])} more for Lee; {usd(n['Bernie Sanders'])} to Sanders, an independent; {usd(n['Jim Banks'])} to Banks, where a corrected report no longer names Anthropic.")


def draw():
    im = Image.new('RGB', (W, 5200), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=520, c=INK, lh=1.25):
        f, line = font(size, w), ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                d.text((x, y), line, fill=c, font=f, anchor='ls')
                y, line = y+size*lh, ''
            line = (line+' '+z).strip()
        d.text((x, y), line, fill=c, font=f, anchor='ls')
        return y

    R = table('the_100_senators')
    need(len(R) == 100, 'not 100 senators')
    val = {r['senator']: Decimal(r['dollars']) for r in R}
    top = max(val.values())
    some = sum(v > 0 for v in val.values())
    t(L, 214, f'{some} of 100 senators in 2026 had money', 195, 600, serif=True, width=RR-L)
    t(L, 436, 'from people at Anthropic', 195, 600, RUST, serif=True, width=RR-L)
    G = [Decimal(r['dollars']) for r in table('the_givers')]
    need(57 <= len(G) <= 62 and sum(G[:10])*2 > sum(val.values()) and round(sum(val.values())/100000) == 23, 'the givers')
    t(L, 584, '$2.3 million from about 60 people. Ten of them gave more than half.', 100, 760, width=RR-L)
    y = para(L, 688, 'Gifts since January 2025 from people who list Anthropic as their employer, to Senate campaigns and leadership PACs. It is their own money, not the company’s.', 70, RR-L, 540, SEC)

    gap, y0, h, cols = 80, y+276, 236, 4
    c = (RR-L-gap)/(2*cols)
    parts = []
    for side, (head, p) in enumerate((('Republicans', 'R'), ('Democrats', 'D'))):
        x0 = L+side*(cols*c+gap)
        own = [r for r in R if r['party'] == p]
        paid = [r for r in own if val[r['senator']] > 0]
        parts.append((x0, [r for r in own if val[r['senator']] == 0]))
        t(x0, y0-120, f'{head}: {len(paid)} of {len(own)}', 108, 800)
        t(x0, y0-34, usd(sum(val[r['senator']] for r in own))+' in all', 72, 600, SEC)
        spots = list(enumerate(paid))
        if side:
            king = [r for r in R if r['party'] == 'I' and val[r['senator']] > 0]
            need([r['last name'] for r in king] == ['King'], 'the independents')
            spots.append((8*cols-1, king[0]))
        need(len(paid) == 30-side, 'the last row of tiles')
        for i, r in spots:
            x, y, v = x0+i % cols*c, y0+i//cols*h, val[r['senator']]
            k = float(v/top)**.75
            fill = tuple(round(a+(b-a)*k) for a, b in zip(LIGHT, DARK))
            ink = '#ffffff' if k > .58 else INK
            d.rectangle((x+5, y+5, x+c-5, y+h-5), fill=fill)
            t(x+c/2, y+72, r['last name'], 78, 720, ink, 'm', width=c-30)
            t(x+c/2, y+131, r['state']+(', independent' if r['party'] == 'I' else ''), 46, 600, ink, 'm')
            star = r['senator'] in STAR
            n = t(x+c/2-(16 if star else 0), y+211, usd(v), 78, 780, ink, 'm', width=c-26)
            if star:
                t(x+c/2-16+n/2+2, y+211, '*', 78, 780, ink)
    # what the shades mean stands in the free place of the last row
    t(L+2*c+40, y0+7*h+100, 'The darker the tile,', 62, 560, SEC, width=2*c-60)
    t(L+2*c+40, y0+7*h+176, 'the more money.', 62, 560, SEC, width=2*c-60)
    y1, h1 = y0+8*h+176, 98
    none = 100-some
    t(L, y1-42, f'The other {none}: none of this money listed', 96, 800)
    for side, (x0, rows) in enumerate(parts):
        rows = [(r, '') for r in rows]
        if side:
            rows += [(r, '') for r in R if r['party'] == 'I' and val[r['senator']] == 0]
        parts[side] = len(rows)
        for i, (r, more) in enumerate(rows):
            x, y = x0+i % cols*c, y1+i//cols*h1
            d.rectangle((x+5, y+5, x+c-5, y+h1-5), fill=NONE)
            t(x+c/2, y+68, f"{r['last name']} {r['state']}{more}{'*' if r['senator'] in STAR else ''}", 58, 640, '#3d3a35', 'm', width=c-30)
    need(parts == [22, 18], 'the gray tiles')
    y = para(L, y1+6*h1+96, notes(), 74, RR-L, 560, INK, 1.22)
    direct = sum(Decimal(r['given straight to the committees']) > 0 for r in R)
    need(direct == 45, 'the direct gifts alone')
    d.line((L, y+38, RR, y+38), fill=INK, width=4)
    y = para(L, y+116, 'Refunds are taken off. Of a gift to a joint fund, only the senator’s listed part counts; without joint funds it is 45 senators. PAC money and ads are not in it. Nothing here ties a gift to a vote.', 62, RR-L, 520, INK, 1.22)
    y = para(L, y+80, 'Source: reports to the Federal Election Commission received by December 9, 2026; many end on September 30.', 54, RR-L, 480, SEC)
    return im.crop((0, 0, W, int(y+50)))


def pictures():
    p = draw()
    yield 'CARD__v2.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}__v2.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
