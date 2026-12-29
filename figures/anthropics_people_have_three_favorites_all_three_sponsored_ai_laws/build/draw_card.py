"""Draws CARD.png and two previews: what people at Anthropic gave to campaigns for Congress, and the two launch days, with two marked passages."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#b9b4a8'
NAMES = {'C00923706': ('Alex Bores', 'New York’s AI law'), 'C00909283': ('Scott Wiener', 'California’s AI law'), 'C00896670': ('Manny Rutinel', 'Colorado’s AI law'), 'C00532465': ('Mike Rounds',), 'C00438713': ('Mark Warner',),
         'C00720078': ('Jay Obernolte',), 'C00718866': ('Jon Ossoff',), 'C00445023': ('Brett Guthrie',), 'C00570994': ('Dan Sullivan',), 'C00895763': ('Ashley Moody',)}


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

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 32, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def slant(x, y, s):
        f = font(40, 600)
        n = Image.new('L', (int(d.textlength(s, font=f))+12, 56), 0)
        ImageDraw.Draw(n).text((4, 42), s, fill=255, font=f, anchor='ls')
        n = n.rotate(45, expand=True, resample=Image.Resampling.BICUBIC)
        im.paste(Image.new('RGB', n.size, INK), (int(x-14), int(y-n.height)), n)
    P, D = table('every_campaign'), table('the_two_days')
    need(len(P) == 305 and [r['number'] for r in P[:10]] == list(NAMES), 'the campaigns')
    t(L, 190, 'Anthropic’s people have three favorites.', 200, 600, serif=True, width=RR-L)
    t(L, 392, 'All three sponsored AI laws.', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 488, 'Three state lawmakers put their names to AI laws, and in 2026 all three ran for Congress. Here is what people who list', 58, 450, SEC, width=RR-L)
    t(L, 558, 'Anthropic as their employer gave to campaigns for Congress since January 2025.', 58, 450, SEC, width=RR-L)
    d.line((L, 606, RR, 606), fill=INK, width=4)
    mid, y = 1800, 700
    t(L, y, 'They gave to 305 campaigns. Three stand out', 66, 760, width=mid-L-60)
    t(L, y+62, 'The ten campaigns that got the most', 46, 500, SEC)
    y += 160
    top = float(P[0]['dollars_from_people_at_Anthropic'])
    for i, r in enumerate(P[:10]):
        v, n = float(r['dollars_from_people_at_Anthropic']), NAMES[r['number']]
        c = RUST if i < 3 else GRAY
        t(L, y+18, n[0], 52, 760 if i < 3 else 560, RUST if i < 3 else INK)
        d.rectangle((L+430, y-34 if i < 3 else y-26, L+430+920*v/top, y+34 if i < 3 else y+26), fill=c)
        if i < 3:
            t(L+452, y+17, n[1], 48, 700, '#ffffff', width=920*v/top-30)
        t(L+450+920*v/top, y+18, f'${v:,.0f}', 52, 760 if i < 3 else 600, RUST if i < 3 else SEC)
        y += 96 if i < 2 else 104 if i == 2 else 74
    left = y
    d.line((mid-30, 650, mid-30, left-30), fill=RULE, width=3)
    x0, y = mid+30, 700
    t(x0, y, 'The day Bores announced, a post asked for $7,000', 66, 760, RUST, width=RR-x0)
    t(x0, y+62, 'Eric Neyman: “My donation suggestion is $7,000 (the maximum), if you can afford it.”', 46, 500, SEC, width=RR-x0)
    cw = RR-x0-4

    def passage(y, name):
        crop = Image.open(ROOT/'images'/name).convert('RGB')
        crop = crop.resize((cw, round(crop.height*cw/crop.width)), Image.Resampling.LANCZOS)
        d.rectangle((x0, y, x0+cw+4, y+4+crop.height), fill=RULE)
        im.paste(crop, (x0+2, y+2))
        return y+crop.height
    y = passage(y+100, 'neyman_20251020_link.png')
    t(x0, y+92, 'And what does a gift do?', 66, 760, RUST, width=RR-x0)
    t(x0, y+154, 'Neyman two days later, in a post for Scott Wiener', 46, 500, SEC, width=RR-x0)
    y = passage(y+190, 'neyman_20251022_bonds.png')+80
    y = max(left, y)
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    t(L, y, 'Two announcements, two days apart. Eight gave on both days', 66, 760, width=RR-L)
    t(L, y+62, 'Every dot is one person who lists Anthropic, with a letter. In rust: gave on both days. 18 of the 20 gave Bores exactly $7,000', 46, 500, SEC, width=RR-L)
    xs = L+650
    step = (RR-xs-30)/22
    col = {chr(65+i): xs+step*i+step/2 for i in range(22)}
    y += 260
    for key, day, who in (('2025-10-20, Bores', 'October 20, 2025', 'Bores announces'), ('2025-10-22, Wiener', 'October 22, 2025', 'Wiener announces')):
        R = [r for r in D if r['day_and_campaign'] == key]
        s = sum(int(r['dollars']) for r in R)
        t(L, y-24, day, 50, 760)
        t(L, y+34, who, 46, 500, SEC)
        t(L, y+100, f'${s:,.0f}', 62, 760, RUST)
        d.line((xs, y, RR, y), fill=RULE, width=4)
        for r in R:
            x, on = col[r['person']], r['gave_on_both_days'] == 'yes'
            d.ellipse((x-46, y-46, x+46, y+46), fill=RUST if on else GRAY)
            t(x, y+18, r['person'], 50, 760, '#ffffff' if on else INK, 'm')
            slant(x, y-56, f'${int(r["dollars"]):,}')
        y += 300
    y -= 150
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('Bores lost the primary and sent $108,500 of the $263,000 back to the givers. Wiener and Rutinel won their seats. 27 people gave to all three, $483,100.',
                              'With shares that joint funds passed on. Reports to September 30 (Bores) and November 23, 2026. $7,000 is the most a person may give for a primary and a general election.',
                              'It’s personal money and legal. Of the other 372 people who gave to Bores that day, 158 gave $7,000, too. Politico: much of the day’s money was bundled by Neyman and a partner.')):
        t(L, y+66+k*60, line, 48, 500, SEC, width=RR-L)
    t(L, y+256, 'Sources   Federal Election Commission, newest version of every campaign’s reports; legislatures of New York, California and Colorado; Neyman’s posts of October 20 and 22, 2025; Politico, November 6, 2026.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+296)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
