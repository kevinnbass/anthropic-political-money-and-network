"""Draws CARD__v2.png from tables/the_28_stories.tsv: python3 -IB build/draw_card__v2.py OUT.png
One bar a story that says nothing about TIME's owner, as long as the story names Anthropic often; the last bar is the six shortest together."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, M, CW = 2000, 90, 1820
PAPER, INK, SEC, MUTED, LINE, RUST, RUSTT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
N, V = 'times Anthropic is named', 'what the reader is told'
YES, HALF, NO = 'Salesforce is an investor in Anthropic', 'only that the owner runs Salesforce', 'nothing'
# headlines too long for their line: the words that stand on the card
SHORT = {
    'How Do You Teach an AI to Be Good? Anthropic Just Published Its Answer': 'How Do You Teach an AI to Be Good? …',
    'Anthropic Pulls Its Most Powerful AI Models After U.S. Bars Foreign Access': 'Anthropic Pulls Its Most Powerful AI Models…',
    "He Helped Build Powerful AI at OpenAI and Anthropic. Now He's Afraid It Could Kill Us": 'He Helped Build Powerful AI at OpenAI and Anthropic…',
    'AI Is Moving Beyond Chatbots. Claude Cowork Shows What Comes Next': 'AI Is Moving Beyond Chatbots…'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def curly(s):
    s = s.replace("'", '’')
    return '‘' + s[1:] if s.startswith('’') else s


def content():
    """every word and number of the card, counted from the table -> title, line, [(label, number)], foot"""
    with (ROOT/'tables/the_28_stories.tsv').open(encoding='utf-8', newline='') as f:
        R = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    none, half, full = [sorted((r for r in R if r[V] == v), key=lambda r: -int(r[N])) for v in (NO, HALF, YES)]
    need(len(none) + len(half) + len(full) == len(R), 'a story of no kind')
    add = lambda rows: sum(int(r[N]) for r in rows)
    few = [r for r in none if int(r[N]) <= 2]
    need(len(few) == 6, 'the six shortest')
    bars = [(SHORT.get(r['headline'], curly(r['headline'])), int(r[N])) for r in none if r not in few]
    bars.append(('Six more stories, once or twice each', add(few)))
    need(sum(n for _, n in bars) == add(none), 'the bars do not add up')
    return (f'{len(none)} of {len(R)} TIME stories: Anthropic {add(none)} times, TIME’s owner never',
            'Marc Benioff owns TIME and runs Salesforce, an investor in Anthropic.', bars,
            f'In 2026 TIME ran {len(R)} stories with Anthropic, Claude or Amodei in the web address. {len(full)} others, like Person of the Year, '
            f'name Anthropic {add(full)} times and tell of the investment; {len(half)} says only that its owner runs Salesforce. Source: time.com, December 30, 2026.')


@lru_cache(None)
def font(size, weight, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), size)
    f.set_variation_by_axes([weight, 72] if serif else [min(32, max(14, size)), weight])
    return f


def wrap(text, f, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= width:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + [cur]


def lines(text, f):
    """as few lines as fit, and those as even as they get"""
    best, lo, hi = wrap(text, f, CW), CW*.5, CW
    for _ in range(10 if len(best) > 1 else 0):
        mid = (lo + hi)/2
        got = wrap(text, f, mid)
        if len(got) <= len(best) and max(f.getlength(x) for x in got) <= mid:
            best, hi = got, mid
        else:
            lo = mid
    need(max(f.getlength(x) for x in best) <= CW, 'too wide: ' + text[:40])
    return best


def draw():
    title, under, bars, foot = content()
    im = Image.new('RGB', (W, 4000), PAPER)
    d = ImageDraw.Draw(im)
    y = 78

    def text(t, f, fill, lh):
        nonlocal y
        for x in lines(t, f):
            d.text((M, y), x, font=f, fill=fill)
            y += round(f.size*lh)

    def rule():
        nonlocal y
        d.rectangle([M, y, W - M, y + 3], fill=LINE)
        y += 4

    text(title, font(104, 650, True), INK, 1.08)
    y += 16
    text(under, font(50, 400), SEC, 1.3)
    y += 24
    rule()
    y += 28
    shown = [f'named {n} times' if i == 0 else str(n) for i, (_, n) in enumerate(bars)]
    fv = font(52, 700)
    room = max(fv.getlength(s) for s in shown) + 30
    longest = max(n for _, n in bars)
    for i, (label, n) in enumerate(bars):
        one = i < len(bars) - 1
        text(label, font(48, 600 if one else 500), RUSTT if one else INK, 1.25)
        y += 4
        w = (CW - room)*n/longest
        d.rectangle([M, y, M + w, y + 44], fill=RUST if one else SEC)
        d.text((M + w + 22, y + 22), shown[i], font=fv, fill=INK, anchor='lm')
        y += 60
    rule()
    y += 22
    text(foot, font(48, 400), MUTED, 1.32)
    return im.crop((0, 0, W, y + 66))


def same():
    with Image.open(ROOT/'CARD__v2.png') as im:
        p = draw()
        return im.size == p.size and ImageChops.difference(im.convert('RGB'), p).getbbox() is None


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    draw().save(sys.argv[1])
    print('card v2:', 'PASS, the same pixels' if same() else 'FAIL, other pixels')
    sys.exit(not same())
