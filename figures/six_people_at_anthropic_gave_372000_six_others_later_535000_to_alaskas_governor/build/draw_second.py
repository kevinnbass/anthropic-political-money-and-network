"""python3 -IB build/draw_second.py OUT.png : draws the comparison out of the tables of this page: the gifts of the twenty until and after August 3, 2026."""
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
G=[g for g in rows('every_gift_on_the_map.tsv')]; list_a={p['person'] for p in rows('the_people.tsv') if p['group']=='Anthropic'}; D='2026-08-03'
def part(anthropic,after): g=[x for x in G if (x['person'] in list_a)==anthropic and (x['day']>D)==after]; return sum(float(x['dollars']) for x in g),len({x['person'] for x in g})
A0,A1,B0,B1=part(True,False),part(True,True),part(False,False),part(False,True)
assert B1==(535000,6) and A0==(372000,6) and A1==(0,0) and sum(x[0] for x in (A0,A1,B0,B1))==1209600; last=max(x['day'] for x in G if x['person'] in list_a); assert last=='2026-05-07'
raw=[l.split('\t') for l in (ROOT/'tables/the_whole_count.tsv').read_text().rstrip('\n').split('\n')]; late=next(l for l in raw if l[0]=='all after August 3'); assert int(late[3])==6 and float(late[4])==B1[0] and late[5]=='0'      # two columns there have the same name: read by place
word={6:'six'}; others=len({x['person'] for x in G}-list_a); assert (len(list_a),others)==(6,13)
c=Card(3440); y=c.title('The candidate said no to Anthropic employees.',f'Then {word[B1[1]]} others gave {usd(B1[0])}.',"Gifts to Jonathan Kreiss-Tomkins, a Democrat, now governor of Alaska")
bw=676; gap=30; H=1180; top=y+640; base=top+H+20; x2=R-2*bw-gap; TINT='#dcb9a9'
for x,h,s1,s2 in ((L,'People who list Anthropic','',''),(x2,'The others around them','at AI safety groups, a grant giver,','Jane Street, Adobe and elsewhere')):
    c.text(x,y+190,h,sans(104,700)); c.text(x,y+306,s1,sans(80),SECOND); c.text(x,y+406,s2,sans(80),SECOND)
for x,(d,n),color,when in ((L,A0,TINT,'until Aug. 3'),(L+bw+gap,A1,RUST,'after Aug. 3'),(x2,B0,TINT,'until Aug. 3'),(x2+bw+gap,B1,RUST,'after Aug. 3')):
    h=H*d/B1[0]; h and c.bar(x,base-h,x+bw,base,color); c.text(x+bw/2,base-h-44,usd(d),serif(210 if d==0 else 138),RUST if color==RUST else INK,'ms')
    c.text(x+bw/2,base+112,when,sans(92,650),RUST if color==RUST else INK,'ms'); c.text(x+bw/2,base+218,f'{n} people' if n else 'nobody',sans(86),SECOND,'ms')
for x in (L,x2): c.bar(x,base,x+2*bw+gap,base+6,INK)
y=base+218+190
c.text(L,y,'Aug. 3, 2026: "I think I\'m going to avoid support from any other',sans(86,600)); c.text(L,y+112,'Anthropic employees," the Anchorage Press quoted the candidate.',sans(86,600))
c.text(L,y+252,f'After that day {int(late[7]):,} others gave {usd(float(late[8]))}.',sans(86),SECOND); c.text(L,y+364,'The six at Anthropic had last given in May.',sans(86),SECOND); print('text ends',y+252,'foot',c.h-318)
c.foot("Each person's own money, not the employer's. No report says who asked.","The 19 were picked after I saw the gifts. Source: Alaska's campaign reports."); c.save()
