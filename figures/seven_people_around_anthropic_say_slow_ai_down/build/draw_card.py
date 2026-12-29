"""Draw the card directly from the tables and the page-one PDF detail."""
from pathlib import Path
from datetime import date
from functools import lru_cache
import sys
from PIL import Image,ImageFont,ImageDraw,ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parent))
from prepare import ROOT, TAB, rows, tables, validate, take

# Palette, grid and typography
PAPER,INK,SEC,MUT,LINE='#faf9f5','#141413','#4a4843','#69655d','#d9d4c9'
RUST,GREEN,MARK='#9a3e20','#2f6b4a','#ffe582'
W,L,R,Q,END=3000,96,2904,744,2494
SERIF='newsreader'
SANS='inter'
@lru_cache(None)
def font(size,weight=500,family=SANS):
    assert size>=40
    f=ImageFont.truetype(str(ROOT/'build/fonts'/(family+'.woff2')),size)
    f.set_variation_by_axes([weight,60] if family==SERIF else [32,weight])
    return f

def width(text,size,weight=500,family=SANS):
    return font(size,weight,family).getlength(text)

def fmt(day,year=False):
    dt=date.fromisoformat(day)
    m=dt.strftime('%b')+'.' if dt.month not in (5,6,7,9) else ('Sept.' if dt.month==9 else dt.strftime('%B'))
    return m+' '+str(dt.day)+(f', {dt.year}' if year else '')

def number(n):
    return 'zero one two three four five six seven eight nine ten'.split()[n]

def money(f):
    return (f"{f['company']} announced {f['first_sum']} for {f['group']} on {fmt(f['first_day'],True)}, "
            f"and another {f['second_sum']} on {fmt(f['second_day'])}. It says that the money can't be used to influence elections.")

def data():
    base,_,other,_=tables()
    facts=validate(rows(TAB/'facts.tsv'))
    people=rows(TAB/'speakers.tsv')
    year=max(a['day'] for a in people)[:4]
    season=[r for r in people if r['day'].startswith(year)]
    old,=[r for r in people if r not in season]
    company=facts['company']
    months=[date.fromisoformat(a['day']).strftime('%B') for a in season]
    initials=''.join(w[0]+'.' for w in facts['nation'].split())
    ai=take(r'of (AI) models',people[0]['quote'])
    head=[number(len(people)).title()+' people around '+company,'have one message: ','slow '+ai+' down.']
    sub=(number(len(season)).title()+' statements from '+months[0]+' to '+months[-1]+' '+year+
         '. '+old['who'].split()[-1]+' wrote in '+old['day'][:4]+', before joining '+company+'.')
    # Short phrases are substrings of the complete quotations in the original tables.
    advantage=take(r'(without sacrificing .*?) or the',other[0]['words'])
    against=take(r'(both .*)',other[1]['words'])
    wait=take(r'by (.*?), from',other[2]['words'])
    move=take(r'(from .*?), primarily',other[2]['words'])
    alone=other[4]['words'].split(',')[0]
    followup=facts['followup_title'].split(', ')[1]
    then=take(r'(you have to make it a global pause)',base[5]['the_sentence_after'])
    return dict(facts=facts,people=people,season=season,head=head,sub=sub,advantage=advantage,against=against,wait=wait,
                move=move,alone=alone,followup=followup,then=then,company=company,initials=initials,ai=ai)

class Card:
    def __init__(self):
        self.a=data()
        self.f=self.a['facts']
        self.im=Image.new('RGB',(W,4100),PAPER)
        self.d=ImageDraw.Draw(self.im)
        self.copy=[]
        self.bounds=[]
        self.rules=[]
        self.panels=iter(range(1,4))
    def line(self,y,x=L,end=R,color=LINE,w=4):
        self.rules.append((x,end,y))
        self.d.line((x,y,end,y),fill=color,width=w)
    def text(self,x,y,t,s,b=500,c=INK,align='l',family=SANS,limit=None,mark=False):
        f=font(s,b,family)
        length=f.getlength(t)
        if align=='r': x-=length
        if align=='m': x-=length/2
        box=self.d.textbbox((x,y),t,font=f,anchor='ls')
        assert box[0]>=L-15 and box[2]<=R+15 and box[1]>0,(box,t)
        if limit is not None: assert length<=limit+1,(t,s,length,limit)
        if mark:self.d.rectangle((x-5,y-s*.79,x+length+5,y+s*.185),fill=MARK)
        self.d.text((x,y),t,font=f,fill=c,anchor='ls')
        self.bounds.append((box,t))
        self.copy.append(t)
        return length
    def head(self):
        h=self.a['head']
        self.text(L,182,h[0],183,660,INK,family=SERIF)
        x=L+self.text(L,375,h[1],183,660,INK,family=SERIF)
        self.text(x,375,h[2],183,660,RUST,family=SERIF)
        self.text(L,484,self.a['sub'],60,500,SEC,limit=R-L)
        self.line(516,color=INK,w=6)
        self.text(L,588,str(next(self.panels))+'   The speakers',63,755)
        self.text(Q,588,'Their words',63,755)
        self.text(R,588,'Date and source',54,700,SEC,'r')
        self.line(616)
        return 616
    def quote(self,x,y,t,phrase,s,maxwidth,lines,leading,weight=500):
        # Keep marked phrases intact, minimize differences in line length.
        pre,rest=t.split(phrase,1)
        words=pre.split()+[phrase]+rest.split()
        if rest and rest[0] in ',.”':
            words=pre.split()+[phrase+rest.split()[0]]+rest.split()[1:]
        if pre=="“": words=[pre+words[1]]+words[2:]
        def runs(i,j):
            txt=' '.join(words[i:j])
            if phrase not in txt: return [(txt,weight,False)]
            l,r=txt.split(phrase,1)
            return [(p,b,h) for p,b,h in [(l,weight,False),(phrase,745,True),(r,weight,False)] if p]
        for size in range(s,47,-1):
            @lru_cache(None)
            def best(i,n):
                if n==0: return (0,[]) if i==len(words) else (float('inf'),[])
                choice=(float('inf'),[])
                for j in range(i+1,len(words)-n+2):
                    if n==1 and j!=len(words): continue
                    pieces=runs(i,j)
                    length=sum(width(v,size,b) for v,b,h in pieces)
                    if length>maxwidth:break
                    cost,tail=best(j,n-1)
                    score=cost+(maxwidth-length)**2*(.62 if n==1 else 1)
                    if score<choice[0]: choice=(score,[pieces]+tail)
                return choice
            score,out=best(0,lines)
            if out: break
        assert out,(t,s)
        assert ' '.join(''.join(u[0] for u in line) for line in out)==t
        if '--sizes' in sys.argv:print(t[:18],size, [''.join(u[0] for u in z) for z in out])
        off=len(self.copy)
        for i,line in enumerate(out):
            xx=x
            for v,b,h in line:
                xx+=self.text(xx,y+i*leading,v,size,b,mark=h)
        self.copy[off:]=[t]
        return size
    def house(self,y):
        self.text(L,y+61,self.f['chamber']+' hearing form',53,650,SEC)
        self.text(L,y+126,fmt(self.f['house_day'],True)+'  ·  p. '+self.f['page'],48,510,MUT)
        orig=Image.open(ROOT/'build/house-answer.png').convert('RGB')
        tint=Image.new('RGB',orig.size,'white')
        d=ImageDraw.Draw(tint)
        for x0,y0,x1,y1 in [(99,633,249,644.9),(205,645,386,657)]:
            d.rectangle(((x0-54)*8,(y0-627)*8,(x1-54)*8,(y1-627)*8),MARK)
        im=ImageChops.multiply(orig,tint)
        im=im.resize((R-Q,round((R-Q)*im.height/im.width)),Image.Resampling.LANCZOS)
        self.im.paste(im,(Q,y))
        self.copy.append(self.f['disclosure'])
        self.bounds.append(((Q,y,R,y+im.height),'House image'))
    def speaker(self,y,r):
        source=r['source']
        h,sz,n,dy={
            'S1':(201,81,2,86),'S2':(341,69,4,76),'S3':(372,79,1,84),
            'S4':(231,79,2,88),'S5':(340,68,4,76),'S6':(230,86,1,92),'S7':(276,73,3,82)
        }[source]
        b=y+83
        self.text(L,b,r['who'],70,760,limit=Q-L-40)
        for j,role in enumerate(r['role'].replace('|',' ' if source=='S6' else '|').split('|')):
            self.text(L,b+65+j*58,role,49 if source=="S6" else 52,530,SEC,limit=Q-L-25)
        day=fmt(r['day'],True)
        self.text(R,b-4,day,58,715,INK,'r',limit=R-END-18)
        for j,venue in enumerate(r['venue'].replace('|',' ' if source=='S3' else '|').split('|')):
            self.text(R,b+55+j*52,venue,48,520,SEC,'r',limit=R-END-8)
        t='“'+r['quote'].replace('“','‘').replace('”','’')+'”'
        if source=='S5':t=r['quote'].replace('"','“',1).replace('"','”')
        self.quote(Q,b+(22 if source=='S3' else 8 if source=='S6' else 0),t,r['mark'],sz,END-Q,n,dy)
        if source=='S3': self.house(y+157)
        if source=='S6':
            self.text(Q,y+172,'The next sentence   ·   “'+self.a['then']+'”',52,600,SEC,limit=END-Q)
            self.text(L,y+201,self.f['total']+' announced',48,680,SEC)
        y+=h
        if source!='S7': self.line(y)
        return y
    def lower(self,y):
        a,f=self.a,self.f
        self.line(y,color=INK,w=6)
        x=L+self.text(L,y+95,str(next(self.panels))+'   '+a['company']+' delayed training its next model by ',83,745)
        self.text(x,y+95,a['wait'],97,670,GREEN,family=SERIF,limit=R-x)
        # One linear calendar. The line begins on September 1 and leaves a small
        # margin beyond the final event for the two December labels.
        start=date.fromisoformat(a['season'][0]['day']).replace(day=1)
        stop=date.fromisoformat(a['season'][-1]['day']).replace(day=15)
        def pos(day):
            return round(L+(R-L)*(date.fromisoformat(day)-start)/(stop-start))
        axis=y+297
        self.line(axis,color=SEC,w=5)
        for i in range((stop-start).days+1):
            xx=L+round((R-L)*i/(stop-start).days)
            self.d.line((xx,axis,xx,axis+(18 if i%7==0 else 9)),MUT,3)
        locs=[390,1290,1810,2180,2508,2788]
        for r,anchor in zip(a['season'],locs,strict=True):
            label=r['who'].split()[-1]
            if r['source']=='S1': label+='’s essay'
            if r['source']=='S2': label+='’s speech'
            self.text(anchor,y+179,label,66,685,align='m')
            self.text(anchor,y+235,fmt(r['day']),55,590,SEC,'m')
            xx=pos(r['day'])
            stem=xx if abs(xx-anchor)<85 else anchor
            if r['source']=='S5': stem+=54
            self.d.line([(stem,y+249),(stem,y+268),(xx,y+268),(xx,axis)],SEC,5)
            self.d.ellipse((xx-10,axis-10,xx+10,axis+10),fill=INK)
        xx=pos(f['followup'])
        self.d.ellipse((xx-22,axis-22,xx+22,axis+22),fill=GREEN)
        z=L+self.text(L,y+383,fmt(f['followup'],True)+'    ',61,730,GREEN)
        z+=self.text(z,y+383,'In '+a['followup']+', '+a['people'][0]['who'].split()[-1]+' said pretraining moved '+a['move']+'.',60,575,SEC,limit=xx-z-40)
        self.d.line([(round(z)+32,y+360),(xx,y+360),(xx,axis)],GREEN,5)
        y+=424
        self.line(y,color=INK,w=6)
        mid,x2=1460,1530
        who=a['people'][0]['who'].split()[-1]
        self.text(L,y+80,str(next(self.panels))+'   But not '+a['company']+' alone',74,745)
        self.text(L,y+158,who+' on '+f['platform']+'   ·   '+fmt(f['x_local'],True)+' (Central time)',55,660,SEC)
        self.text(x2,y+158,who+'’s first essay   ·   '+fmt(f['essay'],True),55,660,SEC)
        self.quote(L,y+243,'“'+a['alone']+'”',a['alone'],70,mid-L,1,75)
        self.quote(x2,y+243,'“'+a['advantage']+'”',a['advantage'],70,R-x2,1,75)
        self.text(L,y+315,'The exception was a global, verifiable pause',57,520,SEC,limit=mid-L)
        self.text(L,y+380,'with '+f['country']+'. '+who+' saw little chance of it.',57,520,SEC,limit=mid-L)
        self.text(x2,y+315,'If leading labs slow down together, '+who+' says,',57,520,SEC,limit=R-x2)
        self.text(x2,y+380,'they gain time for safety and keep the '+a['initials']+' ahead.',57,520,SEC,limit=R-x2)
        self.d.line((1494,y+108,1494,y+384),LINE,4)
        return y+417
    def foot(self,y):
        self.line(y,color=INK,w=5)
        a=self.a
        self.text(L,y+72,'Each spoke for themself. Some want a slower pace. Others want a pause.',60,725,limit=R-L)
        self.text(L,y+140,a['people'][0]['who'].split()[-1]+' called stopping or pausing '+a['ai']+' “'+a['against']+'” ('+fmt(self.f['followup'],True)+').',55,540,SEC,limit=R-L)
        first,last=money(self.f).split('. It says')
        self.text(L,y+200,first+'.',51,525,SEC,limit=R-L)
        self.text(L,y+255,'It says'+last,51,525,SEC,limit=R-L)
        end=y+255
        self.text(R,end,'Roles and funding   ·   '+a['company']+'’s prospectus and announcements',45,535,MUT,'r')
        return end+46
    def draw(self):
        y=self.head()
        for r in self.a['people']:y=self.speaker(y,r)
        self.main=y
        h=self.foot(self.lower(y))
        for i,(box,t) in enumerate(self.bounds):
            for x,end,y in self.rules:
                if box[2]>x and box[0]<end and box[1]-5<y<box[3]+5:
                    raise ValueError(('rule crosses text',box,t,y))
            for b,v in self.bounds[:i]:
                if min(b[2],box[2])-max(b[0],box[0])>4 and min(b[3],box[3])-max(b[1],box[1])>4:
                    raise ValueError(('overlap',box,t,b,v))
        assert 3000<=h<=3750 and self.main-516>h/2
        assert max(b[3] for b,_ in self.bounds)<h-20
        return self.im.crop((0,0,W,h))

def renders():
    c=Card()
    im=c.draw()
    print('CARD',im.size,sum(any(ch.isalnum() for ch in w) for w in ' '.join(c.copy).split()),'words and numbers including sources and PDF')
    yield 'CARD.png',im
    for size in (390,1000):
        yield 'preview'+str(size)+'.png',im.resize((size,round(im.height*size/im.width)),Image.Resampling.LANCZOS)

def check(write=False):
    for path,im in renders():
        if write:im.save(ROOT/path)
        with Image.open(ROOT/path) as stored:
            assert im.size==stored.size and ImageChops.difference(stored,im).getbbox() is None,'changed pixels in '+path
    print('card: PASS')

if __name__=='__main__': check('--write' in sys.argv)
