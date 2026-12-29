"""Picture 1, the time line. One dot is one gift, one scale. The rows stand in the order in which the money came in."""
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, table, require

W, H, L, R = 3000, 3750, 86, 2914
PAPER, INK, SEC, MUTE, RULE = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
RUST, BAND = '#9a3e20', '#f3e0d3'
FONTS = ('inter.woff2', 'newsreader.woff2')
G, A, B, Q, P = [table(n) for n in ('every_gift_since_july_31', 'the_list', 'who_got_it', 'every_deposit_day', 'workplaces_that_gave_like_this')]
I = {r['field']: r['value'] for r in table('senate_and_dates')}
passed, conf = [date.fromisoformat(I[k]) for k in ('senate', 'conference')]
NAMES = list(A[0])[1:20]
WAVE = date(2026, 8, 12)
on_list = [g for g in G if g['receiver'] in NAMES]
wave = [g for g in on_list if g['day_of_deposit'] == str(WAVE)]
SIX = NAMES[:6]
WORD = {6: 'six', 10: 'Ten'}
title = [f"{WORD[len({g['giver'] for g in wave})]} people at Anthropic, {len(wave)} gifts,", 'one deposit day. It looks coordinated.']
SHOW = {'Barry R. Finegold': 'Barry Finegold', 'Committee for a Democratic Senate Pol Action Comm.': "Senate Democrats' fund",
        'House Victory Fund Political Action Committee': "House Democrats' fund", 'Michael J. Rodrigues': 'Michael Rodrigues', 'William N. Brownsberger': 'William Brownsberger',
        'Mark James Cusack': 'Mark Cusack', 'Michael J. Finn': 'Michael Finn', 'Nicholas P. Collins': 'Nicholas Collins', 'Democratic State Committee': 'State Democratic Party',
        'Maura T. Healey': 'Maura Healey'}
ROLE = {'Karen Spilka': 'Senate president', 'Ronald Mariano': 'House speaker', 'Michael Rush': 'Senate, offered the audits', 'Maura T. Healey': 'Governor', 'Kimberley Driscoll': 'Lieutenant governor'}


def cash(v):
    return f'${D(v).quantize(D(1), rounding=ROUND_HALF_UP):,}'


def md(d):
    return d.strftime('%B ')+str(d.day)


@lru_cache(None)
def font(size, weight, serif):
    f = ImageFont.truetype(BUILD/'fonts'/FONTS[serif], size)
    f.set_variation_by_axes([weight, 48] if serif else [26, weight])
    return f


def render():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    items = []

    def label(x, y, s, size=54, w=550, c=INK, align='l', width=None, serif=False):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        require(size >= 40, 'Small text '+s+' '+str(size))
        p = dict(font=font(size, w, serif), anchor=align+'s')
        box = d.textbbox((x, y), s, **p)
        require(box[0] >= 50 and box[1] > 5 and box[2] < W-50 and box[3] < H-8, 'Bounds '+s)
        for b, t in items:
            require(min(b[2], box[2]) <= max(b[0], box[0]) or min(b[3], box[3]) <= max(b[1], box[1]), 'Touching type: '+t+' / '+s)
        items.append((box, s))
        d.text((x, y), s, fill=c, **p)
        return box

    def rule(y):
        d.line((L, y, R, y), fill=SEC, width=4)
    unit = 14.5
    drawn = []

    def radius(v):
        return unit*(float(v)/1000)**.5

    def dot(x, y, v):
        k = 4
        n = round(2*radius(v)*k)+2*k
        m = Image.new('L', (n, n), 0)
        ImageDraw.Draw(m).ellipse((k, k, n-k-1, n-k-1), fill=255)
        m = m.resize((round(n/k), round(n/k)), Image.Resampling.LANCZOS)
        im.paste(RUST, (round(x-m.width/2), round(y-m.height/2)), m)
    label(L, 150, title[0], 150, 650, INK, width=R-L, serif=True)
    label(L, 310, title[1], 160, 650, RUST, width=R-L, serif=True)
    label(L, 394, f'Massachusetts, {md(WAVE)}, 2026, the day of deposit. All ten gave to the same six names, and most of them to five more.', 50, 500, SEC, width=R-L)
    rule(428)
    label(L, 520, f'{len(wave)} of the {len(on_list)} gifts landed on one deposit day', 72, 725)
    x = label(L, 594, 'One dot is one gift from a person at Anthropic, on its day of deposit:', 48, 560, SEC)[2]+56
    for v in (500, 1000, 5000):
        dot(x+radius(v), 578, v)
        x = label(x+2*radius(v)+14, 594, cash(v), 47, 600, SEC)[2]+46
    # rows by the first day of deposit, then by the size of the wave
    day = lambda g: date.fromisoformat(g['day_of_deposit'])
    per = defaultdict(lambda: defaultdict(list))
    for g in on_list:
        per[g['receiver']][day(g)].append(g['dollars'])
    require(set(per) == set(NAMES), '19 rows')
    lead = ['Ronald Mariano', 'Karen Spilka', 'Aaron Michlewitz', 'Barry R. Finegold']
    state = NAMES[16:]
    order = sorted(NAMES, key=lambda n: (n in state, min(per[n]), -len(per[n][min(per[n])]) if min(per[n]) == WAVE else 0, lead.index(n) if n in lead else 9, NAMES.index(n)))
    a, b = date(2026, 7, 22), date(2026, 10, 9)
    left, right = 740, 2360

    def pos(q):
        if q > b:
            return 2500
        return left+(right-left)*((q-a).days+.5)/((b-a).days+1)
    all_day = {(q['receiver'], q['day_of_deposit']): int(q['all_gifts_from_individuals']) for q in Q}
    # heads of the three days
    top = 850
    heights = {}
    cols = {}
    for n in order:
        high = 0
        for q, v in per[n].items():
            k = len(v)
            c = 1 if k <= 2 or n == 'Maura T. Healey' else 3 if k >= 7 else 2
            cols[n, q] = c
            high = max(high, -(-k//c)*2*max(map(radius, v)))
        heights[n] = max(95, round(high+14))
    floor = top+sum(heights.values())
    inrows = [n for n in order if WAVE in per[n]]
    y0 = top+sum(heights[n] for n in order[:order.index(inrows[0])])
    y1 = y0+sum(heights[n] for n in inrows)
    require(order[order.index(inrows[0]):order.index(inrows[0])+len(inrows)] == inrows, 'one column')
    half = 66
    d.rectangle((pos(WAVE)-half, top-72, pos(WAVE)+half, y1), fill=BAND)
    for q, y, s, w in ((passed, 672, 'the Senate passes its AI rules', 560), (conf, 734, 'six lawmakers are named to negotiate the law', 560)):
        d.line((pos(q), y-38, pos(q), floor), fill=INK, width=4)
        e = label(pos(q)+18, y, md(q), 48, 740)[2]
        label(e+14, y, s, 48, w, SEC)
    e = label(pos(WAVE)-half+4, top-20, md(WAVE), 58, 760, RUST)[2]
    label(e+4, top-20, f': {len(wave)} gifts from {len({g["giver"] for g in wave})} people', 58, 760, RUST)
    label(2500, top-20, 'later', 46, 600, SEC, 'm')
    label(R, top-20, 'Until Dec. 28', 46, 600, SEC, 'r')
    require(all(int(q['gifts_from_people_at_anthropic']) == 0 for q in Q if q['day_of_deposit'] <= str(conf)), 'nothing before')
    label(L, 672, '2026 until July 30:', 48, 600, SEC)
    label(L, 734, '$0 to these 19 names', 56, 740, RUST)
    y = top
    for n in order:
        h = heights[n]
        foot = y+h-6
        room = any(b_['receiver'] == n and b_['who'].startswith('negotiator') for b_ in B)
        who = next(b_['who'] for b_ in B if b_['receiver'] == n)
        role = 'negotiates the AI law' if room else ROLE.get(n) or {'state House': 'House', 'state Senate': 'Senate'}.get(who, '')
        if role:
            label(L, foot-52, SHOW.get(n, n), 48, 700, RUST if room else INK, width=600)
            label(L, foot-9, role, 41, 620 if room else 500, RUST if room else SEC, width=600)
        else:
            label(L, foot-32, SHOW.get(n, n), 48, 700, INK, width=600)
        d.line((L, foot+3, R, foot+3), fill=RULE, width=3)
        placed = []
        for q in sorted(per[n]):
            v = sorted(per[n][q], key=lambda s: -D(s))
            c = cols[n, q]
            big = max(map(radius, v))
            up = [foot]*c
            for i, s in enumerate(v):
                j = up.index(max(up))
                x, r = pos(q)+(2*j-c+1)*big, radius(s)
                yy = up[j]-r
                for px, py, pr in sorted(placed, key=lambda t: -t[1]):
                    if (px-x)**2+(py-yy)**2 < (pr+r-1)**2:
                        yy = min(yy, py-max(0, (pr+r)**2-(px-x)**2)**.5)
                require(yy-r > y-2, 'dot too high '+n)
                dot(x, yy, s)
                placed.append((x, yy, r))
                drawn.append((n, str(q), s))
                up[j] = yy-r
            if q > b:
                label(pos(q)+30, foot-20, q.strftime('%b ')+str(q.day), 42, 600, SEC)
            if len(v) >= 5 and q != WAVE or n == 'Maura T. Healey' and q == min(per[n]):
                say = f'{md(q)}: {len(v)} gifts'.replace('September', 'Sept.')
                label(pos(q)+c*big+26+(52 if n == 'Maura T. Healey' else 0), foot-h+48, say, 46, 680, INK)
            if q == WAVE:
                t = all_day[n, str(q)]
                if n in SIX:
                    s = (f'all {t}' if len(v) == t else f'{len(v)} of {t}')+' personal gifts that day'
                    label(pos(q)+half+16, foot-h+48, s, 45, 760, RUST)
                else:
                    label(pos(q)+half+16, foot-h+46, f'{len(v)} gifts', 46, 680, INK)
        label(R, foot-26, cash(sum(D(s) for v in per[n].values() for s in v)), 54, 720, INK, 'r')
        y += h
    require(sorted(drawn) == sorted((g['receiver'], g['day_of_deposit'], g['dollars']) for g in on_list), 'every gift once')
    for m in range(8, 11):
        x = left+(right-left)*(date(2026, m, 1)-a).days/((b-a).days+1)
        d.line((x, floor, x, floor+18), fill=SEC, width=3)
        label(x+12, floor+48, date(2026, m, 1).strftime('%B'), 46, 560, SEC)
    cut = floor+72
    rule(cut)
    one = [p for p in P if p['days'] == '1']
    require(one[0]['workplace_as_printed'] == 'Anthropic' and len(one) == 4 and all((p['people'], p['same_names']) == ('3', '3') for p in one[1:]), 'the others')
    label(L, cut+86, 'Who else in the state gives like this? Three workplaces, three people each', 72, 725, width=R-L)
    label(L, cut+146, 'Every workplace in 2026 with 3 or more people, the same 3 or more names, one day of deposit. One square: one giver, one name.', 47, 520, SEC, width=R-L)
    gy = cut+186
    blocks = [('Anthropic', 10, 6, md(WAVE), RUST)]+[(p['workplace_as_printed'].replace(', P.C.', ''), 3, 3, md(date.fromisoformat(p['first_day_of_deposit'])), '#8b867b') for p in one[1:]]
    xs = [L, 860, 1560, 2260]
    for (name, people, names, when, colour), x in zip(blocks, xs):
        s = 32
        for i in range(people):
            for j in range(names):
                d.rectangle((x+i*(s+6), gy+j*(s+6), x+i*(s+6)+s, gy+j*(s+6)+s), fill=colour)
        tx = x+people*(s+6)+16
        if name == 'Anthropic':
            for i, t in enumerate(('10 people,', 'the same', '6 names')):
                label(tx, gy+50+i*62, t, 50, 720, RUST)
        else:
            for i, t in enumerate(('3 people,', 'the same 3 names')):
                label(tx, gy+42+i*54, t, 46, 600, SEC, width=x+690-tx)
        label(x, gy+(286 if name == 'Anthropic' else 190), name, 48, 720, RUST if name == 'Anthropic' else INK, width=640)
        if name != 'Anthropic':
            label(x, gy+244, when+', $200 a gift', 44, 520, SEC)
    label(860, gy+300, 'With 14 days instead of one: eight workplaces, at most seven names in common.', 46, 600, INK)
    cut = gy+324
    rule(cut)
    label(L, cut+56, 'No record found says who made a list. Anthropic told the Boston Globe that the gifts "'+I['statement']+'".', 49, 640, width=R-L)
    other = sum(D(g['dollars']) for g in G)-sum(D(g['dollars']) for g in on_list)
    label(L, cut+108, f'"Coordinated" is our reading of the pattern, no finding of an authority. {len(G)-len(on_list)} more gifts, {cash(other)}, went to two other Democrats. The Globe had August 12 first.', 46, 505, SEC, width=R-L)
    label(L, cut+158, 'Sources   Massachusetts campaign finance office (OCPF), reports of 2026 as of December 28; Legislature; Boston Globe, August 28, 2026.', 44, 490, MUTE, width=R-L)
    end = cut+184
    require(end <= H, 'length '+str(end))
    render.end = end
    render.words = [t for _, t in items]
    im = im.crop((0, 0, W, end))
    return {'CARD.png': im, **{f'preview{w}.png': im.resize((w, round(end*w/W)), Image.Resampling.LANCZOS) for w in (390, 1000)}}


if __name__ == '__main__':
    require(sys.argv[1:] == ['--write'], 'Use draw_card.py --write')
    for name, image in render().items():
        image.save(ROOT/name)
    print('end', render.end, 'words', sum(len(t.split()) for t in render.words))
