"""Draws CARD.png out of the tables, the photographed passage and the fonts in build.
python3 -IB build/draw_card.py          draws the card again and compares every pixel with CARD.png, the last line is "card: PASS"
python3 -IB build/draw_card.py --write  writes CARD.png"""
import sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent
PAPER, INK, SEC, MUT, HAIR, ACC, ACCT, GREY, SOFT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897d', '#f0e3da'
W, H = 3600, 5400
mx = 110
KICK = 'BANKS FOR SENATE, REPORT FOR APRIL TO JUNE 2026, FIRST VERSION AND NEW VERSION'
HEAD = ("Jim Banks's donor report named Anthropic", '13 times. The new one: zero')
FOOT = ("The new version gives no reason, and we found no word from the campaign. Every change of this kind that we know of is in a report made with one filing program; fourteen other committees with the same program changed none of their Anthropic entries. "
        "The July version is still on the FEC's site, and other reports still have the name. No paper shows whether these seven were asked. The gifts were legal.")
SOURCES = "Sources: FEC reports 1994865 and 2011599, compared line by line; the FEC's file of contributions, December 20, 2026, gifts of $500 and more; the FEC's guide on best efforts."


def table(name):
    lines = [x.split('\t') for x in (O / 'tables' / name).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def numbers():
    v = lambda t: int(t.strip('$').replace(',', ''))
    E = table('the_13_entries.tsv')
    if len(E) != 13 or sum(v(r['dollars']) for r in E) != 45500 or len({r['person'] for r in E}) != 7 or {r['employer_in_september'] for r in E} != {'INFORMATION REQUESTED'} or {r['employer_in_july'] for r in E} != {'ANTHROPIC', 'ANTHROPIC PBC'}:
        raise ValueError('the 13 entries')
    if [v(r['reports']) for r in table('the_control.tsv')] != [7586, 134, 99, 7, 2]:
        raise ValueError('the control')
    if {r['employer']: (r['lines_in_july'], r['lines_in_september']) for r in table('names_before_and_after.tsv')} != {'Anthropic': ('13', '0'), 'METR': ('2', '2'), 'Encode': ('2', '2'), 'Blackstone': ('1', '1'), 'General Mills': ('1', '1'), 'Lewis and Wilkins': ('2', '0')}:
        raise ValueError('the names')
    return E


def draw():
    from PIL import Image, ImageDraw, ImageFont
    numbers()
    im = Image.new('RGB', (W, H), PAPER)
    D = ImageDraw.Draw(im)
    cache = {}

    def font(name, size, weight):
        if (name, size, weight) not in cache:
            f = ImageFont.truetype(str(O / 'build' / 'fonts' / name), size)
            v = []
            for q in f.get_variation_axes():
                n = q['name'].decode() if isinstance(q['name'], bytes) else q['name']
                v.append(weight if 'eight' in n else min(max(size, q['minimum']), q['maximum']))
            f.set_variation_by_axes(v)
            cache[name, size, weight] = f
        return cache[name, size, weight]

    serif = lambda s, w=640: font('newsreader.woff2', s, w)
    sans = lambda s, w: font('inter.woff2', s, w)

    def wrap(t, f, width):
        out, cur = [], ''
        for z in t.split():
            k = (cur + ' ' + z).strip()
            if D.textlength(k, font=f) > width:
                out.append(cur)
                cur = z
            else:
                cur = k
        return out + [cur]

    def para(x, y, t, f, width, fill, lh):
        for line in wrap(t, f, width):
            D.text((x, y), line, font=f, fill=fill)
            y += lh
        return y

    def title(y, t, x=mx, x2=W - mx):
        D.line((x, y, x2, y), fill=INK, width=5)
        D.text((x, y + 26), t, font=sans(62, 700), fill=INK)

    def mid(x, y, t, f, fill):
        D.text((x - D.textlength(t, font=f) / 2, y), t, font=f, fill=fill)

    D.text((mx, 80), KICK, font=sans(56, 600), fill=MUT)
    D.line((mx, 172, W - mx, 172), fill=HAIR, width=4)
    s = 226
    while max(D.textlength(t, font=serif(s)) for t in HEAD) > W - 2 * mx:
        s -= 2
    D.text((mx, 212), HEAD[0], font=serif(s), fill=INK)
    y = 212 + round(s * 1.14)
    D.text((mx, y), HEAD[1], font=serif(s), fill=ACCT)
    y += round(s * 1.14) + 74

    full = W - 2 * mx

    NAVY, GREY2 = '#1f3b57', '#b9b3a4'

    def photo(y, name, k=1.0):
        with Image.open(O / 'build' / 'crops' / name) as f:
            p = f.convert('RGB')
        w = (full - 50) * k
        p = p.resize((round(w), round(w * p.size[1] / p.size[0])), Image.LANCZOS)
        D.rectangle((mx, y, W - mx, y + p.size[1] + 48), fill='#ffffff', outline=HAIR, width=4)
        im.paste(p, (mx + 25, y + 24))
        return y + p.size[1] + 48

    # panel 1: the same entry in both versions
    title(y, "1  The same two entries, photographed from the FEC's pages")
    y += 146
    gap = 70
    cw = (full - gap) // 2
    low = y
    for k, (n, lab) in enumerate((('1994865', 'July 15, 2026'), ('2011599', 'September 11, 2026'))):
        x = mx + k * (cw + gap)
        D.text((x, y), lab, font=serif(92), fill=(INK, ACCT)[k])
        yy = y + 132
        parts = []
        for f in (f'head_{n}.png', f'a_{n}.png', f'b3_{n}.png'):
            with Image.open(O / 'build' / 'crops' / f) as p:
                p = p.convert('RGB')
                parts.append(p.resize((cw - 40, round((cw - 40) * p.size[1] / p.size[0])), Image.LANCZOS))
        hh = sum(p.size[1] for p in parts) + 40 + 34 * 2
        D.rectangle((x, yy, x + cw, yy + hh), fill='#ffffff', outline=HAIR, width=4)
        q = yy + 20
        for p in parts:
            im.paste(p, (x + 20, q))
            q += p.size[1] + 34
        low = yy + hh
    y = low + 54

    # panel 2: all 13
    title(y, '2  All 13 entries: seven people, $45,500, the same days, dollars and jobs')
    y += 142
    bw = (full - 720) / 13
    for lab, word, hot in (('July', 'ANTHROPIC', True), ('September', 'INFORMATION REQUESTED', False)):
        D.text((mx, y + 4), lab, font=serif(82), fill=ACCT if hot else INK)
        D.text((mx, y + 104), word, font=sans(42, 700), fill=ACCT if hot else MUT)
        for i in range(13):
            box = (mx + 720 + i * bw, y, mx + 720 + (i + 1) * bw - 18, y + 156)
            D.rectangle(box, fill=ACC if hot else PAPER, outline=ACC if hot else GREY, width=6)
            mid((box[0] + box[2]) / 2, y + 34, 'A' if hot else '?', serif(88), '#ffffff' if hot else GREY)
        y += 196
    y = para(mx, y + 6, 'Still named in September: METR, Encode, Blackstone, General Mills. Gone as well: one small law firm with one donor.', sans(54, 500), full, INK, 70) + 44

    # panel 3: how rare
    title(y, '3  How often does that happen?')
    y += 140
    D.text((mx, y - 12), '134', font=serif(190), fill=INK)
    D.text((mx, y + 212), 'corrected reports', font=sans(48, 600), fill=SEC)
    D.text((mx, y + 270), 'list somebody from', font=sans(48, 600), fill=SEC)
    D.text((mx, y + 328), 'Anthropic, out of 7,586', font=sans(48, 600), fill=SEC)
    x0, cols = mx + 720, 34
    s = (full - 720) / cols
    for i in range(134):
        cx, cy = x0 + (i % cols) * s, y + 10 + (i // cols) * s
        D.rectangle((cx, cy, cx + s - 14, cy + s - 14), fill=ACC if i < 2 else '#cfcabc')
    yy = y + 10 + 4 * s + 18
    y = round(max(para(x0, yy, "On two of them there are several such people and the company's name is gone for all. Both are Banks's: the campaign and a joint fund.", sans(54, 600), full - 720, ACCT, 70), y + 400)) + 40

    # panel 4: the FEC's rule
    title(y, "4  What the FEC writes about a donor who doesn't answer")
    y = photo(y + 124, 'rule.png', 1.0) + 40
    y += 14
    D.line((mx, y, W - mx, y), fill=INK, width=5)
    y = para(mx, y + 28, FOOT, sans(46, 400), W - 2 * mx, MUT, 59) + 6
    y = para(mx, y, SOURCES, sans(46, 600), W - 2 * mx, SEC, 59)
    print('the last line ends at', round(y), 'of', H)
    if y + 50 > H:
        raise ValueError(f'the card is too long: {y}')
    return im.crop((0, 0, W, round(y) + 50))


def difference(im):
    """how many pixels of CARD.png are not as drawn"""
    from PIL import Image, ImageChops
    with Image.open(O / 'CARD.png') as f:
        old = f.convert('RGB')
    if old.size != im.size:
        return im.size[0] * im.size[1]
    d = ImageChops.difference(old, im)
    if not d.getbbox():
        return 0
    r, g, b = d.split()
    return im.size[0] * im.size[1] - ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]


if __name__ == '__main__':
    card = draw()
    if '--write' in sys.argv:
        card.save(O / 'CARD.png')
        print('card written')
    else:
        n = difference(card)
        print(n, 'pixels differ')
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(1 if n else 0)
