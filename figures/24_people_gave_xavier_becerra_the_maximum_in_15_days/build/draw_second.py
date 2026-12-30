"""python3 -IB build/draw_second.py OUT.png : draws the first picture out of the tables of this page: how many people had given Becerra $39,200, day by day, the circle and everybody else."""
import csv,sys,datetime as dt,collections as C
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent; T=str(ROOT/'tables')+'/'; FN=str(ROOT/'build/fonts')+'/'
def f(s,w,serif=False):
    x=ImageFont.truetype(FN+('newsreader.woff2' if serif else 'inter.woff2'),s); x.set_variation_by_axes([w,48] if serif else [26,w]); return x
rd=lambda n:list(csv.DictReader(open(T+n),delimiter='\t',quoting=csv.QUOTE_NONE)); D=dt.date; iso=D.fromisoformat
INK,SEC,RUST,BLUE,BG,GR='#141413','#5a5750','#9a3e20','#1d4e6b','#faf9f5','#b3aea2'
W=3600; N={r['what']:r['number'] for r in rd('the_counts.tsv')}
def new(h): im=Image.new('RGB',(W,h),BG); return im,ImageDraw.Draw(im,'RGBA')
def head(d,a,b,sub):
    d.text((100,40),a,font=f(208,600,True),fill=INK); d.text((100,272),b,font=f(208,600,True),fill=RUST)
    for i,t in enumerate(sub): d.text((100,556+i*88),t,font=f(68,480),fill=SEC)
    y=556+len(sub)*88+24; d.line((100,y,3500,y),fill=INK,width=5); return y
def foot(im,d,y,bold,L):
    d.line((100,y,3500,y),fill=INK,width=5); d.text((100,y+28),bold,font=f(72,720),fill=INK)
    for i,t in enumerate(L):
        assert f(56,470).getlength(t)<=3400,(t,f(56,470).getlength(t)); d.text((100,y+136+i*80),t,font=f(56,470),fill=SEC)
    im=im.crop((0,0,W,y+136+len(L)*80+50)); im.save(sys.argv[1]); print(im.size)
RULE=['The circle: people who list an AI company, a group around AI safety or effective altruism, or Jane Street, or who had','already given $1,000 or more to both Alex Bores and Scott Wiener, the authors of the AI laws of New York and California.']
SRC='Source: California Secretary of State, all campaign reports, as of December 12, 2026.'
OWN="Each person's own money, not the employer's. No record says who asked."
Z=rd('when_each_person_had_given_39200_dollars.tsv'); ci=[iso(r['day_the_sum_reached_39200']) for r in Z if r['person']]; ot=[iso(r['day_the_sum_reached_39200']) for r in Z if not r['person']]
assert len(ci)==24 and len(ot)==35 and min(ci)==D(2026,5,18) and sum(x<D(2026,5,18) for x in ot)==22
gap=(D(2026,5,18)-D(2025,4,2)).days; print('days before',gap)
im,d=new(5000); y=head(d,'For 13 months, not one.','Then 24 in 15 days.',["How many people had given Xavier Becerra, California's next governor, the legal maximum",'of $39,200. Red: a circle of donors around AI safety. Blue: everybody else.'])
x0,x1,yt,yb=110,2920,y+130,y+1850; d0,d1=D(2025,4,1),D(2026,6,2); X=lambda t:x0+(t-d0).days/(d1-d0).days*(x1-x0); Y=lambda v:yb-v/36*(yb-yt)
def st(L):
    p=[(x0,yb)]
    for i,t in enumerate(sorted(L)): p+=[(X(t),Y(i)),(X(t),Y(i+1))]
    return p+[(x1,Y(len(L)))]
xs=X(D(2026,5,18)); d.rectangle((xs,yt-60,x1,yb),fill=(243,230,220,190))
for L,c,a in ((ot,BLUE,(29,78,107,40)),(ci,RUST,(154,62,32,90))): p=st(L); d.polygon(p+[(x1,yb)],fill=a)
d.line((x0,yb,x1,yb),fill=INK,width=6); d.line(st(ot),fill=BLUE,width=20,joint='curve'); d.line(st(ci),fill=RUST,width=26,joint='curve')
for yy,m,t in ((2025,4,'April 2025'),(2025,7,'July'),(2025,10,'Oct.'),(2026,1,'Jan. 2026'),(2026,4,'April')):
    q=X(D(yy,m,1)); d.line((q,yb,q,yb+22),fill=INK,width=4); d.text((q,yb+34),t,font=f(60,560),fill=INK)
d.line((xs,yt-60,xs,yb),fill=INK,width=9)
d.text((xs-46,yt+60),'From May 18, 2026,',font=f(84,700),fill=INK,anchor='rs'); d.text((xs-46,yt+168),'the last 15 days before',font=f(84,560),fill=INK,anchor='rs'); d.text((xs-46,yt+276),'the primary',font=f(84,560),fill=INK,anchor='rs')
d.text((x0+60,yt+900),f'{gap} days:',font=f(100,700),fill=RUST,anchor='ls'); d.text((x0+60,yt+1040),'nobody from the circle',font=f(124,600,True),fill=RUST,anchor='ls')
for v,c,n,a,b in ((35,BLUE,'35','everybody else,','22 before May 18'),(24,RUST,'24','the circle,','0 before May 18')):
    d.text((x1+36,Y(v)+10),n,font=f(230,600,True),fill=c,anchor='lm'); d.text((x1+36,Y(v)+160),a,font=f(62,660),fill=c,anchor='lm'); d.text((x1+36,Y(v)+236),b,font=f(62,560),fill=c,anchor='lm')
y=yb+170; d.line((100,y,3500,y),fill=INK,width=5); d.text((100,y+26),'Who the 24 are',font=f(94,740),fill=INK)
P={r['person']:r['employer_on_the_latest_gifts'] for r in rd('the_people.tsv')}; c24=[P[r['person']] for r in Z if r['person']]; k=C.Counter(c24); assert k['Anthropic']==12
bw=108
for i in range(12): d.rectangle((100+i*bw,y+176,100+i*bw+92,y+286),fill=RUST)
d.text((100+12*bw+16,y+231),'12 list Anthropic',font=f(72,720),fill=RUST,anchor='lm')
want=['OpenAI','Google DeepMind','Trajectory Labs','AI Futures Project','AI Lab Watch','80,000 Hours','Effective Ventures','Constellation Bio','Academia.edu','ZIP','Protective Equipment','no employer']
nm=lambda e:{'Not Employed':'no employer','Effective Ventures US':'Effective Ventures','ZIP, Inc.':'ZIP','Protective Equipment, Inc.':'Protective Equipment'}.get(e,e)
assert sorted(map(nm,(e for e in c24 if e!='Anthropic')))==sorted(want),sorted(map(nm,(e for e in c24 if e!='Anthropic')))
for i,w in enumerate(want):
    cx,cy=100+(i%3)*760,y+392+(i//3)*96; d.rectangle((cx,cy-24,cx+48,cy+24),fill='#c98a6f'); d.text((cx+70,cy),w,font=f(62,600),fill=INK,anchor='lm')
X2=2500; d.text((X2,y+346),'$10,000 or more, same 15 days',font=f(60,700),fill=INK,anchor='lm')
w=520
d.rectangle((X2,y+400,X2+w,y+490),fill=RUST); d.text((X2+w+24,y+445),'12 at Anthropic',font=f(58,700),fill=RUST,anchor='lm'); d.rectangle((X2,y+530,X2+w*2/12,y+620),fill=GR); d.text((X2+w*2/12+24,y+575),'2 at the next company',font=f(58,640),fill=SEC,anchor='lm')
foot(im,d,y+800,OWN,RULE+[SRC])
