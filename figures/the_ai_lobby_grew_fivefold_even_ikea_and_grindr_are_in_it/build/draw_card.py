"""Draws CARD.png and two previews: every quarter of the AI lobby since 2021, the AI safety groups in it, ten names nobody expects, and AI against other subjects."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, PALE, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b4a6f', '#d8d2c4', '#f6df8e'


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


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-3, y-size*.86, x2+3, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    C, G, T, U, B = [table(n) for n in ('clients_by_quarter', 'safety_groups_by_quarter', 'ten_nobody_expects', 'ai_against_other_subjects', 'who_was_lobbying_before')]
    all_, few = list(C[0])[1:3]
    n = [int(r[all_]) for r in C]
    S = [r for r in G if r['class'] == 'AI safety is its main subject']
    quarters = [r['quarter'] for r in C]
    k = [sum(r[q] == 'yes' for r in S) for q in quarters]
    need(k == [int(r[few]) for r in C] and len(n) == 23, 'the safety groups')
    first, late = quarters.index('Q1 2023'), len(n)-1
    need((k[first], k[late]) == (1, 8) and 5 <= n[late]/n[first] < 6, 'the title')
    t(L, 202, 'The AI lobby grew fivefold.', 206, 600, serif=True, width=RR-L)
    t(L, 398, 'Even IKEA and Grindr are in it.', 206, 600, RUST, serif=True)
    t(L, 492, f'Organizations whose lobbying reports to Congress name “artificial intelligence”: {n[first]} at the start of 2023, {n[late]} in the summer of 2026.', 56, 450, SEC, width=RR-L)
    d.line((L, 536, RR, 536), fill=INK, width=4)
    t(L, 630, '1  About a hundred for two years. Then, after ChatGPT, 614.', 64, 780)
    X, step, base, tall = 912, 112.5, 1530, 760
    at = lambda i: X+step*i
    para(L, 800, 'One bar is one quarter: how many organizations have the two words in their reports.', 52, 640, 450, SEC, serif=False)
    d.rectangle((L, 1110, L+48, 1158), fill=RUST)
    para(L+70, 1152, 'AI safety groups among them', 52, 600, 700, RUST, serif=False)
    for i, v in enumerate(n):
        h = tall*v/max(n)
        x = at(i)
        big = i in (first, late)
        d.rectangle((x+6, base-h, x+step-6, base), fill=INK if big else '#8d8778')
        d.rectangle((x+6, base-tall*k[i]/max(n), x+step-6, base), fill=RUST)
        t(x+step/2, base-h-18, str(v), 56 if big else 46, 800 if big else 600, INK if big else SEC, a='m')
    d.line((X, base, RR, base), fill=INK, width=4)
    for i, q in enumerate(quarters):
        if q.startswith('Q1'):
            m = min(4, 23-i)
            t(at(i)+step*m/2, base+62, q[3:], 52, 700, INK, a='m')
    # the safety groups, on the same quarters
    y = base+170
    t(L, y, 'The AI safety groups, one by one, with the first quarter in which each one names AI', 56, 760, RUST)
    y += 34
    rows, rh = y, 62
    for i, q in enumerate(quarters):
        if q.startswith('Q1') and i:
            d.line((at(i), base+80, at(i), base+96), fill=RULE, width=4)
            d.line((at(i), rows+4, at(i), rows+rh*len(S)), fill=RULE, width=4)
    px = at(quarters.index('Q4 2022')+61/92)
    for r in S:
        t(L, y+48, r['group'], 48, 600, width=780)
        on = [i for i, q in enumerate(quarters) if r[q] == 'yes']
        for i in on:
            d.rectangle((at(i)+6, y+8, at(i)+step-6, y+rh-6), fill=RUST)
        if on[0]:
            z = d.textlength(quarters[on[0]], font=font(42, 650))
            d.rectangle((at(on[0])-24-z, y+6, at(on[0])-6, y+rh-4), fill=PAPER)
            t(at(on[0])-14, y+47, quarters[on[0]], 42, 650, RUST, a='r')
        else:
            z = '2021 or earlier'
            d.rectangle((at(0)+6, y+8, at(3)+step-6, y+rh-6), fill=RUST)
            t(at(0)+22, y+47, z, 42, 700, '#ffffff')
        d.line((L, y+rh, RR, y+rh), fill=RULE, width=2)
        y += rh
    y += 62
    t(L, y, 'How many in the quarter', 48, 800, RUST)
    for i, v in enumerate(k):
        big = i in (first, late)
        t(at(i)+step/2, y, str(v), 60 if big else 48, 800 if big else 600, RUST, a='m')
    # ChatGPT, one line through both
    for a, b in ((765, base-tall*n[first-1]/max(n)-80), (rows, rows+rh*len(S))):
        d.line((px, a, px, b), fill=BLUE, width=6)
    t(px+22, 802, 'ChatGPT comes out', 54, 760, BLUE)
    t(px+22, 862, 'November 30, 2022', 46, 550, BLUE)
    y += 60
    d.line((L, y, RR, y), fill=INK, width=4)
    top = y
    # ten names
    t(L, y+92, '2  Ten you wouldn’t expect, and what their reports say', 64, 780, width=2230-L)
    y += 130
    for r in T:
        a = t(L, y+58, r['name'], 52, 760, width=600)
        t(L, y+104, r['what it is'], 42, 450, MUTE, width=600)
        w = r['words of its report, July to September 2026']
        f = font(48, 480, True)
        mark = next(m for m in ('artificial intelligence', 'Artificial intelligence', 'Artificial Intelligence', 'artificial intelligence,') if (' '+w+' ').find(' '+m+' ') >= 0)
        two = d.textlength('“'+w+'”', font=f) > 1480
        w = '“'+w+'”'
        mark = '“'+mark if w.startswith('“'+mark) else mark+'”' if w.endswith(mark+'”') else mark
        para(750, y+(56 if two else 80), w, 48, 1480, 480, mark=mark, lh=1.12)
        d.line((L, y+122, 2230, y+122), fill=RULE, width=2)
        y += 124
    low = y
    d.line((2290, top+40, 2290, low), fill=RULE, width=4)
    # other subjects
    x, rw = 2350, RR-2350
    y = top
    t(x, y+92, '3  AI outgrew tariffs, crypto and China', 64, 780, width=rw)
    t(x, y+154, 'Clients that name it, start of 2023 to end of 2025', 46, 450, SEC, width=rw)
    y += 190
    one = (rw-600)/float(U[0]['times'])
    for j, r in enumerate(U):
        v = float(r['times'])
        t(x, y+54, r['subject'].replace('Artificial intelligence', 'AI').replace('All clients of lobbyists', 'All clients'), 52, 760 if not j else 560)
        d.rectangle((x+330, y+10, x+330+one*v, y+68), fill=INK if not j else '#b9b2a2')
        t(x+330+one*v+18, y+58, f'{v} times', 50, 760 if not j else 560)
        y += 80
    ai, tariffs = int(U[0]['clients Q4 2025']), int(U[1]['clients Q4 2025'])
    need(tariffs > ai, 'tariffs')
    t(x, y+50, 'More clients name tariffs than AI.', 48, 500, SEC, width=rw)
    y += 100
    d.line((x, y, RR, y), fill=INK, width=4)
    share = sum(r['had a lobbying report in Q1 2023'] == 'yes' for r in B)/len(B)
    need(round(share*100) == 80, 'eight in ten')
    t(x, y+92, '4  The lobbyists aren’t new. The word is.', 64, 780, width=rw)
    y = para(x, y+166, 'Of the clients that name AI at the end of 2025, 8 in 10 were lobbying Congress already at the start of 2023.', 50, rw, 450, SEC, serif=False)-20
    cut = x+rw*share
    d.rectangle((x, y, cut-4, y+130), fill=INK)
    d.rectangle((cut+4, y, RR, y+130), fill='#b9b2a2')
    t((x+cut)/2, y+84, '80% were there', 56, 760, '#ffffff', a='m')
    t((cut+RR)/2, y+84, 'new', 52, 760, INK, a='m')
    y += 206
    pta = [r for r in table('three_parents_groups') if r['group'] == 'National PTA']
    need(len(pta) == 1 and pta[0]['its report of July to September 2026 names AI or chatbots'] == 'no' and 'School Meals' in pta[0]['the words of the report'], 'the PTA')
    t(x, y, 'Not on the list: the National PTA.', 54, 760, INK, width=rw)
    y = para(x, y+66, 'It has a position on AI, not in its report.', 48, rw, 450, SEC, serif=False)
    need(y < low+50, 'right column too long')
    y = low+16
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    for s, col in (('A name counts once a quarter, however many reports it has. A report that says only “AI” isn’t counted. A mention shows no position and no sum of money.', SEC),
                   ('AI safety group: a nonprofit whose main subject, in its own words, is severe danger from AI or AI safety. With the doubtful ones it’s 1 and 12. A gap: the words are missing.', SEC),
                   ('Control AI also reported in the summer of 2026, on a ban on superintelligence, without the two words. “New” is at most: a client can have changed its name.', SEC),
                   ('Sources: lobbying reports under the Lobbying Disclosure Act, January 2021 to September 2026, lda.gov; every name, with a report for each, on the page.', MUTE)):
        y += 62
        t(L, y, s, 46, 450, col, width=RR-L)
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
