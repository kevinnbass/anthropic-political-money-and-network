"""Draws CARD.png and two previews: where the group's money for committees went, and whom its own ads name."""
import csv
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, L, R = 3000, 100, 2900
paper, ink, sec = '#faf9f5', '#141413', '#4a4843'
blue, red, gray, yellow = '#2f6db0', '#b8452a', '#aaa69b', '#ffeb89'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def numbers():
    """all numbers of the card, out of the tables"""
    n = defaultdict(float)
    for r in table('gifts_to_committees'):
        n[r['side']] += float(r['dollars'])
        n['all'] += float(r['dollars'])
    members = {}
    for r in table('its_own_ads'):
        if r['member_named']:
            members[r['member_named']] = r['party']
        if r['member_named'] and not r['where_the_row_comes_from'].startswith('press'):
            n['ads '+r['party']] += float(r['dollars_low'])
    n['ads'] = n['ads R']+n['ads D']
    n['members'], n['members R'] = len(members), sum(p == 'R' for p in members.values())
    return n


@lru_cache(None)
def font(n, w, serif):
    f = ImageFont.truetype(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2'), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    n = numbers()
    H = 2800
    im = Image.new('RGB', (W, H), paper)
    g = ImageDraw.Draw(im)
    boxes = []

    def text(x, y, s, size, w=550, c=ink, serif=False, align='l'):
        f = font(size, w, serif)
        b = g.textbbox((x, y), s, font=f, anchor=align+'s')
        need(size >= 44 and b[0] >= L-14 and b[2] <= R+14 and b[1] >= 0 and b[3] <= H, 'bounds '+s+str(b))
        for o in boxes:
            need(b[2] <= o[0] or b[0] >= o[2] or b[3] <= o[1] or b[1] >= o[3], 'overlap '+s)
        boxes.append(b)
        g.text((x, y), s, font=f, anchor=align+'s', fill=c)
        return b

    def bar(y, h, parts):
        """parts: share, color; a gap of 12 pixels between them"""
        x = L
        out = []
        for share, c in parts:
            z = share*(R-L)
            g.rounded_rectangle((x, y, x+z-12, y+h), 14, fill=c)
            out.append((x, x+z-12))
            x += z
        return out

    text(L, 190, 'The group Anthropic funds pays to elect', 142, 620, ink, True)
    text(L, 366, 'mostly Democrats, and thanks Republicans', 142, 620, ink, True)

    pc = lambda a, b: f'{100*a/b:.0f}%'
    y = 560
    text(L, y, 'Public First Action’s gifts to political committees', 84, 720)
    text(R, y, f"${n['all']/1e6:.1f} million", 84, 720, align='r')
    d, r, b = n['Democratic side'], n['Republican side'], n['gives to both']
    a = bar(y+60, 420, [(d/n['all'], blue), (r/n['all'], red), (b/n['all'], gray)])
    text(a[0][0]+50, y+330, pc(d, n['all']), 250, 760, 'white')
    text(a[0][0]+640, y+250, 'Democratic side', 92, 700, 'white')
    text(a[0][0]+640, y+356, f'${d/1e6:.1f} million', 80, 560, 'white')
    text(a[1][0]+40, y+260, pc(r, n['all']), 150, 760, 'white')
    text(a[1][0]+40, y+350, 'Republican side', 74, 700, 'white')
    text(a[1][0]+40, y+430, f'${r/1e6:.1f} million', 66, 560, 'white')
    text(R, y+556, f"{pc(b, n['all'])}: a super PAC that feeds both", 56, 540, sec, align='r')

    y = 1370
    text(L, y, 'Ads in its own name, by the member of Congress in them', 84, 720)
    a = bar(y+60, 420, [(n['ads R']/n['ads'], red), (n['ads D']/n['ads'], blue)])
    text(a[0][0]+50, y+330, pc(n['ads R'], n['ads']), 250, 760, 'white')
    text(a[0][0]+640, y+250, 'Republicans', 92, 700, 'white')
    text(a[0][0]+640, y+356, f"{n['members R']:.0f} of the {n['members']:.0f} members it named", 80, 560, 'white')
    text(R, y+556, f"{pc(n['ads D'], n['ads'])}: Democrats", 56, 540, sec, align='r')

    y = 2130
    words = 'Thank Josh Hawley for putting Americans first.'
    need(words in {c['words'] for c in table('claims')}, 'the words of the film')
    f = font(118, 540, True)
    lead = '“Thank Josh Hawley'
    g.rounded_rectangle((L-10, y-98, L+g.textlength(lead, font=f)+8, y+34), 8, fill=yellow)
    text(L, y, '“'+words+'”', 118, 540, ink, True)
    text(L, y+92, 'The end of its film of July 9, 2026', 60, 560, sec)
    y += 250
    text(L, y, 'Public First Action, December 2025 to Nov. 23, 2026. Its ads: at least $4.7 million on paper.', 50, 540, sec)
    text(L, y+72, 'Anthropic announced $20 million for the group on Feb. 12, 2026, and another $20 million on July 21.', 50, 540, sec)
    text(L, y+144, 'It says that its money can’t be used to influence elections. No filing says whose money paid for the ads.', 50, 540, sec)
    text(L, y+216, 'Sources: Federal Election Commission; IRS; TV station papers at the FCC; Google; Meta.', 50, 540, sec)
    return im.crop((0, 0, W, y+272))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    if '--write' in sys.argv:
        for n, i in pictures():
            i.save(ROOT/n)
            print(n, i.size)
