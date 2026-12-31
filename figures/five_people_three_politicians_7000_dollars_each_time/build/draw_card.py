"""Draws CARD.png out of tables/: one letter is one of the five people, one dot is $7,000 from that person to that politician on that day."""
import collections
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, NEW, BAND, YEL, GRAY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#1d4e6b', '#f3e6dc', '#f5dd8a', '#b9b4a6'
F = str(ROOT/'build/fonts')+'/'


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(F+('newsreader.woff2' if serif else 'inter.woff2'), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def usd(v):
    return f'${int(v):,}'


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def tl(s, z, w=550, serif=False):
        return d.textlength(s, font=font(z, w, serif))

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        if width and tl(s, size, w, serif) > width:
            raise ValueError('too wide: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return tl(s, size, w, serif)

    def dash(x, y1, y2):
        y = y1
        while y < y2:
            d.line((x, y, x, min(y+22, y2)), fill=INK, width=6)
            y += 38

    G, five, quarter, pacs, reports, crowd = [table(n) for n in ('the_15_gifts', 'the_five_people', 'pallones_50_people_that_quarter', 'pallones_pacs_that_quarter', 'pallones_reports_2025_and_2026', 'everybody_october_8_to_23')]
    names = ['Frank Pallone', 'Alex Bores', 'Scott Wiener']
    ANT = {p['person'] for p in five if p['lists as employer'] == 'Anthropic'}
    emp = {p['person']: p['lists as employer'] for p in five}
    tot = collections.Counter()
    for g in G:
        tot[g['to']] += int(g['dollars'])
    total = sum(tot.values())
    first3 = names == sorted(names, key=lambda n: min(g['day'] for g in G if g['to'] == n))
    if (len(G), len(five), len(ANT), first3, {int(g['dollars']) for g in G}) != (15, 5, 3, True, {7000}):
        raise ValueError('the 15 gifts')

    t(L, 190, 'Five people. Three politicians.', 204, 600, serif=True)
    t(L, 392, '$7,000 each time.', 204, 600, RUST, serif=True)
    t(L, 496, 'October 8 to 23, 2025. One letter is one person, one dot is $7,000. Three of the five list Anthropic as their employer.', 62, 480, SEC, width=RR-L)
    d.line((L, 540, RR, 540), fill=INK, width=4)

    # days: as many places as dots on that day
    days = collections.Counter()
    for n in names:
        for q in {g['day'] for g in G if g['to'] == n}:
            days[int(q[8:])] = max(days[int(q[8:])], sum(g['to'] == n and g['day'] == q for g in G))
    x, u, gap = 1180, 109, 18
    col = {}
    for q in list(range(8, 14))+['no', 20, 21, 22, 23]:
        k = 1.5 if q == 'no' else max(1, days[q])
        col[q] = (x, x+u*k)
        x += u*k+(112 if q == 21 else 44 if q in ('no', 20, 22) else gap)
    top, rh = 1040, 318
    bot = top+rh*3
    for q in (20, 22):
        d.rectangle((col[q][0]-14, top-160, col[q][1]+14, bot), fill=BAND)
    for q, (a, b) in col.items():
        if q == 'no':
            t((a+b)/2, 970, '14-19', 54, 450, MUTE, 'm')
        else:
            t((a+b)/2, 970, str(q), 68, 720 if days[q] else 450, RUST if q in (20, 22) else INK if days[q] else MUTE, 'm')
    t(L, 970, 'October 2025', 68, 720)
    t(L+tl('October 2025  ', 68, 720), 970, 'days not to scale', 50, 450, MUTE)
    ev = {20: ('October 20', ['Bores announces for', 'Congress. A blogger asks', 'readers to give $7,000.']), 22: ('October 22', ['Wiener announces.', 'The same blogger', 'asks for $7,000, too.'])}
    for q, (h, ls) in ev.items():
        xx = col[q][0]-22
        dash(xx, 566, bot)
        t(xx+26, 628, h, 64, 740)
        for i, s in enumerate(ls):
            t(xx+26, 698+i*62, s, 54, 500, SEC, width=(col[22][0]-60 if q == 20 else RR+20)-xx-26)
    t(col[8][0]-6, 822, 'All five give to Pallone in six days.', 54, 500, SEC, width=col[20][0]-60-col[8][0])
    role = {'Frank Pallone': ('top Democrat on the House Energy and', 'Commerce Committee, its next chairman'), 'Alex Bores': ('sponsor of New York’s AI bill in the', 'Assembly, signed two months later'), 'Scott Wiener': ('author of California’s AI law,', 'signed on September 29, 2025')}
    r = 49
    for i, n in enumerate(names):
        y0 = top+rh*i
        d.line((L, y0, RR, y0), fill=RULE, width=3)
        t(L, y0+130, n, 84, 700)
        t(1130, y0+130, usd(tot[n]), 84, 740, RUST, 'r')
        for j, s in enumerate(role[n]):
            t(L, y0+204+j*58, s, 52, 540, RUST, width=1040)
        by = collections.defaultdict(list)
        for g in G:
            if g['to'] == n:
                by[int(g['day'][8:])].append(g)
        base = y0+rh-(84 if i == 0 else rh//2)
        for q, gs in by.items():
            a, b = col[q]
            for k, g in enumerate(sorted(gs, key=lambda g: g['person'])):
                xm = a+u*(k+.5)
                d.ellipse((xm-r, base-r, xm+r, base+r), fill=RUST if g['person'] in ANT else NEW)
                t(xm, base+2, g['person'], 64, 760, '#fff', 'm', an='m')
        if i == 0:
            for j, s in enumerate(('Nothing here shows a public', 'appeal for Pallone.')):
                t(col[8][0]-6, y0+78+j*62, s, 54, 640, INK, width=col[20][0]-50-col[8][0])
    d.line((L, bot, RR, bot), fill=RULE, width=3)
    y = bot+112
    xx = L
    for c, ls, s in ((RUST, sorted(ANT), 'list Anthropic'), (NEW, [p for p in emp if emp[p] == 'Academia.edu'], 'lists Academia.edu'), (NEW, [p for p in emp if emp[p] == 'self-employed'], 'is self-employed')):
        for p in ls:
            d.ellipse((xx, y-69, xx+92, y+23), fill=c)
            t(xx+46, y-21, p, 58, 760, '#fff', 'm', an='m')
            xx += 102
        xx += 12+t(xx+12, y, s, 72, 660)+90
    t(RR, y, f'together {usd(total)}', 72, 740, RUST, 'r')

    y = bot+180
    d.line((L, y, RR, y), fill=INK, width=4)
    mid = 1890
    d.line((mid, y+40, mid, y+1130), fill=RULE, width=3)
    # Pallone's quarter
    v = [int(p['dollars, October to December 2025']) for p in quarter]
    if v.count(7000) != 5 or v != sorted(v, reverse=True):
        raise ValueError('the quarter')
    t(L, y+92, 'Nobody else gave Pallone $7,000 that quarter', 70, 720, width=mid-L-40)
    t(L, y+166, f'All {len(v)} people the campaign names, October to December 2025.', 54, 480, SEC, width=mid-L-40)
    pv = [float(p['dollars, October to December 2025']) for p in pacs]
    if max(pv) != 5000:
        raise ValueError('PACs')
    t(L, y+236, f'PACs gave {usd(round(sum(pv)))}, none of them more than {usd(max(pv))}.', 54, 480, SEC, width=mid-L-40)
    bw, base, sc = (mid-60-L)/len(v), y+920, 510/7000
    for i, p in enumerate(quarter):
        x0 = L+i*bw
        c = GRAY if not p['person'] else RUST if p['person'] in ANT else NEW
        d.rectangle((x0, base-v[i]*sc, x0+bw-7, base), fill=c)
    d.line((L, base, mid-60, base), fill=INK, width=3)
    t(L, base-7000*sc-26, f'A to E: {usd(7000)} each. Three of them list Anthropic.', 58, 700, width=mid-L-60)
    t(L+7.2*bw, base-5000*sc+26, f'two people: {usd(5000)} each', 56, 560, SEC)
    t(L+13.4*bw, base-1000*sc-24, f'the other 45 people: {usd(sum(v[5:]))} together', 56, 560, SEC)
    before = [q for q in reports if '2025-01-01' <= q['from'] < '2025-10-01']
    if len(before) != 3 or sum(int(q['people who list Anthropic']) for q in before) or before[-1]['to'] != '2025-09-30':
        raise ValueError('nine months before')
    t(L, base+92, 'January to September 2025, from people who list Anthropic:', 54, 480, SEC, width=mid-L-230)
    t(mid-60, base+92, '$0', 72, 740, RUST, 'r')
    # what Pallone said
    xq = mid+60
    t(xq, y+92, 'Pallone said it before the gifts and after', 70, 720, width=RR-xq)

    def quote(y, day, about, lines):
        t(xq, y, day, 56, 720, width=RR-xq)
        t(xq, y+66, about, 52, 480, SEC, width=RR-xq)
        yy = y+158
        for ln in lines:
            xx = xq
            for s, mark in ln:
                w = tl(s, 73, 480, True)
                if mark:
                    d.rectangle((xx-6, yy-60, xx+w+6, yy+20), fill=YEL)
                t(xx, yy, s, 73, 480, serif=True)
                xx += w
            if xx > RR:
                raise ValueError('quotation too wide')
            yy += 86
    quote(y+192, 'June 4, 2025, four months before', 'on a 10-year ban on enforcing state AI laws', [[('“This provision ... is nothing more than', 0)], [('a giant gift to Big Tech.”', 1)]])
    quote(y+552, 'November 18, 2025, five weeks after', 'at a hearing on AI chatbots', [[('“There is ', 0), ('no reason for Congress to stop states', 1)], [('from regulating the harms of AI', 1), (' when Congress', 0)], [('has not yet passed a similar law.”', 0)]])

    t(xq, y+986, 'June 24, 2026', 56, 720)
    t(xq, y+1052, 'Pallone comes out for a national moratorium', 56, 500, INK, width=RR-xq)
    t(xq, y+1116, 'on AI data centers.', 56, 500, INK)

    y += 1170
    d.line((L, y, RR, y), fill=INK, width=4)
    back = {p['sent back by Bores'] for p in five}
    if back != {'3500'} or {p['day of that'] for p in five} != {'2026-08-06'}:
        raise ValueError('refunds')
    c = {q['to']: q['of them with exactly $7,000'] for q in crowd}
    t(L, y+100, 'Bores lost the primary, so the November half, $3,500 each, went back on August 6, 2026.', 72, 700, width=RR-L)
    foot = ('Three people who list Anthropic, the same three campaigns, within two weeks:',
            'it’s the first time we find that in the federal reports.',
            f'From October 8 to 23 Bores got exactly $7,000 from {c["Alex Bores"]} people and Wiener from {c["Scott Wiener"]}.',
            'It’s the givers’ own money, and $7,000 is the legal limit. No report says who asked, if anybody.')
    for i, s in enumerate(foot):
        t(L, y+200+i*90, s, 72, 500, SEC, width=RR-L)
    t(L, y+560, 'Sources   Campaign reports to the Federal Election Commission; Energy and Commerce Democrats; Pallone; Eric Neyman; New York; California.', 48, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, y+620))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
