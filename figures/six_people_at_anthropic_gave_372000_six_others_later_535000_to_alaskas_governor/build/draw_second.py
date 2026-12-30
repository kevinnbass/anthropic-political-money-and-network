"""python3 -IB build/draw_second.py OUT.png : draws the first picture out of the tables of this page: the gifts of the six who list Anthropic and of the other 13, added up day by day."""
import csv,sys,datetime as dt
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; E=str(ROOT/'tables')+'/'; FN=str(ROOT/'build/fonts')+'/'
def f(s,w,serif=False):
    x=ImageFont.truetype(FN+('newsreader.woff2' if serif else 'inter.woff2'),s); x.set_variation_by_axes([w,48] if serif else [26,w]); return x
G=[(dt.date.fromisoformat(r['day']),r['person'],float(r['dollars'])) for r in csv.DictReader(open(E+'every_gift_on_the_map.tsv'),delimiter='\t')]
AN={r['person'] for r in csv.DictReader(open(E+'the_people.tsv'),delimiter='\t') if r['group']=='Anthropic'}; C={r[0]:r for r in csv.reader(open(E+'the_whole_count.tsv'),delimiter='\t')}
A=sorted(g for g in G if g[1] in AN); O=sorted(g for g in G if g[1] not in AN); Q=dt.date(2026,8,3)
sa,so=sum(g[2] for g in A),sum(g[2] for g in O); so0=sum(g[2] for g in O if g[0]<=Q); after=[g for g in O if g[0]>Q]
print(sa,so0,so,len({g[1] for g in after}),sum(g[2] for g in after)); assert (sa,so0,so-so0,len({g[1] for g in after}))==(372000,302600,535000,6) and max(g[0] for g in A)==dt.date(2026,5,7)
Z=C['August 6 to 18']; assert float(Z[4])==405000 and Z[3]=='5'
INK,SEC,RUST,BLUE,BG,GR='#141413','#5a5750','#9a3e20','#1d4e6b','#faf9f5','#b3aea2'
W,H=3600,4400; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im,'RGBA')
d.text((100,50),'He said no to more Anthropic employees.',font=f(180,600,True),fill=INK); d.text((100,240),'Then six others gave $535,000.',font=f(212,600,True),fill=RUST)
d.text((100,508),'Jonathan Kreiss-Tomkins, now governor of Alaska. 19 donors, 15 of them at Anthropic or in AI safety, day by day.',font=f(66,480),fill=SEC)
d.line((100,612,3500,612),fill=INK,width=5)
x0,x1,yb,yt=110,2990,2560,900; d0,d1=dt.date(2026,2,1),dt.date(2026,11,3); X=lambda t:x0+(t-d0).days/(d1-d0).days*(x1-x0); Y=lambda v:yb-v/so*(yb-yt)
def steps(L):
    p=[(x0,yb)]; v=0
    for t,_,m in L: p.append((X(t),Y(v))); v+=m; p.append((X(t),Y(v)))
    p.append((x1,Y(v))); return p
xq=X(Q); d.rectangle((xq,yt-60,x1,yb),fill=(243,230,220,150))
po,pa=steps(O),steps(A)
d.polygon(po+[(x1,yb)],fill=(29,78,107,46)); d.polygon([p for p in pa if p[0]<=x1]+[(x1,yb)],fill=(154,62,32,40))
d.line(po,fill=BLUE,width=20,joint='curve'); last=X(A[-1][0]); cut=[p for p in pa if p[0]<=last]; d.line(cut,fill=RUST,width=20,joint='curve')
x=last
while x<x1: d.line((x,Y(sa),min(x+46,x1),Y(sa)),fill=RUST,width=14); x+=78
d.line((x0,yb,x1,yb),fill=INK,width=6)
for m,t in ((2,'Feb.'),(4,'April'),(6,'June'),(8,'Aug.'),(10,'Oct.')):
    q=X(dt.date(2026,m,1)); d.line((q,yb,q,yb+22),fill=INK,width=4); d.text((q,yb+34),t,font=f(60,560),fill=INK)
d.line((xq,yt-60,xq,yb),fill=INK,width=9)
r=lambda y,t,fo,c: d.text((xq-46,y),t,font=fo,fill=c,anchor='rs')
r(760,'August 3, in the Anchorage Press:',f(72,680),INK); 
for i,t in enumerate(('"I think I\'m going to','avoid support from any','other Anthropic employees."')): r(885+i*122,t,f(112,600,True),INK)
d.text((x1+26,Y(so)-16),'$837,600',font=f(104,600,True),fill=BLUE,anchor='lm'); d.text((x1+26,Y(so)+76),'the 13 others',font=f(60,640),fill=BLUE,anchor='lm'); d.text((x1+26,Y(so)+146),'on this list',font=f(60,640),fill=BLUE,anchor='lm')
d.text((x1+26,Y(sa)-16),'$372,000',font=f(104,600,True),fill=RUST,anchor='lm'); d.text((x1+26,Y(sa)+76),'6 at Anthropic,',font=f(60,640),fill=RUST,anchor='lm'); d.text((x1+26,Y(sa)+146),'last gift May 7',font=f(60,640),fill=RUST,anchor='lm')
v=so0+85000; cx,cy=X(dt.date(2026,8,6)),Y(sa); d.ellipse((cx-34,cy-34,cx+34,cy+34),outline=INK,width=10); d.text((cx+70,cy+92),'Three days later:',font=f(64,720),fill=INK,anchor='lm'); d.text((cx+70,cy+168),'$85,000 from one person',font=f(64,560),fill=INK,anchor='lm')
# 2. the 13 days
y=2740; d.line((100,y,3500,y),fill=INK,width=5); d.text((100,y+26),'August 6 to 18, gift by gift',font=f(94,740),fill=INK)
L=[('Aug. 6','Jane Street',85000),('Aug. 7','Trajectory Labs',95000),('Aug. 11','Coefficient Giving',90000),('Aug. 13','Adobe',25000),('Aug. 18','Rethink Priorities',90000),('Aug. 18','Jane Street',20000)]
got=sorted((g[0].strftime('%b. %-d'),g[2]) for g in after if g[0]<=dt.date(2026,8,18)); assert got==sorted((a,float(c)) for a,_,c in L)
for i,(a,b,c) in enumerate(L):
    yy=y+190+i*112; d.text((100,yy),a,font=f(62,560),fill=SEC,anchor='lm'); d.text((370,yy),b,font=f(66,700),fill=INK,anchor='lm'); w=c/95000*740; d.rectangle((1010,yy-38,1010+w,yy+38),fill=BLUE); d.text((1010+w+22,yy),f'${c:,}',font=f(62,680),fill=INK,anchor='lm')
X2=2260; d.text((X2,y+190),'The same 13 days',font=f(70,700),fill=INK,anchor='lm')
mx=1240; ot=float(Z[8]); no=int(Z[7]); assert no==338 and ot==145173
d.rectangle((X2,y+262,X2+mx,y+372),fill=BLUE); d.text((X2+26,y+317),'$405,000',font=f(80,740),fill='#fff',anchor='lm'); d.text((X2,y+424),'from five of them',font=f(66,660),fill=BLUE,anchor='lm')
w=ot/405000*mx; d.rectangle((X2,y+512,X2+w,y+622),fill=GR); d.text((X2+w+26,y+567),'about $145,000',font=f(80,740),fill=INK,anchor='lm'); d.text((X2,y+674),'from 338 other people',font=f(66,600),fill=SEC,anchor='lm')
y+=880; d.line((100,y,3500,y),fill=INK,width=5); 
d.text((100,y+26),"Each person's own money, not the employer's. No report says who asked.",font=f(72,720),fill=INK)
for i,t in enumerate(('The 13 others list an AI safety group, a company that tests AI, a grant giver, Jane Street, Adobe, another firm','or no job. I picked the 19 after I saw the gifts. Everybody else, 7,438 people, gave $3.1 million after August 3.','The six who list Anthropic had last given on May 7. Source: Alaska Public Offices Commission, campaign reports.')): d.text((100,y+132+i*80),t,font=f(56,470),fill=SEC)
for t in ('The 13 others list an AI safety group, a company that tests AI, a grant giver, Jane Street, Adobe, another firm',): print(f(56,470).getlength(t))
im=im.crop((0,0,W,y+410)); print(im.size); im.save(sys.argv[1])
