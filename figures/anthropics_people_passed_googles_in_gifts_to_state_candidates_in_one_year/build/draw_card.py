"""Draws CARD.png and the previews out of tables/by_company_and_year.tsv and tables/left_out_2026.tsv: gifts to candidates for state office, seven companies, 2021 to 2026."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4310, 110, 3490
PAPER, INK, SEC, GRAY, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#8d887c', '#e1dcd0', '#b23a14'
YEARS = [str(y) for y in range(2021, 2027)]


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


@lru_cache(None)
def font(s, w=500, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def usd(v):
    return f'${v:,.0f}'


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=56, w=500, c=INK, a='l', serif=False):
        n = d.textlength(s, font=font(size, w, serif))
        left = {'l': x, 'm': x-n/2, 'r': x-n}[a]
        if size < 50 or left < L-5 or left+n > RR+5:
            raise ValueError(f'does not fit: {s} {n}')
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return n
    rows = table('by_company_and_year')
    v = {(r['company'], r['year']): float(r['dollars to candidates for state office']) for r in rows}
    who = {(r['company'], r['year']): r for r in rows}
    others = [c for c in dict.fromkeys(r['company'] for r in rows) if c != 'Anthropic']
    end = v['Anthropic', '2026']
    # title
    t(L, 240, "Anthropic's people passed Google's in", 186, 600, serif=True)
    n = t(L, 440, 'gifts to state candidates.', 186, 600, serif=True)
    t(L+n+45, 440, 'In one year.', 186, 600, RUST, serif=True)
    t(L, 575, 'Gifts to the campaigns of candidates for state office, in ten states, from', 88, c=SEC)
    t(L, 690, 'people who list the company as their employer.', 88, c=SEC)
    # seven lines, one scale
    base, top, x0, x1 = 2170, 860, 650, 2480
    X = {y: x0+i*(x1-x0)/5 for i, y in enumerate(YEARS)}

    def yy(q):
        return base-(base-top)*q/end
    for y in YEARS:
        d.line((X[y], top, X[y], base), fill=RULE, width=3)
    d.line((x0, base, x1, base), fill=GRAY, width=3)
    for c in others:
        d.line([(X[y], yy(v[c, y])) for y in YEARS], fill=INK if c == 'Google' else '#b9b4a8', width=15 if c == 'Google' else 8, joint='curve')
    p = [(X[y], yy(v['Anthropic', y])) for y in YEARS]
    d.line(p, fill=RUST, width=26, joint='curve')
    d.ellipse((p[-1][0]-28, p[-1][1]-28, p[-1][0]+28, p[-1][1]+28), fill=RUST)
    # the names and the end numbers
    t(x1+70, top+40, 'Anthropic', 136, 700, RUST)
    t(x1+70, top+215, usd(end), 170, 700, RUST)
    small = sorted(others, key=lambda c: -v[c, '2026'])
    t(x1+70, 1640, small[0]+' '+usd(v[small[0], '2026']), 100, 700, INK)
    for i, c in enumerate(small[1:]):
        t(x1+70, 1765+i*88, c+' '+usd(v[c, '2026']), 70, 500, SEC)
    # the years, the elections and the two rows of numbers
    for y in YEARS:
        t(X[y], base+125, y, 96, 700 if y in ('2025', '2026') else 500, a='m')
        if y in ('2022', '2026'):
            t(X[y], base+205, '9 of the 10 states', 58, 500, SEC, 'm')
            t(X[y], base+275, 'elected a governor', 58, 500, SEC, 'm')
    for c, y, col in (('Google', base+405, INK), ('Anthropic', base+515, RUST)):
        t(L, y, c, 72, 700, col)
        for q in YEARS:
            t(X[q], y, usd(v[c, q]), 68, 700 if q in ('2025', '2026') else 500, col, 'm')
    # one comparison
    y = base+610
    d.line((L, y, RR, y), fill=RULE, width=4)
    t(L, y+135, 'In 2026 they gave more than twice what people', 124, 600, serif=True)
    t(L, y+270, 'at these six companies gave together', 124, 600, serif=True)
    k = 2540/end
    six = sum(round(v[c, '2026']) for c in others)
    t(L, y+395, 'Anthropic', 80, 700, RUST)
    d.rectangle((L, y+425, L+round(end*k), y+545), fill=RUST)
    t(L+round(end*k)+40, y+533, usd(end), 136, 700, RUST)
    t(L, y+655, 'Google, Nvidia, Meta, Microsoft, OpenAI and Andreessen Horowitz', 80, 700, SEC)
    d.rectangle((L, y+685, L+round(six*k), y+805), fill=GRAY)
    t(L+round(six*k)+40, y+793, usd(six), 136, 700, INK)
    # foot
    left = {r['company']: float(r['parties, PACs and outside groups']) for r in table('left_out_2026')}
    foot = [('It is their own money, and giving is legal. At both companies, a few people gave most of it.', 76, 600, INK),
            ("Not counted: parties, PACs and outside groups. There Google's people gave far more in 2026,", 74, 500, SEC),
            (f"${left['Google']/1e6:.1f} million. Anthropic's people gave ${left['Anthropic']/1e6:.1f} million.", 74, 500, SEC),
            ('Gifts reported by December 2026, less money paid back. Source: campaign reports to California,', 66, 500, SEC),
            ('Colorado, Illinois, Massachusetts, Michigan, Minnesota, New Mexico, New York, Texas, Virginia.', 66, 500, SEC),
            ("New York's file names no employers in 2021 and 2022.", 66, 500, SEC)]
    y += 930
    for s, size, w, c in foot:
        t(L, y, s, size, w, c)
        y += 92
    if y-92 > H-50:
        raise ValueError(f'foot {y}')
    return im


def pictures():
    im = draw()
    yield 'CARD.png', im
    for n in (1000, 430, 390):
        yield f'preview{n}.png', im.resize((n, round(H*n/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    for name, im in pictures():
        im.save(out/name, optimize=True)
