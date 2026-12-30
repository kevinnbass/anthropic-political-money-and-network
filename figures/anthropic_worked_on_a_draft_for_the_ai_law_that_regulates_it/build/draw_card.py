"""Draws CARD.png and three previews: Dario Amodei's words, Anthropic's 18 points in the older bill, in the experts' report and in California's bill by day, the length of the bill, and what came after Anthropic's letter of 2024."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5600, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, FILL = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#f0d9cf'
MON = ('Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.')
REPORT = 'in the experts’ report of June 17, 2025, at least in part'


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


def day(s):
    m, k = s.split('-')[1:]
    return MON[int(m)-1]+' '+str(int(k))


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, mark=''):
        """Words of a paper in large type; the words in mark get a colored ground."""
        f, line, out, pos = font(size, 520, True), [], [], 0
        m0 = s.index(mark) if mark else 0
        for word in s.split(' '):
            hot = bool(mark) and m0 <= pos < m0+len(mark)
            pos += len(word)+1
            if line and d.textlength(' '.join(k for k, _ in line)+' '+word, font=f) > width:
                out.append(line)
                line = []
            line.append((word, hot))
        for line in out+[line]:
            words = [k for k, _ in line]
            on = [n for n, (_, h) in enumerate(line) if h]
            if on:
                u = x+d.textlength(' '.join(words[:on[0]])+(' ' if on[0] else ''), font=f)
                v = x+d.textlength(' '.join(words[:on[-1]+1]), font=f)
                d.rectangle((u-5, y-size*0.78, v+5, y+size*0.26), fill='#f3d9a0')
            d.text((x, y), ' '.join(words), fill=INK, font=f, anchor='ls')
            y += round(size*1.24)
        return y

    P, V, Q, O = table('the_18_points'), table('ten_versions_of_the_bill'), table('the_words'), {r['point']: r for r in table('the_older_bill')}
    LAW, OLD, SINCE = 'in the law as signed', 'in SB 1047 as passed, at least in part', 'since'
    c = {k: sum(r[LAW] == k for r in P) for k in ('whole', 'in part', 'not in the law')}
    first = [sum(r['first day in the bill'] == k for r in P) for k in ('2025-02-27', '2025-07-08', '2025-07-17', '2025-09-05')]
    held = [r for r in P if r[LAW] != 'not in the law']
    old = [r for r in held if O[r['point']][OLD] == 'yes']
    late = [r for r in old if O[r['point']][SINCE].startswith('after')]
    rep = [r for r in held if r[REPORT] == 'yes']
    either = [r for r in held if r in old or r in rep]
    need((list(c.values()), len(V), first) == ([8, 7, 3], 10, [3, 8, 2, 2]), 'the 18 points')
    need([len(x) for x in (old, late, rep, either)] == [12, 3, 9, 14], 'the older papers')

    def said(start):
        got = [r['the words'] for r in Q if r['the words'].startswith(start)]
        need(len(got) == 1, start)
        return got[0]

    t(L, 176, 'Anthropic worked on a draft', 206, 600, serif=True)
    t(L, 382, 'for the AI law that regulates it.', 206, 600, RUST, serif=True)
    t(L, 490, f'California’s law SB 53 of 2025. Of the 18 points on Anthropic’s own list, {c["whole"]} are in it whole, {c["in part"]} in part, {c["not in the law"]} not.', 66, 500, SEC, width=RR-L)
    d.line((L, 526, RR, 526), fill=INK, width=4)

    # 1 the words
    y = 606
    t(L, y, '1  Its CEO, Dario Amodei, on X, December 6, 2026', 70, 780)
    q = said('We tried to get the strongest bill')
    y = para(L, y+112, '“'+q.replace('“', '‘').replace('”', '’')+'”', 94, RR-L, 'we worked earlier on a stronger draft that was one of the inputs to the bill')
    y -= 62
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2 the points
    C1, C2, XA, XZ = 1590, 1930, 2150, 3490
    a, z = date(2025, 2, 27).toordinal(), date(2025, 9, 29).toordinal()

    def px(s):
        return round(XA+(XZ-XA)*(date.fromisoformat(s).toordinal()-a)/(z-a))

    y += 82
    t(L, y, f'2  {len(either)} of the {len(held)} points were already in older California papers', 70, 780, width=RR-L)
    ja = px('2025-07-07')
    y += 78
    for k, s in enumerate(('Bill of 2024,', 'vetoed', f'{len(old)} of {len(held)}')):
        t(C1, y+k*58, s, 48, 780 if k == 2 else 600, INK, a='m')
    for k, s in enumerate(('Experts’', 'report, 2025', f'{len(rep)} of {len(held)}')):
        t(C2, y+k*58, s, 48, 780 if k == 2 else 600, INK, a='m')
    t(L, y, 'Anthropic’s list of July 7, 2025', 56, 780, RUST)
    t(L, y+62, 'Bar: from the first day in the new bill, SB 53,', 48, 480, SEC)
    t(L, y+118, 'to the day when the law was signed', 48, 480, SEC)
    t(ja-20, y+8, 'July 7: Anthropic’s list', 52, 780, RUST, a='r')
    t(ja+20, y+8, 'July 8: new version', 52, 600, width=RR-ja-20)
    t(XA, y+116, f'Feb. 27: {first[0]} points', 48, 700)
    t(px('2025-07-08')+14, y+116, f'July 8: {first[1]} more', 48, 700)
    top0, y1, last = y-40, y+142, None

    def mark(x, y, after=False):
        if after:
            d.ellipse((x-25, y-25, x+25, y+25), fill=PAPER, outline=RUST, width=11)
        else:
            d.ellipse((x-25, y-25, x+25, y+25), fill=INK)

    for r in P:
        k, s, sub = r['first day in the bill'], r[LAW], r['what the law has instead']
        low2 = bool(sub) and k == '2025-02-27'
        rh = 112 if low2 else 70
        if k != last:
            d.line((L, y1+5, RR, y1+5), fill='#bdb6a6', width=3)
            y1 += 11
            last = k
        out = s == 'not in the law'
        t(L, y1+(51 if low2 else 53), r['name on the card'], 54, 560 if out else 650, SEC if out else INK, width=C1-L-60)
        m = y1+rh//2
        if low2:
            t(L, y1+98, sub, 42, 480, SEC, width=C1-L-50)
        elif sub:
            t(ja-26, m+15, sub, 42, 480, SEC, a='r', width=ja-26-C2-50)
        t0, t1 = m-31, m+31
        o = O[r['point']]
        if o[OLD] == 'yes':
            mark(C1, m, o[SINCE].startswith('after'))
        if r[REPORT] == 'yes':
            mark(C2, m)
        if out and r['point'] == 'IV.C':
            u, v = px('2025-07-17'), px('2025-09-05')
            d.rectangle((u, t0, v, t1), outline=MUTE, width=4)
            t((u+v)//2, m+16, 'taken out', 46, 600, SEC, a='m')
        elif out:
            t(ja+24, m+16, 'never in the new bill', 46, 500, SEC)
        else:
            u = px(k)
            d.rectangle((u, t0, XZ, t1), fill=RUST if s == 'whole' else FILL, outline=RUST, width=5)
            if s != 'whole':
                for g in range(u+8, XZ-(t1-t0), 26):
                    d.line((g, t1-6, g+(t1-t0)-12, t0+6), fill='#d9a08a', width=4)
            size = 46 if XZ-u > 200 else 40
            wd = d.textlength(s, font=font(size, 720))
            xx = u+24 if k < '2025-06' else (u+XZ)/2-wd/2
            if s != 'whole':
                d.rectangle((xx-10, t0+6, xx+wd+10, t1-6), fill=FILL)
            t(xx, m+16, s, size, 720, '#ffffff' if s == 'whole' else INK)
        y1 += rh
    d.line((L, y1+8, RR, y1+8), fill='#bdb6a6', width=3)
    y = y1+74
    mark(L+26, y-17)
    w = t(L+66, y, 'already had this point, at least in part', 50, 600)
    mark(L+66+w+90, y-17, True)
    t(L+66+w+130, y, 'came into the bill of 2024 only after Anthropic’s letter: see 4', 50, 600, RUST, width=RR-L-w-200)

    # 3 the length, on the same days
    v = {r['day']: int(r['words']) for r in V}
    need(v['2025-07-08'] > 2*v['2025-05-23'], 'more than doubled')
    y += 32
    d.line((L, y, RR, y), fill=INK, width=4)
    yl = y
    t(L, y+84, '3  On July 8 the new bill more than doubled', 70, 780, width=XA-L-120)
    t(L+62, y+152, 'Words in each version. In January it was one sentence that', 48, 480, SEC)
    t(L+62, y+210, 'promised safeguards for AI. From February to July it was about', 48, 480, SEC)
    t(L+62, y+268, 'a public computing center and protecting whistleblowers.', 48, 480, SEC)
    top, base = y+90, y+266

    def py(k):
        return round(base-(base-top)*v[k]/max(v.values()))

    ds = [k for k in v if k > '2025-02-01']
    pts = [(px(ds[0]), base)]
    for n, k in enumerate(ds):
        pts += [(px(k), py(k)), (px(ds[n+1]) if n+1 < len(ds) else XZ, py(k))]
    d.polygon(pts+[(XZ, base)], fill='#dcd7ca')
    d.line(pts, fill=INK, width=7)
    for k, x, yy, al in (('2025-02-27', 4, -18, 'l'), ('2025-05-23', 4, -18, 'l'), ('2025-07-08', -34, -4, 'r'), ('2025-07-17', 4, -18, 'l'), ('2025-09-05', 0, -18, 'l')):
        t(px(k)+x, py(k)+yy, f'{v[k]:,}', 50, 760, RUST if k == '2025-07-08' else INK, a=al)
    for k, x, al in (('2025-02-27', 0, 'l'), ('2025-05-23', 0, 'm'), ('2025-07-08', 0, 'm'), ('2025-09-29', 0, 'r')):
        d.line((px(k), base, px(k), base+14), fill=INK, width=4)
        t(px(k)+x, base+58, {'2025-09-29': 'Sept. 29'}.get(k, day(k)), 46, 500, SEC, a=al)
    d.line((ja, top0+62, ja, y1+4), fill=RUST, width=7)
    d.line((ja, yl+20, ja, base), fill=RUST, width=7)
    y = base+88
    d.line((L, y, RR, y), fill=INK, width=4)

    # 4 the letter of 2024, 5 the days
    ys, mid = y, 2010
    y += 84
    t(L, y, '4  Three came into the older bill after Anthropic’s letter', 70, 780, width=mid-L-50)
    letter = said('Requiring developers of covered models')
    cut = 'publish a public version of an SSP, redacted as appropriate, and retain a copy for five years'
    need(cut in letter, 'the letter')
    y += 76
    t(L, y, 'Anthropic’s letter, July 23, 2024. An SSP is a safety plan.', 50, 600, SEC, width=mid-L-60)
    y = para(L+8, y+80, '“'+cut+'”', 74, mid-L-90, '“'+cut)
    y += 6
    cols = (1120, 1560)
    t(cols[0], y, 'July 3, 2024', 50, 700, a='m')
    t(cols[1], y, 'Aug. 19, 2024', 50, 700, a='m')
    t(L, y, 'Was it in the older bill?', 50, 600, SEC)
    for r in late:
        y += 70
        t(L, y, r['name on the card'].replace(', and say why', '').replace('Keep copies of the plan for five years', 'Keep copies for five years'), 54, 650, width=780)
        t(cols[0], y, 'no', 54, 650, SEC, a='m')
        t(cols[1], y, 'yes', 54, 780, RUST, a='m')
    low = y+36
    x, y = mid+60, ys+84
    t(x, y, '5  From 72 hours to 15 days', 70, 780, width=RR-x)
    t(x, y+66, 'To report an accident with AI.', 50, 480, SEC, width=RR-x)
    t(x, y+122, 'It isn’t one of the 18 points.', 50, 480, SEC, width=RR-x)
    y += 220
    need(said('Increasing the time').endswith('from 72 hours to 15 days.') and 'within 15 days' in said('a frontier developer shall report') and 'within 72 hours' in said('to the Attorney General within'), 'the days')
    for k, s, hot in (('Bill of 2024', '72 hours', 0), ('Anthropic asked for', '15 days', 1), ('The law of 2025', '15 days', 1)):
        t(x, y, k, 54, 600)
        t(RR, y, s, 84, 600, RUST if hot else INK, a='r', serif=True)
        d.line((x, y+28, RR, y+28), fill=RULE, width=3)
        y += 100
    t(x, y-12, '24 hours in the law when somebody', 50, 480, SEC, width=RR-x)
    t(x, y+46, 'could soon die or be badly hurt', 50, 480, SEC, width=RR-x)
    low = max(low, y+76)
    d.line((mid, ys, mid, low), fill=RULE, width=4)
    y = low
    d.line((L, y, RR, y), fill=INK, width=4)
    for n, (s, wt, k) in enumerate((('No paper says that Anthropic wrote the law. The order of the days proves no cause.', 760, INK),
                     ('Anthropic endorsed the bill in public on September 8, 2025. It isn’t one of the bill’s three sponsors.', 600, INK),
                     ('“In part” is a judgment: a strict reader would leave 12 of the 15.', 500, SEC),
                     ('Sources: Anthropic’s list; the versions of SB 53 and SB 1047 and the analyses, from the legislature; the experts’ report.', 500, SEC))):
        y += 76 if n < 2 else 64
        t(L, y, s, 74 if n == 0 else 62 if n == 1 else 54, wt, k, width=RR-L)
    return im.crop((0, 0, W, int(y+40)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size, round(p.height/p.width, 3))
