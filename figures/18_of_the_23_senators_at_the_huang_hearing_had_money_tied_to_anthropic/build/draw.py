#!/usr/bin/env python3
"""Draws CARD.png out of tables/the_23_senators.tsv. Needs Pillow."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from count import ROOT, KIND, numbers, usd
from decimal import Decimal as D
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
COL = {'employees': '#c96442', 'PAC': '#141413', 'lobbyists': '#275a82'}; W, L, R = 3000, 120, 2880
S, _, n = numbers(); im = Image.new('RGB', (W, 3750), PAPER); d = ImageDraw.Draw(im)
def font(s, w, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s); f.set_variation_by_axes([w, 60] if serif else [28, w]); return f
def t(x, y, s, size, c=INK, w=400, a='ls', serif=False):
    f = font(size, w, serif); d.text((x, y), s, font=f, fill=c, anchor=a); b = d.textbbox((x, y), s, font=f, anchor=a); assert b[0] >= 40 and b[2] <= W-60, ('runs out', s, b); return b
T = [f"{n['all'][1]} of 23 senators at Huang’s hearing", f"took {usd(n['all'][0])} tied to Anthropic"]
z = 250
while max(d.textlength(x, font=font(z, 650, True)) for x in T) > R-L: z -= 2
t(L, 245, T[0], z, serif=True, w=650); t(L, 245+int(z*1.07), T[1], z, '#9a3e20', 650, serif=True)
y = 245+int(z*1.07)+150; x = L
for k, name in zip(KIND, ('Its employees', 'Its PAC', 'Its lobbyists')):
    d.rectangle([x, y-62, x+62, y], fill=COL[k]); b = t(x+86, y, name, 88, w=700); t(x+86, y+100, usd(n[k][0]), 88, INK2, 600); t(x+86, y+192, f'to {n[k][1]} senators', 76, INK2); x += 960
y0 = y+262; h = 99; X = 980; top = D(S[0]['all three']); NAME = {x: x for x in ('Tim Scott',)} | {'Chris Van Hollen': 'Van Hollen', 'Catherine Cortez Masto': 'Cortez Masto', 'Lisa Blunt Rochester': 'Blunt Rochester'}; K = 1440/float(top)
d.rectangle([L, y0-24, R, y0-21], fill=LINE)
for i, r in enumerate(S):
    yy = y0+i*h; v = D(r['all three']); c = INK if v else MUTE; star = '*' if r['senator'] == 'Tim Scott' else ''
    b = t(L, yy+76, NAME.get(r['senator'], r['senator'].split()[-1])+star, 78, c, 650 if v else 450); t(X-40, yy+76, f"{r['party']}-{r['state']}", 64, MUTE, 450, 'rs'); xx = X
    for k in KIND:
        w = float(D(r[k]))*K
        if w: d.rectangle([xx, yy+14, xx+w, yy+h-14], fill=COL[k]); xx += w
    t(xx+(28 if v else 0), yy+76, usd(v), 78, c, 700 if v else 450)
y = y0+23*h+22; d.rectangle([L, y, R, y+3], fill=LINE)
for s, c, w in (('* $75,000 went to a fund Tim Scott shares with his party. By its last report,', INK2, 500), ('no part of it was listed as passed on to him.', INK2, 500), ('A gift to a joint fund counts only with the part that was passed on,', INK2, 500), ('or whole when the fund belongs to this one senator alone.', INK2, 500), ('The 23 who spoke on December 3, 2026. Gifts since 2023, less refunds.', MUTE, 400), ('Sources: FEC reports to November 23, 2026, and LD-203 reports to June 30, 2026.', MUTE, 400)): y += 88; t(L, y+4, s, 70, c, w)
im = im.crop((0, 0, W, y+56)); assert im.size[1] <= 1.25*W, im.size
im.save(ROOT/'CARD.png', optimize=True); print('CARD.png', im.size, 'title size', z)
