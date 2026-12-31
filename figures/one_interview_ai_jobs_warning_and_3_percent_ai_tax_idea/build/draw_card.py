"""Draws CARD.png and three previews: the warning of one interview and its 15 uses by members of Congress, the tax idea beside the tax bill, what is behind the half, and the company's own numbers."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 120, 3480
M0, M1 = 1740, 1880   # end of the left column, start of the right one
PAPER, INK, SEC, MUTE, RULE, RUST, BLUE, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2b4a6f', '#f6df8e'
MON = ('Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.')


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


def day(s):
    y, m, d = s.split('-')
    return MON[int(m)-1]+' '+str(int(d))


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    U, Q = table('the_15_uses'), {r['key']: r for r in table('the_words')}
    F, N = table('unemployment_forecast_and_now')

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
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    def crop(name, x, y, width):
        y = int(y)
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
            h = round(z.height*width/z.width)
            z = z.resize((width-6, h-6), Image.Resampling.LANCZOS)
        d.rectangle((x, y, x+width-1, y+h-1), fill='#bdb6a6')
        im.paste(z, (x+3, y+3))
        return y+h

    def said(key, words):
        need(words in Q[key]['words'], key+': '+words)
        return '“'+words+'”'

    members = {r['member']: r['party'] for r in U}
    party = list(members.values())
    half = sum(r['what it uses'] == 'the half' for r in U)
    need((len(U), len(members), party.count('D'), party.count('R'), party.count('I'), half) == (15, 8, 5, 2, 1, 12), 'the uses')
    LW, RW = M0-L, RR-M1
    t(L, 300, 'One interview: an AI jobs warning', 214, 600, serif=True, width=RR-L)
    t(L, 510, 'and a 3% AI tax idea.', 214, 600, RUST, serif=True)
    t(L, 640, 'Dario Amodei, the CEO of Anthropic, to Axios in May 2025, and what members of Congress have said and filed since.', 64, 450, SEC, width=RR-L)

    def band(y):
        d.line((L, y, RR, y), fill=INK, width=4)
        return y
    # 1 the warning and its uses
    y = band(690)
    t(L, y+106, '1  Eight members of Congress have used the warning at least 15 times', 84, 740, width=RR-L)
    a = crop('page161.png', L, y+148, LW+60)
    x = M1+60
    z = t(x-10, y+330, f'{half} times', 150, 600, BLUE, serif=True)
    z = max(z, t(x, y+406, 'half of the jobs', 60, 520, SEC))
    x += z+130
    t(x-10, y+330, f'{len(U)-half} times', 150, 600, BLUE, serif=True)
    t(x, y+406, 'only the unemployment', 60, 520, SEC, width=RR-x)
    y = max(a, y+426)+88
    x2, x3, x4 = L+500, L+1450, L+1940
    d.rectangle((x4-12, y-52, x4+58, y+10), fill=MARK)
    t(x4+80, y, 'the wording moved, in our reading', 56, 520, SEC)
    y += 32
    for r in U:
        d.line((L, y, RR, y), fill=RULE, width=3)
        b = y+64
        t(L, b, day(r['day'])+', '+r['day'][:4], 62, 480, SEC, width=x2-L-30)
        z = t(x2, b, r['member'], 66, 660, width=x3-x2-110)
        t(x2+z+18, b, r['party'], 56, 500, MUTE)
        t(x3, b, r['paper'], 60, 480, SEC, width=x4-x3-40)
        need(r['words on the card'] in r['the exact words'], 'words of '+r['day'])
        s = '“'+r['words on the card']+'”'
        if r['what moved']:
            d.rectangle((x4-12, y+5, x4+d.textlength(s, font=font(70, 540, True))+12, y+86), fill=MARK)
        need(t(x4, b, s, 70, 540, serif=True) <= RR-x4, 'too wide: '+s)
        y += 90
    # 2 the tax
    y = band(y+36)
    t(L, y+100, '2  The same interview has a tax idea', 72, 740, width=LW)
    a = crop('page169.png', L, y+146, LW)
    t(M1, y+100, 'A tax bill, 14 months later', 72, 740, BLUE)
    need('3 percent' in Q['bill revenue']['words'] and '2 percent' in Q['bill tokens']['words'], 'the rates')
    z = t(M1-12, y+318, '3 percent', 200, 600, BLUE, serif=True)
    para(M1+z+50, y+178, 'of a company’s AI revenue, or 2 percent of its tokens’ value, whichever is more', 54, RW-z-50, 480, SEC, serif=False, lh=1.28)
    t(M1, y+450, 'Filed in August 2026 by Greg Casar, a Democrat from Texas.', 58, 480, SEC, width=RW)
    b = para(M1, y+558, 'No paper says that the bill has its 3 percent from Amodei. Bill Gates called for a tax on tokens, too.', 60, RW, 680, INK, serif=False, lh=1.3)
    y = max(a, b-50)+44
    # 3 behind the half, 4 the numbers
    y = band(y)
    t(L, y+100, '3  The half has reasons, but no calculation', 72, 740, width=LW)
    b = para(L, y+206, 'The article gives no study for it and no table. Amodei’s essay of January 2026 gives reasons at length, and no calculation of the half.', 66, LW, 450, lh=1.28)
    b = para(L, b+26, 'It agrees that AI is '+said('likely not', 'likely not')+' displacing jobs right now. Two bills quote the essay without that.', 66, LW, 450, lh=1.28)
    t(M1, y+100, '4  Anthropic’s own economists, Dec. 2026', 72, 740, width=RW)
    para(M1, y+214, said('not visibly', 'AI has not visibly affected unemployment or wages.'), 96, RW, 600, RUST, lh=1.12)
    lo, hi, now = float(F['from percent']), float(F['to percent']), float(N['from percent'])
    x0, k, ax = M1, (RW-10)/20, y+530
    d.rectangle((x0+lo*k, ax-96, x0+hi*k, ax), fill='#e9c3b4')
    t(x0+(lo+hi)/2*k, ax-28, f'the warning: {lo:.0f} to {hi:.0f}%', 60, 700, RUST, a='m')
    d.rectangle((x0, ax-96, x0+now*k, ax), fill=BLUE)
    t(x0+now*k+22, ax-28, f'now: {now:.1f}%', 60, 700, BLUE)
    d.line((x0, ax, x0+20*k, ax), fill=INK, width=4)
    t(x0, ax+70, 'US unemployment. The warning runs until May 2030.', 56, 480, SEC, width=RW)
    y = band(max(b-60, ax+70)+46)
    for s, c in (('No paper shows that a bill came out of the interview. 15 is a floor: X and TV aren’t covered here. The half is Axios’s sentence; Amodei said “Yes” to it on CBS.', SEC),
                 ('Hearings, floor speeches and bills have Elon Musk’s and Bill Gates’s forecasts as often as this one, in six papers each.', SEC),
                 ('The economists can’t measure first-time workers, and US junior jobs fell more where AI is used most. The warning can still come true.', SEC),
                 ('Sources: House hearing 119-60730; the 15 papers; Amodei’s essay; H.R. 10044; Anthropic Economic Index, Dec. 15, 2026; Fortune, Sept. 1, 2026.', MUTE)):
        y += 63
        t(L, y, s, 49, 450, c, width=RR-L)
    return im.crop((0, 0, W, int(y+64)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
