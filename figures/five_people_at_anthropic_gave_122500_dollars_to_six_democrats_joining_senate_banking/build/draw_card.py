"""Draws CARD.png out of tables/: one row a senator, one dot a gift of $3,500, one letter a person."""
import collections
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY, BAND, YEL = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#8b877c', '#f3e6dc', (245, 221, 138)
F = str(ROOT/'build/fonts')+'/'
A, AP, N, NP, FIVE = 'dollars, people who list Anthropic', 'people, Anthropic', 'dollars, people who list Nvidia', 'people, Nvidia', 'dollars, the five'
STATES = {'TX': 'Texas', 'MI': 'Michigan', 'NH': 'New Hampshire', 'MN': 'Minnesota', 'ME': 'Maine', 'OH': 'Ohio, chair 2021 to 2024'}
MONTHS = {'04': 'April', '05': 'May', '07': 'July', '08': 'August', '09': 'September', '10': 'Oct.'}
FOUR = ('2026-08-07', '2026-08-10')


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(F+('newsreader.woff2' if serif else 'inter.woff2'), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def usd(v):
    return f'${round(v):,}'


def numbers():
    """Every sum on the card, out of the tables."""
    M, G = table('the_13_democrats'), table('every_gift')
    new = [m for m in M if m['seat'] == 'joining']
    names = [m['senator'] for m in new]
    dots = [g for g in G if g['person'] in 'ABCDE' and g['to'] in names]
    r = {'new': new, 'old': [m for m in M if m not in new], 'dots': dots, 'five': sum(float(g['dollars']) for g in dots)}
    for g, col in (('Anthropic', A), ('Nvidia', N)):
        r[g] = (sum(float(m[col]) for m in new), len({x['person'] for x in G if x['company listed'] == g and x['to'] in names}))
    f = [g for g in dots if FOUR[0] <= g['day'] <= FOUR[1]]
    r['four days'] = (len(f), sum(float(g['dollars']) for g in f), len({g['person'] for g in f}))
    r['others'] = sorted((o for o in table('new_democrats_on_other_committees') if float(o[FIVE]) > 0), key=lambda o: -float(o[FIVE]))
    r['like that'] = table('people_who_gave_3500_to_at_least_five')[0]
    r['funds'] = {z['senator']: float(z['did not reach it, dollars']) for z in table('joint_funds')}
    return r


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def tl(s, z, w=550, serif=False):
        return d.textlength(s, font=font(z, w, serif))

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        if width and tl(s, size, w, serif) > width:
            raise ValueError(f'too wide: {s} {tl(s, size, w, serif):.0f} > {width}')
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return tl(s, size, w, serif)

    def dot(x, y, s, back=False):
        r = 44
        if back:
            d.ellipse((x-r, y-r, x+r, y+r), fill=PAPER, outline=GRAY, width=6)
        else:
            d.ellipse((x-r, y-r, x+r, y+r), fill=RUST)
        d.text((x, y+1), s, fill=GRAY if back else PAPER, font=font(56, 760), anchor='mm')

    q = numbers()
    if len(q['new']) != 6 or any(abs(float(g['dollars'])) != 3500 for g in q['dots']):
        raise ValueError('six rows, and every gift $3,500')
    t(L, 196, f'Five people at Anthropic gave {usd(q["five"])}', 184, 600, serif=True, width=RR-L)
    t(L, 396, 'to six Democrats joining Senate Banking.', 184, 600, RUST, serif=True, width=RR-L)
    t(L, 506, 'Each of A to E lists Anthropic as employer and gave to at least five of the six.', 68, 480, SEC, width=RR-L)
    t(L, 594, 'One letter is one person, one dot a gift of $3,500. Days in order, not to scale. All in 2026.', 68, 480, SEC, width=RR-L)
    d.line((L, 640, RR, 640), fill=INK, width=5)

    # the days
    days = sorted({g['day'] for g in q['dots']})
    cell = collections.defaultdict(list)
    for g in sorted(q['dots'], key=lambda g: (g['day'], g['person'])):
        cell[g['to'], g['day']].append((g['person'], float(g['dollars']) < 0))
    wide = {x: max(-(-len(cell[m['senator'], x])//2) for m in q['new']) for x in days}
    x0, xe, top = 770, 2850, 660
    gap = 26
    months = sorted({x[5:7] for x in days})
    unit = (xe-x0-gap*(len(months)-1))/sum(wide.values())
    left, x = {}, x0
    for i, y in enumerate(days):
        if i and y[5:7] != days[i-1][5:7]:
            x += gap
        left[y] = x
        x += unit*wide[y]
    right = {y: left[y]+unit*wide[y] for y in days}
    head, rowh = 1000, 252
    bottom = head+rowh*6
    bx = left[FOUR[0]]+2, right[FOUR[1]]-2
    d.rectangle((bx[0], top+130, bx[1], bottom), fill=BAND)
    n4, s4, p4 = q['four days']
    words = {10: 'Ten', 4: 'four'}
    t(bx[0], top+76, f'{words[n4]} of the {sum(float(g["dollars"]) > 0 for g in q["dots"])} gifts came in four days: {usd(s4)} from {words[p4]} people', 60, 720, RUST, width=RR-bx[0])
    t(L, top+312, 'Sums from the five', 50, 700, RUST)
    for m in months:
        ds = [y for y in days if y[5:7] == m]
        a, b = left[ds[0]], right[ds[-1]]
        hot = m == '08'
        t(a+8, top+218, MONTHS[m], 47, 700, RUST if hot else INK)
        d.line((a+6, top+240, b-6, top+240), fill=RUST if hot else INK, width=4)
        for y in ds:
            t((left[y]+right[y])/2, top+312, str(int(y[8:])), 52, 700, RUST if FOUR[0] <= y <= FOUR[1] else INK, 'm')
    c1, c2 = 3170, RR
    t(c1, top+190, 'All of', 48, 700, INK, 'r')
    t(c1, top+248, 'Anthropic’s', 48, 700, INK, 'r')
    t(c1, top+306, 'people', 48, 700, INK, 'r')
    t(c2, top+248, 'Nvidia’s', 48, 500, MUTE, 'r')
    t(c2, top+306, 'people', 48, 500, MUTE, 'r')
    y = head
    for m in q['new']:
        d.line((L, y, RR, y), fill=INK if y == head else RULE, width=4)
        t(L, y+84, m['senator'], 76, 740, width=x0-L-20)
        t(L, y+146, STATES[m['state']], 50, 480, SEC, width=x0-L-20)
        t(L, y+226, usd(float(m[FIVE])), 70, 760, RUST)
        for z in days:
            g = cell[m['senator'], z]
            rows = min(len(g), 2)
            for i, (who, back) in enumerate(g):
                xx = left[z]+unit*(i//2+.5)+(unit*(wide[z]-(len(g)+1)//2)/2)
                yy = y+rowh/2+(i % 2-(rows-1)/2)*98
                dot(xx, yy, who, back)
                if back:
                    t(xx+44, yy+104, 'sent back', 44, 600, MUTE, 'r')
        t(c1, y+150, usd(float(m[A])), 68, 740, INK, 'r')
        t(c2, y+150, usd(float(m[N])), 60, 480, MUTE, 'r')
        y += rowh
    d.line((L, y, RR, y), fill=INK, width=4)
    a, n = q['Anthropic'], q['Nvidia']
    t(L, y+88, usd(q['five']), 80, 760, RUST)
    t(L+410, y+88, 'from the five to the six, less the one gift sent back', 58, 620, RUST)
    t(c1, y+82, usd(a[0]), 68, 760, INK, 'r')
    t(c1, y+142, f'{a[1]} people', 48, 550, SEC, 'r')
    t(c2, y+82, usd(n[0]), 60, 480, MUTE, 'r')
    t(c2, y+142, f'{n[1]} people', 48, 480, MUTE, 'r')
    y += 172
    d.line((L, y, RR, y), fill=RULE, width=4)
    sit = sorted(q['old'], key=lambda m: -float(m[A]))
    s = ', '.join(f'{m["senator"].split(" ", 1)[1]} {usd(float(m[A]))}' for m in sit if float(m[A]) > 0)
    t(L, y+76, 'The seven there already, from all of Anthropic’s people:', 56, 700)
    zero = [m['senator'].split(' ', 1)[1] for m in sit if float(m[A]) == 0]
    if zero != ['Warren', 'Gallego', 'Alsobrooks']:
        raise ValueError('who shows nothing')
    t(L, y+150, f'{s}. No gift by September 30: Warren (picked as chair), Gallego, Alsobrooks.', 50, 500, SEC, width=RR-L)
    y += 186
    d.line((L, y, RR, y), fill=INK, width=5)

    # why it matters: the cut-out
    mid = 1790
    t(L, y+92, 'This committee handles export controls', 72, 760, width=mid-L-50)
    t(L, y+158, 'the rules for selling things like AI chips abroad', 54, 480, SEC, width=mid-L-50)
    with Image.open(ROOT/'build/crops/senate_rule_25_page_20.png') as c:
        crop = c.convert('RGB')
    k = crop.width/326
    p = crop.load()
    for yy in range(round(89.7*k), min(round(99.4*k), crop.height)):
        for xx in range(round(33*k), round(121*k)):
            v = p[xx, yy]
            p[xx, yy] = tuple(a*b//255 for a, b in zip(v, YEL))
    cw = mid-L-60
    crop = crop.resize((cw, round(crop.height*cw/crop.width)), Image.Resampling.LANCZOS)
    yc = y+190+crop.height+44
    d.rectangle((L, y+190, L+cw, yc), fill='#ffffff', outline=GRAY, width=3)
    im.paste(crop.crop((4, 0, cw-4, crop.height)), (L+4, y+212))
    t(L, yc+60, 'Standing Rules of the Senate, Rule XXV, page 20. The yellow is ours.', 46, 480, MUTE, width=cw)

    # against us
    xq = mid+50
    o = sum(float(z[FIVE]) for z in q['others'])
    t(xq, y+92, f'They gave {usd(o)} to six others, too', 72, 760, width=RR-xq)
    t(xq, y+158, 'new Democrats who go to other committees', 54, 480, SEC, width=RR-xq)
    yy = y+244
    top_ = max(float(z[FIVE]) for z in q['others'])
    for i, z in enumerate(q['others']):
        xx, yb = xq+(i % 2)*850, yy+(i//2)*76
        t(xx, yb, z['senator'], 58, 560)
        t(xx+780, yb, usd(float(z[FIVE])), 58, 740, INK, 'r')
    yy += 200
    d.line((xq, yy, RR, yy), fill=RULE, width=4)
    z = q['like that']
    if not (265 <= int(z['people']) <= 275 and z['list Anthropic'] == '5' and z['most for any other employer'] == '2'):
        raise ValueError('about 270')
    t(xq, yy+92, 'About 270 people gave like that', 72, 760, width=RR-xq)
    t(xq, yy+158, 'at least $3,500 to each of five or more of the six', 54, 480, SEC, width=RR-xq)
    t(xq, yy+240, 'Five list Anthropic.', 60, 740, RUST)
    t(xq+tl('Five list Anthropic.', 60, 740)+20, yy+240, 'No other employer has more than two.', 60, 560, width=1200)
    d.line((mid-5, y+40, mid-5, yc+60), fill=RULE, width=4)
    y = yc+100
    d.line((L, y, RR, y), fill=INK, width=5)
    foot = ('Nobody says that a seat came from a gift. Every gift came before the list of December 29, 2026,',
            'and the new Senate still has to approve it. Reports run to November 23, for five of the seven to September 30.',
            'Not in the sums: company PACs, lobbyists, the senators’ other PACs, and the parts of joint-fund gifts that didn’t reach',
            f'a campaign, such as {usd(q["funds"]["Abdul El-Sayed"])} from Anthropic’s people in El-Sayed’s fund and {usd(q["funds"]["Angela Alsobrooks"])} in Alsobrooks’s.')
    for i, s in enumerate(foot):
        t(L, y+80+i*74, s, 58, 500, INK if i < 2 else SEC, width=RR-L)
    t(L, y+382, 'Sources   Campaign reports to the Federal Election Commission since January 2025; Senate Democrats; Rules of the Senate.', 46, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, y+425))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
