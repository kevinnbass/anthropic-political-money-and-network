"""python3 -IB spike/build/draw_card.py [OUT.png] : 57 bars of twelve days, out of ../tables/12_day_blocks_side_by_side.tsv and senators_before_and_in_the_12_days.tsv"""
import csv,sys,datetime as dt
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
E=Path(__file__).resolve().parent.parent; B=str(E.parent)+'/'; FN=str(E/'build/fonts')+'/'
def f(s,w,serif=False):
    x=ImageFont.truetype(FN+('newsreader.woff2' if serif else 'inter.woff2'),s); x.set_variation_by_axes([w,48] if serif else [26,w]); return x
R=[(dt.date.fromisoformat(r['first_day']),dt.date.fromisoformat(r['last_day']),float(r['republican_senators_and_the_partys_senate_funds'])) for r in csv.DictReader(open(B+'tables/12_day_blocks_side_by_side.tsv'),delimiter='\t')]
J=dt.date(2026,7,13); k=[i for i,r in enumerate(R) if r[0]==J][0]; before=sum(r[2] for r in R[:k]); print(len(R),R[k],'before',before,'months from',R[0][0],'max other',sorted(r[2] for r in R)[-4:])
S0={r['by_the_fund_that_took_the_gift_in']:r for r in csv.DictReader(open(B+'tables/senators_before_and_in_the_12_days.tsv'),delimiter='\t')}
for n in ('Tim Scott','Roger F. Wicker'): print(n,S0[n])
W,H=3600,4150; INK,SEC,RUST,GR,BG='#141413','#5a5750','#9a3e20','#b3aea2','#faf9f5'
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.text((100,50),'18 months: $735,000.',font=f(236,600,True),fill=INK); d.text((100,300),'Then 12 days: $675,000.',font=f(236,600,True),fill=RUST)
d.text((100,590),'Donations from people who list Anthropic to Republican senators and their party.',font=f(76,480),fill=SEC); d.text((100,690),'One bar is twelve days, January 2025 to November 2026.',font=f(76,480),fill=SEC)
d.line((100,810,3500,810),fill=INK,width=5)
x0,x1,yb,yt=130,3480,2890,1010; n=len(R); step=(x1-x0)/n; sc=(yb-yt)/R[k][2]
X=lambda day: x0+((day-R[0][0]).days/12)*step
for i,(a,b,v) in enumerate(R):
    x=x0+i*step
    if v: d.rectangle((x+4,yb-max(v*sc,4),x+step-4,yb),fill=RUST if i==k else GR)
d.line((x0-10,yb,x1,yb),fill=INK,width=6)
for y in (2025,2026):
    for m,t in ((1,'Jan.'),(4,'April'),(7,'July'),(10,'Oct.')):
        q=X(dt.date(y,m,1)) if not(y==2025 and m==1) else x0; d.line((q,yb,q,yb+24),fill=INK,width=4); d.text((q,yb+36),t,font=f(60,560),fill=INK)
        if m==1: d.text((q,yb+108),str(y),font=f(66,760),fill=INK)
xk=x0+k*step
# the brace over 18 months
yl=2480; d.line((x0,yl,xk-24,yl),fill=INK,width=5); d.line((x0,yl,x0,yl+34),fill=INK,width=5); d.line((xk-24,yl,xk-24,yl+34),fill=INK,width=5)
d.text((x0+20,yl-190),'All 18 months before: $735,000',font=f(100,740),fill=INK)
# the spike and the bills, left of it
def ev(y,day,t,c=INK):
    d.text((xk-60,y),day,font=f(82,760),fill=c,anchor='rm'); 
    for j,l in enumerate(t): d.text((xk-60,y+84+j*76),l,font=f(68,500),fill=SEC if c==INK else c,anchor='rm')
d.text((xk-60,1010+60),'$674,893',font=f(190,600,True),fill=RUST,anchor='rm'); d.text((xk-60,1010+190),'July 13 to 24, 2026, from 20 people',font=f(74,620),fill=RUST,anchor='rm')
ev(1390,'June 24',['Senators ask to put three AI chip bills','into the defense bill']); ev(1690,'July 13',['Two of the three are filed again']); ev(1925,'July 14',['Roger Wicker files all three in one amendment'])
i2=[i for i,r in enumerate(R) if i>k and r[2]>250000]; xs=x0+i2[0]*step; d.text((3500,yb-R[i2[0]][2]*sc-40),f'Sept.: ${R[i2[0]][2]:,.0f}',font=f(58,600),fill=SEC,anchor='rs')
y=3110; d.line((100,y,3500,y),fill=INK,width=5)
d.text((100,y+30),'The two committee chairmen over the chip bills',font=f(92,740),fill=INK)
for c,(nm,ro,v) in enumerate((('Tim Scott','Banking Committee',S0['Tim Scott']['july_13_to_24_2026']),('Roger Wicker','Armed Services Committee',S0['Roger F. Wicker']['july_13_to_24_2026']))):
    xx=100+c*1740; d.text((xx,y+175),nm,font=f(116,600,True),fill=INK); d.text((xx,y+310),ro,font=f(64,500),fill=SEC)
    d.text((xx,y+410),'18 months: $0',font=f(80,620),fill=SEC); w=f(80,620).getlength('18 months: $0'); d.text((xx,y+510),f'12 days: ${float(v):,.0f}',font=f(100,760),fill=RUST)
y+=670; d.line((100,y,3500,y),fill=INK,width=5)
d.text((100,y+26),"I found no record that ties the money to the bills or says who asked for it.",font=f(70,700),fill=INK)
d.text((100,y+124),"Each person's own money, not Anthropic's. Most came through a fund that the party shares with its senators.",font=f(60,480),fill=SEC)
d.text((100,y+208),'Scott and Wicker: their own funds. Sources: Federal Election Commission; Congressional Record.',font=f(56,460),fill=SEC)
im.save(sys.argv[1] if len(sys.argv)>1 else E/"CARD.png")
