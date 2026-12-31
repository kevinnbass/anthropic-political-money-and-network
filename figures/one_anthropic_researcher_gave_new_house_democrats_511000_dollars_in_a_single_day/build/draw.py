"""Draws the card out of tables/the_bars.tsv with the fonts in build/fonts:  python3 -IB build/draw.py OUT.png"""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
W, M, CW = 2000, 90, 1820
TOP = 'One Anthropic researcher gave new House Democrats $511,000 in a single day'
BELOW = 'Gifts of people who work at Anthropic to the 74 new House Democrats in 2026'
FOOT = (ROOT/'ALT.txt').read_text(encoding='utf-8').split('\n')[1]


def font(name, size, *axes):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/name), size)
    f.set_variation_by_axes(list(axes))
    return f


def inter(size, weight=400):
    return font('inter.woff2', size, min(32, max(14, size)), weight)


def wrap(text, f, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur+' '+w).strip()
        if f.getlength(t) <= width:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out+[cur]


def lines(text, f):
    """as few lines as fit, and those as even as they get"""
    best = wrap(text, f, CW)
    lo, hi = CW*.5, CW
    if len(best) > 1:
        for _ in range(10):
            mid = (lo+hi)/2
            q = wrap(text, f, mid)
            if max(f.getlength(x) for x in q) <= mid and len(q) <= len(best):
                hi, best = mid, q
            else:
                lo = mid
    return best


def draw():
    with open(ROOT/'tables/the_bars.tsv', encoding='utf-8') as h:
        rows = [(r['label'], float(r['dollars']), r['period'].endswith('researcher')) for r in csv.DictReader(h, delimiter='\t')]
    for bh, step, lab in ((74, 34, 54), (56, 24, 50), (44, 16, 48)):      # smaller bars until the card is at most 1.25 times as tall as wide
        im = Image.new('RGB', (W, 9000), PAPER)
        d = ImageDraw.Draw(im)
        y = 78

        def text(t, f, fill, lh):
            nonlocal y
            for x in lines(t, f):
                d.text((M, y), x, font=f, fill=fill)
                y += round(f.size*lh)

        def rule():
            nonlocal y
            d.rectangle([M, y, W-M, y+3], fill=LINE)
            y += 4
        text(TOP, font('newsreader.woff2', 104, 650, 72), INK, 1.08)
        y += 16
        text(BELOW, inter(50), INK2, 1.3)
        y += 24
        rule()
        y += 28
        fv = inter(lab+4, 700)
        room = max(fv.getlength(f'${v:,.0f}') for _, v, _ in rows)+30
        most = max(v for _, v, _ in rows)
        for label, v, on in rows:
            text(label, inter(lab, 600 if on else 500), ACCT if on else INK, 1.25)
            y += 4
            w = max(4, (CW-room)*v/most)
            d.rectangle([M, y, M+w, y+bh], fill=ACC if on else INK2)
            d.text((M+w+22, y+bh/2), f'${v:,.0f}', font=fv, fill=INK, anchor='lm')
            y += bh+step
        rule()
        y += 22
        text(FOOT, inter(48), MUTED, 1.32)
        if y+66 <= 1.25*W:
            break
    return im.crop((0, 0, W, y+66))


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    draw().save(sys.argv[1])
