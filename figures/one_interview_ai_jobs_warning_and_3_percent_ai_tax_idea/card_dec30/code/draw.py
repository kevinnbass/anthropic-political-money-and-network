"""Draws out/2_PICTURE_1.png, the phone view and ELEMENTS.tsv. Numbers, names, days and quotations come out of tables/; every string that is drawn is written into ELEMENTS.tsv with its paper."""
import csv, datetime as dt, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
R = Path(__file__).resolve().parent.parent
W, L, RR, SMALL = 3000, 100, 2900, 64
PAPER, INK, SEC, MUTE, RULE, WARN, WARNT, TINT, BLUE = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c8603f', '#9a3e20', '#f3d9cd', '#275a82'
GOV = 'https://www.govinfo.gov/content/pkg/'
PDF = (GOV+'CHRG-119hhrg60730/pdf/CHRG-119hhrg60730.pdf', 'papers/hearing_60730_pages_160_to_169.pdf')
MON = 'Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.'.split()

def table(n):
    with (R/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
DRAFT = '--draft' in sys.argv   # shows every fault of the layout at once; without it the first one stops the program
def need(ok, what):
    if ok: return
    if DRAFT: print('FAULT', what)
    else: raise ValueError(what)
@lru_cache(None)
def font(s, w=500, serif=False):
    f = ImageFont.truetype(str(R/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 60] if serif else [28, w]); return f

def draw():
    U, Q, J = table('the_15_uses'), {r['key']: r for r in table('the_words')}, table('unemployment_monthly')
    F = table('unemployment_forecast_and_now')[0]; lo, hi = int(F['from percent']), int(F['to percent'])
    im = Image.new('RGB', (W, 4300), PAPER); d = ImageDraw.Draw(im); E = []; boxes = []
    def el(s, words, address, file, place): E.append((s, words, address, file, place))
    def q(k): r = Q[k]; return r['words'], r['address'], 'papers/'+r['saved file'], r['who and when']+', '+r['place']
    def t(x, y, s, size=66, w=500, c=INK, a='l', serif=False, src=None, room=None, ground=False):
        f = font(size, w, serif); n = d.textlength(s, font=f)
        need(size >= SMALL, 'too small: '+s); need(n <= (room or RR-L), f'too wide by {n-(room or RR-L):.0f}: {s}')
        b = d.textbbox((x, y), s, font=f, anchor=a+'s'); need(b[0] >= L-12 and b[2] <= RR+12, 'off the card: '+s)
        for bb, ss in boxes: need(b[2] <= bb[0] or bb[2] <= b[0] or b[3] <= bb[1] or bb[3] <= b[1], f'{s!r} touches {ss!r}')
        boxes.append((b, s))
        if ground: d.rectangle((b[0]-8, y-52, b[2]+8, y+20), fill=PAPER)
        d.text((x, y), s, fill=c, font=f, anchor=a+'s'); el(s, *(src or ('our heading or label', '', '', ''))); return n
    def crop(name, box, marks, x, y, width, white=()):
        z = Image.open(R/'build/crops'/name).convert('RGB'); m = Image.new('RGB', z.size, 'white'); k = ImageDraw.Draw(m)
        for b in white: ImageDraw.Draw(z).rectangle(b, fill='white')
        for b in marks: k.rectangle(b, fill=TINT)
        z = ImageChops.multiply(z, m); k = ImageDraw.Draw(z)
        for b in marks: k.line((b[0], b[3], b[2], b[3]), fill=WARN, width=5)
        z = z.crop(box); h = round(z.height*width/z.width); d.rectangle((x-3, y-3, x+width+2, y+h+2), fill='#cfc8b8'); im.paste(z.resize((width, h), Image.Resampling.LANCZOS), (x, y)); return y+h
    use = lambda r: (r['the exact words'], r['address'], 'papers/'+r['saved file'], r['day']+', '+r['where'])
    # head
    t(L-6, 210, 'One interview: an AI jobs warning', 177, 620, serif=True, src=q('interview 161'))
    t(L-6, 386, 'and a 3% AI tax idea.', 177, 620, WARNT, serif=True, src=q('interview 169'))
    t(L, 484, 'Dario Amodei, the CEO of Anthropic, to Axios in May 2025, and 18 months later.', 70, 450, SEC, src=('AI jobs article of May 28, 2025; last month drawn: November 2026', *PDF, 'pages 160 to 169'))
    # 1 one time axis: above it the warned and the counted unemployment, below it the uses
    d.line((L, 530, RR, 530), fill=INK, width=4)
    t(L, 626, '1  So far, unemployment is well below the warning', 86, 700, src=('every month 4.0 to 4.5, the warning 10 to 20', J[-1]['address'], 'tables/unemployment_monthly.tsv', 'counted by build/check.py'))
    D0, D1 = dt.date(2025, 5, 1), dt.date(2026, 12, 1); PR = RR-150; k = (PR-L)/(D1-D0).days
    X = lambda q: L+(dt.date.fromisoformat(q) if isinstance(q, str) else q).toordinal()*k-D0.toordinal()*k
    top, base = 680, 1440; Y = lambda v: base-(base-top)*v/hi
    one = X('2026-05-28')
    d.rectangle((one, Y(hi), PR, Y(lo)), fill=TINT)
    for v in (0, 10, 20):
        d.line((L, Y(v), PR, Y(v)), fill=INK if v == 0 else RULE, width=4 if v == 0 else 3)
        t(RR, Y(v)+(46 if v == 20 else 23 if v else 0), f'{v}%', 64, 450, SEC, 'r', src=('scale', '', '', ''))
    P = [(X(r['month']+'-12'), float(r['percent'])) if r['percent'] else None for r in J]
    src = ('Selected Unemployment Rates, all civilian workers, monthly, seasonally adjusted', J[-1]['address'], 'papers/ECONI-2026-05.pdf and ECONI-2026-11.pdf', 'printed page 12 of each')
    w = im.crop((0, 0, 1, 1))
    crop('page161_raw.png', (138, 30, 1982, 330), [(684, 52, 1772, 130), (312, 150, 1038, 224)], L+3, int(Y(hi))+76, int(one-L-40))
    el('[cut-out of the page, two marks]', *q('interview 161'))
    t(L, int(Y(hi))+54, 'Axios, May 28, 2025, as printed in the House record', 64, 450, SEC, src=(Q['interview 161']['who and when'], *PDF, 'page 161'))
    m = (one+PR)/2
    t(m, Y(15.9), f'{lo} to {hi}%', 160, 640, WARNT, 'm', True, src=(F['words'], *PDF, 'page 161'))
    t(m, Y(13.4), 'the warning, for', 66, 600, WARNT, 'm', src=(F['words'], *PDF, 'page 161'))
    t(m, Y(11.3), 'May 2026 to May 2030', 66, 600, WARNT, 'm', src=('in the next one to five years (counted from May 28, 2025)', *PDF, 'page 161'))
    run = []
    for p in P+[None]:
        if p: run.append((p[0], Y(p[1])))
        elif run: d.line(run, fill=BLUE, width=13, joint='curve'); run = []
    for r, p in zip(J, P):
        if p: d.ellipse((p[0]-11, Y(p[1])-11, p[0]+11, Y(p[1])+11), fill=BLUE)
        el(f'[point] {r["month"]}: {r["percent"] or "no point"}', r['percent'] or 'Data for October 2025 are unavailable due to the 2025 lapse in appropriations.', r['address'], 'papers/'+r['saved file'], r['place'])
    a, b = P[0], P[-1]
    t(a[0]-30, Y(0)-54, f'{a[1]:.1f}%', 80, 700, BLUE, src=('May 2025: '+J[0]['percent'], J[0]['address'], 'papers/'+J[0]['saved file'], J[0]['place']))
    t(PR, Y(b[1])-34, f'{b[1]:.1f}%', 150, 700, BLUE, 'r', src=('November 2026: '+J[-1]['percent'], J[-1]['address'], 'papers/'+J[-1]['saved file'], J[-1]['place']))
    t(X('2025-10-12'), Y(0)-54, 'no Oct. rate', 64, 450, SEC, 'm', src=('Data for October 2025 are unavailable due to the 2025 lapse in appropriations.', J[5]['address'], 'papers/ECONI-2026-11.pdf', 'page 12, note'))
    t(PR-20, Y(0)-54, 'US unemployment, month by month', 66, 600, BLUE, 'r', src=src)
    t(L, Y(10)+86, '“'+Q['not visibly']['words']+'”', 72, 620, INK, serif=True, src=q('not visibly'))
    t(L, Y(10)+162, 'Anthropic’s own economists, Dec. 15, 2026', 64, 450, SEC, src=q('not visibly'))
    for mo in ('2025-05', '2025-08', '2025-11', '2026-02', '2026-05', '2026-08', '2026-11'):
        x = X(mo+'-01'); d.line((x, base, x, base+18), fill=INK, width=4); n = MON[int(mo[5:])-1]
        t(x+(0 if mo == '2025-05' else 8), base+78, n+(' '+mo[:4] if mo in ('2025-05', '2026-02') else ''), 64, 450, SEC, src=('axis', '', '', ''))
    # the uses
    M = {}
    for r in U: M.setdefault(r['member'], []).append(r)
    half = sum(r['what it uses'] == 'the half' for r in U); need((len(U), len(M), half) == (15, 8, 12), 'the uses')
    y = base+180
    t(L, y, '2  Eight members of Congress have used the warning at least 15 times', 83, 700, src=('15 rows, 8 names in tables/the_15_uses.tsv', 'the 15 papers', 'tables/the_15_uses.tsv', 'counted by build/check.py'))
    y += 84; g = 20
    def dot(x, y, full):
        d.ellipse((x-g-4, y-g-4, x+g+4, y+g+4), fill=PAPER); d.ellipse((x-g, y-g, x+g, y+g), fill=WARN)
        if not full: d.ellipse((x-g+8, y-g+8, x+g-8, y+g-8), fill=PAPER)
    c = ('counted in the column "what it uses"', 'the 15 papers', 'tables/the_15_uses.tsv', 'the count is made twice by build/check.py')
    dot(L+g, y-22, True); n = t(L+60, y, f'half of the entry-level office jobs: {half} times', 64, 480, SEC, src=c)
    dot(L+60+n+110, y-22, False); t(L+60+n+150, y, f'only the unemployment: {len(U)-half} times', 64, 480, SEC, src=c)
    MONTHS = ('2025-05', '2025-08', '2025-11', '2026-02', '2026-05', '2026-08', '2026-11')
    y += 82   # the months once more, right above the rows
    for mo in MONTHS: t(X(mo+'-01')+(0 if mo == '2025-05' else 8), y, MON[int(mo[5:])-1]+(' '+mo[:4] if mo in ('2025-05', '2026-02') else ''), 64, 450, SEC, src=('axis', '', '', ''))
    y += 18; y0 = y; near = lambda rs: any(abs(X(a['day'])-X(b['day'])) < 2*g+4 for i, a in enumerate(rs) for b in rs[:i])
    RH = {n: 96 if near(rs) else 78 for n, rs in M.items()}   # a member with two uses within nine days gets a taller row
    bill = X('2026-08-06'); yb = y0+sum(RH.values()); yc = y0+sum(RH[n] for n in list(M)[:list(M).index('Greg Casar')])
    for mo in MONTHS: d.line((X(mo+'-01'), y0-62 if mo != '2025-05' else y0, X(mo+'-01'), yb), fill=RULE, width=3)
    d.line((bill, yc+8, bill, yb+76), fill=INK, width=5)
    say = lambda R: ', '.join((f'{n} ' if n > 1 else '')+p+('s' if n > 1 else '') for p, n in [(p, sum(('bill' if z['paper'].startswith('bill') else z['paper']) == p for z in R)) for p in dict.fromkeys('bill' if z['paper'].startswith('bill') else z['paper'] for z in R)])
    for name, rs in M.items():
        d.line((L, y, RR, y), fill=RULE, width=3); mid = y+RH[name]//2; b = mid+21; xs = [X(r['day']) for r in rs]
        for i, r in enumerate(rs):   # every dot on its own day; two that would touch stand one up, one down, never sideways
            x = xs[i]; before = any(abs(x-o) < 2*g+4 for o in xs[:i]); after = any(abs(x-o) < 2*g+4 for o in xs[i+1:]); need(not (before and after), 'three dots in one place')
            dot(x, mid+(22 if before else -22 if after else 0), r['what it uses'] == 'the half'); el(f'[dot] {name}, {r["day"]}, {r["what it uses"]}', *use(r))
        who = '; '.join(z['the exact words'] for z in rs), ' ; '.join(z['address'] for z in rs), ' ; '.join('papers/'+z['saved file'] for z in rs), ' ; '.join(z['day'] for z in rs)
        nn = font(68, 660); ww = d.textlength(name, font=nn); p = rs[0]['party']; pp = ' '+p+' '; s = say(rs)
        if name == 'Bernie Sanders':
            x = min(xs)-50; t(x, b, p, 64, 450, MUTE, 'r', src=who, ground=True); t(x-60, b, name, 68, 660, a='r', src=who, ground=True); t(max(xs)+50, b, s, 64, 450, SEC, src=who, ground=True)
        elif min(xs) < X('2026-02-01'):
            x = max(xs)+50; t(x, b, name, 68, 660, src=who, ground=True); t(x+ww+22, b, p, 64, 450, MUTE, src=who, ground=True); t(x+ww+100, b, s, 64, 450, SEC, src=who, ground=True)
        else:
            x = min(xs)-50; n = t(x, b, s, 64, 450, SEC, 'r', src=who, ground=True); t(x-n-40, b, p, 64, 450, MUTE, 'r', src=who, ground=True); t(x-n-104, b, name, 68, 660, a='r', src=who, ground=True)
        y += RH[name]
    d.line((L, y, RR, y), fill=RULE, width=3)
    t(bill-24, y+70, 'Aug. 6, 2026: a 3% AI tax bill is filed', 66, 650, a='r', room=2600, src=q('bill revenue'))
    # 2 the tax
    y += 96; d.line((L, y, RR, y), fill=INK, width=4)
    CW = 1670; x = L+CW+70; room = RR-x
    t(L, y+98, '3  The same interview has a tax idea', 80, 700, src=q('interview 169'))
    t(x, y+98, 'The bill, 14 months later', 72, 700, room=room, src=('May 28, 2025 to August 6, 2026; HR 10044 IH', Q['bill revenue']['address'], 'papers/BILLS-119hr10044ih.pdf', 'page 1'))
    raw = 'page169_raw.png'; white = [(1806, 590, 2119, 699), (0, 676, 2119, 699)]
    e = crop(raw, (45, 18, 2020, 400), [(1258, 34, 1566, 110), (1728, 130, 1962, 206), (60, 226, 606, 300)], L+3, y+130, CW-3)
    c2 = crop(raw, (45, 480, 2020, 676), [(488, 500, 1482, 574), (782, 596, 1786, 668)], L+3, e+16, CW-3, white)
    el('[cut-out of the page, two pieces, marks]', Q['interview 169']['words']+' '+Q['interview 169 interest']['words'], *PDF, 'page 169')
    t(x-8, y+264, '3 percent', 190, 640, serif=True, room=room+10, src=q('bill revenue'))
    z = y+362
    for s, k_ in (('of a company’s AI revenue, or 2', 'bill tokens'), ('percent of its tokens’ value,', 'bill tokens'), ('whichever is more. Higher if', 'bill greater'), ('unemployment (U-4) tops 5%. By', 'bill higher'), ('Greg Casar, a Democrat from Texas.', 'sponsor')):
        t(x, z, s, 64, 450, SEC, room=room, src=(Q['bill higher']['words']+' // '+Q['bill U-4']['words'], *q('bill higher')[1:]) if k_ == 'bill higher' else q(k_)); z += 73
    y = int(max(c2, z-56))+30; d.line((L, y, RR, y), fill=INK, width=4)
    foot = [('No paper says that the bill’s 3% is from Amodei. The warning can still come true.', INK, 660, ('no words that join the two in the bill, the release or the article // in the next one to five years (May 28, 2025)', Q['release']['address'], 'papers/20260807_casar_casar_20260807.txt ; papers/hr10044.txt ; papers/axios_in_the_record.txt', 'whole')),
      ('The article has no study for the half. Amodei’s essay has reasons, but no calculation.', SEC, 450, q('reasons')),
      ('The economists can’t measure first-time workers. Junior jobs fell more where AI is used most.', SEC, 450, (Q['first-time']['words']+' // '+Q['junior']['words'], *q('junior')[1:])),
      ('15 is a floor: it counts hearings, speeches, bills, letters, releases, a report and op-eds.', SEC, 450, ('the kinds in the column paper: hearing, speech, floor speech, bill, letter, release, report, op-ed', 'the 15 papers', 'tables/the_15_uses.tsv', 'column paper')),
      ('Bill Gates called for a token tax, too.', SEC, 450, q('gates')),
      ('Hearings, floor speeches and bills have Musk’s and Gates’s forecasts as often as this one.', SEC, 450, ('six papers each', 'the papers named in the table', 'tables/musk_and_gates_in_hearings_speeches_and_bills.tsv', 'counted by build/check.py')),
      ('Sources: House hearing 119-60730, the 15 papers, H.R. 10044, BLS, Fortune, Amodei, Anthropic.', MUTE, 450, ('names of the papers', '', '', ''))]
    for s, c_, w_, sr in foot: y += 69; t(L, y, s, 64, w_, c_, src=sr)
    return im.crop((0, 0, W, y+50)), E

if __name__ == '__main__':
    im, E = draw(); o = R/'out'; o.mkdir(exist_ok=True); im.save(o/'2_PICTURE_1.png', optimize=True)
    for w in (400, 1000): im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(o/f'look_{w}.png')
    with (R/'ELEMENTS.tsv').open('w', encoding='utf-8', newline='') as f:
        z = csv.writer(f, delimiter='\t', lineterminator='\n'); z.writerow(['on the picture', "the paper's exact words", 'address', 'saved file', 'place']); z.writerows(E)
    print(im.size, round(im.height/W, 3), len(E), 'elements')
