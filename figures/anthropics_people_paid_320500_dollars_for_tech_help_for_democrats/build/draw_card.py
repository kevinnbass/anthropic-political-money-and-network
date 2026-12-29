"""Draws CARD.png and two previews: the gifts through Zinc Collective PAC to two lists of Democrats, one lettered dot a gift, by day."""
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
    G, N, S = table('the_two_lists'), table('how_many_of_the_seven_names'), table('technology_services_paid_with_gifts_from_Anthropics_people')
    paid = sum(int(r['dollars_marked_by_people_who_list_Anthropic']) for r in S)
    need((len(G), len({r['person'] for r in G}), paid) == (87, 15, 320500), 'gifts')
    rust = sum(float(r['dollars']) for r in G if r['employer_as_printed'] == 'Anthropic')
    need(rust == 171500, 'the rust dots')
    names = {k: sorted({r['candidate'] for r in G if r['list'] == k}) for k in '12'}
    need((len(names['1']), len(names['2'])) == (2, 7), 'the lists')
    people = {k: sorted({(r['day'], r['person'], r['employer_as_printed']) for r in G if r['list'] == k}) for k in '12'}
    need((len(people['1']), len(people['2'])) == (12, 9), 'the people')
    for k in '12':
        for r in names[k]:
            need(sorted((x['day'], x['person'], x['employer_as_printed']) for x in G if x['candidate'] == r) == people[k], 'every row alike: '+r)
    t(L, 190, 'Anthropic’s people paid $320,500', 196, 600, serif=True, width=RR-L)
    t(L, 386, 'for tech help for Democrats.', 196, 600, RUST, serif=True, width=RR-L)
    t(L, 480, 'All of it through one PAC, Zinc Collective. Its reports print a name beside each gift: 12 people gave to the same two, nine to the same seven.', 58, 450, SEC, width=RR-L)
    t(L, 550, 'One letter is one person. One dot is one gift, with its dollars. Rust: the person lists Anthropic as the employer.', 58, 450, SEC, width=RR-L)
    d.line((L, 596, RR, 596), fill=INK, width=4)
    x0, x1, r0 = 1130, 3470, 38
    gap = 90
    pitch = (x1-x0-gap)/21
    X = {'1': [x0+pitch*(i+.5) for i in range(12)], '2': [x0+gap+pitch*(12+i+.5) for i in range(9)]}
    top, rh = 900, 172
    order = [('1', n) for n in ('Roy Cooper', 'James Talarico')]+[('2', n) for n in ('Mark Kelly', 'Annie Andrews', 'Rebecca Cooke', 'Maxwell Frost', 'Steven Horsford', 'Kristen McDonald Rivet', 'Gabe Vasquez')]
    end = top+rh*9
    d.rectangle((X['1'][0]-pitch/2-6, top, X['1'][-1]+pitch/2+6, top+2*rh), fill=BAND)
    d.rectangle((X['2'][0]-pitch/2-6, top+2*rh, X['2'][-1]+pitch/2+6, end), fill=BAND)
    t(X['1'][0]-pitch/2, 690, 'List 1: two names, 12 people', 66, 760, INK)
    t(X['2'][0]-pitch/2, 690, 'List 2: seven names, 9 people', 66, 760, INK)
    for k in '12':
        last = None
        for x, (day, _, _) in zip(X[k], people[k]):
            m, dd = {'08': 'Aug.', '09': 'Sept.'}[day[5:7]], int(day[8:])
            same = [q for q, z in zip(X[k], people[k]) if z[0] == day]
            if day != last:
                t(sum(same)/len(same), 810, m, 42, 560, SEC, 'm')
                t(sum(same)/len(same), 864, str(dd), 54, 760, INK, 'm')
                if len(same) > 1:
                    d.line((same[0]-40, 880, same[-1]+40, 880), fill=INK, width=4)
            last = day
    y = top
    for k, n in order:
        g = [r for r in G if r['candidate'] == n]
        d.line((L, y, RR, y), fill=INK if n == 'Mark Kelly' else RULE, width=4 if n == 'Mark Kelly' else 3)
        t(L, y+92, n, 62, 720, width=700)
        t(L, y+144, g[0]['running_for']+(', next election 2028' if n == 'Mark Kelly' else ''), 42, 520, RUST if n == 'Mark Kelly' else SEC, width=720)
        t(x0-40, y+118, f'${sum(float(r["dollars"]) for r in g):,.0f}', 60, 760, INK, 'r')
        for x, (day, p, e) in zip(X[k], people[k]):
            r = next(r for r in g if r['person'] == p)
            c = RUST if e == 'Anthropic' else SEC
            d.ellipse((x-r0, y+122-r0, x+r0, y+122+r0), fill=c)
            t(x, y+123, p, 50, 760, '#ffffff', 'm', an='m')
            slant(x-8, y+76, f'${float(r["dollars"]):,.0f}', 34)
        y += rh
    # what the two lists mean, in the empty space beside them
    A = table('every_gift_of_the_15')
    committees = {r['for'] for r in A if 'Committee' in r['for']} | {'the PAC itself'}
    for day, p, _ in people['2']:
        need({r['for'] for r in A if (r['day'], r['person']) == (day, p)}-committees == set(names['2']), 'one day, seven names: '+p)
    both = {p for _, p, _ in people['1']} & {p for _, p, _ in people['2']}
    need(len(both) == 6, 'on both lists')
    bx = X['2'][0]-pitch/2+30
    d.rectangle((bx-10, top+10, RR, top+2*rh-10), fill=PAPER)
    t(bx, top+128, 'In the PAC’s reports nobody', 62, 720, RUST, width=RR-bx)
    t(bx, top+206, 'else gave to these two. Six of', 62, 720, RUST, width=RR-bx)
    t(bx, top+284, 'the 12 are on list 2, too.', 62, 720, RUST, width=RR-bx)
    d.rectangle((x0+30, top+2*rh+20, X['2'][0]-pitch/2-30, end-20), fill=PAPER)
    yy = top+2*rh+270
    for s in ('Nine people, one day each:', 'all seven names, and that day', 'no other candidate', 'through this PAC.'):
        t(x0+90, yy, s, 104, 600, INK if s == 'Nine people, one day each:' else RUST, serif=True, width=1200)
        yy += 128
    t(x0+90, yy+40, 'In the PAC’s reports nobody else', 58, 600, SEC, width=1200)
    t(x0+90, yy+112, 'gave to Kelly, Andrews or Frost.', 58, 600, SEC, width=1200)
    d.line((L, end, RR, end), fill=INK, width=4)
    em = {r['person']: r['employer_as_printed'] for r in G}
    others = [f'{p} {em[p]}' for p in sorted(em) if em[p] != 'Anthropic']
    need(''.join(p for p in sorted(em) if em[p] == 'Anthropic') == 'ACDEFKLN', 'letters')
    q = t(L, end+72, 'A, C, D, E, F, K, L, N  Anthropic', 50, 740, RUST)
    t(L+q+50, end+72, '     '.join(others), 50, 560, SEC, width=RR-L-q-50)
    # two panels
    y = end+190
    d.line((L, y-70, RR, y-70), fill=RULE, width=3)
    n = {int(r['of_the_seven_names']): (int(r['people']), int(r['of_them_list_Anthropic'])) for r in N}
    allp = sum(v[0] for v in n.values())
    need((allp, n[7], n[4], n[2], n[1], n[0]) == (95, (9, 5), (2, 0), (3, 0), (5, 0), (76, 6)), 'the 95')
    t(L, y, 'Nobody else gave to all seven.', 66, 760, INK, width=1640)
    t(L, y+62, f'All {allp} givers named in the PAC’s reports since January 2025', 48, 500, SEC, width=1640)
    yy = y+146
    for k, label in ((7, 'all seven names'), (4, 'four of them'), (2, 'two'), (1, 'one'), (0, 'none')):
        a, b = n[k]
        t(L+400, yy+16, label, 48, 640, INK if k == 7 else SEC, 'r')
        step = 34 if k else 13
        for i in range(a):
            cx = L+440+i*step
            s = 14 if k else 5
            d.ellipse((cx-s, yy-s, cx+s, yy+s), fill=RUST if k == 7 and i < b else SEC if k == 7 else GRAY)
        t(L+440+a*step+10, yy+16, f'{a} people'+(', five list Anthropic' if k == 7 else ''), 48, 740 if k == 7 else 540, RUST if k == 7 else SEC)
        yy += 70
    q = 1870
    d.line((q-60, y-40, q-60, yy-30), fill=RULE, width=3)
    t(q, y, 'The campaigns didn’t get cash. They got tech help.', 66, 760, INK, width=RR-q)
    t(q, y+62, 'One payment in the PAC’s reports, set by us, the giver’s name left out:', 48, 500, SEC, width=RR-q)
    d.rectangle((q, y+92, RR, y+232), fill='#ffffff', outline=GRAY, width=3)
    f = font(44, 600)
    a = 'DigiDems LLC  $3,500  '
    b = 'Technology Services'
    c = '  In-Kind: Earmarked by ...'
    xx = q+28
    d.text((xx, y+180), a, fill=INK, font=f, anchor='ls')
    xx += d.textlength(a, font=f)
    d.rectangle((xx-8, y+130, xx+d.textlength(b, font=f)+8, y+196), fill='#ffe07a')
    d.text((xx, y+180), b, fill=INK, font=f, anchor='ls')
    xx += d.textlength(b, font=f)
    need(xx+d.textlength(c, font=f) < RR-10, 'the line of the report is too long')
    d.text((xx, y+180), c, fill=INK, font=f, anchor='ls')
    zz = y+306
    for s, w, cc in (('DigiDems on itself: “We recruit, train, and embed social & digital', 560, SEC), ('communications experts directly onto campaigns”. The PAC wants', 560, SEC), ('“persistent Democratic majorities”.', 560, SEC)):
        t(q, zz, s, 50, w, cc, width=RR-q)
        zz += 62
    y = max(yy, zz)+4
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+64, 'No paper found says who picked the names. It can be the PAC, and it can be Oath, a service that tells Democratic donors where to give and stands in the same reports.', 46, 500, SEC, width=RR-L)
    t(L, y+122, f'The $320,500: ${rust:,.0f} in the rust dots, ${paid-rust:,.0f} more for Pappas, Rutinel, Ossoff and three party committees. The first gift is of August 7, 2026. Each gift is personal.', 46, 500, SEC, width=RR-L)
    t(L, y+180, 'Sources   Zinc Collective PAC, until May 2026 DigiDems PAC: 27 federal reports, January 2025 to November 23, 2026; zinccollective.com; highergroundlabs.com.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+220)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
