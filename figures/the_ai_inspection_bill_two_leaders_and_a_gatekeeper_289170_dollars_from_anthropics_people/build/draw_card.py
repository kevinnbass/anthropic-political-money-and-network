"""Draws CARD.png and two previews: gifts from people who list Anthropic to the two leaders of the FRONTIER Act and the chairman of the committee it went to, by day."""
import csv
import sys
from collections import defaultdict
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


BLOCKS = (('2025-11-03', '2026-02-07', 'Nov. 3-Feb. 7', 5), ('2026-05-01', '2026-05-31', 'May 1-31', 5), ('2026-06-23', '2026-06-30', 'June 23-30', 4), ('2026-07-16', '2026-07-23', 'July 16-23', 5),
          ('2026-08-06', '2026-08-23', 'Aug. 6-23', 5), ('2026-08-26', '2026-09-03', 'Aug. 26-Sept. 3', 6), ('2026-09-09', '2026-09-14', 'Sept. 9-14', 4), ('2026-09-17', '2026-11-23', 'Sept. 17 on', 3))
THREE = (('Brett Guthrie', 'Republican, chairman of its', 'first committee in 2026'), ('Jay Obernolte', 'Republican, leads the bill', ''), ('Lori Trahan', 'Democrat, leads it, too', ''))


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 32, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return d.textlength(s, font=font(size, w, serif))

    def slant(x, y, s, size, c=INK, w=620):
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
    G = [r for r in table('every_gift') if r['kind'] == 'gift']
    T, P, S = {r['politician']: r for r in table('the_three')}, table('anthropics_own_pac'), table('who_gave_to_both_republicans')
    need(round(sum(float(r['dollars']) for r in T.values())) == 289170, 'the sum')
    t(L, 190, 'Anthropic’s people gave $289,170', 196, 600, RUST, serif=True, width=RR-L)
    t(L, 386, 'to three who steer the AI inspection bill.', 196, 600, serif=True, width=RR-L)
    t(L, 480, 'The FRONTIER Act would make the big AI companies hire outside inspectors. Two lead it, one chaired the first of its two committees.', 58, 450, SEC, width=RR-L)
    t(L, 550, 'One dot is what one person gave on one day. The same letter is the same person. No letter: gave to one of the three.', 58, 450, SEC, width=RR-L)
    d.line((L, 596, RR, 596), fill=INK, width=4)
    x0, r0, pitch = 900, 28, 60
    least = [n*pitch for _, _, _, n in BLOCKS]
    gap = (RR-x0-sum(least))/len(BLOCKS)
    X, x = [], x0+gap/2
    for w in least:
        X.append((x, x+w))
        x += w+gap
    top, rh = 1010, 270
    end = top+rh*3
    for i in (2, 3):
        d.rectangle((X[i][0]-gap*.28, top-172, X[i][1]+gap*.72, end), fill=BAND)
    for ex, ey, day, what in ((X[1][1]+gap*.72, 690, 'June 4', ''), (X[3][1]+gap*.72, 690, 'July 23', 'they file the bill'), (X[6][1]+gap*.72, 690, 'Sept. 16', '')):
        dash(ex, ey-46, end)
        if what:
            w = t(ex+22, ey, day, 54, 760)
            t(ex+42+w, ey, what, 54, 500, SEC)
    ex = X[1][1]+gap*.72
    t(ex-22, 690, 'June 4', 54, 760, a='r')
    t(ex-22, 752, 'the two show a first draft', 54, 500, SEC, 'r')
    ex = X[6][1]+gap*.72
    t(ex-22, 690, 'Sept. 16', 54, 760, a='r')
    t(ex-22, 752, 'Guthrie won’t promise a vote', 54, 500, SEC, 'r')
    by = defaultdict(lambda: [0, ''])
    seen = defaultdict(set)
    for i, r in enumerate(G):
        k = (r['politician'], r['day'], r['letter_if_the_person_gave_to_two_or_more'] or r['person_key'])
        by[k][0] += float(r['dollars'])
        by[k][1] = r['letter_if_the_person_gave_to_two_or_more']
    dots = sorted((day, pol, v[1], v[0], who) for (pol, day, who), v in by.items())
    for i, (a, b, name, _) in enumerate(BLOCKS):
        g = [q for q in dots if a <= q[0] <= b]
        for q in g:
            seen[i].add(q)
        hot = i in (2, 3)
        cx = (X[i][0]+X[i][1])/2
        room = X[i][1]-X[i][0]+gap-14
        n = len({q[4] for q in g})
        t(cx, top-118, name, 44, 740, RUST if hot else INK, 'm', width=room)
        t(cx, top-68, f'{n} people', 42, 560, RUST if hot else SEC, 'm')
        t(cx, top-18, f'${sum(q[3] for q in g):,.0f}', 46, 740, RUST if hot else SEC, 'm')
    need(sum(len(v) for v in seen.values()) == len(dots), 'every dot has a block')
    y = top
    for n, a1, a2 in THREE:
        d.line((L, y, RR, y), fill=RULE, width=3)
        t(L, y+92, n, 66, 720, INK)
        t(L, y+146, a1, 42, 540, SEC)
        if a2:
            t(L, y+194, a2, 42, 540, SEC)
        t(x0-50, y+92, f'${float(T[n]["dollars"]):,.0f}', 66, 780, RUST, 'r')
        t(x0-50, y+(194 if not a2 else 238), T[n]['people_who_list_Anthropic']+' people', 42, 600, RUST, 'r')
        for i, (a, b, _, slots) in enumerate(BLOCKS):
            h = [q for q in dots if q[1] == n and a <= q[0] <= b]
            pac = [p for p in P if a <= p['day'] <= b and p['to'] in {'Brett Guthrie': ('Guthrie for Congress',), 'Jay Obernolte': ('Jay Obernolte for Congress',), 'Lori Trahan': ('Spike PAC',)}[n]]
            cx = X[i][0]+r0+((X[i][1]-X[i][0])-(len(h)+len(pac))*pitch)/2+3
            for q in h:
                d.ellipse((cx-r0, y+206-r0, cx+r0, y+206+r0), fill=RUST)
                if q[2]:
                    t(cx, y+207, q[2], 42, 760, '#ffffff', 'm', an='m')
                slant(cx-4, y+166, f'${q[3]:,.0f}', 38)
                cx += pitch
            for p in pac:
                d.rounded_rectangle((cx-r0, y+206-r0, cx+r0, y+206+r0), 8, fill=BLUE)
                slant(cx-4, y+166, '$3,500', 38, BLUE)
                cx += pitch
            if i == 7 and not h:
                d.line(((X[i][0]+X[i][1])/2-26, y+206, (X[i][0]+X[i][1])/2+26, y+206), fill=GRAY, width=8)
        y += rh
    d.line((L, end, RR, end), fill=INK, width=4)
    d.rounded_rectangle((L, end+34, L+44, end+78), 8, fill=BLUE)
    t(L+66, end+74, 'Anthropic’s own PAC, $3,500 to each of the three.', 50, 640, BLUE)
    t(RR, end+74, 'The $62,913 is more than a third of what people gave Guthrie from June 23 to 30.', 50, 640, INK, 'r')
    y = end+120
    d.rounded_rectangle((L, y, RR, y+168), 24, fill=BAND)
    t(L+40, y+68, 'Guthrie, September 16: “I’m not going to say that the bill is going to move,” and: “It’s really complicated, and I', 58, 560, INK, serif=True, width=RR-L-80)
    t(L+40, y+136, 'wouldn’t want to do something in a lame duck session to do it quickly and not get it right.”', 58, 560, INK, serif=True, width=RR-L-80)
    y += 250
    # three panels
    a, b, c = L, 1290, 2440
    for q in (b-50, c-50):
        d.line((q, y-30, q, y+560), fill=RULE, width=3)
    t(a, y+30, 'What the bill orders', 60, 760, width=b-a-90)
    for k, (s, w, col, serif) in enumerate((('A big AI company “shall retain a', 560, BLUE, True), ('third party to perform an', 560, BLUE, True), ('independent audit”, every year.', 560, BLUE, True), ('And the states? “no State ... may', 560, BLUE, True), ('adopt or enforce any law” with new', 560, BLUE, True), ('duties on these risks for developers.', 560, BLUE, True))):
        t(a, y+112+k*68+(24 if k > 2 else 0), s, 58, w, col, serif=serif, width=b-a-90)
    t(a, y+545, 'H.R. 9925, sections 4(c) and 9(b)', 42, 500, MUTE)
    n, m = next((int(r['people']), int(r['of_them_list_Anthropic'])) for r in S if r['at_least_dollars_to_each'] == '3500')
    need((n, m) == (30, 12), 'both')
    t(b, y+30, '12 of 30 list Anthropic', 60, 760, width=c-b-90)
    t(b, y+92, '30 people gave $3,500 or more to both', 46, 500, SEC, width=c-b-90)
    t(b, y+146, 'Republicans, of 1,369 who gave to either.', 46, 500, SEC, width=c-b-90)
    for i in range(n):
        cx, cy = b+44+(i % 10)*102, y+250+(i//10)*102
        d.ellipse((cx-38, cy-38, cx+38, cy+38), fill=RUST if i < m else GRAY)
    F = table('first_five_of_433_house_members')
    t(c, y+30, 'Nobody in the House got as much', 60, 760, width=RR-c)
    t(c, y+92, 'from people at Anthropic in 2025 and 2026', 46, 500, SEC, width=RR-c)
    for i, r in enumerate(F):
        q = y+176+i*76
        v = float(r['dollars'])
        hot = i < 2
        t(c, q+16, r['member'].replace(', Jr.', ''), 46, 700 if hot else 540, INK if hot else SEC)
        d.rectangle((c+400, q-22, c+400+380*v/float(F[0]['dollars']), q+22), fill=RUST if hot else GRAY)
        t(RR, q+16, f'${v:,.0f}', 46, 760 if hot else 600, RUST if hot else SEC, 'r')
    y += 610
    d.line((L, y, RR, y), fill=INK, width=4)
    for k, line in enumerate(('28 people, each with their own money. Campaigns, own PACs and joint funds. A joint fund passes a part on to the party. Dots leave out refunds of $431.',
                              'No paper found says who asked for the gifts, and none ties a gift to the bill. Some came before the draft of June 4.')):
        t(L, y+66+k*60, line, 48, 560 if k else 500, INK if k else SEC, width=RR-L)
    t(L, y+196, 'Sources   Federal Election Commission, reports to November 23, 2026; H.R. 9925; The Record, September 16, 2026.', 44, 450, MUTE, width=RR-L)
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
