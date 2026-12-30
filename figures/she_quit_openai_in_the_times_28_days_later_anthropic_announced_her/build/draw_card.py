"""Draws CARD.png and three previews: the essay and the announcement, the 28 days between them, and the promise."""
import csv
import datetime
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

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
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    P, DAYS = table('the_papers'), table('the_days')
    A = 'Anthropic'
    MON = ('Jan.', 'Feb.', 'March')
    date = datetime.date.fromisoformat
    say = lambda s: MON[date(s).month-1]+' '+str(date(s).day)
    p = {(r['paper'][:3], r['part']): r for r in P}
    first, last = date(p['The', 'headline']['day']), date(p['Ant', 'the hire']['day'])
    gap = (last-first).days
    need(gap == 28, '28 days')

    t(L, 232, 'She quit OpenAI in the Times.', 242, 600, serif=True, width=RR-L)
    t(L, 462, f'{gap} days later Anthropic announced her.', 242, 600, RUST, serif=True, width=RR-L)
    t(L, 582, 'Zoë Hitzig is an economist. Anthropic is OpenAI’s rival and promises that its AI, Claude, has no ads.', 76, 520, SEC, width=RR-L)
    d.line((L, 630, RR, 630), fill=INK, width=4)

    # 1: the two papers
    y = 738
    t(L, y, '1  February: why she quit OpenAI. March: her next employer.', 88, 780, width=RR-L)
    top, bw, bh = y+46, 1670, 1222
    X2 = RR-bw
    for x in (L, X2):
        d.rectangle((x, top, x+bw, top+bh), fill='#ffffff', outline='#bdb6a6', width=3)
    x, w = L+60, bw-120
    t(x, top+96, 'The New York Times, essay', 66, 740)
    t(L+bw-60, top+96, say(p['The', 'headline']['day'])+', 2026', 66, 740, a='r')
    y = para(x, top+222, p['The', 'headline']['its words'], 104, w, 640, lh=1.06)+26
    r = p['The', 'warning']
    y = para(x, y, '“'+r['its words']+'”', 76, w, 480, lh=1.2, mark=r['marked on the card'])+40
    y = para(x, y, '“'+p['The', 'on ads as such']['its words']+'. ... '+p['The', 'on OpenAI']['its words']+'”', 76, w, 480, lh=1.2)
    need(y < top+bh-36, 'left box')
    t(x, top+bh-46, '“That archive”: what people have told ChatGPT.', 60, 480, SEC)
    x = X2+60
    t(x, top+96, 'Anthropic, announcement', 66, 740, RUST)
    t(RR-60, top+96, say(p['Ant', 'the hire']['day'])+', 2026', 66, 740, RUST, a='r')
    y = para(x, top+222, p['Ant', 'headline']['its words'], 104, w, 640, lh=1.06)+26
    r = p['Ant', 'the hire']
    y = para(x, y, '“'+r['its words']+'”', 92, w, 480, lh=1.24, mark=r['marked on the card'])
    need(y < top+bh-108, 'right box')
    t(x, top+bh-122, 'She is one of three hires, two of them economists.', 60, 480, SEC)
    t(x, top+bh-46, 'The announcement doesn’t mention the essay or the ads.', 60, 480, SEC)

    # 2: one square a day
    y = top+bh+54
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 110
    a0 = date(DAYS[0]['day'])
    n = (last-a0).days+1
    t(L, y, '2  The days between the two papers, and the week before', 88, 780)
    y += 92
    t(L, y, 'One square is one day.', 64, 480, SEC)
    x = L+790
    for col, s in ((INK, 'about OpenAI'), (RUST, 'about Anthropic')):
        d.rectangle((x, y-50, x+54, y+4), fill=col)
        x += 76+t(x+76, y, s, 64, 620, col)+80
    pitch, sq = (RR-L+12)/n, (RR-L+12)/n-12
    whose = {date(r['day']): r['whose day'] for r in DAYS}
    base = y+176
    mid = lambda z: L+(z-a0).days*pitch+sq/2
    x1, x2, up = mid(first), mid(last), base-70
    for a, b in (((x1, up), (x2, up)), ((x1, up), (x1, base-14)), ((x2, up), (x2, base-14))):
        d.line((*a, *b), fill=RUST, width=8)
    s = f'{gap} days'
    tw = d.textlength(s, font=font(120, 640, True))
    m = (x1+x2)/2
    d.rectangle((m-tw/2-40, up-20, m+tw/2+40, up+20), fill=PAPER)
    t(m, up+38, s, 120, 640, RUST, a='m', serif=True)
    for i in range(n):
        z = a0+datetime.timedelta(days=i)
        x = L+i*pitch
        d.rectangle((x, base, x+sq, base+sq+14), fill={A: RUST, 'OpenAI': INK}.get(whose.get(z), RULE))
        t(x+sq/2, base+sq/2+26, str(z.day), 56, 680, '#ffffff' if z in whose else SEC, a='m')
    y = base+sq+14
    for z, s in ((a0, 'February 2026'), (datetime.date(2026, 3, 1), 'March 2026')):
        t(L+(z-a0).days*pitch, y+70, s, 60, 620, SEC)
    y += 184
    for r in DAYS:
        col = RUST if r['whose day'] == A else INK
        d.rectangle((L, y-54, L+58, y+4), fill=col)
        t(L+86, y, say(r['day']), 76, 760, col)
        t(L+468, y, r['on the card'], 76, 500, INK, width=RR-L-468)
        y += 105
    y -= 34

    # 3: the door
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 110
    t(L, y, '3  The promise has a door', 88, 780)
    t(RR, y, f"Anthropic, {say(DAYS[0]['day'])}, 2026", 66, 740, RUST, a='r')
    q = [r for r in P if r['part'] in ('promise', 'door')]
    top = y+50
    y = para(L+60, top+112, '“'+q[0]['its words']+'” And further down:', 80, RR-L-120, 480, SEC)+24
    y = para(L+60, y+16, '“'+q[1]['its words']+'”', 124, RR-L-120, 560, lh=1.24, mark='“'+q[1]['its words']+'”')
    bot = y-124*1.24+86
    d.rectangle((L, top, RR, bot), outline='#bdb6a6', width=3)
    y = bot+60
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    for s, col, n in (('No paper I found says when she and Anthropic first talked, and I haven’t asked them. Her own website links to the essay. Nothing shows that it got her the job.', INK, 64),
                      ('I couldn’t open the Times: its words here are as Scripps News, Gizmodo and Futurism print them. More sources: Anthropic; Digital Rights Monitor; Resultsense. All addresses are on the page.', SEC, 52)):
        y = para(L, y+n*1.14, s, n, RR-L, 600 if col == INK else 470, col, lh=1.2, serif=False)-n*1.2+22
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
