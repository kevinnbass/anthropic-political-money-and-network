"""Draws CARD.png and two previews: lobbyists of Anthropic and OpenAI by the party of their former bosses, quarter by quarter, and Anthropic's 30 with a Republican past."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RED, BLUE, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b5f8c', '#f6df8d'
MON = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()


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


def day(s, year=False):
    d = date.fromisoformat(s)
    return f'{MON[d.month-1]} {d.day}'+(f', {d.year}' if year else '')


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, halo=False):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        if halo:
            d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s', stroke_width=9, stroke_fill=PAPER)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    C, P, J, Q = [table(n) for n in ('quarter_by_quarter', 'the_30_republican_pasts', 'the_day_each_job_began', 'words_on_the_card')]
    cur = {c: [r for r in C if r['company'] == c] for c in ('Anthropic', 'OpenAI')}
    R, DD = 'worked for a Republican', 'worked for a Democrat'
    last, y24 = cur['Anthropic'][-1], next(r for r in cur['Anthropic'] if r['quarter'] == '2024 Q4')
    need(len(P) == int(last[R]), 'the list and the curve')

    t(L, 200, f'In 2024 Anthropic had {y24[R]} lobbyists', 214, 600, serif=True, width=RR-L)
    t(L, 412, f'with a Republican past. Now: {last[R]}.', 214, 600, RED, serif=True, width=RR-L)
    t(L, 520, 'Everybody named as a lobbyist on the quarterly reports, by the party of their former bosses. Now means July to September 2026.', 56, 450, SEC, width=RR-L)
    d.line((L, 566, RR, 566), fill=INK, width=4)

    # 1 the curves
    split = 2240
    x0, x1 = L+40, split-215
    a, z = date(2023, 1, 1).toordinal(), date(2026, 9, 30).toordinal()
    u = 41

    def px(s):
        return x0+(x1-x0)*(date.fromisoformat(s).toordinal()-a)/(z-a)

    def end(q):
        return px(q[:4]+{'1': '-03-31', '2': '-06-30', '3': '-09-30', '4': '-12-31'}[q[-1]])

    t(L, 654, '1  Three and three. Then Washington changed.', 70, 780)
    t(L, 730, 'Lobbyists who had worked', 54, 500, SEC)
    n = L+d.textlength('Lobbyists who had worked ', font=font(54, 500))
    n += t(n, 730, 'for a Republican', 54, 760, RED)
    n += t(n, 730, ' or ', 54, 500, SEC)
    t(n, 730, 'for a Democrat', 54, 760, BLUE)

    def chart(co, base, top):
        rows = cur[co]
        for yr in range(2023, 2027):
            x = px(f'{yr}-01-01')
            d.line((x, base, x, base+18), fill=INK, width=4)
            t((x+(px(f'{yr}-12-31') if yr < 2026 else x1))/2, base+70, str(yr), 54, 560, SEC, a='m')
        d.line((x0, base, x1, base), fill=INK, width=4)
        for s in ('2024-11-05', '2025-01-20'):
            x = px(s)
            for yy in range(round(top), base, 22):
                d.line((x, yy, x, min(yy+12, base)), fill='#8d887c', width=4)
        for k, col in ((DD, BLUE), (R, RED)):
            pts = [(end(r['quarter']), base-u*int(r[k])) for r in rows]
            d.line(pts, fill=col, width=10, joint='curve')
            for p in pts:
                d.ellipse((p[0]-13, p[1]-13, p[0]+13, p[1]+13), fill=col, outline=PAPER, width=3)
        for r in rows:
            x, v, w = end(r['quarter']), int(r[R]), int(r[DD])
            if r is rows[-1]:
                t(x+34, base-u*v+30, str(v), 92, 800, RED)
                t(x+34, base-u*w+30, str(w), 92, 800, BLUE)
                continue
            hi, lo, q = -28, 70, r['quarter']
            up, dn = (v, w) if v >= w else (w, v)
            cu, cd = (RED, BLUE) if v >= w else (BLUE, RED)
            if (co, q) in (('Anthropic', '2025 Q4'), ('Anthropic', '2026 Q1')):  # steep line: beside the point
                if q == '2025 Q4':
                    t(x+20, base-u*up+48, str(up), 54, 740, cu, halo=True)
                else:
                    t(x-14, base-u*up-26, str(up), 54, 740, cu, halo=True)
                t(x+14, base-u*dn+lo, str(dn), 54, 740, cd, halo=True)
            elif (co, q) == ('OpenAI', '2023 Q4'):
                t(x-24, base-u*up+4, str(up), 54, 740, cu, a='r', halo=True)
                t(x-24, base-u*dn+26, str(dn), 54, 740, cd, a='r', halo=True)
            else:
                t(x-(18 if (co, q) in (('Anthropic', '2025 Q1'), ('Anthropic', '2025 Q3'), ('Anthropic', '2026 Q2')) else 0), base-u*up+hi, str(up), 54, 740, cu, a='m', halo=True)
                t(x, base-u*dn+lo, str(dn), 54, 740, cd, a='m', halo=True)

    base = 2300
    top = base-u*30
    ev = top-90
    # the firms, each on the day its job began: a staircase, the last one highest
    hired = [r for r in J if r['company'] == 'Anthropic' and r['day'] > '2025-01-20']
    need(len(hired) == 7, 'seven firms')
    step = 15.4
    for r in hired:
        x, s, m = px(r['day']), r['firm'].split()[0].replace('Thorn', 'Thorn Run'), MON[int(r['day'][5:7])-1]
        if s == 'Continental':
            yy = base-u*13.35
            d.line((x, yy-44, x, base), fill='#b9b3a4', width=4)
            t(x+13, yy, s, 41, 680)
            t(x+13, yy+50, m, 41, 480, SEC)
            continue
        yy = base-u*step
        step += 2.3
        d.line((x, yy-44, x, base), fill='#b9b3a4', width=4)
        w2 = t(x-18, yy, m, 50, 480, SEC, a='r')
        t(x-18-w2-14, yy, s, 50, 680, INK, a='r')
    chart('Anthropic', base, ev)
    t(L, 860, 'Anthropic', 96, 650, serif=True)
    for s, side, a1, a2 in (('2024-11-05', -18, 'Election', 'r'), ('2025-01-20', 18, 'Trump takes office', 'l')):
        t(px(s)+side, ev+34, a1, 52, 650, SEC, a=a2)
        t(px(s)+side, ev+94, day(s, True), 52, 480, SEC, a=a2)
    q25 = next(r for r in cur['Anthropic'] if r['quarter'] == '2025 Q4')
    t(L, 1190, 'Since the end of 2024', 56, 560, SEC)
    n = t(L, 1330, f'+{int(last[R])-int(y24[R])}', 140, 800, RED)
    t(L+n+28, 1330, 'Republican past', 58, 650, RED)
    n = t(L, 1470, f'+{int(last[DD])-int(y24[DD])}', 140, 800, BLUE)
    t(L+n+28, 1470, 'Democratic past', 58, 650, BLUE)
    share = [round(100*int(r[R])/int(r['lobbyists'])) for r in (y24, last)]
    for yy, s, wt, c in ((1610, 'As a share of the team, the', 480, SEC), (1674, f'Republican side was {share[0]} percent', 480, SEC), (1738, f'then and is {share[1]} percent now.', 480, SEC),
                         (1846, f'{q25[R]} to {q25[DD]} by the end of 2025:', 700, INK), (1910, 'two months before the Pentagon', 480, SEC), (1974, 'called Anthropic a supply chain risk.', 480, SEC)):
        t(L, yy, s, 52, wt, c, width=930)

    base2 = round(base+118+u*12+200)
    d.line((L, base+122, split-60, base+122), fill=RULE, width=4)
    chart('OpenAI', base2, base2-u*12-20)
    t(L, base+222, 'OpenAI, the same rule', 96, 650, serif=True)

    # 2 the thirty
    x = split+40
    d.line((split-10, 600, split-10, base2+80), fill=RULE, width=4)
    out = sum(r['firm'] != 'Anthropic itself' for r in P)
    need(out == int(last['Republican past, hired firms']), 'hired firms')
    y = 654
    t(x, y, f'2  The {len(P)} and their old bosses', 70, 780, width=RR-x)
    t(x, y+76, f'{out} of them work for hired firms', 52, 500, SEC)
    t(RR, y+76, 'first year named', 46, 450, MUTE, a='r')
    y += 82
    firms = list(dict.fromkeys(r['firm'] for r in P))
    began = {r['firm']: r['day'] for r in J if r['company'] == 'Anthropic'}
    space = (base2+76-y-len(firms)*82)/len(P)
    for f in firms:
        rows = [r for r in P if r['firm'] == f]
        y += 82
        w2 = t(x, y-6, f, 56, 780)
        t(x+w2+20, y-6, ('own lobbyists since ' if f == 'Anthropic itself' else 'firm’s job since ')+day(began[f], True), 44, 450, MUTE)
        for r in rows:
            y += space
            d.ellipse((x+2, y-29, x+24, y-7), fill=RED)
            t(x+44, y, r['former boss, short'], 52, 500, width=RR-x-44-125)
            t(RR, y, r['first quarter'][:4], 46, 480, MUTE, a='r')
    # below
    y = base2+120
    d.line((L, y, RR, y), fill=INK, width=4)
    y0 = y
    y += 92
    mid = 1790
    t(L, y, '3  One of the firms says it itself', 70, 780)
    d.rectangle((L, y+40, mid-70, y+536), fill='#ffffff', outline='#bdb6a6', width=4)
    f = font(130, 520, True)
    q = Q[0]['words on the card']
    need(q == 'As a small, all-Republican lobbying firm', 'the words of Fierce')
    xx = L+44
    w1 = d.textlength('“As a small, ', font=f)
    w3 = d.textlength('all-Republican', font=f)
    d.rectangle((xx+w1-8, y+84, xx+w1+w3+8, y+236), fill=MARK)
    t(xx, y+198, '“As a small, all-Republican', 130, 520, serif=True)
    t(xx, y+360, 'lobbying firm …”', 130, 520, serif=True)
    t(xx, y+480, 'Fierce Government Relations, on its own site', 52, 480, SEC)
    x = mid
    t(x, y, '4  Two from Obama’s White House lead policy', 70, 780, width=RR-x)
    y += 82
    for i, r in enumerate(Q[1:5]):
        if i == 2:
            t(x, y, 'Two more heads, one from each side:', 52, 560, SEC)
            y += 66
        d.ellipse((x+2, y-32, x+30, y-4), fill=RED if 'Republican' in r['words on the card'] else BLUE)
        t(x+50, y, r['who'], 54, 720)
        t(x+50, y+55, r['words on the card'], 52, 460, SEC, width=RR-x-50)
        y += 117
    y -= 30
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 8
    for s, wt, col in ((f'One of Anthropic’s lobbyists worked for both parties and stands in both lines. For {last["not shown"]} of its {last["lobbyists"]}, no paper shows a side.', 600, INK),
                       ('Republicans held the White House and Congress through all of these quarters of 2025 and 2026, so hiring them is ordinary.', 500, SEC),
                       (f'{Q[5]["who"].split()[0]}’s job began ten days after the Pentagon’s step. Its form says: “{Q[5]["the whole passage"]}” DOW is the Department of War.', 500, SEC),
                       ('One of the 30 rests on little, an internship. The last two in panel 4 are lobbyists, too, and counted above.', 500, SEC),
                       ('Sources: all lobbying reports for both companies at lda.gov to Nov. 2, 2026; former bosses from the reports and other papers, all on the page.', 450, MUTE)):
        y += 69
        t(L, y, s, 54, wt, col, width=RR-L)
    return im.crop((0, 0, W, int(y+52)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
