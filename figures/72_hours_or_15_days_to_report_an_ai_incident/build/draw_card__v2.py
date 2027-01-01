#!/usr/bin/env python3
"""Draws the second card of this folder, CARD__v2.png, from tables/six_deadlines.tsv.

    python3 -IB build/draw_card__v2.py OUT.png

One bar is one law, bill or draft, its length is the days a company has. The last line says whether the pixels are those of CARD__v2.png.
It needs pillow 12.1.1 (build/requirements.txt), no network and no other folder."""
import csv
import functools
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TOP = 'New York’s law: 72 hours. Anthropic’s draft bill: 15 days.'
BELOW = 'How long an AI company has to report a serious AI incident to the government'
FOOT = ('If lives are at risk, it’s 24 hours in all six. The clocks start at different moments: in Anthropic’s draft, after the company’s own inquiry. '
        'Sources: New York S. 8828; Illinois Public Act 104-0538; the House draft of June 2, 2026, page 36, and the House bill; California SB 53; '
        'Anthropic’s draft, last edited 9/29/26, page 11.')
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
W, M, CW = 2000, 90, 1820            # width of the card, its margin, width of the text
BAR, STEP, LABEL = 74, 34, 54        # height of a bar, the room under it, size of its label


@functools.lru_cache(64)
def font(name, size, *axes):
    f = ImageFont.truetype(str(ROOT / 'build/fonts' / name), size)
    f.set_variation_by_axes(list(axes))
    return f


def inter(size, weight=400): return font('inter.woff2', size, min(32, max(14, size)), weight)
def serif(size, weight=650): return font('newsreader.woff2', size, weight, 72)


def wrap(text, f, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= width: cur = t
        else: out.append(cur); cur = w
    return out + [cur]


def lines(text, f, width):
    """as few lines as fit, and those as even as they get"""
    best = wrap(text, f, width); lo, hi = width * .5, width
    if len(best) > 1:
        for _ in range(10):
            mid = (lo + hi) / 2; q = wrap(text, f, mid)
            if len(q) <= len(best) and max(f.getlength(l) for l in q) <= mid: hi = mid; best = q
            else: lo = mid
    return best


class Card:
    def __init__(s): s.im = Image.new('RGB', (W, 9000), PAPER); s.d = ImageDraw.Draw(s.im); s.y = 78
    def text(s, t, f, fill, lh):
        for l in lines(t, f, CW): s.d.text((M, s.y), l, font=f, fill=fill); s.y += round(f.size * lh)
    def rule(s): s.d.rectangle([M, s.y, W - M, s.y + 3], fill=LINE); s.y += 4


def draw():
    rows = list(csv.DictReader(open(ROOT / 'tables/six_deadlines.tsv', encoding='utf-8', newline=''), delimiter='\t'))
    c = Card(); c.text(TOP, serif(104), INK, 1.08); c.y += 16; c.text(BELOW, inter(50), INK2, 1.3); c.y += 24; c.rule(); c.y += 28
    value = inter(LABEL + 4, 700); room = max(value.getlength(r['shown_on_the_card']) for r in rows) + 30; most = max(float(r['days']) for r in rows)
    for r in rows:
        ours = r['source_id'] == 'S5'                          # Anthropic's draft is the bar in colour
        c.text(r['label_on_the_card'], inter(LABEL, 600 if ours else 500), ACCT if ours else INK, 1.25); c.y += 4
        w = (CW - room) * float(r['days']) / most
        c.d.rectangle([M, c.y, M + w, c.y + BAR], fill=ACC if ours else INK2)
        c.d.text((M + w + 22, c.y + BAR / 2), r['shown_on_the_card'], font=value, fill=INK, anchor='lm'); c.y += BAR + STEP
    c.rule(); c.y += 22; c.text(FOOT, inter(48), MUTED, 1.32)
    return c.im.crop((0, 0, W, c.y + 66))


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'): sys.exit(__doc__)
    out = Path(sys.argv[1]).resolve()
    if out.is_relative_to(ROOT): sys.exit('name a file outside this folder')
    card = draw(); card.save(out); there = Image.open(ROOT / 'CARD__v2.png').convert('RGB')
    same = card.size == there.size and ImageChops.difference(card, there).getbbox() is None
    print('card v2: PASS, the same pixels' if same else 'card v2: DIFFERENT'); sys.exit(0 if same else 1)
