"""Draws CARD.png and two previews out of the tables. One dot is one gift of one of the ten people, its area is the dollars, one scale."""
import csv, math, sys
from datetime import date
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, R = 3000, 3750, 86, 2914
paper, ink, sec, muted, rule = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
rust, yellow, band = '#9a3e20', '#ffeb89', '#f3e6dc'
SIGNED = date(2026, 7, 6)
MEN = ['Daniel Didech', 'Jennifer Gong-Gershowitz']
# name, first line under it, second line
ROWS = [('Daniel Didech', 'the bill’s sponsor in the House'), ('Jennifer Gong-Gershowitz', 'chief co-sponsor in the House'),
        ('Emanuel "Chris" Welch', 'Speaker of the House, chief co-sponsor'), ('Don Harmon', 'Senate President, filed it as a loan bill'),
        ('Kwame Raoul', 'Attorney General, office signed in for it'), ('Tony McCombie', 'House Republican, chief co-sponsor'),
        ('Mary Edly-Allen', 'the bill’s sponsor in the Senate'), ('Cristina Castro', 'co-sponsor in the Senate'), ('Sue Rezin', 'Senate Republican, chief co-sponsor')]


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def cash(v):
    return f'${D(v):,.0f}'


day = date.fromisoformat


def the_gifts():
    """every gift of the ten: day, to, person, employer, dollars"""
    G = [(day(r['day']), r['to'], r['code'], r['employer or organization'], D(r['dollars'])) for r in table('gifts_july_to_december_2026') if r['code']]
    G += [(day(r['day']), r['to'], r['person'], r['employer as printed'], D(r['dollars'])) for r in table('the_ten_in_the_fall')]
    return sorted(G)


@lru_cache(None)
def font(n, w, serif):
    f = ImageFont.truetype(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2'), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    G = the_gifts()
    total = sum(g[4] for g in G)
    lists = {g[2] for g in G if 'Anthropic' in g[3]}
    need(len({g[2] for g in G}) == 10 and len(lists) == 7 and len(G) == 34 and {g[1] for g in G} == {r[0] for r in ROWS}, 'the ten and the nine')
    im = Image.new('RGB', (W, H), paper)
    g = ImageDraw.Draw(im)
    boxes = []

    def text(x, y, s, n, w=550, c=ink, serif=False, align='l', limit=None):
        while True:
            f = font(n, w, serif)
            b = g.textbbox((x, y), s, font=f, anchor=align+'m')
            if not limit or b[2]-b[0] <= limit:
                break
            n -= 1
        need(n >= 40 and b[0] >= 0 and b[1] >= 0 and b[2] <= W and b[3] <= H, 'text bounds '+s+str(n))
        for o in boxes:
            need(b[2] <= o[0] or b[0] >= o[2] or b[3] <= o[1] or b[1] >= o[3], 'overlap '+s)
        boxes.append(b)
        g.text((x, y), s, font=f, anchor=align+'m', fill=c)
        return b

    def line(y, x=L, end=R, c=rule, width=3):
        g.line((x, y, end, y), fill=c, width=width)
    unit = 27/math.sqrt(7300)

    def rad(v):
        return unit*math.sqrt(float(v))

    def disk(x, y, r, color):
        k = 4
        n = round(2*r*k)+2*k
        m = Image.new('L', (n, n), 0)
        ImageDraw.Draw(m).ellipse((k, k, n-k-1, n-k-1), fill=255)
        m = m.resize((round(n/k), round(n/k)), Image.Resampling.LANCZOS)
        im.paste(color, (round(x-m.width/2), round(y-m.height/2)), m)
    text(L, 112, 'The AI law passed. Ten people sent', 156, 650, ink, True, limit=R-L)
    text(L, 284, f'the politicians behind it {cash(total)}.', 156, 650, rust, True, limit=R-L)
    text(L, 384, 'Illinois, July 10 to November 7, 2026. None of the ten gives an address in the state. Seven list Anthropic as their employer.', 50, 500, sec, limit=R-L)
    line(430, c=ink, width=4)
    text(L, 502, 'Nine campaigns got money from the ten. All nine are tied to the law.', 72, 730)
    y = 582
    disk(L+27, y, 27, rust)
    x = text(L+68, y, 'One dot is one gift. Rust: lists Anthropic', 49, 620)[2]+48
    disk(x+27, y, 27, ink)
    text(x+68, y, 'another of the ten', 49, 620)
    text(R, y, 'Bigger dot, more dollars. Big dots', 46, 560, sec, align='r')
    text(R, y+58, 'push each other to the right.', 46, 560, sec, align='r')
    a, b = date(2026, 7, 1), date(2026, 11, 16)
    left, right = 940, 2500

    def pos(d):
        return left+(right-left)*((d-a).days+.5)/((b-a).days)
    top = 720
    hh = [430, 370, 204, 204, 128, 122, 122, 122, 122]
    floor = top+sum(hh)
    sx = round(pos(SIGNED))
    g.line((sx, 640, sx, floor), fill=ink, width=5)
    text(sx+22, 664, 'July 6: the governor signs the law', 54, 720)
    F = table('the_groups_fundraising_entries')
    drawn = []
    base = top
    for (name, what), h in zip(ROWS, hh):
        bottom = base+h-(62 if name in MEN else 10)
        mid = base+h/2
        text(L, mid-26, name.replace('Emanuel "Chris"', 'Chris'), 54, 720, limit=780)
        text(L, mid+28, what, 43, 520, sec, limit=780)
        marks = []
        for d, _, who, _, v in sorted((q for q in G if q[1] == name), key=lambda q: (q[0], -q[4])):
            r = rad(v)
            x, y = pos(d), bottom-r-4
            for xx, yy, rr in sorted(marks, key=lambda t: -t[1]):
                if math.hypot(x-xx, y-yy) < rr+r+2:
                    y = min(y, yy-math.sqrt(max(0, (rr+r+2)**2-(x-xx)**2)))
            if y-r < base:
                x, y = max(xx+rr for xx, _, rr in marks)+r+4, bottom-r-4
            need(y-r > base-6, name+' dot too high')
            marks.append((x, y, r))
            disk(x, y, r, rust if who in lists else ink)
            drawn.append((d, name, who, v))
        g.line((left, bottom, right, bottom), fill=muted, width=3)
        if name not in MEN:
            on = sorted({q[0] for q in G if q[1] == name})
            text(sx+22, mid+8, on[0].strftime('%B ')+' and '.join(str(d.day) for d in on), 50, 640)
        if name in MEN:
            days = sorted({day(r['day']) for r in F if r['in the report of'] == name})
            word, = {r['words'] for r in F if r['in the report of'] == name}
            for d in days:
                x = pos(d)
                g.rectangle((x-10, bottom+14, x+10, bottom+34), fill=ink)
            text(pos(days[-1])+30, bottom+26, f'the lobbying group’s “{word}”, {len(days)} days', 45, 660)
        s = sum(q[4] for q in G if q[1] == name)
        text(R, mid, cash(s), 84 if s > 60000 else 64, 720, rust, align='r')
        base += h
        if name != ROWS[-1][0]:
            line(base-1, c=rule)
    need(sorted(drawn) == sorted((q[0], q[1], q[2], q[4]) for q in G), 'every gift once')
    for m in range(7, 12):
        x = left+(right-left)*(date(2026, m, 1)-a).days/(b-a).days
        g.line((x, floor-14, x, floor+8), fill=sec, width=3)
        text(x+12, floor+30, date(2026, m, 1).strftime('%B'), 46, 600, sec)
    text(L, floor+98, 'Every other campaign in Illinois', 54, 720)
    text(R, floor+98, '$0', 64, 720, rust, align='r')
    line(floor+58, c=rule)
    y0 = floor+142
    line(y0, c=ink, width=4)
    text(L, y0+72, 'The group that lobbied for the law gave two of them its people’s work', 70, 730, limit=R-L)
    lob = sum(r['who did it'] == "the group's lobbyist" for r in F)
    need(len(F) == 50 and lob == 9, 'entries')
    for i, (when, words, word) in enumerate([('May 13 and 26', 'The lobbyist of the Secure AI Project signs in for the bill. So does Anthropic.', 'Proponent'),
                                            ('July 14 to August 5', 'The same lobbyist and two more policy directors stand in both reports, 50 entries.', 'Fundraising')]):
        y = y0+156+i*74
        text(L, y, when, 50, 700)
        text(640, y, words, 50, 540, limit=1840)
        f = font(56, 560, True)
        w = g.textlength('“'+word+'”', font=f)
        g.rectangle((R-w-14, y-33, R+4, y+35), fill=yellow)
        text(R, y, '“'+word+'”', 56, 560, ink, True, 'r')
    y1 = y0+286
    line(y1, c=ink, width=4)
    pairs = {int(list(r.values())[0]): int(list(r.values())[1]) for r in table('shared_givers_of_every_pair')}
    n = sum(pairs.values())
    need(sorted(pairs) == [0, 1, 2, 3, 4, 10] and pairs[10] == 1, 'pairs')
    text(L, y1+68, 'Two campaigns, ten givers in common', 64, 730, limit=1340)
    text(L, y1+196, '10', 150, 650, rust, True)
    w = boxes[-1][2]
    text(w+30, y1+158, 'Didech and Gong-Gershowitz, July to September', 46, 620, limit=1080)
    text(w+30, y1+218, f'The next pair: 4. Compared: {n:,} pairs.', 46, 540, sec, limit=1080)
    mid = 1530
    g.line((mid-40, y1+30, mid-40, y1+270), fill=rule, width=4)
    text(mid, y1+68, 'Neither ever got so much from people', 64, 730, limit=R-mid)
    Q = table('gifts_of_people_by_quarter')
    for i, name in enumerate(MEN):
        v = sorted(((D(r['dollars']), r['quarter']) for r in Q if r['campaign'] == name), reverse=True)
        need(v[0][1] == '2026 Q3', 'best quarter')
        y = y1+158+i*62
        text(mid, y, name.split()[-1], 46, 640)
        text(mid+410, y, cash(v[0][0]), 54, 720, rust)
        text(R, y, f'best quarter before: {cash(v[1][0])}, in {v[1][1][:4]}', 44, 540, sec, align='r')
    y3 = y1+290
    line(y3, c=ink, width=4)
    first = min(day(r['day']) for r in F)
    five = sum(q[1] == MEN[0] and q[0] < first for q in G)
    need(five == 5, 'five before')
    text(L, y3+44, 'It’s legal and all of it is reported. No report says who asked the ten. Five of them gave to Didech before the group’s first entry.', 47, 640, limit=R-L)
    text(L, y3+98, '59 House members and 32 senators sponsored the bill, so many campaigns would fit. Gifts above $7,300: races without a limit.', 45, 520, sec, limit=R-L)
    text(L, y3+148, 'Sources   Illinois State Board of Elections, receipts to December 14, 2026; Illinois General Assembly, SB 315, Public Act 104-0538.', 43, 520, muted, limit=R-L)
    end = y3+184
    need(end <= H, 'too high '+str(end))
    print('end', end) if '--write' in sys.argv else None
    return im.crop((0, 0, W, end))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    if '--write' in sys.argv:
        for n, i in pictures():
            i.save(ROOT/n)
