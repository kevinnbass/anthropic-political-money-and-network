"""Draws CARD.png and two previews: 16 gifts of $12,000 to three senators, who gave to all three, and one joint fund by quarter."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5000, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, GRAY, BAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#1d4e6b', '#b9b4a8', '#f3e6dc'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 36, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return d.textlength(s, font=font(size, w, serif))

    G, N, F, Q = [table(n) for n in ('the_16_gifts', 'how_many_gave_to_all_three', 'the_21_funds', 'van_hollens_joint_fund_by_quarter')]
    P = sum(int(r['people']) for r in table('people_by_number_of_senators'))
    four = next(r for r in N if r['at_least_dollars_to_each'] == '3500')
    need((len(G), sum(int(r['dollars']) for r in G), P, four['people'], four['of_them_list_Anthropic']) == (16, 192000, 4222, '4', '4'), 'the counts')
    t(L, 190, 'Three senators, $12,000 each, four people.', 190, 600, serif=True, width=RR-L)
    t(L, 386, 'All four list Anthropic.', 190, 600, RUST, serif=True, width=RR-L)
    t(L, 486, 'None of the three was on the ballot in 2026. Four people gave each of them $12,000 between August 24 and September 30, 2026.', 58, 450, SEC, width=RR-L)
    d.line((L, 540, RR, 540), fill=INK, width=4)
    # the order sheet: a row for each senator, a column for each person
    x = lambda i: 1190+i*225+(70 if i > 3 else 0)
    d.rounded_rectangle((x(0)-115, 590, x(3)+115, 1720), 30, fill=BAND)
    t((x(0)+x(3))/2, 660, 'gave to all three', 56, 760, RUST, 'm')
    t((x(4)+x(7))/2, 660, 'gave to one', 56, 640, SEC, 'm')
    t(RR, 660, 'from the eight', 50, 560, SEC, 'r')
    say = {'2026-08-24': 'Aug. 24', '2026-09-26': 'Sept. 26', '2026-09-29': 'Sept. 29', '2026-09-30': 'Sept. 30'}
    for k, (n, st) in enumerate((('Chris Van Hollen', 'Maryland, seat up in 2028'), ('Kirsten Gillibrand', 'New York, seat up in 2030'), ('Alex Padilla', 'California, seat up in 2028'))):
        y = 830+k*340
        t(L, y, n, 76, 740, INK, width=900)
        t(L, y+66, st, 48, 500, SEC)
        row = [r for r in G if r['senator'] == n]
        for r in row:
            i = 'ABCDEFGH'.index(r['person'])
            d.ellipse((x(i)-82, y-102, x(i)+82, y+62), fill=RUST)
            t(x(i), y+10, r['person'], 84, 760, '#ffffff', 'm')
            t(x(i), y+122, '$12,000', 48, 720, INK, 'm')
            t(x(i), y+176, say[r['day']], 44, 540, SEC, 'm')
        t(RR, y+16, f"${sum(int(r['dollars']) for r in row):,}", 92, 760, RUST, 'r')
        t(RR, y+80, f"{len(row)} people", 48, 540, SEC, 'r')
        if k < 2:
            d.line((L, y+215, RR, y+215), fill=RULE, width=3)
    y = 1790
    d.line((L, y, RR, y), fill=INK, width=4)
    # everybody else
    t(L, y+88, f'{P:,} people gave to at least one of the three.', 68, 760, INK, width=1740)
    t(L, y+160, 'Four gave $3,500 or more to all three.', 68, 760, RUST, width=1740)
    t(L, y+222, 'Everybody named in the reports of 21 funds, January 2025 to November 23, 2026', 46, 500, SEC, width=1740)
    wide, step = 101, 17
    for i in range(P-4):
        a, b = L+(i % wide)*step, y+268+(i//wide)*step
        d.ellipse((a, b, a+11, b+11), fill=GRAY)
    low = y+268+((P-5)//wide+1)*step
    for i, z in enumerate('ABCD'):
        d.ellipse((L+i*120, low+26, L+i*120+96, low+122), fill=RUST)
        t(L+i*120+48, low+92, z, 54, 760, '#ffffff', 'm')
    t(L+500, low+92, 'all four at Anthropic', 56, 700, RUST)
    # Van Hollen's joint fund by quarter
    q = 2010
    d.line((q-65, y+40, q-65, low+122), fill=RULE, width=3)
    t(q, y+88, 'One of Van Hollen’s joint funds: half of it', 68, 760, INK, width=RR-q)
    t(q, y+160, 'came from seven people at Anthropic.', 68, 760, RUST, width=RR-q)
    t(q, y+222, 'What people gave, by quarter', 46, 500, SEC)
    base, tall = low+40, low+40-(y+420)
    d.line((q, base, RR, base), fill=INK, width=4)
    names = ('early 2025', 'spring', 'summer', 'fall', 'early 2026', 'spring', 'summer', 'to Nov. 23')
    top = max(float(r['from_people_in_all']) for r in Q)
    need(round(sum(float(r['from_people_in_all']) for r in Q)) == 168783, 'the fund')
    for i, r in enumerate(Q):
        c, v, a = q+90+i*(RR-q-185)/7, float(r['from_people_in_all']), int(r['of_it_seven_who_list_Anthropic'])
        h = v/top*tall
        d.rectangle((c-62, base-h, c+62, base), fill=GRAY)
        if a:
            d.rectangle((c-62, base-a/top*tall, c+62, base), fill=RUST)
            t(c-86, base-a/top*tall/2+18, '$84,000', 60, 760, RUST, 'r')
        t(c, base-h-22, f'${v:,.0f}', 46, 700 if a else 560, INK, 'm')
        t(c, base+56, names[i], 38, 540, SEC, 'm')
    y = low+190
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+88, 'What the three say about AI', 68, 760, INK)
    for k, (n, role, when, a) in enumerate((
            ('Van Hollen', 'with 16 senators, Padilla among them. Now crafting an AI safety bill (Nextgov, December 17)', 'September 23, 2026, in a letter to Trump', ('“slow down, and potentially', 'enact a mutual pause in,', 'frontier AI development”')),
            ('Gillibrand', 'chairs the campaign arm of the Senate’s Democrats', 'March 5, 2026, on the Pentagon’s label for Anthropic', ('“a dangerous misuse of a tool', 'meant to address adversary-', 'controlled technology”')),
            ('Padilla', 'senator of California, whose AI law Anthropic endorsed', 'December 11, 2025, on Trump’s order on state AI laws', ('“attacking state leadership', 'and basic safeguards', 'in one fell swoop”')))):
        c = L+k*1160
        t(c, y+178, n, 60, 760, RUST)
        for j, z in enumerate(a):
            t(c, y+262+j*76, z, 66, 560, INK, serif=True, width=1080)
        t(c, y+490, when, 44, 640, SEC, width=1080)
        words, line, j = role.split(), '', 0
        for w in words+['']:
            if not w or d.textlength(line+' '+w, font=font(44, 500)) > 1060:
                t(c, y+546+j*54, line.strip(), 44, 500, SEC)
                line, j = '', j+1
            line += ' '+w
    y += 690
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+84, 'Nothing here says who picked the three, or that anybody did, and nothing here ties a gift to a senator’s words.', 66, 700, INK, width=RR-L)
    t(L, y+156, '$12,000 is an ordinary sum: $7,000 for a campaign and $5,000 for the senator’s own PAC. 39 other gifts to these joint funds have the same size.', 46, 500, SEC, width=RR-L)
    t(L, y+222, 'Sources   Reports of 21 funds to the Federal Election Commission; the senators’ own releases; Nextgov, December 17, 2026; DSCC, December 15, 2026; senate.gov.', 44, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+262)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
