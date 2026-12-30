"""python3 -IB build/draw_second.py OUT.png : draws the comparison out of the tables of this page: which of the eleven gave to which attorney general."""
import csv,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
def rows(n): return list(csv.DictReader((ROOT/'tables'/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
PAPER,INK,SECOND,MUTED,PALE,RUST,GRAY='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#a5a096'
S=2      # everything is drawn twice as large and made smaller at the end: smooth edges
W=3200; L=144; R=W-L
def font(kind,size,weight):
    f=ImageFont.truetype(str(ROOT/f'build/fonts/{kind}.woff2'),round(size*S)); f.set_variation_by_axes([weight,72] if kind=='newsreader' else [min(32,max(14,size/4)),weight]); return f
def serif(size,weight=650): return font('newsreader',size,weight)
def sans(size,weight=450): return font('inter',size,weight)
def usd(x): return f'${round(x):,}'
class Card:
    def __init__(self,h): self.h=h; self.i=Image.new('RGB',(W*S,h*S),PAPER); self.d=ImageDraw.Draw(self.i)
    def text(self,x,y,s,f,fill=INK,anchor='ls'):      # y is the line the letters stand on
        b=self.d.textbbox((x*S,y*S),s,font=f,anchor=anchor); assert b[0]>=(L-12)*S and b[2]<=(R+12)*S and b[3]<=self.h*S,('too wide',s,b[0]/S,b[2]/S)
        self.d.text((x*S,y*S),s,font=f,fill=fill,anchor=anchor); return b[2]/S
    def bar(self,x0,y0,x1,y1,fill): self.d.rectangle((round(x0*S),round(y0*S),round(x1*S)-1,round(y1*S)-1),fill=fill)
    def dot(self,x,y,r,fill): self.d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=fill)
    def title(self,a,b,sub,ca=INK,cb=RUST):      # two lines of the same size, as large as the width lets them
        z=236
        while max(serif(z).getlength(t) for t in (a,b))>(R-L)*S: z-=2
        y=60+z*.86; self.text(L,y,a,serif(z),ca); y+=z*1.04; self.text(L,y,b,serif(z),cb); y+=z*.36+92; self.text(L,y,sub,sans(88),SECOND); return y
    def foot(self,a,b):
        self.bar(L,self.h-318,R,self.h-314,PALE); self.text(L,self.h-200,a,sans(82,650)); self.text(L,self.h-84,b,sans(82),MUTED)
    def save(self): self.i.resize((W,self.h),Image.LANCZOS).save(sys.argv[1])
G=[g for g in rows('every_gift_on_the_map.tsv') if g['receiver']!='Phil Weiser']; P={p['person']:p for p in rows('the_people.tsv')}
AG=[('Rob Bonta','California'),('Letitia James','New York'),('Kwame Raoul','Illinois')]
gave={n:{g['person'] for g in G if g['receiver']==n} for n,_ in AG}; money={n:sum(float(g['dollars']) for g in G if g['receiver']==n) for n,_ in AG}; total=sum(money.values())
who=sorted(set().union(*gave.values()),key=lambda p:(-sum(p in gave[n] for n in gave),p)); assert len(who)==11 and total==215500
E={r['test']:r for r in rows('everybody_in_the_three_campaigns.tsv')}; ever={n:set(E[f'people by name, {n}, since January 2025']['which'].split()) for n in gave}
allthree=E['gave to all three, any sum']; assert allthree['people']=='2' and set(allthree['which'].split())=={p for p in who if all(p in gave[n] for n in gave)}
assert [(n,p) for n in gave for p in ever[n]-gave[n]]==[('Letitia James','D')]      # an earlier gift, in March, that the page leaves out: the foot says it
a=sum(P[p]['group']=='Anthropic' for p in who); assert a==7
c=Card(3190); y=c.title('Three attorneys general, three AI safety laws.',f'Eleven people gave them {usd(total)}.',"Each column is one person. Rust: gave in 2026. Pale: no gift counted.")
r=104; step=(R-L-2*r)/10; y+=70
for n,state in AG:
    x=c.text(L,y+190,n,serif(170)); c.text(x+44,y+190,state,sans(96),SECOND); c.text(R,y+190,usd(money[n]),serif(230),RUST,'rs')
    yy=y+190+92+r
    for i,p in enumerate(who):
        X=L+r+i*step; c.dot(X,yy,r,RUST if p in gave[n] else PALE)
    y=yy+r+70
c.text(L,y+130,'Seven of the eleven list Anthropic. Four do not.',sans(86,600))
c.text(L,y+246,"Of everybody in the three campaigns' reports since January 2025",sans(86),SECOND); c.text(L,y+352,'two people gave to all three: the first two columns.',sans(86),SECOND); c.text(L,y+458,"New York's and Illinois' laws start January 1, 2027.",sans(86),SECOND); print('text ends',y+352,'foot',c.h-318)
c.foot("Each person's own money, not the employer's. No report says who asked.",'One pale dot gave James $9,000 in March, left out here. Source: state files.'); c.save()
