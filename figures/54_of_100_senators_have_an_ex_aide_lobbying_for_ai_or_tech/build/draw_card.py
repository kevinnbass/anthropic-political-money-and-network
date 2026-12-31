"""python3 -IB build/draw_card.py [--write]  |  default checks every pixel."""
import csv
from datetime import date
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H, M = 3000, 3750, 88
END = W - M
PAPER, INK, SEC, MUT, HAIR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0'
TECH, DRUG, OUTLINE, MARK = '#9a3e20', '#2f6b4a', '#c8c3b7', '#ffe790'
FACES = ('inter.woff2', 'newsreader.woff2')
TYPE = dict(title=176, sub=56, head=61, name=59, state=55, party=48, number=48,
            label=49, value=51, note=44, quote=54, source=42)


def table(name):
    with (ROOT / 'tables' / (name + '.tsv')).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


@lru_cache(None)
def font(size, weight, serif):
    f = ImageFont.truetype(str(ROOT / 'build' / 'fonts' / FACES[serif]), size)
    f.set_variation_by_axes([weight if b'eight' in a['name'] else a['maximum']
                             for a in f.get_variation_axes()])
    return f


def surname(s):
    full = s.split(',')[0]
    for part in ('Blunt Rochester', 'Van Hollen', 'Cortez Masto'):
        if full.endswith(part):
            return full[-len(part):]
    return full if full.endswith((' Scott', ' Graham')) else full.split()[-1]


def draw():
    people = table('the_100_senators')
    groups = {c['group']: c for c in table('comparison')}
    tech, seven, drug = [groups[g] for g in ('tech', 'seven', 'drug')]
    firms = table('by_company')
    dates, = table('dates')
    passages = table('passages')
    senate = date.fromisoformat(dates['senate'])
    states = sorted({s['state'] for s in people})
    pairs = [sorted([s for s in people if s['state'] == st], key=lambda n:surname(n['senator']))
             for st in states]
    hit = [p for p in people if int(p['aides_tech'])]
    parties = [sum(p['party'] == k for p in hit) for k in 'RDI']
    both = sum(all(int(p['aides_tech']) for p in pair) for pair in pairs)
    im = Image.new('RGB', (W,H), PAPER)
    d = ImageDraw.Draw(im)

    def put(x, baseline, text, sz, wt=560, color=INK, width=None, right=False, serif=False, mark=''):
        text = str(text)
        size = TYPE[sz] if isinstance(sz, str) else sz
        while True:
            f = font(size, wt, serif)
            features = ['tnum'] if text.isdigit() else []
            length = f.getlength(text,features=features)
            if width is None or length <= width:
                break
            size -= 1
        if size < (40 if sz in ('note','source') else 48):
            raise ValueError((text, size, width))
        if right:
            x -= length
        bounds = d.textbbox((x, baseline), text, f, anchor='ls')
        if bounds[0] < M-9 or bounds[2] > END+9 or bounds[3] > H or bounds[1] < 0:
            raise ValueError((text, bounds))
        if mark:
            lo = x + f.getlength(text[:text.index(mark)])
            d.rectangle((lo-3, baseline-size*.83, lo+f.getlength(mark)+4, baseline+10), fill=MARK)
        d.text((x,baseline), text, font=f, anchor='ls', fill=color, features=features)
        return x+length

    def rule(y, left=M, right=END, color=INK, thickness=4):
        d.line((left,y,right,y), fill=color, width=thickness)

    def section(x,y,n,words,w):
        put(x,y,n,'head',740,INK)
        put(x+68,y,words,'head',720,INK,w-68)

    @lru_cache(None)
    def disc(n):
        diameter, up = 65, 4
        z = diameter*up
        stamp = Image.new('RGB',(z,z),PAPER)
        ctx = ImageDraw.Draw(stamp)
        ctx.ellipse((0,0,z-1,z-1),fill=TECH if n else PAPER,outline=TECH if n else OUTLINE,width=4*up)
        f = font(TYPE['number']*up,720 if n else 500,False)
        a,b,c,e = ctx.textbbox((0,0),str(n),font=f)
        ctx.text(((z-a-c)/2,(z-b-e)/2),str(n),font=f,fill=PAPER if n else MUT)
        return stamp.resize((diameter,diameter), Image.Resampling.LANCZOS)

    # Each state has two adjacent seats. Party is a letter, never a color.
    put(M,167,f"{tech['senators']} of {len(people)} senators have",'title',660,TECH,END-M,serif=True)
    put(M,351,'an ex-aide lobbying for AI or tech.','title',660,INK,END-M,serif=True)
    period = f"{dates['start']} to {dates['end']} {dates['year']}"
    put(M,457,f"Top {tech['companies']} companies by lobbying spending in each industry, {period}  ·  U.S. Senate, {senate:%B %Y}",
        'sub',510,SEC,END-M)
    rule(499)
    section(M,578,1,f"Ex-aides per senator  ·  Both senators in {both} states",1420)
    put(END,578,f"{parties[0]} Republicans, {parties[1]} Democrats and {parties[2]} independent",
        'sub',650,TECH,1510,True)
    half = len(states)//2
    for i,(st,pair) in enumerate(zip(states,pairs)):
        col,j = divmod(i,half)
        x = M + col*1444
        y = 651 + j*75
        if j:
            rule(y-38,x,x+1380,OUTLINE if j%5==0 else HAIR,4 if j%5==0 else 2)
        put(x,y+20,st,'state',740,SEC)
        for k,p in enumerate(pair):
            start = x+130+k*627
            n = int(p['aides_tech'])
            im.paste(disc(n),(start,y-32))
            label = surname(p['senator'])
            stop = put(start+86,y+20,label,'name',650 if n else 495,INK if n else SEC,463)
            put(stop+16,y+19,p['party'],'party',550,MUT)
    d.line((1500,616,1500,2488),HAIR,4)
    rule(2505)
    # All four company columns share exactly the same linear scale.
    first = firms[0]
    section(M,2580,2,f"{first['label']} leads with {first['former_aides']} former aides",1200)
    put(END,2580,'An aide can appear several times. TikTok and ByteDance count as one group.','label',500,SEC,1690,True)
    for x,edge,group,color,word in ((M,1256,tech,TECH,'AI and tech'),(1324,END,drug,DRUG,'Drugmakers')):
        put(x,2655,f"{word}  ·  {group['former_aides']} former aides",'sub',690,color)
        rule(2677,x,edge,color,4)
    geom = [(M,362,747),(822,1092,1256),(1324,1798,2130),(2202,2692,END)]
    for i,row in enumerate(firms):
        col,j = divmod(i,len(firms)//4)
        x,base,edge = geom[col]
        y = 2723+59*j
        color = TECH if row['industry']=='tech' else DRUG
        label = row['label']+('*' if row['seven']=='yes' else '')
        tip = put(x,y+17,label,48,585,INK,base-x-12)
        if base-tip > 58:
            rule(y,int(tip)+15,base-14,HAIR,3)
        n = int(row['former_aides'])
        tail = base+n*16
        d.rectangle((base,y-13,tail-1,y+13),fill=color)
        put(tail+13,y+18,n,'value',710,color,edge-tail-13)

    rule(3315,M,1350)
    rule(3315,1418,END)
    section(M,3389,3,f"Drugmakers have ex-aides of {drug['senators']} senators",1260)
    for j,(g,suffix,clr) in enumerate([(tech,'AI and tech firms',TECH),
                                      (seven,'starred firms*',TECH),(drug,'drugmakers',DRUG)]):
        y = 3450+j*72
        put(M,y+18,f"{g['companies']} {suffix}",'value',600,INK,495)
        start = 600
        tail = start+int(g['senators'])*11
        d.rectangle((start,y-17,tail-1,y+17),fill=clr)
        put(tail+20,y+22,g['senators'],64,725,clr)
    bosses = [p['passage'].split(' (')[0].split()[-1] for p in passages]
    section(1418,3389,4,f"{' and '.join(bosses)} in the lobbying reports",END-1418)
    for i,q in enumerate(passages):
        y = 3442 + i*124
        firm = q['firm'].split(',')[0].title()
        day = date.fromisoformat(q['posted'])
        put(1418,y,f"{firm} for {q['company']}  ·  {day:%b. %d, %Y}",'source',590,SEC,END-1418)
        s = q['passage']
        put(1418,y+62,'“'+s+'”','quote',610,INK,END-1418,mark=s.split(', ')[-1])
    rule(3650,color=OUTLINE,thickness=4)
    put(M,3711,'Counts are minimums. No interns, fellows or committee staff. No proof of contact with a former boss.',
        'note',540,SEC,2030)
    put(END,3711,'Sources  ·  U.S. Senate and LDA filings','source',560,SEC,772,True)
    return im


if __name__ == '__main__':
    card = draw()
    for path,im in [('CARD.png',card)] + [(f'preview{w}.png',card.resize((w,round(w*H/W)), Image.Resampling.LANCZOS))
                                         for w in [390,1000]]:
        if '--write' in sys.argv:
            im.save(ROOT/path)
        else:
            with Image.open(ROOT/path) as ref:
                if im.size != ref.size or ImageChops.difference(im,ref.convert('RGB')).getbbox():
                    sys.exit(path + ': pixels differ')
            print(path, '0 pixels differ')
    print('card: PASS')
