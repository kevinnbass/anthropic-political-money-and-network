"""python3 -IB build/draw_grid.py OUT.png : draws the grid, four people by six Republicans, out of the tables of this page."""
import csv
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
PAPER, INK, SECOND, MUTED, PALE, RUST = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20'
S = 2      # everything is drawn twice as large and made smaller at the end: smooth edges
W, H, L = 3200, 4000, 144
R = W-L
FOUR = 'ABCW'
SPAN = ('2026-04-10', '2026-06-01')
MONTH = {4: 'April', 5: 'May', 6: 'June'}
# what the map says of each, set on two lines behind the state
WORDS = {'chairs House Energy and Commerce': ('Chairs House', 'Energy and Commerce'), 'filed an AI bill in July': ('Filed an', 'AI bill in July'), 'chairs House Foreign Affairs': ('Chairs House', 'Foreign Affairs'),
         'signed on to a chip bill': ('Signed on', 'to a chip bill'), 'chairs Senate Environment': ('Chairs', 'Senate Environment'), 'Senate, South Dakota': ('', 'Senator')}


def rows(n):
    return list(csv.DictReader((ROOT/n).read_text(encoding='utf-8').rstrip('\n').split('\n'), delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def usd(x):
    return f'${x:,.2f}'.replace('.00', '')


def date(s):
    return f'{MONTH[int(s[5:7])]} {int(s[8:])}'


def numbers():
    """everything the picture prints that comes out of a table"""
    who = rows('map/tables/who_got_it.tsv')
    state = {r['lawmaker']: r['from'] for r in rows('tables/the_gavels.tsv')}
    state['Mike Rounds'] = next(r['who'] for r in who if r['receiver'] == 'Mike Rounds').split(', ')[1]
    field = {}
    for g in rows('map/tables/every_gift_on_the_map.tsv'):
        if g['person'] in FOUR and SPAN[0] <= g['day'] <= SPAN[1]:
            field.setdefault((g['receiver'], g['person']), []).append((g['day'], float(g['dollars'])))
    need(len(who) == 6 and set(field) == {(r['receiver'], p) for r in who for p in FOUR} and all(len(v) == 1 for v in field.values()), 'four people by six Republicans, one gift in every field')
    firm = {p['person']: p['employer_on_the_latest_gifts'] for p in rows('map/tables/the_people.tsv')}
    k = rows('tables/how_many_of_the_six_a_person_gave_to.tsv')
    first = 'how_many_of_the_six_April_10_to_June_1_2026'
    count = {r[first]: int(r['people_gross_gifts']) for r in k}
    need(sum(count[str(i)] for i in range(1, 7)) == count['at least one'] and count['6'] == len(FOUR), 'how many people gave to how many of the six')
    return {'who': [(r['receiver'], state[r['receiver']], WORDS[r['who']]) for r in who], 'field': {k: v[0] for k, v in field.items()}, 'firm': {p: firm[p] for p in FOUR}, 'count': count}


def font(kind, size, weight):
    f = ImageFont.truetype(str(ROOT/f'build/fonts/{kind}.woff2'), round(size*S))
    f.set_variation_by_axes([weight, 72] if kind == 'newsreader' else [min(32, max(14, size/4)), weight])
    return f


def serif(size, weight=650):
    return font('newsreader', size, weight)


def sans(size, weight=450):
    return font('inter', size, weight)


def draw():
    N = numbers()
    im = Image.new('RGB', (W*S, H*S), PAPER)
    d = ImageDraw.Draw(im)

    def text(x, y, s, f, fill=INK, anchor='ls', left=L, right=R):      # y is the line the letters stand on
        b = d.textbbox((x*S, y*S), s, font=f, anchor=anchor)
        need(b[0] >= (left-12)*S and b[2] <= (right+12)*S and b[3] <= H*S, f'too wide: {s} {b[0]/S:.0f} {b[2]/S:.0f}')
        d.text((x*S, y*S), s, font=f, fill=fill, anchor=anchor)

    def rule(y, c=PALE, h=4):
        d.rectangle((L*S, round(y*S), R*S-1, round((y+h)*S)-1), fill=c)

    a, b = 'Only four people gave to all six Republicans.', 'Three list Anthropic.'
    z = 236
    while serif(z).getlength(a) > (R-L)*S:
        z -= 2
    y = 60+z*.86
    text(L, y, a, serif(z))
    y += z*1.04
    text(L, y, b, serif(z), RUST)
    y += z*.36+92
    text(L, y, f"{N['count']['at least one']:,} people gave to at least one of these six, {date(SPAN[0])} to {date(SPAN[1])}, 2026.", sans(88), SECOND)
    # the grid
    X0, step = 1090, (R-1090)/4
    mid = [X0+step*(i+.5) for i in range(4)]
    top = y+64
    text(L, top+118, 'One column, one person,', sans(84), SECOND)
    text(L, top+222, 'with the employer listed', sans(84), SECOND)
    for p, x in zip(FOUR, mid):
        c = RUST if N['firm'][p] == 'Anthropic' else INK
        r = 58
        d.ellipse(((x-r)*S, (top+72-r)*S, (x+r)*S, (top+72+r)*S), fill=c)
        d.text((x*S, (top+73)*S), p, font=sans(76, 700), fill=PAPER, anchor='mm')
        text(x, top+222, N['firm'][p], sans(84, 650), c, 'ms')
    y = top+262
    rule(y, INK, 5)
    hi = 398
    for name, state, what in N['who']:
        f = serif(88, 700)
        text(L, y+140, name, f, right=X0+20)
        text(L, y+240, state+('. '+what[0] if what[0] else ''), sans(82), SECOND, right=X0)
        text(L, y+336, what[1], sans(82), SECOND, right=X0)
        for p, x in zip(FOUR, mid):
            day, m = N['field'][name, p]
            c = RUST if N['firm'][p] == 'Anthropic' else INK
            z = 140
            while serif(z, 680).getlength(usd(m)) > (step-24)*S:
                z -= 2
            text(x, y+206, usd(m), serif(z, 680), c, 'ms')
            text(x, y+318, date(day), sans(82), SECOND, 'ms')
        y += hi
        rule(y)
    # everybody else
    n = N['count']
    text(L, y+124, f"How many of the six did each of the {n['at least one']:,} give to?", sans(84, 650))
    six = [('to one', '1'), ('to two', '2'), ('to three', '3'), ('to four', '4'), ('to five', '5'), ('to all six', '6')]
    for i, (w, k) in enumerate(six):
        x = L+(R-L)/6*i
        c = RUST if k == '6' else MUTED
        text(x, y+278, f'{n[k]:,}', serif(138), c)
        text(x, y+378, w, sans(84, 650 if k == '6' else 450), c if k == '6' else SECOND)
    rule(H-318)
    text(L, H-200, "Their own money, not the employers'. We found no record of who chose.", sans(82, 650))
    text(L, H-84, 'We picked these six after seeing the gifts. Source: FEC reports.', sans(82), MUTED)
    return im.resize((W, H), Image.LANCZOS)


if __name__ == '__main__':
    draw().save(sys.argv[1])
