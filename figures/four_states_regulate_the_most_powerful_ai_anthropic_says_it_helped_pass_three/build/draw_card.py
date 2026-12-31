"""Draw from local evidence. Run with --write to replace the three PNGs."""
import csv, sys, re
from collections import Counter
from datetime import date
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops

ROOT = Path(__file__).resolve().parents[1]
W,H,M = 3000,3750,94
RIGHT = W-M
PAPER, INK, SECOND, MUTED = '#faf9f5','#141413','#4a4843','#68645b'
HAIR, UNIT, SOFT = '#e1dcd0','#b8b2a4','#eeebe2'
RUST, SIGNED, MARK = '#9a3e20','#2f6b4a','#ffe581'
FONTS = {'serif': 'newsreader.woff2', 'sans': 'inter.woff2'}
STATUS = ['Became law','Vetoed','In committee','Introduced','Replaced by another bill','Did not pass']
ROLE='anthropic_says_it_helped_pass'
RESULT='what_became_of_it'
DAY='day_signed_or_vetoed'

def table(name):
    with (ROOT/'tables'/(name+'.tsv')).open(encoding='utf-8',newline='') as file:
        return list(csv.DictReader(file,delimiter='\t',quoting=csv.QUOTE_NONE))

B,L,V,Q,P=(table(n) for n in ('the_bills','the_four_laws','who_stood_where','quotations','report_lines'))
R,OLD,SCOPE=(table(n)[0] for n in ('revenue','previous_law','scope'))
with (ROOT/'sources.tsv').open() as f:
    SOURCES={r['source_id']:r for r in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE)}
ABBR={r['state']:r['abbreviation'] for r in table('states')}
STATES=Counter(b['state'] for b in B)
LAW={l['state']:l for l in L}
CLAIM=[l['state'] for l in L if l[ROLE]=='yes']
OTHER=next(s for s in LAW if s not in CLAIM)
ORDER=sorted(STATES,key=lambda s:(s not in LAW, -STATES[s], s))
EVENTS=sorted([b for b in B if b[DAY]],key=lambda b:b[DAY])
NY=OLD['state']
CA,IL=[s for s in CLAIM if s!=NY]
A,O=V[0]['who'],next(r['who'] for r in V if r['words'].startswith(Q[3]['words'].split()[0]))
LEDGER=SOURCES[R['source_id']]['what'].split(',')[0]
NUM='zero one two three four five six seven eight nine ten'.split()
HEAD=(f'{NUM[len(L)].capitalize()} states regulate the strongest AI.',f'{A} says it helped pass {NUM[len(CLAIM)]}.')
ALSO=f'{O} says it supported the same {NUM[len(CLAIM)]}.'
def dollars(n):
    return f'${n/10**9:g} billion' if n>=10**9 else f'${n/10**6:g} million'
LIMIT,={int(l['revenue_line_dollars']) for l in L}
SHARED=dollars(LIMIT)
def bills(s):
    return sorted([b for b in B if b['state']==s],key=lambda b:(STATUS.index(b[RESULT]), b[DAY],b['bill'].split()[0], int(b['bill'].split()[1])))
def excerpt(l):
    return re.search(r'revenues in excess of (?:five hundred million dollars|\$[\d,]+)',l['the_line_in_the_laws_own_words'])[0]
def shortname(name):
    return ''.join(x[0] for x in name.split() if x!='&') if '&' in name else name
def positions():
    # The two companies name the RAISE Act without specifying a version.
    groups={}
    for v in V:
        if v['what_it_is']=='AI company' and v['law']==V[0]['law']:
            for s in CLAIM:
                groups.setdefault(v['who'],{})[s]=v['side']
        if v['what_it_is']=='trade group':
            s=next(l['state'] for l in L if v['law']==l['bill'])
            groups.setdefault(shortname(v['who']),{})[s]=v['side']
    return groups

@lru_cache(None)
def font(size,weight,serif):
    f=ImageFont.truetype(str(ROOT/'build'/'fonts'/FONTS['serif' if serif else 'sans']),size)
    f.set_variation_by_axes([weight,62] if serif else [32,weight])
    return f


class Page:
    def __init__(self):
        self.image=Image.new('RGB',(W,H),PAPER)
        self.d=ImageDraw.Draw(self.image)
        self.labels=[]
        self.boxes=[]
        self.plotted=[]
        self.panel=0
    def space(self,x0,y0,x1,y1,s):
        if min(x0,y0)<0 or x1>W or y1>H:
            raise ValueError(f'Clipping {s}')
        for a,b,c,d,t in self.boxes:
            if max(x0,a)<min(x1,c) and max(y0,b)<min(y1,d):
                raise ValueError(f'Overlap: {t} / {s}')
        self.boxes.append((x0,y0,x1,y1,s))
    def text(self,x,y,s,size,weight=500,col=INK,align='l',serif=False,maxw=None,mark=None,minimum=48):
        s=str(s)
        f=font(size,weight,serif)
        if maxw:
            while f.getlength(s)>maxw:
                size-=1
                f=font(size,weight,serif)
        if size<minimum:
            raise ValueError(f'Small type {s} {size}')
        dx=round({'l':0,'r':-f.getlength(s),'m':-f.getlength(s)/2}[align])
        x+=dx
        bb=f.getbbox(s,anchor='ls')
        self.space(x+bb[0],y+bb[1],x+bb[2],y+bb[3],s)
        if mark:
            i=s.index(mark)
            left=x+round(f.getlength(s[:i]))
            right=x+round(f.getlength(s[:i+len(mark)]))
            self.d.rectangle((left-3,y-round(size*.76),right+2,y+round(.12*size)),MARK)
        self.d.text((x,y),s,font=f,fill=col,anchor='ls')
        self.labels.append((self.panel,size,s))
        return x+round(f.getlength(s))
    def rule(self,y,x=M,x2=RIGHT,col=HAIR,w=3):
        self.d.rectangle((x,y,x2,y+w-1),fill=col)
    def heading(self,n,x,y,end,s):
        self.panel=n
        self.rule(y,x,end,INK,5)
        self.text(x,y+83,n,70,750)
        self.text(x+74,y+83,s,70,705,maxw=end-x-74)
    def band(self,x,y,width,status,h=19):
        color={STATUS[0]:SIGNED,STATUS[1]:INK}.get(status,UNIT)
        self.rule(y,x,x+width-1,color,h)
        if status==STATUS[1]:
            for u in range(x+2,x+width-h,17):
                self.d.line((u,y+h-1,u+h-1,y),fill=PAPER,width=5)
    def masthead(self):
        self.text(M,143,HEAD[0],150,650,serif=True,maxw=W-2*M)
        self.text(M,315,HEAD[1],175,650,RUST,serif=True,maxw=W-2*M)
        self.text(M,436,f'{len(B)} bills on frontier AI in {len(STATES)} states, {SCOPE["first_year"]} through {SCOPE["through"]}.',72,510,SECOND,maxw=W-2*M)
    def chart(self):
        n=sum(b[RESULT]==STATUS[0] for b in B)
        self.heading(1,M,482,RIGHT,f'{NUM[n].capitalize()} bills became law in {NUM[len(L)]} states')
        v=sum(b[RESULT]==STATUS[1] for b in B)
        for x,cat,label in [(1540,STATUS[0],f'{n} signed'),(2010,STATUS[1],f'{v} vetoed'),(2465,None,f'{len(B)-n-v} others')]:
            self.band(x,531,102,cat,23)
            self.text(x+127,561,label,57,620,SIGNED if cat==STATUS[0] else SECOND)
        start=618
        pitch=(RIGHT-start)/max(STATES.values())
        for i,s in enumerate(ORDER):
            top=s in LAW
            y=656+i*122 if top else 1132+(i-len(L))*84
            color=RUST if s in CLAIM else INK
            self.text(M,y+(20 if top else 6),s,76 if top else 58,740 if top else 565,color,maxw=391)
            self.text(566,y+(20 if top else 6),STATES[s],73 if top else 59,700,INK if top else SECOND,'r')
            for j,b in enumerate(bills(s)):
                x=round(start+pitch*j)
                st=b[RESULT]
                strong=st in STATUS[:2]
                self.band(x,y+(13 if top else 8),round(pitch)-12,st,30 if strong else (21 if top else 14))
                label=b['bill'].replace(' ','')
                self.text(round(x+pitch/2)-6,y,label,59 if strong else 52,
                          790 if strong else 540,SIGNED if st==STATUS[0] else INK if strong else SECOND,'m',maxw=pitch-20)
                self.plotted.append((s,b['bill'],st))
            if top and i<len(L)-1: self.rule(y+63)
            if s==OTHER:
                self.text(880,y+14,f'{A}’s sentence doesn’t name it.',59,520,SECOND)
                self.rule(y+57)
        self.history()
    def history(self):
        x=1565
        self.d.rectangle((x,1110,RIGHT,2348),SOFT)
        totals=Counter(b[RESULT] for b in EVENTS)
        title=f'{NUM[totals[STATUS[1]]].capitalize()} veto, then {NUM[totals[STATUS[0]]]} signatures'
        self.text(x+58,1228,title,88,655,serif=True,maxw=RIGHT-x-105)
        self.d.line((x+85,1323,x+85,2188),fill=UNIT,width=6)
        old=dollars(int(OLD['compute_dollars']))
        audit=re.search(r'from (\d{4})', LAW[IL]["what_the_revenue_line_decides"])[1]
        raise_name=re.search(r'\(([A-Z]+)\) (Act)',LAW[NY]['law'])
        notes={(CA,'Vetoed'):'Governor’s veto',
               (CA,'Became law'):'Large developers publish safety plans',
               (NY,True):f'Over {old} in computing costs',
               (NY,False):f'{raise_name[1]} {raise_name[2]} switches to revenue',
               (OTHER,'Became law'):'Anonymous reporting for employees',
               (IL,'Became law'):f'Yearly outside audits from {audit}'}
        for i,b in enumerate(EVENTS):
            y=1344+i*173
            st=b['state']
            ink=SIGNED if b[RESULT]==STATUS[0] else INK
            t=date.fromisoformat(b[DAY]).strftime('%m/%d/%Y')
            if ink==SIGNED:
                self.d.ellipse((x+62,y-44,x+108,y+2),fill=SIGNED)
            else:
                for delta in [-1,1]:
                    self.d.line((x+65,y-21+delta*20,x+105,y-21-delta*20),fill=INK,width=12)
            self.text(x+148,y,t,56,550,SECOND,maxw=320)
            self.text(x+510,y,st,62,710,maxw=375)
            self.text(RIGHT-52,y,b['bill'].replace(' ',''),60,755,ink,'r',maxw=275)
            key=(st, b[DAY]==LAW[NY]['signed'].split()[0] if st==NY else b[RESULT])
            self.text(x+148,y+70,notes[key],58,485,SECOND,maxw=RIGHT-x-180)
    def revenue(self):
        self.heading(2,M,2394,RIGHT,f'All {NUM[len(L)]} laws use a {SHARED} annual revenue test')
        for j,s in enumerate([CA,NY,IL,OTHER]):
            y=2575+76*j
            self.text(M,y,s,58,710,RUST if s in CLAIM else INK)
            excerpted=excerpt(LAW[s])
            self.text(470,y,'“'+excerpted+'”',57,490,mark=excerpted.split('excess of ')[1],maxw=1330)
            if j!=len(L)-1:self.rule(y+21,M,1795)
        x=1920
        r=int(R['dollars'])
        for j,(n,label) in enumerate([(LIMIT,'Threshold'),(r,A+', '+R['year'])]):
            y=2570+j*156
            self.text(x,y,label,59,560,SECOND,maxw=478)
            self.text(RIGHT,y,dollars(n),85,655,INK,'r',True,maxw=469)
            self.rule(y+28,x,x+round((RIGHT-x)*n/r)-1,INK if j else MUTED,47)
        exponent=re.search(r'10\^(\d+)',L[0]['second_line_computing_power'])
        power=exponent[0].split('^')[0]+exponent[1].translate(str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹'))
        self.text(M,2900,f'Extra duties apply when training also exceeds {power} operations.',54,540,SECOND,maxw=RIGHT-M)
    def proof(self):
        edge=1485
        self.heading(3,M,2950,edge,f'{A}’s account')
        ratio=(edge-M-10)/max(int(p['width']) for p in P)
        for i,p in enumerate(P):
            im=Image.open(ROOT/'data'/p['file']).convert('RGB')
            im=im.resize(tuple(round(v*ratio) for v in im.size),Image.Resampling.LANCZOS)
            x,y=M,3062+i*94
            if p['marked']=='yes':
                im=ImageChops.multiply(im,Image.new('RGB',im.size,MARK))
            self.space(x,y,x+im.width,y+im.height,p['words'])
            self.image.paste(im,(x,y))
            self.labels.append((self.panel,round(ratio*80),p['words']))
        self.text(M,3500,f'{SOURCES[P[0]["source_id"]]["what"]}, pp. {P[0]["page"]}–{P[-1]["page"]}.',51,590,SECOND,maxw=edge-M)
    def matrix(self):
        x=1560
        self.heading(4,x,2950,RIGHT,ALSO)
        cols=[CA,NY,IL,OTHER]
        xs=[x+600+210*j for j in range(len(cols))]
        self.text(x,3110,'+  For     −  Against',51,660,SECOND)
        for mid,s in zip(xs,cols):
            self.text(mid,3110,ABBR[s],54,710,RUST if s in CLAIM else INK,'m',maxw=184,minimum=40)
        for i,(who,row) in enumerate(positions().items()):
            y=3171+i*58
            self.rule(y-44,x,RIGHT,w=2)
            self.text(x,y,who,49,640,maxw=475)
            for mid,s in zip(xs,cols):
                v=row.get(s)
                if not v:
                    continue
                self.text(mid,y+4,'+' if v=='for' else '−',69,740,INK,'m')
                if 'unless' in v:
                    self.text(mid+22,y-1,'*',49,565)
        self.text(x,3525,'* Unless amended.   Blank = no position shown.',48,525,SECOND)
    def foot(self):
        self.panel=0
        self.rule(3556,M,RIGHT,INK,4)
        d=[date.fromisoformat(t) for t in LAW[NY]['signed'].split(' and ')]
        self.text(M,3625,f'“Helped pass” is {A}’s claim. {NY}’s {d[1]:%B %Y} law replaced its {d[0]:%B %Y} law.',55,565,maxw=RIGHT-M)
        self.text(M,3700,f'State legislation  ·  {SCOPE["missing_texts"]} bill texts unavailable  ·  {LEDGER} (revenue)  ·  {Q[3]["who"]}  ·  Trade group testimony',48,545,SECOND,maxw=RIGHT-M,minimum=40)
    def compose(self):
        self.masthead()
        self.chart()
        self.revenue()
        self.proof()
        self.matrix()
        self.foot()
        return self
    def sizes(self):
        yield 'CARD.png',self.image
        for width in (390,1000):
            yield f'preview{width}.png',self.image.resize((width,round(H*width/W)),Image.Resampling.LANCZOS)
    def check(self):
        for fn,im in self.sizes():
            other=Image.open(ROOT/fn)
            if im.size!=other.size or im.mode!=other.mode or ImageChops.difference(im,other).getbbox():
                raise ValueError('Pixel mismatch: '+fn)
if __name__=='__main__':
    page=Page().compose()
    if '--write' in sys.argv:
        for fn,im in page.sizes():
            im.save(ROOT/fn)
    page.check()
    print('card: PASS')
