"""Draws CARD.png and three previews: three candidates by day, one lettered dot a gift; below the employer test, October 2025 and the official count."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GRAY, BAND, STRIP, YELLOW = '#faf9f5', '#141413', '#4a4843', '#6b675f', '#d9d3c6', '#9a3e20', '#8d887c', '#f3e6dc', '#efeadf', '#f6dc86'
DAYS = ('2026-04-28', '2026-04-29', '2026-04-30', '2026-05-01', '2026-05-02', '2026-05-03')
NAMES = ('David Siffert', 'Amish Shah', 'Will Dreher')


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def total(rows):
    return sum(int(r['dollars']) for r in rows)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def wide(s, size, w=550, serif=False):
        return d.textlength(s, font=font(size, w, serif))

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        while width and wide(s, size, w, serif) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        need(x >= 0 and (a != 'l' or x+wide(s, size, w, serif) <= RR+4), 'runs out: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return wide(s, size, w, serif)

    def dash(x, y1, y2, c=INK, w=6):
        y = y1
        while y < y2:
            d.line((x, y, x, min(y+22, y2)), fill=c, width=w)
            y += 38

    def dot(cx, cy, r, who, seven):
        d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=RUST if seven else GRAY)
        t(cx, cy+2, who, int(r*1.25), 760, '#ffffff', 'm', an='m')

    G = table('the_36_gifts')
    X = {(r['candidate'], r['race']): r for r in table('the_three_candidates')}
    is7 = lambda r: r['lists_Anthropic'] == 'yes'
    need(len(G) == 36 and len({(r['person'], r['candidate']) for r in G}) == 36, '36 gifts')
    need({r['person'] for r in G if is7(r)} == set('ABCDEFG') and {r['person'] for r in G} == set('ABCDEFGHIJKL'), 'seven and five')
    s7, s12 = total(r for r in G if is7(r)), total(G)
    need((s7, s12) == (61100, 100600), 'the two sums')
    need((min(r['day'] for r in G if is7(r)), max(r['day'] for r in G if is7(r))) == (DAYS[1], DAYS[5]), 'five days')

    t(L, 186, 'Seven people at Anthropic.', 190, 600, serif=True)
    t(L, 382, 'Three candidates, three states. The same five days.', 190, 600, RUST, serif=True, width=RR-L)
    t(L, 482, 'One dot is one gift, one letter one person. Shaded: the five days in which the seven gave, April 29 to May 3, 2026.', 64, 450, SEC, width=RR-L)
    d.line((L, 526, RR, 526), fill=INK, width=4)

    # the time line
    r0, pitch, x0, pad = 50, 112, 1330, 34
    cols = {k: max(max(sum(1 for r in G if r['candidate'] == n and r['day'] == k and is7(r) == b) for n in NAMES) for b in (True, False)) for k in DAYS}
    gap = (RR-x0-pitch*sum(cols.values())-2*pad*len(DAYS))/len(DAYS)
    need(gap >= 0, f'no room {gap}')
    left, x = {}, x0
    for k in DAYS:
        left[k] = x
        x += cols[k]*pitch+2*pad+gap
    right = {k: (left[DAYS[i+1]] if i < 5 else RR) for i, k in enumerate(DAYS)}
    top, rowh = 970, 366
    end = top+3*rowh
    d.rectangle((left[DAYS[1]], 816, RR, end), fill=BAND)
    # what happened
    xa = left[DAYS[0]]
    dash(xa, 560, end)
    d.ellipse((L, 592, L+84, 676), fill=RUST)
    t(L+112, 658, 'Rust: lists Anthropic', 74, 720, RUST)
    d.ellipse((L, 712, L+84, 796), fill=GRAY)
    t(L+112, 778, 'Gray: doesn’t', 74, 720, SEC)
    t(xa+26, 616, 'April 28', 66, 760)
    t(xa+26+wide('April 28 ', 66, 760)+10, 616, 'A researcher who writes about AI safety gives Dreher the maximum.', 58, 500, SEC, width=RR-xa-330)
    t(xa+26, 692, 'That nod “uncorked about 50 donations within a week from folks working at Anthropic,', 58, 500, SEC, width=RR-xa-30)
    t(xa+26, 768, 'OpenAI and firms in the AI food chain”, wrote Post Alley of Seattle. L is the researcher.', 58, 500, SEC, width=RR-xa-30)
    for k in DAYS:
        cx = left[k]+pad+cols[k]*pitch/2
        name = ('April ' if k[6] == '4' else 'May ')+str(int(k[8:]))
        if cols[k] == 1:
            t(cx, 882, name.split()[0], 46, 600, SEC if k == DAYS[0] else RUST, 'm')
            t(cx, 946, name.split()[1], 66, 760, SEC if k == DAYS[0] else RUST, 'm')
        else:
            t(cx, 946, name, 66, 760, RUST, 'm')
    what = {'David Siffert': ('New York, State Assembly', 'Won the primary by 15 votes,', '4,388 to 4,373, then the seat'),
            'Amish Shah': ('Arizona, U.S. House', 'Won the seat in November,', '52 to 45 percent'),
            'Will Dreher': ('Washington, State House', 'Lost in November,', '37 to 63 percent')}
    p, q, s, w = X['David Siffert', 'primary'], X['Amish Shah', 'general election'], X['Will Dreher', 'general election'], X['David Siffert', 'general election']
    need((int(p['votes']), int(p['next'])) == (4388, 4373) and w['result'].startswith('won'), 'Siffert')
    need([round(float(z)) for z in (q['percent'], q['percent_next'], s['percent'], s['percent_next'])] == [52, 45, 37, 63], 'Shah and Dreher')
    for i, n in enumerate(NAMES):
        y = top+i*rowh
        d.line((L, y, RR, y), fill=RULE if i else INK, width=4)
        t(L, y+100, n, 100, 740)
        for m, (z, ww, c) in enumerate(zip(what[n], (520, 640, 640), (SEC, RUST, RUST))):
            t(L, y+182+m*70, z, 58, ww, c, width=xa-L-50)
        for k in DAYS:
            for b in (True, False):
                g = sorted(r['person'] for r in G if r['candidate'] == n and r['day'] == k and is7(r) == b)
                for m, who in enumerate(g):
                    dot(left[k]+pad+(m+.5)*pitch, y+(124 if b else 248), r0, who, b)
    d.line((L, end, RR, end), fill=INK, width=4)
    # the legend, with the sums once
    y = end+72
    dot(L+42, y, 42, 'A', True)
    t(L+104, y+20, 'to', 56, 640, RUST)
    dot(L+212, y, 42, 'G', True)
    t(L+280, y+20, 'list Anthropic as their employer:', 56, 640, RUST)
    t(L+280+wide('list Anthropic as their employer: ', 56, 640), y+22, f'${s7:,}', 62, 780, RUST)
    xb = 1800
    dot(xb+42, y, 42, 'H', False)
    t(xb+104, y+20, 'to', 56, 640, SEC)
    dot(xb+212, y, 42, 'L', False)
    t(xb+280, y+20, 'don’t. All twelve together:', 56, 640, SEC)
    t(xb+280+wide('don’t. All twelve together: ', 56, 640), y+22, f'${s12:,}', 62, 780, INK)
    odd = [r for r in G if int(r['dollars']) != {'David Siffert': 3000, 'Amish Shah': 3500, 'Will Dreher': 2400}[r['candidate']]]
    need(sorted((r['person'], r['candidate'], r['dollars']) for r in odd) == [('F', 'Will Dreher', '1200'), ('L', 'Amish Shah', '1000'), ('L', 'David Siffert', '500')], 'smaller gifts')
    t(L, y+116, '$3,000 each to Siffert, $3,500 to Shah, $2,400 to Dreher. Three were smaller: L gave Siffert $500 and Shah $1,000, F gave Dreher $1,200.', 52, 500, SEC, width=RR-L)
    y += 162
    d.line((L, y, RR, y), fill=INK, width=4)

    # the employer test
    y0, mid = y, 1850
    T = {r['employer_name']: r for r in table('the_employer_test')}
    n = int(T['all names tested']['names'])
    need(n == sum(int(r['names']) for k, r in T.items() if k != 'all names tested') == 154888, 'the names add up')
    O = {r['what_the_person_lists']: r for r in table('the_words_left_out')}
    most = int(O['not employed']['most_people_same_three_five_days'])
    t(L, y0+96, f'{n:,} named employers. It came up once.', 78, 760, width=mid-L-70)
    t(L, y0+174, 'The most people from one employer who gave to the same', 58, 500, SEC, width=mid-L-70)
    t(L, y0+244, 'three candidates in three states within five days:', 58, 500, SEC, width=mid-L-70)
    yy = y0+344
    for name, key, c in (('Anthropic', 'Anthropic', RUST), ('five, Google among them', 'five companies and schools, among them Google and Andreessen Horowitz', GRAY), (f'the other {int(T["every other name"]["names"]):,}', 'every other name', GRAY)):
        v = T[key]['biggest_group']
        k = int(v.split()[0])
        t(L, yy+20, name, 60, 660, RUST if c == RUST else INK, width=730)
        for m in range(k):
            cx = L+800+m*88
            d.ellipse((cx-36, yy-36, cx+36, yy+36), fill=c)
        need(L+800+k*88-20+wide(v+(' each' if 'five' in key else ''), 64, 760) < mid-60, 'over the line')
        t(L+800+k*88-20, yy+22, v if v == '2 or fewer' else v+(' each' if 'five' in key else ''), 64, 760, RUST if c == RUST else SEC)
        yy += 104
    t(L, yy+30, f'People who list no job do it often: {most} in five days.', 66, 740, width=mid-L-70)
    t(L, yy+108, 'They aren’t in the count above, nor are people who are', 58, 500, SEC, width=mid-L-70)
    t(L, yy+176, 'retired or work for themselves.', 58, 500, SEC, width=mid-L-70)
    yy += 240
    d.line((mid-35, y0+44, mid-35, yy-8), fill=RULE, width=4)

    # October 2025
    B = [r for r in table('bores_the_twelve') if r['what'].startswith('gift')]
    O10 = [r for r in B if r['day'] == '2025-10-20']
    need(len(O10) == 10 and {r['dollars'] for r in B} == {'7000'} and len(B) == 12, 'October 20')
    n7 = int(table('other_counts')[0]['number'])
    x = mid+35
    t(x, y0+96, 'Half a year before: ten of them, one day.', 78, 760, width=RR-x)
    t(x, y0+174, 'October 20, 2025: Alex Bores runs for Congress in New York.', 58, 500, SEC, width=RR-x)
    t(x, y0+244, '$7,000 from each of these ten on that one day:', 58, 500, SEC, width=RR-x)
    for m, r in enumerate(sorted(O10, key=lambda r: r['person'])):
        dot(x+54+m*128, y0+344, 54, r['person'], is7(r))
    for m, (z, ww, c) in enumerate(((f'L asked readers for $7,000 that day, and {n7} people gave it.', 640, INK), ('C and D followed in March and April. Bores lost in June 2026.', 500, SEC))):
        t(x, y0+474+m*72, z, 58, ww, c, width=RR-x)
    for m, (z, ww, c) in enumerate((('Politico names two people who organize gifts', 740, INK), ('from donors worried about AI: L and one more, who gave', 500, SEC), ('to all three here before the seven did, too. The article', 500, SEC), ('doesn’t mention the three candidates.', 500, SEC))):
        t(x, y0+660+(0 if not m else 6)+m*68, z, 66 if not m else 58, ww, c, width=RR-x)
    y = max(yy+30, y0+666+3*68+44)
    d.line((L, y, RR, y), fill=INK, width=4)

    # the paper
    y1 = y
    cw = 1650
    t(L, y1+92, 'Fifteen votes', 78, 760)
    t(L+wide('Fifteen votes ', 78, 760), y1+92, 'the official count of July 21, 2026', 54, 500, SEC)
    with Image.open(ROOT/'build/crops/the_count_of_july_21.png') as src:
        crop = src.convert('RGB')
    crop0 = crop.width
    h = round(crop.height*cw/crop.width)
    crop = crop.resize((cw, h), Image.Resampling.LANCZOS)
    px = crop.load()
    f = 209.7*cw/crop0
    for a in (0, 4):     # yellow over the two columns, the black stays
        for xx in range(int(4*cw/crop0+a*f)+5, int(4*cw/crop0+(a+1)*f)-3):
            for zz in range(8, h-8):
                px[xx, zz] = tuple(int(u*v/255) for u, v in zip(px[xx, zz], (246, 220, 134)))
    im.paste(crop, (L, y1+126))
    d.rectangle((L, y1+126, L+cw, y1+126+h), outline=GRAY, width=3)
    U = {r['what']: float(r['dollars']) for r in table('siffert_until_primary_day')}
    pct = round(100*U['of it from the seven who list Anthropic']/U['people, all gifts entered by name until June 23, 2026'])
    t(L, y1+126+h+78, f'The seven gave {pct} percent of what people gave Siffert', 62, 640, width=cw)
    t(L, y1+126+h+152, 'by primary day. No paper says that it decided the race.', 62, 640, width=cw)
    x = mid+35
    t(x, y1+92, 'Siffert and the AI law', 78, 760)
    t(x+wide('Siffert and the AI law ', 78, 760), y1+92, 'The Village View, Aug. 1, 2026', 50, 500, SEC, width=RR-x-wide('Siffert and the AI law ', 78, 760))
    q = next(r['exact_words'] for r in table('the_words') if r['paper'] == 'The Village View')
    parts = (('“In 2025, Siffert ', 'helped pass the Responsible AI', ''), ('', 'Safety and Education Act,', ' establishing'), ('transparency and safety regulations for', '', ''), ('the state’s leading AI developers.”', '', ''))
    need(' '.join(''.join(p) for p in parts).strip('“”') == q, 'the words')
    for m, (a, hot, z) in enumerate(parts):
        zz, u = y1+196+m*90, x
        for w0, mark in ((a, 0), (hot, 1), (z, 0)):
            if mark and w0:
                d.rectangle((u-8, zz-62, u+wide(w0, 76, 480, True)+8, zz+22), fill=YELLOW)
            t(u, zz, w0, 76, 480, serif=True)
            u += wide(w0, 76, 480, True)
    y = max(y1+126+h+152, y1+196+3*90)+56
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+82, 'It’s the givers’ own money: legal, capped and public. For Siffert and Shah we didn’t find who started it.', 64, 560, INK, width=RR-L)
    t(L, y+160, 'The test: gifts of $500 and more in 2026, federal file and 17 states. We ran it because we had seen these seven.', 64, 560, INK, width=RR-L)
    t(L, y+240, 'Sources   Registers of New York, Washington State and the FEC; New York City and King County, results; Wikipedia (Arizona); Post Alley;', 46, 450, MUTE, width=RR-L)
    t(L, y+298, 'Politico; LessWrong; The Village View. The yellow is ours.', 46, 450, MUTE, width=RR-L)
    return im.crop((0, 0, W, int(y+344)))


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (390, 430, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
