"""Draws CARD.png and three previews: what each of the 60 Democrats in California's Assembly got from Anthropic in 2026, the days of the checks, two other committees, and three other companies."""
import csv
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, SAND, NONE = '#faf9f5', '#141413', '#4a4843', '#6b675f', '#e1dcd0', '#b23a14', '#efc9b5', '#f0ece1'
LIMIT = 5900
DAYS = ('2026-06-02', '2026-07-23', '2026-08-04', '2026-10-30')
LAST = DAYS[-1]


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


def two(name):
    a = name.split(' ')
    k = 2 if a[-2:] == ['Avila', 'Farias'] else 1
    return ' '.join(a[:-k]), ' '.join(a[-k:])


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    M, F, K = table('the_60_democrats'), table('four_companies'), table('three_committees')
    on = [r for r in M if r['on the committee'] == 'yes']
    off = [r for r in M if r['on the committee'] == 'no']
    eight = [r for r in M if int(r[LAST])]
    need((len(on), len(off), len(eight)) == (11, 49, 8) and all(r in on for r in eight), 'the 60')

    t(L, 184, 'Anthropic’s last eight Assembly checks', 190, 600, serif=True, width=RR-L)
    t(L, 372, 'all went to members of one committee.', 190, 600, RUST, serif=True, width=RR-L)
    t(L, 520, 'It hears AI bills: Privacy and Consumer Protection.', 134, 560, serif=True, width=RR-L)
    t(L, 606, 'Counted: every check from the company to California’s 60 Assembly Democrats in 2026. The eight are of October 30.', 58, 450, SEC, width=RR-L)
    d.line((L, 644, RR, 644), fill=INK, width=4)

    # 1 the sixty
    y = 728
    t(L, y, '1  All 60 Democrats in the Assembly, and what each got from Anthropic in 2026', 68, 780, width=RR-L)
    gap, mid = 12, 64
    ta = 362
    tb = (RR-L-mid-8*gap-3*ta)//7
    th, tz = 218, 128
    x2 = RR-7*tb-6*gap
    y += 82
    t(L, y, 'On the committee: 11', 58, 740)
    t(x2, y, 'Not on it: 49', 58, 740)
    y += 26

    def tile(r, x, y, h, tw):
        s = int(r['all in 2026'])
        f, c = (RUST, '#ffffff') if s >= LIMIT else (SAND, INK) if s else (NONE, SEC)
        d.rectangle((x, y, x+tw, y+h), fill=f)
        a, b = two(r['member'])
        t(x+16, y+46, a, 46, 540, c, width=tw-(100 if h == tz else 28))
        t(x+16, y+95, b, 50, 740, c, width=tw-28)
        if int(r[LAST]):
            d.rectangle((x, y+h-56, x+tw, y+h), fill=INK)
            t(x+16, y+h-13, 'Oct. 30', 41, 560, '#ffffff')
            t(x+tw-14, y+h-13, f'${int(r[LAST]):,}', 44, 700, '#ffffff', a='r')
            t(x+tw-14, y+h-69, f'${s:,}', 50, 740, c, a='r')
        elif h == tz:
            t(x+tw-14, y+46, '$0', 46, 740, c, a='r')
        else:
            t(x+tw-14, y+h-20, f'${s:,}', 54, 740, c, a='r')

    first = eight+[r for r in on if r not in eight]
    for i, r in enumerate(first):
        tile(r, L+(i % 3)*(ta+gap), y+(i//3)*(th+gap), th, ta)
    need(all(int(r['all in 2026']) == 0 for r in off[27:]) and int(off[26]['all in 2026']), 'the order of the 49')
    for i, r in enumerate(off):
        q = i//7
        tile(r, x2+(i % 7)*(tb+gap), y+min(q, 4)*(th+gap)+max(q-4, 0)*(tz+gap), th if q < 4 else tz, tb)
    end = y+4*(th+gap)+3*(tz+gap)-gap
    k = y+4*(th+gap)+46
    c1, c2 = L+2*ta-10, L+3*ta+2*gap
    t(c1, k, 'on it', 48, 650, SEC, a='r')
    t(c2, k, 'not on it', 48, 650, SEC, a='r')
    full = [sum(int(r['all in 2026']) >= LIMIT for r in g) for g in (on, off)]
    some = [sum(0 < int(r['all in 2026']) < LIMIT for r in g) for g in (on, off)]
    zero = [sum(int(r['all in 2026']) == 0 for r in g) for g in (on, off)]
    need([full[i]+some[i]+zero[i] for i in (0, 1)] == [11, 49], 'the colours')
    k -= 6
    for f, s, v in ((RUST, '$5,900 or more', full), (SAND, 'less', some), (NONE, 'nothing', zero), (INK, 'check on Oct. 30', [sum(bool(int(r[LAST])) for r in g) for g in (on, off)])):
        k += 88
        if f == INK:
            d.rectangle((L, k-34, L+60, k+2), fill=f)
        else:
            d.rectangle((L, k-46, L+60, k+14), fill=f, outline='#cfc8b8' if f == NONE else None, width=3)
        t(L+80, k, s, 50, 620)
        t(c1, k, str(v[0]), 70, 780, a='r')
        t(c2, k, str(v[1]), 70, 780, a='r')
    y = end+38
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2 the days
    top = y
    split = 2500
    y += 84
    t(L, y, '2  The October checks came after the last vote on SB 813', 68, 780, width=split-L-60)
    x0, x1 = L+500, split-280
    a, z = date(2026, 5, 27).toordinal(), date(2026, 11, 8).toordinal()

    def px(s):
        return x0+(x1-x0)*(date.fromisoformat(s).toordinal()-a)/(z-a)

    rh = 77
    y0 = y+164
    y9 = y0+11*rh
    order = first
    for i, r in enumerate(order):
        if i % 2 == 0:
            d.rectangle((L-14, y0+i*rh, split-36, y0+i*rh+rh), fill='#f2efe6')
    for s, one, tx, al, dx in (('2026-07-01', 'July 1', 'committee', 'm', 0), ('2026-08-30', 'Aug. 30', 'Assembly', 'r', 14), ('2026-09-09', 'Sept. 9', 'signed', 'l', -14), ('2026-11-03', 'Nov. 3', 'election', 'm', -10)):
        x = px(s)
        d.line((x, y0-18, x, y9), fill='#8f897c', width=4)
        t(x+dx, y0-80, one, 48, 720, a=al)
        t(x+dx, y0-30, tx, 46, 520, SEC, a=al)
    t(L, y0-30, 'The bill SB 813:', 46, 620, SEC)
    t(split-50, y0-30, 'all 2026', 46, 520, SEC, a='r')
    n = 0
    for i, r in enumerate(order):
        b = y0+i*rh
        t(L, b+56, r['member'], 50, 620, width=500)
        for day in DAYS:
            v = int(r[day])
            if v:
                q = 31*(v/LIMIT)**.5
                x, m = px(day), b+rh/2
                d.ellipse((x-q, m-q, x+q, m+q), fill=INK if day == LAST else RUST, outline=PAPER, width=3)
                left = day == LAST
                t(x-q-12 if left else x+q+12, b+55, f'${v:,}', 46, 600, a='r' if left else 'l')
                n += 1
        if not int(r['all in 2026']):
            t(px('2026-07-01')+24, b+55, 'term limit: couldn’t run', 46, 500, SEC)
        s = int(r['all in 2026'])
        t(split-50, b+56, f'${s:,}', 50, 740, RUST if s >= LIMIT else MUTE, a='r')
    need(n == len([c for c in table('every_check') if c['member'] in {r['member'] for r in on}]), 'every dot')
    t(L, y9+60, 'One dot is one check. SB 813 is about who audits AI. The committee’s paper on it quotes Anthropic’s CEO:', 48, 500, SEC, width=split-L-40)
    t(L, y9+134, '“Frontier AI models, like airplanes, should be required', 72, 500, serif=True, width=split-L-60)
    t(L, y9+206, 'to go through technical testing and auditing ...”', 72, 500, serif=True, width=split-L-60)
    low = y9+230

    # 3 the two other committees
    x = split+50
    d.line((split+4, top+36, split+4, low), fill=RULE, width=4)
    t(x, top+84, '3  Two other committees', 68, 780, width=RR-x)
    t(x, top+162, 'hear AI bills. Nobody else', 68, 780, width=RR-x)
    t(x, top+240, 'there got an October check.', 68, 780, width=RR-x)
    sq, sg = 71, 12
    b = top+330
    skipped = set()
    for name, short in (('Privacy and Consumer Protection', None), ('Judiciary', None), ('Appropriations', None)):
        G = [r for r in K if r['committee'] == name]
        skipped |= {r['member'] for r in G if r['had money and room'] == 'yes' and not int(r['October 30'])}
        t(x, b, name, 54, 740, width=RR-x)
        for i, r in enumerate(G):
            q, s = x+i*(sq+sg), int(r['all in 2026'])
            d.rectangle((q, b+20, q+sq, b+20+sq), fill=RUST if s >= LIMIT else SAND if s else NONE, outline='#cfc8b8' if not s else None, width=3)
            if int(r['October 30']):
                d.rectangle((q, b+20+sq-24, q+sq, b+20+sq), fill=INK)
        u = sum(int(r['all in 2026']) >= LIMIT for r in G)
        o = sum(bool(int(r['October 30'])) for r in G)
        t(x, b+146, f'{u} of {len(G)} dark, {o} check'+('s' if o != 1 else '')+' on Oct. 30', 48, 600, RUST if o > 1 else INK, width=RR-x)
        b += 232
    need(len(skipped) == 7 and {r['member'] for r in K if int(r['October 30']) and r['committee'] != 'Privacy and Consumer Protection'} == {'Isaac Bryan', 'Gail Pellerin'}, 'panel 3')
    for i, s in enumerate(('Isaac Bryan and Gail Pellerin got one.', 'They were on Privacy, too. Seven others', 'had Anthropic money and room for more:', 'nothing in October.')):
        t(x, b+4+i*58, s, 48, 500, SEC, width=RR-x)
    need(b+4+3*58 <= low, 'panel 3 is too long')
    y = low+24
    d.line((L, y, RR, y), fill=INK, width=4)

    # 4 the others
    y += 82
    t(L, y, '4  No such gap at Meta, Amazon or Google', 68, 780)
    t(RR, y, 'Dark: $5,900 or more in 2026. Pale: less.', 50, 560, SEC, a='r')
    y += 26
    sq, sg = 36, 7
    xa = L+350
    xb = xa+11*(sq+sg)+232
    for c in ('Anthropic', 'Meta', 'Amazon', 'Google'):
        t(L, y+52, c, 56, 740 if c == 'Anthropic' else 580)
        for g, x in ((on, xa), (off, xb)):
            names = {r['member'] for r in g}
            v = sorted((int(r[c]) for r in F if r['member'] in names), reverse=True)
            for i, s in enumerate(v):
                a = x+i*(sq+sg)
                d.rectangle((a, y+14, a+sq, y+14+sq), fill=RUST if s >= LIMIT else SAND if s else NONE, outline='#cfc8b8' if not s else None, width=2)
            t(x+len(v)*(sq+sg)+14, y+52, f'{sum(s >= LIMIT for s in v)} of {len(v)}', 56, 740, RUST if c == 'Anthropic' else INK)
        y += 70
    t(xa, y+46, 'on the committee', 48, 520, SEC)
    t(xb, y+46, 'not on it', 48, 520, SEC)
    y += 74
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, w, col in (('No paper says why these eight. They got $26,200 together. SB 813 was signed seven weeks before, and 59 of 60 Democrats had voted for it.', 580, INK),
                      ('Two state senators got checks the same day, Democratic Party groups around it. No Republican in the legislature got one from the company.', 580, INK),
                      ('$5,900 is the legal limit for one election; a sum for the year can cover two. As of Dec. 21, 2026; more may show in January’s reports.', 450, SEC),
                      ('Sources: state campaign money register; member lists of the three committees, Aug. 16, Oct. 17 and Oct. 21, 2026; the committee’s paper.', 450, SEC)):
        y += 64
        t(L, y, s, 54, w, col, width=RR-L)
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
