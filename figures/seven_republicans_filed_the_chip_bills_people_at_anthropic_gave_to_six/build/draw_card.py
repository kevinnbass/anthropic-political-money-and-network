"""Draws CARD.png and two previews: the 2026 gifts to the seven Republican sponsors of eight chip control bills from people who list Anthropic, by day, and how rare that is."""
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


SPONSORS = (('Pete Ricketts', 'MATCH Act, Senate'), ('Tom Cotton', 'Chip Security Act, Senate'), ('Jim Banks', 'OVERWATCH and GAIN, Senate'), ('Brian Mast', 'OVERWATCH Act, House'),
            ('Bill Huizenga', 'Chip Security Act, House'), ('John Moolenaar', 'GAIN AI Act, House'), ('Michael Baumgartner', 'MATCH Act, House'))
BLOCKS = (('2026-04-09', '2026-04-17', 'April 9-17'), ('2026-04-29', '2026-05-11', 'April 29-May 11'), ('2026-05-12', '2026-06-03', 'May 12-June 3'), ('2026-06-09', '2026-06-15', 'June 9-15'),
          ('2026-06-21', '2026-06-23', 'June 21-23'), ('2026-06-30', '2026-06-30', 'June 30'), ('2026-07-04', '2026-07-24', 'July 4-24'), ('2026-08-19', '2026-10-28', 'Aug. 19 on'))


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 25, 'too small: '+s)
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

    def dash(x, y1, y2, c=INK):
        y = y1
        while y < y2:
            d.line((x, y, x, min(y+22, y2)), fill=c, width=6)
            y += 38
    G = table('every_gift_2026')
    need(len(G) == 53 and sum(float(r['dollars']) for r in G) == 342250 and len({r['person'] for r in G}) == 21, 'gifts')
    need(min(r['day'] for r in G) == '2026-04-09', 'first day')
    t(L, 190, 'Seven Republicans filed the chip bills.', 196, 600, serif=True, width=RR-L)
    t(L, 386, 'Anthropic’s people gave to six.', 196, 600, RUST, serif=True, width=RR-L)
    t(L, 480, 'All eight chip control bills in the lobbying reports for Anthropic, their sponsors, and the 2026 gifts from people who list Anthropic.', 58, 450, SEC, width=RR-L)
    t(L, 550, 'One letter is one person. One dot is what that person gave on one day, with its dollars. In each block the dots stand in the order of the days.', 58, 450, SEC, width=RR-L)
    d.line((L, 596, RR, 596), fill=INK, width=4)
    # place the blocks
    x0, r0, pitch = 1040, 26, 55
    wide = []
    for a, b, _ in BLOCKS:
        wide.append(max(sum(r['sponsor'] == n and a <= r['day'] <= b for r in G) for n, _ in SPONSORS))
    need(sum(any(a <= r['day'] <= b for a, b, _ in BLOCKS) for r in G) == 53, 'every gift has a block')
    least = [max(n*pitch, m) for n, m in zip(wide, (275, 385, 385, 212, 222, 165, 275, 225))]
    room = (0, 46, 0, 0, 0, 46, 0, 0)
    gap = (RR-x0-sum(least)-sum(room))/len(BLOCKS)
    X = []
    x = x0+gap/2
    for w, more in zip(least, room):
        x += more
        X.append((x, x+w))
        x += w+gap
    top, rh = 1150, 190
    end = top+rh*7
    for i in (4,):
        d.rectangle((X[i][0]-gap/2, top-172, X[i][1]+gap/2, end), fill=BAND)
    events = ((x0-40, 668, 'April 2', 'the MATCH Act is filed in the House, April 13 in the Senate'), (X[1][0]-15, 748, 'April 22', 'a House committee votes for it, 36 to 8'),
              (X[5][0]-15, 748, 'June 24', ''))
    for ex, ey, day, what in events:
        dash(ex, ey-46, end)
        if what:
            w = t(ex+22, ey, day, 54, 760)
            t(ex+40+w, ey, what, 54, 500, SEC)
    ex = X[5][0]-15
    t(ex+22, 748, 'June 24', 54, 760)
    t(ex+22, 808, 'three chip bills are filed for', 50, 500, SEC, width=RR-ex-22)
    t(ex+22, 864, 'the defense bill, one each by', 50, 500, SEC, width=RR-ex-22)
    t(ex+22, 920, 'Ricketts, Cotton and Banks', 50, 500, SEC, width=RR-ex-22)
    for i, (a, b, name) in enumerate(BLOCKS):
        g = [r for r in G if a <= r['day'] <= b]
        n, m = len({r['person'] for r in g}), sum(float(r['dollars']) for r in g)
        hot = i == 4
        cx = (X[i][0]+X[i][1])/2
        t(cx, top-118, name, 46, 740, RUST if hot else INK, 'm', width=X[i][1]-X[i][0]+gap-12)
        t(cx, top-68, f'{n} '+('person' if n == 1 else 'people'), 42, 560, RUST if hot else SEC, 'm')
        t(cx, top-18, f'${m:,.0f}', 44, 720, RUST if hot else SEC, 'm')
    t(L, top-76, 'January 1 to April 8:', 54, 560, SEC)
    t(L, top-14, '$0 to all seven', 60, 780, RUST)
    t(x0-70, top-14, 'since then', 46, 500, SEC, 'r')
    y = top
    totals = []
    for n, bill in SPONSORS:
        d.line((L, y, RR, y), fill=RULE, width=3)
        g = [r for r in G if r['sponsor'] == n]
        s = sum(float(r['dollars']) for r in g)
        totals.append(s)
        t(L, y+108, n, 60, 700, INK if g else MUTE, width=650)
        t(L, y+162, bill, 42, 560, RUST if g else MUTE, width=575)
        t(x0-70, y+136, f'${s:,.0f}', 64, 760, RUST if g else MUTE, 'r')
        for i, (a, b, _) in enumerate(BLOCKS):
            h = [r for r in g if a <= r['day'] <= b]
            cx = X[i][0]+r0+((X[i][1]-X[i][0])-max(wide[i], 1)*pitch)/2+2
            for r in h:
                d.ellipse((cx-r0, y+144-r0, cx+r0, y+144+r0), fill=RUST)
                t(cx, y+145, r['person'], 37, 760, '#ffffff', 'm', an='m')
                slant(cx-4, y+108, f'${float(r["dollars"]):,.0f}', 34)
                cx += pitch
        y += rh
    need(totals == sorted(totals, reverse=True) and totals[-1] == 0, 'biggest first')
    d.line((L, end, RR, end), fill=INK, width=4)
    # two panels
    K = {int(r['sponsors_a_person_gave_500_dollars_or_more_in_2026']): (int(r['people']), int(r['of_them_list_Anthropic'])) for r in table('how_many_sponsors_a_person_gave_to')}
    allp = sum(v[0] for v in K.values())
    need(allp == 4807 and K[6] == (2, 2), 'the country')
    y = end+92
    t(L, y, 'Only two people in the country gave to six. Both list Anthropic.', 64, 760, INK, width=1880)
    t(L, y+66, f'{allp:,} people gave $500 or more to at least one of the seven in 2026. One dot is one person, two bars for the rest.', 48, 500, SEC, width=1880)
    yy = y+158
    for k in (6, 5, 4, 3, 2, 1):
        n, m = K[k]
        t(L+330, yy+16, f'{k} sponsor'+('s' if k > 1 else ''), 48, 640, INK, 'r')
        if n < 40:
            for i in range(n):
                cx = L+390+i*29
                d.ellipse((cx-13, yy-13, cx+13, yy+13), fill=RUST if i < m else GRAY)
            t(L+390+n*29, yy+16, f'{n} people'+(f', {m} list Anthropic' if m else ''), 44, 560, RUST if m else SEC)
        else:
            w = 860*n/K[1][0]
            d.rectangle((L+372, yy-18, L+372+w, yy+18), fill=GRAY)
            d.rectangle((L+372, yy-18, L+372+max(5, 860*m/K[1][0]), yy+18), fill=RUST)
            t(L+396+w, yy+16, f'{n:,} people, {m} list Anthropic', 44, 560, SEC)
        yy += 66
    O = table('other_republicans_2026')
    june = sum(r['first_gift_in_2026'] <= '2026-06-15' for r in O)
    need((june, len(O)) == (27, 72), 'other Republicans')
    q = 2130
    d.line((q-55, end+40, q-55, yy-30), fill=RULE, width=3)
    t(q, y, 'Six of the seven sponsors, 72 of the other 264.', 64, 760, INK, width=RR-q)
    t(q, y+66, 'Republicans in Congress with a gift from Anthropic’s people in 2026', 48, 500, SEC, width=RR-q)
    zz = y+158
    for head, n in (('By June 15', june), ('By November 23', len(O))):
        t(q, zz+16, head, 48, 680)
        for name, a, b, c in (('sponsors', 6, 7, RUST), ('all others', n, 264, GRAY)):
            zz += 62
            t(q+240, zz+16, name, 46, 560, SEC, 'r')
            d.rectangle((q+265, zz-19, q+265+640, zz+19), outline=RULE, width=3)
            d.rectangle((q+265, zz-19, q+265+640*a/b, zz+19), fill=c)
            t(q+930, zz+17, f'{a} of {b}', 52, 760, c if c == RUST else SEC)
            t(RR, zz+17, f'{100*a/b:.0f}%', 52, 760, c if c == RUST else SEC, 'r')
        zz += 82
    y = max(yy, zz)
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('Gifts to campaigns and joint funds. Three more to joint funds, $130,000, all went on to the party and another PAC and aren’t shown. Each gift is personal.',
                              'Nothing here says who asked for them, or that anybody did, or ties a gift to a bill. On June 21-23 others in politics got $116,663 from Anthropic’s people.',
                              'Banks’s corrected reports print “Information Requested” where the first ones printed Anthropic.')):
        t(L, y+64+k*58, line, 46, 500, SEC, width=RR-L)
    t(L, y+238, 'Sources   Federal Election Commission, reports to November 23, 2026; lobbying reports for Anthropic, October 2025 to June 2026; Congress, bill records; Congressional Record.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+278)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
