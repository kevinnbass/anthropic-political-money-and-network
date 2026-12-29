"""Draws CARD.png and two previews: seven days of 2026, the gifts to San Francisco's Democratic Party and what it paid for Scott Wiener."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4600, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, GRAY, BAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#1d4e6b', '#b9b4a8', '#f3e6dc'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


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

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 36, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return d.textlength(s, font=font(size, w, serif))

    def slant(x, y, s, size, c=INK, w=600):
        f = font(size, w)
        wide, high = int(d.textlength(s, font=f))+6, int(size*1.35)
        g = Image.new('L', (wide, high), 0)
        ImageDraw.Draw(g).text((2, high//2), s, fill=255, font=f, anchor='lm')
        q = g.rotate(45, expand=True, resample=Image.BICUBIC)
        k = high/2*.7071
        im.paste(Image.new('RGB', q.size, c), (int(x-k), int(y-q.height+k)), q)
    A, V, P = table('the_ten_gifts'), table('who_gave_before_the_ads'), table('what_the_party_spent_on_federal_candidates')
    ten = sum(int(r['dollars']) for r in A)
    need((len(A), ten, sum(r['gave_the_party_before_since_2024'] == '0' for r in A)) == (10, 91000, 9), 'the ten')
    t(L, 190, 'The Supreme Court lifted a limit.', 190, 600, serif=True, width=RR-L)
    t(L, 386, 'Scott Wiener got $100,000 in ads.', 190, 600, RUST, serif=True, width=RR-L)
    t(L, 486, 'Wiener wrote California’s AI safety law, which Anthropic endorsed, and ran for Congress in 2026 against another Democrat, Connie Chan.', 58, 450, SEC, width=RR-L)
    d.line((L, 540, RR, 540), fill=INK, width=4)
    # the days, June 1 to November 12, on one line; the height of a bar is its dollars
    from datetime import date
    x0, x1, base, top = 120, 3440, 1690, 900
    pos = lambda m, k: x0+(x1-x0)*((date(2026, m, k)-date(2026, 6, 1)).days)/((date(2026, 11, 12)-date(2026, 6, 1)).days)
    high = lambda v: v/100000*(base-top)
    d.line((L, base, RR, base), fill=INK, width=5)
    for m, n in ((6, 'June'), (7, 'July'), (8, 'August'), (9, 'September'), (10, 'October'), (11, 'November')):
        x = pos(m, 1)
        d.line((x, base, x, base+22), fill=INK, width=4)
        t(x+12, base+62, n, 46, 560, SEC)
    x = pos(6, 30)
    d.rectangle((L, base-high(65300), x, base), fill='#dfe7ea')
    d.line((L, base-high(65300), x, base-high(65300)), fill=BLUE, width=10)
    t((L+x)/2, base-high(65300)+90, 'The limit', 54, 700, BLUE, 'm')
    t((L+x)/2, base-high(65300)+170, '$65,300', 82, 780, BLUE, 'm')
    for k, z in enumerate(('for a state party with', 'all its counties, for most', 'candidates for the House')):
        t((L+x)/2, base-high(65300)+236+k*56, z, 44, 560, BLUE, 'm')
    d.line((x, 700, x, base), fill=BLUE, width=8)
    t(x+30, 742, 'June 30', 54, 760, BLUE)
    for k, z in enumerate(('The Supreme Court ends', 'the limits on what a party', 'may spend together with', 'its candidate.')):
        t(x+30, 812+k*62, z, 50, 560, INK)
    # the ten gifts, stacked by day of giving as they came in
    run = 0
    for r in A:
        m, k = int(r['day'][5:7]), int(r['day'][8:])
        a = run
        run += int(r['dollars'])
        x = pos(m, k)
        d.rectangle((x, base-high(run), pos(9, 23), base-high(a)), fill=RUST if A.index(r) % 2 else '#a9512f')
        if r['person'] == 'J':
            t(pos(9, 23)+10, base-high(a)-high(int(r['dollars']))/2+12, 'J', 36, 760, RUST)
        else:
            t(x+12, base-high(a)-high(int(r['dollars']))/2+12, r['person'], 36, 760, '#ffffff')
    t(pos(8, 20)-10, base-high(ten)-190, 'August 20 to September 22', 54, 760, RUST)
    t(pos(8, 20)-10, base-high(ten)-124, 'Ten people at Anthropic give San', 50, 560, INK)
    t(pos(8, 20)-10, base-high(ten)-62, 'Francisco’s Democratic Party $91,000.', 50, 560, INK)
    x = pos(10, 16)
    d.rectangle((x-55, base-high(100000), x+55, base), fill=INK)
    t(x, base-high(100000)-190, 'October 16', 54, 760, INK, 'm')
    t(x, base-high(100000)-124, 'The party pays $100,000', 50, 560, INK, 'm')
    t(x, base-high(100000)-62, 'for Wiener’s digital ads.', 50, 560, INK, 'm')
    d.line((x-55, base-high(65300), x+75, base-high(65300)), fill='#ffffff', width=8)
    d.line((x+55, base-high(65300), x+110, base-high(65300)), fill=BLUE, width=10)
    t(x+126, base-high(65300)+4, 'the old limit', 48, 700, BLUE)
    for k, z in enumerate(('for a state party with', 'all its counties, $65,300')):
        t(x+126, base-high(65300)+58+k*54, z, 44, 560, BLUE, width=RR-x-126)
    x = pos(11, 3)
    d.line((x, 1470, x, base), fill=INK, width=8)
    t(x+22, 1512, 'Nov. 3', 50, 760, INK)
    t(x+22, 1572, 'Wiener', 46, 560, INK)
    t(x+22, 1628, 'wins.', 46, 560, INK)
    y = base+170
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+92, 'What the party spent on federal candidates', 68, 760, INK, width=1980)
    t(L, y+152, 'Its federal reports, 2024 and 2026', 48, 500, SEC)
    yy = y+232
    bars = []
    for r in P:
        name = 'Scott Wiener' if r['candidate'] == 'Scott Wiener' else r['candidate'].replace('Kamala Harris and Tim Walz', 'Harris and Walz')
        m, a = float(r['mailers_signs_and_doorhangers']), float(r['digital_ads_together_with_the_candidate'])
        if bars and bars[-1][1] == name:
            bars[-1] = (r['year'], name, bars[-1][2]+m, bars[-1][3]+a)
        else:
            bars.append((r['year'], name, m, a))
    need(round(sum(b[2]+b[3] for b in bars if b[1] == 'Scott Wiener')) == 157534, 'Wiener')
    for yr, name, m, a in bars:
        t(L, yy+14, yr, 46, 560, SEC)
        t(L+130, yy+14, name, 52, 700, INK, width=430)
        k = 1050/157534
        d.rectangle((L+580, yy-34, L+580+m*k, yy+26), fill=GRAY)
        if a:
            d.rectangle((L+580+m*k, yy-34, L+580+(m+a)*k, yy+26), fill=INK)
            t(L+580+(m+a/2)*k, yy+12, 'ads $100,000', 44, 700, '#ffffff', 'm')
            t(L+580+m*k/2, yy+12, 'mailers', 40, 620, INK, 'm')
        t(L+580+(m+a)*k+20, yy+14, f'${m+a:,.0f}', 50, 740 if a else 560, INK)
        yy += 92
    q = 2240
    d.line((q-60, y+40, q-60, yy-30), fill=RULE, width=3)
    need(round(ten/sum(int(r['dollars']) for r in V)*100) == 33, 'a third')
    t(q, y+92, 'Ten people at Anthropic gave a third of the gifts', 68, 760, INK, width=RR-q)
    t(q, y+152, 'What people gave from August 20 to October 15', 48, 500, SEC)
    tot = sum(int(r['dollars']) for r in V)
    k = (RR-q)/tot
    d.rectangle((q, y+200, q+ten*k, y+300), fill=RUST)
    d.rectangle((q+ten*k, y+200, RR, y+300), fill=GRAY)
    t(q+20, y+266, '$91,000', 52, 740, '#ffffff')
    t(q+ten*k+20, y+266, f'${tot-ten:,}', 52, 740, INK)
    t(q, y+362, 'ten people', 48, 620, RUST)
    t(q, y+418, 'at Anthropic', 48, 620, RUST)
    t(q+ten*k+20, y+362, f'{V[1]["people"]} others, {V[1]["from_san_francisco"]} of them', 48, 560, SEC, width=RR-q-ten*k-20)
    t(q+ten*k+20, y+418, 'from San Francisco', 48, 560, SEC)
    t(q, y+500, 'Nine of the ten appear in none of the party’s earlier', 48, 560, INK, width=RR-q)
    t(q, y+558, 'federal reports since 2024. All ten also gave to Wiener.', 48, 560, INK, width=RR-q)
    y = max(yy, y+590)+10
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+84, 'No line in the reports says that a gift was meant for Wiener, and none says whose money paid for the ads.', 66, 700, INK, width=RR-L)
    t(L, y+156, 'The $100,000 is the party’s largest payment in its federal reports since 2024, and the first on Schedule F, the list for spending together with', 46, 500, SEC, width=RR-L)
    t(L, y+214, 'a candidate. The party also paid for a voter guide and other mailers.', 46, 500, SEC, width=RR-L)
    t(L, y+278, 'Sources   San Francisco Democratic County Central Committee, 15 reports to the FEC; Supreme Court, NRSC v. FEC, No. 24-621; 11 CFR 109.32 and 109.33;', 44, 450, MUTE, width=RR-L)
    t(L, y+334, 'FEC Record, July 1, 2026; Ballotpedia News, November 9, 2026.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, 3600, int(y+374)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
