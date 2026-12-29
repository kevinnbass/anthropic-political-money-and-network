"""Draws CARD.png and two previews: the gifts of nine people to 22 Democrats, July 20 to October 5, 2026, by week, one lettered dot a gift."""
import csv
from datetime import date
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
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
    G, N, C, P = [table(n) for n in ('every_gift_of_the_nine', 'how_many_of_the_41', 'the_41_campaigns', 'the_nine_people')]
    G = [r for r in G if r['running_for'] != 'other']
    need((len(G), len({r['campaign'] for r in G}), sum(int(r['dollars']) for r in G)) == (149, 22, 507500), 'the 22 Democrats')
    start = date(2026, 7, 20)
    week = lambda r: (date.fromisoformat(r['day'])-start).days//7
    by = {}
    for r in G:
        by.setdefault(r['campaign'], []).append(r)
    first = {n: min(week(r) for r in g) for n, g in by.items()}
    busiest = lambda g: max(range(11), key=lambda w: (sum(week(r) == w for r in g), -w))
    order = sorted(by, key=lambda n: (busiest(by[n]), sorted(r['day'] for r in by[n])[len(by[n])//2], n))
    t(L, 190, 'New week, new Democrats, the same nine', 190, 600, serif=True, width=RR-L)
    t(L, 386, 'people. Six of the nine list Anthropic.', 190, 600, RUST, serif=True, width=RR-L)
    n = {int(r['campaigns_with_3500_dollars_or_more_from_one_person']): (int(r['people']), int(r['of_them_list_Anthropic'])) for r in N}
    everybody = sum(v[0] for v in n.values())
    top = sum(v[0] for k, v in n.items() if k >= 14)
    need((everybody, top, sum(v[1] for k, v in n.items() if k >= 14), len(C)) == (164282, 9, 6, 41), 'the country')
    t(L, 480, f'July 20 to October 5, 2026: {everybody:,} people gave to at least one of 41 campaigns, joint funds left out. Only these nine gave $3,500 to 14 or more.', 56, 450, SEC, width=RR-L)
    t(L, 550, 'A letter is a person, the small number is the day. Rust: the person lists Anthropic as the employer. Shown: the 22 that at least three of them gave to.', 56, 450, SEC, width=RR-L)
    d.line((L, 596, RR, 596), fill=INK, width=4)
    x0, x1, y0, rh, r0 = 1130, 3490, 790, 110, 24
    # two gifts of one person on one day (primary and general) are one dot with a ring
    dots = {n: sorted({(r['day'], r['person']) for r in g}) for n, g in by.items()}
    double = {(n, day, p) for n, g in by.items() for day, p in dots[n] if sum((r['day'], r['person']) == (day, p) for r in g) == 2}
    wk = lambda day: (date.fromisoformat(day)-start).days//7
    slots = [max(sum(wk(day) == w for day, _ in g) for g in dots.values()) for w in range(11)]
    slots = [max(s, 2) for s in slots if s]
    need(len(slots) == 11, 'eleven weeks')
    gap = 26
    pitch = (x1-x0-gap*10)/sum(slots)
    X, x = [], x0
    for s in slots:
        X.append((x, x+s*pitch))
        x += s*pitch+gap
    end = y0+rh*len(order)
    for w, (a, b) in enumerate(X):
        day = date.fromordinal(start.toordinal()+7*w)
        t((a+b)/2, 690, {7: 'July', 8: 'Aug.', 9: 'Sept.'}[day.month], 42, 560, SEC, 'm')
        t((a+b)/2, 746, str(day.day), 56, 760, INK, 'm')
        d.line((a, 766, b, 766), fill=INK, width=4)
    t(x0-40, 740, 'Week of', 46, 560, SEC, 'r')
    y = y0
    for name in order:
        g = sorted(by[name], key=lambda r: (r['day'], r['person'], r['election']))
        w = busiest(g)
        a, b = X[w]
        d.rectangle((a-gap/2, y, b+gap/2, y+rh), fill=BAND)
        y += rh
    y = y0
    for name in order:
        g = sorted(by[name], key=lambda r: (r['day'], r['person'], r['election']))
        d.line((L, y, RR, y), fill=RULE, width=3)
        t(L, y+58, name, 52, 720, width=700)
        later = {'Mark Kelly': ', next election 2028', 'Adam Schiff': ', next election 2030'}.get(name, '')
        t(L, y+96, g[0]['running_for']+later, 36, 520, RUST if later else SEC, width=720)
        t(x0-40, y+76, f'${sum(int(r["dollars"]) for r in g):,}', 54, 760, INK, 'r')
        for w, (a, b) in enumerate(X):
            for i, (day, p) in enumerate([x for x in dots[name] if wk(x[0]) == w]):
                cx = a+pitch*(i+.5)
                cy = y+80
                c = SEC if p in 'BGI' else RUST
                if (name, day, p) in double:
                    d.ellipse((cx-r0-7, cy-r0-7, cx+r0+7, cy+r0+7), outline=c, width=4)
                d.ellipse((cx-r0, cy-r0, cx+r0, cy+r0), fill=c)
                t(cx, cy+1, p, 36, 760, '#ffffff', 'm', an='m')
                slant(cx-10, y+47, f'{int(day[5:7])}/{int(day[8:])}', 31)
        y += rh
    d.line((L, end, RR, end), fill=INK, width=4)
    need([r['person'] for r in P if r['employer_as_printed'] != 'Anthropic'] == ['B', 'G', 'I'], 'B, G and I')
    q = t(L, end+70, 'A, C, D, E, F, H  Anthropic', 50, 740, RUST)
    q += 60+t(L+q+60, end+70, 'B  no job listed   G  Trajectory Labs   I  Rethink Priorities', 50, 640, SEC)
    odd = [r for r in G if r['dollars'] != '3500']
    need((len(odd), sum(r['person'] == 'G' and r['dollars'] == '2000' for r in odd)) == (9, 7), 'the nine smaller gifts')
    t(L+q+60, end+70, 'A dot is $3,500, the legal top for one election; a ring is two gifts. Nine are smaller.', 46, 500, SEC, width=RR-L-q-60)
    y = end+190
    d.line((L, y-76, RR, y-76), fill=RULE, width=3)
    t(L, y, 'Everybody else stops at 13 campaigns.', 62, 760, INK, width=1900)
    t(L, y+58, f'How many of the 41 campaigns got $3,500 or more from one person, for all {everybody:,}', 46, 500, SEC, width=1900)
    yy = y+140
    groups = ((18, 20), (14, 15), (13, 13), (11, 12), (8, 10))
    for lo, hi in groups:
        a = sum(n.get(k, (0, 0))[0] for k in range(lo, hi+1))
        b = sum(n.get(k, (0, 0))[1] for k in range(lo, hi+1))
        t(L+360, yy+16, f'{lo} to {hi}' if hi > lo else str(lo), 48, 680, INK, 'r')
        for i in range(a):
            cx = L+410+i*33
            d.ellipse((cx-14, yy-14, cx+14, yy+14), fill=RUST if i < b else SEC if lo > 13 else GRAY)
        t(L+410+a*33+10, yy+16, f'{a} people'+(f', {b} list Anthropic' if b else ''), 46, 640 if lo > 13 else 520, RUST if lo > 13 else SEC)
        yy += 66
    rest = sum(v[0] for k, v in n.items() if 1 <= k <= 7)
    t(L+360, yy+16, '1 to 7', 48, 680, INK, 'r')
    t(L+396, yy+16, f'{rest:,} people', 46, 520, SEC)
    t(L+800, yy+16, f'and {n[0][0]:,} gave less than $3,500 to each', 46, 520, SEC)
    q = 2200
    d.line((q-60, y-46, q-60, yy+20), fill=RULE, width=3)
    t(q, y, 'Seven weeks in a row, a first gift.', 62, 760, INK, width=RR-q)
    t(q, y+58, 'Campaigns that had got nothing from the nine since January 2025', 46, 500, SEC, width=RR-q)
    zz = y+140
    F = {r['campaign']: r for r in table('first_gifts_to_the_22')}
    fresh = [x for x in order if F[x]['earlier_from_and_dollars'] == 'none']
    need((len(fresh), {first[x] for x in fresh}) == (15, set(range(7))), 'a first gift in each of the seven weeks')
    for w in range(7):
        new = [x.split()[-1] if x != 'Kristen McDonald Rivet' else 'McDonald Rivet' for x in fresh if first[x] == w]
        day = date.fromordinal(start.toordinal()+7*w)
        lab = {7: 'July', 8: 'Aug.', 9: 'Sept.'}[day.month]+f' {day.day}'
        words, line, lines = new, '', []
        for k in words:
            z = (line+', '+k) if line else k
            if d.textlength(z, font=font(44, 560)) > RR-q-230:
                lines.append(line+',')
                z = k
            line = z
        lines.append(line)
        t(q+180, zz, lab, 44, 700, INK, 'r')
        for k in lines:
            t(q+220, zz, k, 44, 560, SEC if new else MUTE)
            zz += 52
    y = max(yy+30, zz)
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+60, 'The 41 are all campaigns with gifts of $500 or more from four or more people who list Anthropic: we set that list by them, then counted everybody. With shares of joint funds one more comes to 14.', 44, 500, SEC, width=RR-L)
    zc = sum(r['service'] == 'Zinc Collective' for r in G)
    t(L, y+116, f'{zc} of the {len(G)} gifts, ${sum(int(r["dollars"]) for r in G if r["service"] == "Zinc Collective"):,}, came as tech help through one PAC, Zinc Collective. No paper found says who picked the names, or if anybody did. Each gift is personal.', 44, 500, SEC, width=RR-L)
    t(L, y+172, 'Sources   The 82 reports of the 41 campaigns for July 20 to October 5, 2026, and the reports of Zinc Collective and ActBlue, all to the Federal Election Commission.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+212)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
