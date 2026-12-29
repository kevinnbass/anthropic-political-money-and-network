"""Picture 2, the letters and the boxes: one letter a person, one dot a gift, a box around the lawmakers with a part in the AI rules. First drawn by payouts-desk, counted again and drawn by payouts-supervisor."""
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, table, require

title = ['Twelve people at Anthropic.', 'Then five more. The same list.']
W, H, L, RR = 3000, 4600, 86, 2914
PAPER, INK, SEC, MUTE, RULE, RUST, NEW, BAND, COOL = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#9a3e20', '#1d4e6b', '#f3e6dc', '#e6edf1'
FUNDS = {'Committee for a Democratic Senate Pol Action Comm.': "Senate Democrats' fund", 'House Victory Fund Political Action Committee': "House Democrats' fund", 'Democratic State Committee': 'State Democratic Party'}
GROUPS = [('NEGOTIATE THE FINAL LAW', 'named July 30', 1, [('Aaron Michlewitz', 'Aaron Michlewitz'), ('Barry R. Finegold', 'Barry Finegold'), ('Michael J. Rodrigues', 'Michael Rodrigues'), ('Carole Fiola', 'Carole Fiola')], ''),
          ('LEAD THE TWO CHAMBERS THAT VOTE ON IT', '', 1, [('Karen Spilka', 'Karen Spilka'), ('Ronald Mariano', 'Ronald Mariano')], ''),
          ('MOVED THE STRICT AUDITS', 'amendment 471, July 23', 1, [('Michael Rush', 'Michael Rush'), ('Nicholas P. Collins', 'Nicholas Collins'), ('Michael Moore', 'Michael Moore *')], 'No gift: Jason Lewis, Paul Mark, Mark Montigny and Lydia Edwards moved them, too.'),
          ('CHAIR A COMMITTEE THAT RECOMMENDED THE RULES', '* so does Moore', 1, [('Michael J. Finn', 'Michael Finn'), ('Tricia Farley-Bouvier', 'Tricia Farley-Bouvier')], 'No gift: John Cronin, who chairs one of these committees with Finn.'),
          ('SIGNS OR VETOES IT', 'the governor. Driscoll is the lieutenant governor.', 1, [('Maura T. Healey', 'Gov. Maura Healey'), ('Kimberley Driscoll', 'Lt. Gov. Kim Driscoll')], ''),
          ('NONE OF THESE PARTS', 'four leaders or committee chairs, and party money', 0, [('William N. Brownsberger', 'William Brownsberger'), ('Mark James Cusack', 'Mark Cusack'), ('John Lawn', 'John Lawn'), ("James O'Day", "James O'Day")] + list(FUNDS.items()), '')]
PERIODS = [('2026-08-07', '2026-08-10', 'Aug. 7-10', 'ABCKL'), ('2026-08-12', '2026-08-12', 'August 12', 'ABCDEFGHIJ'), ('2026-08-18', '2026-08-26', 'Aug. 18-26', 'ABCDEFGK'),
           ('2026-09-02', '2026-09-16', 'Sept. 2-16', 'KMNOPQ'), ('2026-09-21', '2026-12-16', 'Sept. 21 on', '123456789')]
EVENTS = [('June 22', 'a House bill has the AI safety rules, outside audits included'), ('July 6-8', 'the House takes them out and passes its bill'),
          ('July 23-24', 'the Senate votes for the rules, audits included'), ('July 30', 'the House says no, six negotiators')]


@lru_cache(None)
def font(size, weight=550, serif=False):
    f = ImageFont.truetype(BUILD/'fonts'/('newsreader.woff2' if serif else 'inter.woff2'), size)
    f.set_variation_by_axes([weight, 48] if serif else [26, weight])
    return f


def data():
    letters = {r['giver']: r for r in table('the_letters')}
    cell = defaultdict(list)
    for g in table('every_gift_since_july_31'):
        if g['receiver'] != 'Burhan Azeem':
            cell[g['receiver']].append((g['day_of_deposit'], letters[g['giver']]['letter'], float(g['dollars'])))
    require(set(cell) == {k for *_, rows, _ in GROUPS for k, _ in rows}, 'every receiver stands in one row')
    fresh = {r['letter'] for r in letters.values() if r['new_in_september'] == 'yes'}
    require(fresh == set('MNOPQ'), 'the five new people')
    part = table('who_handled_the_ai_rules')
    dem = [r for r in part if r['party'] == 'Democrat']
    paid = {r['lawmaker'] for r in dem if int(r['gifts_from_people_at_anthropic'])}
    boxed = {k for *_, box, rows, _ in GROUPS[:4] for k, _ in rows}
    require((len(dem), len(paid), paid) == (16, 11, boxed), 'eleven of sixteen')
    require({r['lawmaker'] for r in dem} - paid == {'Jason M. Lewis', 'Paul W. Mark', 'Mark C. Montigny', 'Lydia Edwards', 'John J. Cronin'}, 'the five without a gift')
    return cell, fresh


def render():
    cell, fresh = data()
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def wide(s, size, w):
        return d.textlength(s, font=font(size, w))

    def t(x, y, s, size=50, w=550, c=INK, a='l', serif=False, width=None, an='s'):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+an)
        return d.textlength(s, font=font(size, w, serif))

    def dash(x, y1, y2, c=INK, w=5):
        while y1 < y2:
            d.line((x, y1, x, min(y1+20, y2)), fill=c, width=w)
            y1 += 34

    t(L, 158, title[0], 170, 600, serif=True, width=RR-L)
    t(L, 326, title[1], 170, 600, RUST, serif=True, width=RR-L)
    t(L, 404, 'Gifts from people at Anthropic to Massachusetts Democrats. One letter is one person, one dot is one gift, by day of deposit, 2026.', 50, 450, SEC, width=RR-L)
    d.line((L, 442, RR, 442), fill=INK, width=3)
    z0, x0, gap = 590, 884, 50
    u = (RR-20-x0-gap*4)/sum(len(p[3]) for p in PERIODS)
    r = u*.47
    at, edge, x = {}, [], x0
    for k, p in enumerate(PERIODS):
        for j, l in enumerate(p[3]):
            at[k, l] = x+u*(j+.5)
        edge.append((x, x+u*len(p[3])))
        x += u*len(p[3])+gap
    xs = edge[2][1]+gap/2
    top, rh, hh, y, plan = 892, 79, 66, 892, []
    for g in GROUPS:
        plan.append((y, y+hh+rh*len(g[3])+(60 if g[4] else 0)+12))
        y = plan[-1][1]+30
    bot = plan[-1][1]
    for k, (p, (a, b)) in enumerate(zip(PERIODS, edge)):
        if k in (1, 3):
            d.rectangle((a-12, top-10, b+12, bot+4), fill=BAND if k == 1 else COOL)
        c = NEW if k == 3 else RUST if k == 1 else INK
        t((a+b)/2, 814, p[2], 54 if k in (1, 3) else 48, 720, c, 'm', width=b-a+gap-8)
        t((a+b)/2, 866, ['5 people', '10 people, 93 gifts', 'later deposits', '5 new people', 'the rest'][k], 42, 600 if k in (1, 3) else 500, c if k in (1, 3) else SEC, 'm', width=b-a+gap-6)
    for i, (a, b) in enumerate(EVENTS):
        x, yy = z0+14+70*i, 508+58*i
        dash(x, yy-36, bot)
        w = t(x+18, yy, a, 46, 740)
        t(x+18+w+16, yy, b, 46, 480, SEC)
    dash(xs, 728, bot, NEW)
    t(xs-16, 738, 'Aug. 28', 44, 740, NEW, 'r')
    w = t(xs+16, 738, 'Globe reports the gifts.', 44, 480, NEW)
    q = t(xs+32+w, 738, 'Sept. 1', 44, 740, NEW)
    t(xs+44+w+q, 738, 'primary', 44, 480, NEW)
    t(L, 814, '2026 until July 30:', 46, 560, SEC)
    t(L, 866, '$0 to all of them', 50, 740, RUST)
    n = 0
    for (head, sub, box, rows, none), (y1, y2) in zip(GROUPS, plan):
        c = RUST if box else MUTE
        total = sum(v for key, _ in rows for *_, v in cell[key])
        if box:
            d.rounded_rectangle((L-34, y1, RR+34, y2), 20, outline=RUST, width=8)
        else:
            d.line((L-34, y1+4, RR+34, y1+4), fill=MUTE, width=4)
        d.rectangle((L-10, y1+10, L+wide(head, 46, 760)+(22+wide(sub, 42, 520) if sub else 0)+14, y1+hh-2), fill=PAPER)
        w = t(L, y1+52, head, 46, 760, c)
        t(L+w+22, y1+52, sub, 42, 520, SEC)
        t(RR-6, y1+52, f'${total:,.0f}', 52, 760, c, 'r')
        for i, (key, name) in enumerate(rows):
            yy = y1+hh+rh*i+rh/2
            t(L, yy+16, name, 46, 620, INK if box else SEC, width=z0-L-16)
            if i:
                d.line((L, yy-rh/2, RR, yy-rh/2), fill=RULE, width=2)
            late = sorted(l for day, l, _ in cell[key] if day >= PERIODS[4][0])
            for day, l, _ in cell[key]:
                k = [j for j, p in enumerate(PERIODS) if p[0] <= day <= p[1]]
                require(len(k) == 1, 'a gift outside the periods: ' + day)
                m = at[k[0], l] if k[0] < 4 else at[4, str(late.index(l)+1)]
                n += 1
                f = NEW if l in fresh else INK if l == 'R' else RUST
                d.ellipse((m-r, yy-r, m+r, yy+r), fill=f if box else ('#c08a74' if f == RUST else '#7d9bad'))
                t(m, yy+1, l, int(r*1.32), 760, '#ffffff', 'm', an='m')
        if head.startswith('NEGOTIATE'):
            t(at[4, '5']-r+4, y1+hh+rh*3+rh/2+14, '18th person', 40, 560, INK, width=RR-at[4, '5']+r-10)
        if none:
            yy = y2-60
            d.rectangle((L-10, yy-4, L+wide(none, 42, 560)+14, yy+46), fill=PAPER)
            t(L, yy+34, none, 42, 560, SEC)
    require(n == 218, 'a gift is missing in the picture')
    y, mid = bot+34, 1500
    d.line((L, y, RR, y), fill=INK, width=3)
    t(L, y+80, '16 Democrats had a leading part in the rules', 64, 700, width=mid-L-60)
    t(L, y+250, '11 of 16', 160, 600, RUST, serif=True)
    t(L+640, y+180, 'got money from people at', 46, 500, SEC)
    t(L+640, y+238, 'Anthropic. That is 69 percent.', 46, 500, SEC)
    d.line((mid, y+30, mid, y+270), fill=RULE, width=4)
    t(mid+60, y+80, 'The 150 other Democrats in the legislature', 64, 700, width=RR-mid-60)
    t(mid+60, y+250, '4 of 150', 160, 600, INK, serif=True)
    t(mid+720, y+180, 'got money. That is 3 percent.', 46, 500, SEC)
    t(mid+720, y+238, 'All four are leaders or chairs.', 46, 500, SEC)
    y += 304
    d.line((L, y, RR, y), fill=INK, width=3)
    t(L, y+64, "The parts come from the bills' own papers. We set them after seeing the gifts. Two Republicans negotiate, too, and got nothing.", 46, 640, width=RR-L)
    t(L, y+122, 'No record found says who made a list. Anthropic told the Boston Globe that the gifts "are personal and not company-directed".', 46, 500, SEC, width=RR-L)
    t(L, y+178, 'Sources   Massachusetts campaign finance office (OCPF), to December 28, 2026; Legislature, S.2630, H.5527, H.5562, H.5576, S.3224, S.3228, rosters.', 44, 450, MUTE, width=RR-L)
    im = im.crop((0, 0, W, int(y+222)))
    size = lambda px: im.resize((px, round(im.height*px/W)), Image.Resampling.LANCZOS)
    return {'CARD_2.png': im, 'preview390_2.png': size(390), 'preview1000_2.png': size(1000)}


if __name__ == '__main__':
    require(sys.argv[1:] == ['--write'], 'Use draw_boxes.py --write')
    for name, image in render().items():
        image.save(ROOT/name)
        print(name, image.size)
