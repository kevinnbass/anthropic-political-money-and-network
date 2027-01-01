"""Draws CARD.png and two previews: what all leadership PACs got from named people since January 2025, by the employer they list."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY, BAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#b9b4a8', '#f3e6dc'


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
        need(size >= 32, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return d.textlength(s, font=font(size, w, serif))
    P, Q, M, C, T = table('employers_of_the_givers'), table('every_leadership_PAC'), table('by_month'), table('the_committee'), table('the_24_democrats')
    need(round(sum(float(r['dollars_from_people_at_Anthropic']) for r in Q)) == 1822381 == round(float(P[0]['dollars'])), 'the sum')
    t(L, 190, 'Anthropic’s people put $1.8 million', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 392, 'into 116 lawmakers’ second wallets.', 200, 600, serif=True, width=RR-L)
    t(L, 488, 'A leadership PAC is a fund that a politician runs beside the campaign. Here is what all of them got from named people', 58, 450, SEC, width=RR-L)
    t(L, 558, 'since January 2025, by the employer they list. The law allows a person $5,000 a year for each PAC.', 58, 450, SEC, width=RR-L)
    d.line((L, 606, RR, 606), fill=INK, width=4)
    # the ranking
    mid = 1850
    y = 700
    t(L, y, 'No other company’s people come close', 66, 760, width=mid-L-60)
    t(L, y+62, 'The ten employers with the most from their people', 46, 500, SEC)
    y += 150
    top = float(P[0]['dollars'])
    for i, r in enumerate(P[:10]):
        v = float(r['dollars'])
        t(L, y+18, r['employer'], 50, 760 if not i else 560, RUST if not i else INK, width=480)
        d.rectangle((L+500, y-28, L+500+620*v/top, y+28), fill=RUST if not i else GRAY)
        t(L+520+620*v/top, y+18, f'${v:,.0f}', 50, 760 if not i else 620, RUST if not i else SEC)
        if not i:
            t(L+500, y+82, f'more than 50 people, {r["leadership_PACs"]} PACs, {r["members_of_Congress"]} members of Congress', 44, 560, RUST)
            y += 66
        y += 84
    left = y
    # the committee
    d.line((mid-30, 650, mid-30, left-40), fill=RULE, width=3)
    x0 = mid+30
    y = 700
    need((C[0]['Democrats_on_Energy_and_Commerce'], C[0]['other_House_Democrats']) == ('14', '24') and sum(r['gift_to_the_leadership_PAC'] == 'yes' for r in T) == 14, 'the committee')
    t(x0, y, '14 of 24 Democrats on Energy and Commerce', 66, 760, RUST, width=RR-x0)
    t(x0, y+62, 'The FRONTIER Act went to this committee first. Rust: their PAC got gifts', 46, 500, SEC, width=RR-x0)
    cw = (RR-x0)/4
    y += 118
    for i, r in enumerate(T):
        cx, cy = x0+(i % 4)*cw, y+(i//4)*82
        on = r['gift_to_the_leadership_PAC'] == 'yes'
        d.rounded_rectangle((cx, cy, cx+cw-14, cy+68), 12, fill=RUST if on else '#e9e5da')
        last = r['member'].replace(', Jr.', '').split()[-1]
        t(cx+(cw-14)/2, cy+48, last, 40, 660, '#ffffff' if on else MUTE, 'm', width=cw-40)
    y += 6*82+64
    t(x0, y, 'And 24 of the other 192 House Democrats', 54, 760, width=RR-x0)
    y += 44
    for i in range(192):
        cx, cy = x0+17+(i % 32)*50.5, y+(i//32)*44
        d.ellipse((cx-16, cy-16, cx+16, cy+16), fill=RUST if i < 24 else '#d9d4c7')
    y += 6*44+30
    best = max(int(r['Democrats_on_Energy_and_Commerce_of_24']) for r in P[1:])
    need(len(P) == 35, 'the employers')
    t(x0, y+12, f'None of the 34 other employers we checked reaches more than {best} of the 24.', 46, 560, INK, width=RR-x0)
    y = max(left, y+50)
    d.line((L, y, RR, y), fill=INK, width=4)
    # whose wallets
    y += 92
    base = y
    S = [r for r in Q if r['chamber'] in ('House', 'Senate')][:10]
    t(L, y, 'Whose wallets got the most', 66, 760, width=mid-L-60)
    t(L, y+62, '62 Democrats, 53 Republicans and an independent got some', 46, 500, SEC, width=mid-L-60)
    y += 140
    for r in S:
        n = r['politician'].replace(' W. ', ' ').replace(' B. ', ' ').replace(' K. ', ' ')
        v = float(r['dollars_from_people_at_Anthropic'])
        t(L, y+16, n, 48, 620, width=480)
        t(L+500, y+16, r['party'][0], 44, 600, MUTE)
        d.rectangle((L+560, y-24, L+560+720*v/59000, y+24), fill=RUST)
        t(L+580+720*v/59000, y+17, f'${v:,.0f}', 48, 700, RUST)
        y += 70
    low = y
    y = base
    d.line((mid-30, y-60, mid-30, low-20), fill=RULE, width=3)
    t(x0, y, 'September 2026: $640,000 to 48 PACs', 66, 760, width=RR-x0)
    t(x0, y+62, 'People at Anthropic to leadership PACs, October 2025 to October 2026', 46, 500, SEC, width=RR-x0)
    B = [r for r in M if r['month'] >= '2025-10' and r['month'] <= '2026-10']
    names = {'2025-10': 'Oct.', '2025-11': 'Nov.', '2025-12': 'Dec.', '2026-01': 'Jan.', '2026-02': 'Feb.', '2026-03': 'March', '2026-04': 'April', '2026-05': 'May', '2026-06': 'June', '2026-07': 'July', '2026-08': 'Aug.', '2026-09': 'Sept.', '2026-10': 'Oct.'}
    val = {r['month']: (float(r['dollars']), float(r['of_it_from_one_person'])) for r in B}
    foot, hi = low-90, low-90-(base+190)
    step = (RR-x0)/len(names)
    for i, (k, n) in enumerate(names.items()):
        v, one = val.get(k, (0, 0))
        cx = x0+i*step+step/2
        h, g = hi*v/640000, hi*one/640000
        d.rectangle((cx-44, foot-h, cx+44, foot), fill=RUST)
        if one:
            d.rectangle((cx-44, foot-g, cx+44, foot), fill=GRAY)
        if v:
            t(cx, foot-h-16, f'${v/1000:,.0f}k' if v >= 0 else '', 40, 640, INK, 'm')
        t(cx, foot+50, n, 40, 560, SEC, 'm', width=step-6)
    d.rectangle((x0+10, base+128, x0+54, base+172), fill=GRAY)
    t(x0+70, base+166, 'one person, in February $5,000 each to 29 PACs', 44, 560, SEC, width=RR-x0-80)
    y = low+10
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('118 of the 120 PACs belong to 116 members of Congress at the time. They got $1,767,381 of it. Reports to November 23, 2026, with joint funds’ shares.',
                              'People who list no employer or “retired” gave far more in all. It’s personal money, the PACs are legal, and nothing here says why somebody gave.')):
        t(L, y+66+k*60, line, 48, 500, SEC, width=RR-L)
    t(L, y+196, 'Sources   Federal Election Commission, 8,349 reports of 915 leadership PACs and its list of their sponsors; the Clerk of the House, committee lists of December 2026.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+236)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
