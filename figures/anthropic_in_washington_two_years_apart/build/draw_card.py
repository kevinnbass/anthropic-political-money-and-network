"""Draws CARD.png out of the tables of this page with the fonts in build/fonts. draw_card.py --write writes it; count.py --check compares it."""
import csv, datetime as dt, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, R, X1 = 3000, 3640, 110, 2890, 2190
PAPER, INK, SEC, RULE, RUST, TINT = '#faf9f5', '#141413', '#4a4843', '#d9d3c5', '#9a3e20', '#f0dcd2'
T = lambda n: list(csv.DictReader(open(ROOT/'tables'/n, encoding='utf8'), delimiter='\t'))
D0, D1 = dt.date(2024, 1, 1), dt.date(2027, 1, 1)
X = lambda d: L+(X1-L)*(d-D0).days/(D1-D0).days
TITLE = [("Anthropic’s rise in Washington", INK), ('took two years', RUST)]


def font(n, w, serif=False):
    f = ImageFont.truetype(str(ROOT/'build'/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def numbers():
    days = sorted(r['first_gift_of_its_people'] for r in T('the_535_seats.tsv') if r['first_gift_of_its_people'])
    q = T('lobbyists_and_lobbying_dollars_by_quarter.tsv')
    s = T('the_20_senate_committees.tsv')
    more = sum(float(r['from_people_at_anthropic']) > float(r['from_people_at_google_microsoft_amazon_and_meta']) for r in s)
    return [dt.date.fromisoformat(d) for d in days], q, (more, len(s)), len(T('members_of_january_2025_with_a_tie.tsv'))


def draw():
    days, q, (more, all_), old = numbers()
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    t = lambda x, y, s, f, c=INK, a='ls': d.text((x, y), s, font=f, fill=c, anchor=a)
    small, head, lab, big = font(74, 450), font(88, 650), font(82, 650), font(300, 600, True)
    y = 250
    for s, c in TITLE:
        t(L, y, s, font(196, 600, True), c)
        y += 210
    panels = [(620, 1240), (1440, 2000), (2200, 2760)]     # heading line and floor
    for yr in (2025, 2026):
        for a, b in panels:
            d.line([(X(dt.date(yr, 1, 1)), a+60), (X(dt.date(yr, 1, 1)), b)], fill=RULE, width=4)
    qs = [(dt.date(int(r['year']), 3*int(r['quarter'])-2, 1), (dt.date(int(r['year']), 3*int(r['quarter']), 28)+dt.timedelta(4)).replace(day=1),
           int(r['lobbyists_named_on_the_reports']), int(r['dollars_on_its_own_report'])) for r in q]

    def step(pts, floor):
        d.polygon([(pts[0][0], floor)]+pts+[(pts[-1][0], floor)], fill=TINT)
        d.line(pts, fill=RUST, width=16, joint='curve')

    def end(floor, n, lines, size=300):
        t(R, floor-140, n, font(size, 600, True), RUST, 'rs')
        for i, s in enumerate(lines):
            t(R, floor-45+i*82, s, small, SEC, 'rs')

    # seats, day by day
    a, b = panels[0]
    t(L, a, 'Seats in the new Congress with a gift from people at Anthropic', head)
    k = (b-a-190)/275
    pts, n = [(X(dt.date(2025, 1, 1)), b)], 0
    for g in sorted(set(days)):
        m = sum(z <= g for z in days)
        pts += [(X(g), b-n*k), (X(g), b-m*k)]
        n = m
    pts.append((X(dt.date(2026, 11, 23)), b-n*k))
    step(pts, b)
    for g, s in ((dt.date(2025, 12, 31), 'end of 2025'), (dt.date(2026, 6, 30), 'end of June'), (dt.date(2026, 11, 3), 'Election Day')):
        m = sum(z <= g for z in days)
        px, py = X(g), b-m*k
        d.ellipse([px-20, py-20, px+20, py+20], fill=RUST, outline=PAPER, width=5)
        t(px-36, py-20, f'{s}: {m}', lab, INK, 'rs')
    t(L, b-122, 'The old Congress:', small, SEC)
    t(L, b-36, f'{old} of 534 members', small, SEC)
    end(b, str(n), ['of 535 seats'])
    # lobbyists, quarter by quarter
    a, b = panels[1]
    t(L, a, 'Lobbyists named on the reports for Anthropic', head)
    k = (b-a-150)/42
    step([p for s, e, v, _ in qs for p in ((X(s), b-v*k), (X(e), b-v*k))], b)
    seen = None
    for s, e, v, _ in qs[:-1]:
        if v != seen and v not in (7, 40):
            t(X(s)+10, b-v*k-28, str(v), lab)
        seen = v
    end(b, str(qs[-1][2]), ['lobbyists'])
    # dollars, quarter by quarter
    a, b = panels[2]
    t(L, a, 'What Anthropic reported for lobbying Washington, by quarter', head)
    k = (b-a-190)/2110000
    for i, (s, e, _, v) in enumerate(qs):
        d.rectangle([X(s)+7, b-v*k, X(e)-7, b], fill=RUST if i == len(qs)-1 else '#c98a72')
    for i in (0, 4, 6, 8):
        s, e, _, v = qs[i]
        t(X(s)+7 if i == 0 else X(e)-7, b-v*k-26, f'${v/1e6:.1f}M', lab, INK, 'ls' if i == 0 else 'rs')
    end(b, f'${qs[-1][3]/1e6:.1f}M', ['July to September'], 240)
    for a, b in panels:
        d.line([(L, b), (X1, b)], fill=INK, width=5)
    for yr in (2024, 2025, 2026):
        t((X(dt.date(yr, 1, 1))+X(dt.date(yr+1, 1, 1)))/2, panels[2][1]+95, str(yr), lab, INK, 'ms')
    # the band
    y = 2960
    d.line([(L, y), (R, y)], fill=RULE, width=4)
    t(L, y+112, 'Senate committees whose members raised more from', small, INK)
    t(L, y+202, "Anthropic’s people than from four tech giants’ people", small, INK)
    t(R, y+190, f'{more} of {all_}', font(190, 600, True), RUST, 'rs')
    d.line([(L, y+260), (R, y+260)], fill=RULE, width=4)
    f = font(58, 450)
    for i, s in enumerate(["Gifts are the people’s own money, any size, to Nov. 23, 2026. Each Congress is counted by the gifts of",
                           'the two years before it. Four giants: Google, Microsoft, Amazon, Meta. Joint funds are included; without',

                           'them it is 12 of 20. Google reaches more members and spends more on lobbying.',
                           'Sources: Federal Election Commission; lda.gov.']):
        t(L, y+350+i*80, s, f, SEC)
    return im


if __name__ == '__main__' and '--write' in sys.argv:
    im = draw()
    im.save(ROOT/'CARD.png', optimize=True)
    for w in (1000, 390):
        im.resize((w, round(H*w/W)), Image.LANCZOS).save(ROOT/f'preview{w}.png', optimize=True)
