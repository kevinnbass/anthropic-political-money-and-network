"""Draws CARD.png and three previews out of tables/by_year.tsv, the_ten.tsv and by_person_2026.tsv: gifts to candidates for state office by people who list Anthropic as their employer."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4310, 110, 3490
PAPER, INK, SEC, RULE, RUST = '#faf9f5', '#141413', '#4a4843', '#e1dcd0', '#b23a14'
SIZES = (1000, 430, 390)


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


@lru_cache(None)
def font(s, w=500, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=60, w=500, c=INK, a='l', serif=False, width=None):
        n = d.textlength(s, font=font(size, w, serif))
        if size < 40 or n > (width or RR-L):
            raise ValueError(f'does not fit: {s} {n}')
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return n
    years, ten = table('by_year'), table('the_ten')
    v = {r['year']: float(r['dollars to candidates']) for r in years}
    t(L, 215, f"Anthropic staff gave state candidates ${v['2024']:,.0f} in 2024,", 134, 600, INK, serif=True)
    t(L, 375, f"${v['2026']/1e6:.0f} million in 2026.", 134, 600, RUST, serif=True)
    t(L, 490, 'Gifts to candidates for state office from people who list Anthropic as their employer, in the', 66, c=SEC)
    t(L, 575, 'states whose records I have. It is their own money, and giving is legal.', 66, c=SEC)
    # years, one scale
    base, top, bw, step = 1390, 790, 380, 575
    k = (base-top)/v['2026']
    share = float(table('by_person_2026')[9]['percent of all'])
    if not 72 <= share < 75:
        raise ValueError('almost three quarters')
    t(L, 850, 'Ten people gave almost three quarters', 88, 600, serif=True)
    t(L, 955, 'of the 2026 money.', 88, 600, serif=True)
    t(L, 1070, f"2022 was the last big year for governors' races: ${v['2022']:,.0f}.", 66, c=SEC, width=2700)
    for i, r in enumerate(years):
        y, x, hot = r['year'], L+20+i*step, r['year'] in ('2024', '2026')
        if i == 5:
            x = RR-bw-75
        h = max(3, round(v[y]*k))
        d.rectangle((x, base-h, x+bw, base), fill=RUST if hot else SEC)
        t(x+bw/2, base-h-36, f'${v[y]:,.0f}', 92 if y == '2026' else 78 if hot else 70, 700 if hot else 550, RUST if hot else INK, 'm')
        t(x+bw/2, base+84, y, 76, 700 if hot else 500, a='m')
        p = int(r['people'])
        t(x+bw/2, base+158, f"{p} {'person' if p == 1 else 'people'}", 60, c=SEC, a='m')
    d.line((L, base, RR, base), fill=INK, width=4)
    # the ten
    y = 1735
    d.line((L, y-115, RR, y-115), fill=RULE, width=4)
    t(L, y, 'The ten candidates who got the most in 2026', 100, 600, serif=True)
    x1, x2, x3 = L, 1475, 2650
    t(x1, y+100, 'Candidate, party, race', 58, 600, SEC)
    t(x2, y+100, 'From people who list Anthropic', 58, 600, SEC)
    t(x3, y+100, 'What became of each', 58, 600, SEC)
    big, y, rh = float(ten[0]['dollars in 2026']), y+135, 214
    for r in ten:
        d.line((L, y, RR, y), fill=RULE, width=3)
        t(x1, y+92, r['candidate'], 78, 700, width=x2-x1-30)
        race = r['office'] if r['office'].startswith(r['state']) or r['state'] in r['office'] else f"for {r['office']} of {r['state']}"
        t(x1, y+170, f"{r['party']}, {race}", 58, c=SEC, width=x2-x1-30)
        v1 = float(r['dollars in 2026'])
        n = round(v1/big*660)
        d.rectangle((x2, y+48, x2+n, y+164), fill=RUST)
        t(x2+n+24, y+100, f'${v1:,.0f}', 74, 700, width=x3-x2-n-54)
        p = int(r['people in 2026'])
        t(x2+n+24, y+170, f"from {p} {'person' if p == 1 else 'people'}", 58, c=SEC, width=x3-x2-n-54)
        t(x3, y+130, r['what became of the candidate'], 62, 600, width=RR-x3)
        y += rh
    d.line((L, y, RR, y), fill=RULE, width=3)
    other = float(next(r for r in years if r['year'] == '2026')['dollars to all others'])+950000  # the DGA Victory Fund, see README
    for i, s in enumerate([
            f"Left out: ${other/1e6:.1f} million in 2026 to parties, PACs and funds, $1.0 million of it to Anthropic's own Texas PAC.",
            'Reports on file in December 2026, less money sent back. Outside Massachusetts the newest gift is from October.',
            'Records are missing in 15 states. Source: campaign reports to the states.']):
        t(L, y+88+i*78, s, 58, c=SEC)
    if y+88+2*78 > H-45:
        raise ValueError('foot')
    return im


def pictures():
    im = draw()
    yield 'CARD.png', im
    for n in SIZES:
        yield f'preview{n}.png', im.resize((n, round(H*n/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    for name, im in pictures():
        im.save(out/name, optimize=True)
