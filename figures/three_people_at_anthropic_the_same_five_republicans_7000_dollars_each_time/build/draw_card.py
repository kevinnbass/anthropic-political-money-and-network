"""Draws CARD.png and two previews: every gift from people who list Anthropic to five Republicans, by day, with the acts and the primaries, and the two facts beside it: a sixth name and the Democrats."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, GRAY, BAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#1d4e6b', '#8d887c', '#f3e6dc'
STRIP = '#efeadf'
MONTH = {4: 'April', 5: 'May', 6: 'June', 7: 'July', 8: 'Aug.'}
# the time line: a block of days, or the day of an act or a primary
LINE = (('2025-01-01', '2026-04-12'), '2026-04-13', ('2026-04-13', '2026-04-21'), '2026-04-22', ('2026-04-22', '2026-04-29'), '2026-04-30', ('2026-05-01', '2026-05-11'), '2026-05-12',
        ('2026-05-12', '2026-05-18'), '2026-05-19', ('2026-05-19', '2026-06-01'), '2026-06-02', ('2026-06-02', '2026-06-17'), '2026-06-18', ('2026-06-18', '2026-06-23'), '2026-06-24',
        ('2026-06-24', '2026-06-30'), ('2026-07-01', '2026-07-22'), '2026-07-23', ('2026-07-23', '2026-11-23'))
HEADS = (('2025-01-01', '2026-04-29', 'Jan. 2025-April 2026'), ('2026-05-01', '2026-05-11', 'May 1-11'), ('2026-05-12', '2026-05-31', 'May 12-31'), ('2026-06-01', '2026-06-30', 'June'), ('2026-07-01', '2026-11-23', 'July 1-Nov. 23'))
HOT = ('2026-05-01', '2026-05-11')


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def money(rows):
    return round(sum(float(r['dollars']) for r in rows), 2)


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
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return d.textlength(s, font=font(size, w, serif))

    def dash(x, y1, y2, c=INK, wide=6):
        y = y1
        while y < y2:
            d.line((x, y, x, min(y+22, y2)), fill=c, width=wide)
            y += 38

    def dot(cx, cy, r0, who, hot):
        if who == 'D':
            d.ellipse((cx-r0, cy-r0, cx+r0, cy+r0), fill=PAPER, outline=RUST, width=6)
        else:
            d.ellipse((cx-r0, cy-r0, cx+r0, cy+r0), fill=RUST if hot else GRAY)
        t(cx, cy+1, who, 42, 760, RUST if who == 'D' else '#ffffff', 'm', an='m')

    G, V = table('every_gift_to_the_five'), table('the_gavels')
    E = {r['day']: r for r in table('the_acts_and_the_primaries') if '2026-04-01' < r['day'] < '2026-08-01'}
    need(len(G) == 66 and money(G) == 487170.40 and len({r['person'] for r in G}) == 25, 'gifts')
    is3 = lambda r: r['person'] in 'ABC' and HOT[0] <= r['day'] <= HOT[1]
    three = [r for r in G if is3(r)]
    need(len(three) == 15 and {float(r['dollars']) for r in three} == {7000} and len({(r['person'], r['lawmaker']) for r in three}) == 15, 'the three and the five')
    six = [r for r in table('mike_rounds_by_june_1') if r['person'] in 'ABC']
    need(len(six) == 3 and {float(r['dollars']) for r in six} == {7000} and max(r['day'] for r in six) == '2026-06-01', 'the sixth name')
    t(L, 186, 'Three people at Anthropic.', 190, 600, serif=True)
    t(L, 376, 'The same five Republicans. $7,000 each time.', 190, 600, RUST, serif=True, width=RR-L)
    t(L, 474, 'A, B and C list Anthropic as their employer. From May 1 to 11, 2026 each of them gave $35,000 to these five lawmakers.', 60, 450, SEC, width=RR-L)
    t(L, 548, 'One letter is one person, one dot a gift. A thick line is a day of the lawmaker in that row. The days stand in order, not to scale.', 60, 450, SEC, width=RR-L)
    d.line((L, 592, RR, 592), fill=INK, width=4)
    # columns: a block of days is one column or more, at most five gifts high; the three have a column of their own
    names = [v['lawmaker'] for v in V]
    blocks = [b for b in LINE if isinstance(b, tuple)]
    need(sum(any(a <= r['day'] <= b for a, b in blocks) for r in G) == 66, 'every gift has a block')
    need([x for x in LINE if isinstance(x, str)] == sorted(E), 'every event has a line')
    r0, pitch, size, wt = 27, 62, 46, 620
    cash = lambda r: f'${int(float(r["dollars"])+.5):,}'
    cell = {}
    for n in names:
        for k in blocks:
            g = sorted((r for r in G if r['lawmaker'] == n and k[0] <= r['day'] <= k[1]), key=lambda r: (r['day'], r['person']))
            if k == HOT:
                g = [sorted((r for r in g if is3(r)), key=lambda r: r['person']), [r for r in g if not is3(r)]]
                cell[n, k] = [c for c in g if c]
            else:
                high = 5 if len(g) > 8 else 4
                cell[n, k] = [g[i:i+high] for i in range(0, len(g), high)]
    tw = lambda s, z=size, w=wt: d.textlength(s, font=font(z, w))
    colw = {k: [max([tw(cash(r)) for n in names for r in (cell[n, k][i] if i < len(cell[n, k]) else [])]+[tw('$7,000')])+2*r0+10 for i in range(max(1, max(len(cell[n, k]) for n in names)))] for k in blocks}
    ncol = sum(len(c) for c in colw.values())
    gap = (RR-L-sum(sum(c) for c in colw.values()))/ncol
    need(gap >= 14, f'no room {gap}')
    X, at, x = {}, {}, L
    for k in LINE:
        if isinstance(k, tuple):
            X[k] = []
            for c in colw[k]:
                X[k].append(x+gap/2)
                x += c+gap
        else:
            at[k] = x
    right = {k: X[k][-1]+colw[k][-1]+gap/2 for k in blocks}
    # the rows
    ev = sorted(E)
    step = 63
    top = 592+30+step*(len(ev)+1)+190
    strip, pad = 78, 20
    Y, y = {}, top
    for n in names:
        rows = max(len(c) for k in blocks for c in cell[n, k])
        Y[n] = (y, y+strip+pad+rows*pitch+pad-8)
        y = Y[n][1]
    end = y
    band = (at['2026-04-30']+6, at['2026-05-12']-6)
    d.rectangle((band[0], top-166, band[1], end), fill=BAND)
    whose = {k: [n for n in names if n.split()[-1] in E[k]['lawmaker']] for k in ev}
    for i, k in enumerate(ev):
        y = 592+66+i*step
        c = BLUE if E[k]['kind'] == 'primary' else INK
        need(whose[k], 'whose day is '+k)
        dash(at[k], y-44, top-166, c)
        dash(at[k], top-14, max(Y[n][1] for n in whose[k]), '#c9c3b5', 4)
        for n in whose[k]:
            d.rectangle((at[k]-5, Y[n][0], at[k]+5, Y[n][1]), fill=c)
        w = t(at[k]+20, y, f'{MONTH[int(k[5:7])]} {int(k[8:])}', 54, 760, c)
        words, room, x, line = E[k]['what'].split(), RR-at[k]-36-w, at[k]+36+w, ''
        for z in words+[None]:
            if z is None or d.textlength(line+z, font=font(54, 500)) > room:
                t(x, y, line.strip(), 54, 500, BLUE if c == BLUE else SEC, width=room+2)
                x, y, line, room = at[k]+20, y+60, '', RR-at[k]-20
            line += (z or '')+' '
    x = 2890
    for q, (who, s, c) in enumerate((('A', 'the three, $7,000 each', RUST), ('D', 'a fourth person', RUST), ('E', 'every other gift', SEC), ('', 'Black: acts on chips and AI', INK), ('', 'Blue: primaries', BLUE))):
        y = 592+66+q*step
        if who:
            dot(x+r0, y-17, r0, who, who == 'A')
        t(x+(72 if who else 0), y, s, 48, 600, c, width=RR-x-(72 if who else 0))
    for lo, hi, name in HEADS:
        g = [r for r in G if lo <= r['day'] <= hi]
        q = [k for k in blocks if k[0] <= hi and k[1] >= lo and (k[0] >= lo or lo == '2025-01-01')]
        x1 = X[q[0]][0]
        hot = lo == HOT[0]
        for a, b in ((name, top-98), (f'${money(g):,.0f}', top-32)):
            d.rectangle((x1-6, b-52, x1+tw(a, 60, 760)+8, b+14), fill=BAND if hot else PAPER)
        t(x1, top-98, name, 54, 760, RUST if hot else INK, width=right[q[-1]]-x1-8)
        t(x1, top-32, f'${money(g):,.0f}', 60, 760, RUST if hot else SEC)
    sums = []
    for v in V:
        n = v['lawmaker']
        y, y2 = Y[n]
        sums.append(money(r for r in G if r['lawmaker'] == n))
        d.rectangle((L, y, RR, y+strip), fill=STRIP)
        w = t(L+22, y+58, n, 60, 740)
        w2 = tw(f'${sums[-1]:,.0f}', 62, 760)
        w3 = tw('from people at Anthropic', 46, 500)
        t(RR-22, y+58, f'${sums[-1]:,.0f}', 62, 760, INK, 'r')
        t(RR-44-w2, y+56, 'from people at Anthropic', 46, 500, SEC, 'r')
        t(L+54+w, y+57, v['on_the_card'], 50, 560, RUST, width=RR-L-w-w2-w3-150)
        for k in blocks:
            for i, col in enumerate(cell[n, k]):
                for m, r in enumerate(col):
                    cy = y+strip+pad+m*pitch+r0
                    dot(X[k][i]+r0, cy, r0, r['person'], is3(r))
                    t(X[k][i]+2*r0+10, cy+1, cash(r), size, 760 if is3(r) else wt, RUST if is3(r) or r['person'] == 'D' else INK, an='m')
    need(sums == sorted(sums, reverse=True) and round(sum(sums), 2) == 487170.40, 'biggest first')
    d.line((L, end, RR, end), fill=INK, width=4)
    # the sixth name
    y = end+26
    d.rectangle((L, y, RR, y+strip), fill=RUST)
    w = t(L+22, y+60, 'A sixth name by June 1: Senator Mike Rounds.', 62, 740, '#ffffff')
    t(L+54+w, y+59, 'A, B and C gave $7,000 each. Only their three gifts are drawn. Primary June 2.', 50, 520, '#ffffff', width=RR-L-w-90)
    deep = 0
    for k in blocks:
        for m, r in enumerate(r for r in six if k[0] <= r['day'] <= k[1]):
            cy = y+strip+pad+m*pitch+r0
            dot(X[k][0]+r0, cy, r0, r['person'], True)
            t(X[k][0]+2*r0+10, cy+1, cash(r), size, 760, RUST, an='m')
            deep = max(deep, m+1)
    need(min(r['day'] for r in six) == '2026-05-18' and max(r['day'] for r in three) == '2026-05-11', 'a week later')
    for i, s in enumerate(('The first of them is dated May 18, a week after', 'the last of the 15 gifts to the five.')):
        t(L+22, y+strip+pad+r0+i*pitch+16, s, 50, 500, SEC, width=X[blocks[4]][0]-L-80)
    y += strip+pad+max(deep, 2)*pitch+20
    d.line((L, y, RR, y), fill=INK, width=4)
    # three panels
    K = {int(r['lawmakers_a_person_gave_to_in_May_2026']): (int(r['people']), int(r['of_them_list_Anthropic'])) for r in table('how_many_of_the_five_a_person_gave_to_in_may')}
    allp = sum(v[0] for v in K.values())
    need(allp == 973 and sum(K[k][0] for k in (3, 4, 5)) == 4 == sum(K[k][1] for k in (3, 4, 5)), 'the 973')
    y0, q1, q2 = y, 1500, 2540
    y = y0+88
    t(L, y, 'In May only four people gave to more than two.', 60, 760, width=q1-90-L)
    t(L, y+66, f'{allp} people gave to at least one of the five. To how many?', 48, 500, SEC, width=q1-90-L)
    yy = y+142
    for k in (5, 4, 3, 2, 1):
        n, m = K[k]
        t(L+190, yy+17, 'all five' if k == 5 else str(k), 50, 660, INK, 'r')
        if n < 40:
            for i in range(n):
                cx = L+240+i*44
                if k == 4:
                    d.ellipse((cx-19, yy-19, cx+19, yy+19), fill=PAPER, outline=RUST, width=6)
                else:
                    d.ellipse((cx-19, yy-19, cx+19, yy+19), fill=RUST if i < m else GRAY)
            t(L+236+n*44 if n else L+221, yy+17, ('nobody' if not n else 'one person, lists Anthropic' if n == 1 else f'{n} people, '+('all list Anthropic' if m == n else 'none does')), 48, 600, RUST if m else SEC)
        else:
            w = 400
            d.rectangle((L+221, yy-20, L+221+w, yy+20), fill=GRAY)
            d.rectangle((L+221, yy-20, L+221+w*m/n, yy+20), fill=RUST)
            t(L+243+w, yy+17, f'{n} people, {m} list Anthropic', 48, 600, SEC)
        yy += 72
    J = [('Jan. 2025-April 2026, 16 months', money(r for r in G if r['day'] < '2026-05-01'), GRAY), ('May 2026, one month', money(r for r in G if r['day'][:7] == '2026-05'), RUST), ('June 1-Nov. 23, 2026', money(r for r in G if r['day'] > '2026-05-31'), GRAY)]
    need(round(sum(z[1] for z in J), 2) == 487170.40, 'before, May, after')
    B5 = money(r for r in G if HOT[0] <= r['day'] <= HOT[1])
    DEM = table('democratic_committees_may_1_to_11')
    BD = sum(float(r['dollars_from_people_who_list_Anthropic']) for r in DEM)
    need((B5, BD, len(DEM)) == (136000, 160000, 17), 'the eleven days')
    need(J[1][1] > 2*J[0][1], 'the heading')
    full = 640/J[2][1]     # one scale for both panels
    bot = yy
    for x0, wide, head, sub, items in ((q1, q2-90-q1, 'May beat the 16 months before.', 'To the five, from people at Anthropic', J),
                                       (q2, RR-q2, 'Democrats got $160,000.', 'May 1 to 11, from people at Anthropic', [('To these five Republicans', B5, RUST), ('To 17 Democratic committees,', BD, GRAY)])):
        d.line((x0-45, y0+36, x0-45, bot-36), fill=RULE, width=3)
        t(x0, y, head, 60, 760, width=wide)
        t(x0, y+66, sub, 48, 500, SEC, width=wide)
        zz = y+142
        for name, v, c in items:
            t(x0, zz+17, name, 48, 640, width=wide)
            if 'Democratic' in name:
                zz += 56
                t(x0, zz+17, 'none of it from A, B or C', 48, 640, width=wide)
            d.rectangle((x0, zz+36, x0+v*full, zz+78), fill=c)
            t(x0+v*full+20, zz+76, f'${v:,.0f}', 54, 760, SEC if c == GRAY else c)
            zz += 122
    y = max(yy, zz)-4
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('No report says who picked the five, or if anybody did. Maybe they just talked to each other. It’s legal, and no record ties a gift to an act.',
                              '$7,000 is the most one person may give a candidate for a primary and a general election. Four of the five had a primary by June 2, Mast on August 18.',
                              'Counted here: gifts to the campaigns and to the lawmakers’ own joint funds, by people who list Anthropic as their employer.')):
        t(L, y+70+k*64, line, 52, 500, SEC, width=RR-L)
    t(L, y+262, 'Sources   Federal Election Commission, reports to November 23, 2026, and its list of primaries; Congress, bill records; Congressional Record; committee lists of House and Senate.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+306)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 430, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
