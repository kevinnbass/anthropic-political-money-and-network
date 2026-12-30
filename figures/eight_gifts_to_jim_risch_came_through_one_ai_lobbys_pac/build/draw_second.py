"""python3 -IB build/draw_second.py OUT.png : what eight people at Anthropic, and eight through the PAC of an AI lobby, had given Jim Risch, day by day. Every number comes out of ../tables."""
import csv,sys,datetime as dt
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent; T=ROOT/'tables'; FN=str(ROOT/'build/fonts')+'/'
rd=lambda n:list(csv.DictReader(open(T/n),delimiter='\t',quoting=csv.QUOTE_NONE)); D=dt.date; iso=D.fromisoformat
INK,SEC,RUST,BLUE,BG,GR='#141413','#5a5750','#9a3e20','#1d4e6b','#faf9f5','#b3aea2'
W=3600; im=Image.new('RGB',(W,5000),BG); d=ImageDraw.Draw(im,'RGBA'); TEXTS,SHAPES=[],[]
def f(s,w,serif=False):
    assert s>=60,('too small',s); x=ImageFont.truetype(FN+('newsreader.woff2' if serif else 'inter.woff2'),s); x.set_variation_by_axes([w,48] if serif else [26,w]); return x
def text(x,y,t,size,w=560,c=INK,serif=False,a='ls'):
    """one line of text; its box is kept, and check() stops when it leaves the page or touches a text, a line or a bar"""
    fo=f(size,w,serif); d.text((x,y),t,font=fo,fill=c,anchor=a); TEXTS.append((t,d.textbbox((x,y),t,font=fo,anchor=a)))
def bar(x0,y0,x1,y1,c): d.rectangle((x0,y0,x1,y1),fill=c); SHAPES.append((x0,y0,x1,y1))
def line(p,c,w):
    d.line(p,fill=c,width=w,joint='curve'); h=w/2
    for (a,b),(e,g) in zip(p,p[1:]): SHAPES.append((min(a,e)-h,min(b,g)-h,max(a,e)+h,max(b,g)+h))
def rule(y): line([(100,y),(3500,y)],INK,5)
def check(h):
    hit=lambda p,q,g: p[0]-g<q[2] and q[0]<p[2]+g and p[1]-g<q[3] and q[1]<p[3]+g
    for i,(t,b) in enumerate(TEXTS):
        assert b[0]>=95 and b[2]<=3510 and b[1]>=40 and b[3]<=h-30,('leaves its place',t,b)
        for u,q in TEXTS[i+1:]: assert not hit(b,q,8),('texts touch',t,u)
        for q in SHAPES: assert not hit(b,q,10),('text touches a line or a bar',t,b,q)
    assert h<=1.2*W,('too tall',h)
def save(h): check(h); im.crop((0,0,W,h)).save(sys.argv[1]); print('PASS',W,h,f'{h/W:.2f}',len(TEXTS),'texts')
G=[g for g in rd('every_gift_on_the_map.tsv') if g['receiver']=='Jim Risch']; E8=rd('the_eight_gifts_through_the_lobbys_pac.tsv'); F=rd('the_joint_fund_july_to_october_14.tsv'); O=rd('who_else_passed_gifts_on.tsv'); R=rd('who_got_it.tsv')[0]
eight={r['person'] for r in E8}; an=[(iso(g['day']),float(g['dollars'])) for g in G if g['employer_as_printed'].startswith('Anthropic')]; lo=[(iso(g['day']),float(g['dollars'])) for g in G if g['person'] in eight]
sa,sl=sum(v for _,v in an),sum(v for _,v in lo); W0,W1=D(2026,10,14),D(2026,10,20)
assert (len(an),sa,len(lo),sl,{v for _,v in lo})==(8,63000,8,28000,{3500.0}) and (min(lo)[0],max(lo)[0],min(an)[0],max(an)[0])==(W0,W1,D(2026,9,4),D(2026,10,2)) and len(G)==17
assert all('THE AI POLICY NETWORK' in r['note_in_the_report'] and 'ANTHROPIC' not in r['employer_as_printed'].upper() for r in E8) and (min(r['day_the_pac_passed_it_on'] for r in E8),max(r['day_the_pac_passed_it_on'] for r in E8))==('2026-10-22','2026-10-28')
f8,fo=sum(float(r['dollars']) for r in F[:2]),float(F[2]['dollars']); assert (sum(int(r['people']) for r in F[:2]),int(F[0]['people']),f8,round(f8+fo,2),F[2]['people'],round(100*f8/(f8+fo)))==(8,7,68000,80372.89,'511',85)
q=[r for r in O if 'AIPAC' in r['passed_on_by'] and r['receiver_and_months'].startswith('Risch')]; assert (sum(int(r['gifts']) for r in q),sum(float(r['dollars']) for r in q))==(50,113391)
assert (R['receiver'],R['other_people_same_days'],R['their_dollars'],R['first_day'],R['last_day'])==('Jim Risch','606','235980','2026-08-07','2026-10-20')
text(100,205,'First eight people at Anthropic.',198,600,INK,True); text(100,415,"Then eight through an AI lobby's PAC.",190,600,RUST,True)
text(100,550,"What they gave Jim Risch's campaign and joint fund, day by day. Risch chairs Senate Foreign Relations.",70,480,SEC)
text(100,638,'Red: eight people who list Anthropic. Blue: eight others, whose gifts came through the PAC.',70,480,SEC); rule(694)
d0,d1=D(2026,8,1),D(2026,10,31); x0,x1,yb,yt=110,2830,2840,1420; X=lambda t:x0+(t-d0).days/((d1-d0).days+1)*(x1-x0); Y=lambda v:yb-v/sa*(yb-yt)
def steps(L,end):
    p=[(x0,yb)]; v=0
    for t,m in sorted(L): p+=[(X(t),Y(v)),(X(t),Y(v+m))]; v+=m
    return p+[(end,Y(v))]
xw,xa=X(W0),X(max(an)[0]); d.rectangle((xw,1360,X(D(2026,10,21)),yb),fill=(243,230,220,190))
pa,pl=steps(an,xa),steps(lo,x1); d.polygon(pa+[(x1,Y(sa)),(x1,yb)],fill=(154,62,32,40)); d.polygon(pl+[(x1,yb)],fill=(29,78,107,80))
line([(x0,yb),(x1,yb)],INK,6); line(pl,BLUE,20); line(pa,RUST,26); x=xa
while x<x1: line([(x,Y(sa)),(min(x+46,x1),Y(sa))],RUST,14); x+=78
for t,s in ((d0,'Aug. 1'),(D(2026,9,1),'Sept. 1'),(D(2026,10,1),'Oct. 1'),(W0,'Oct. 14')): line([(X(t),yb),(X(t),yb+22)],INK,4); text(X(t),yb+90,s,62)
line([(xw,790),(xw,yb)],INK,10); text(xw-46,865,'October 14 to 20:',76,700,a='rs')
for i,t in enumerate(('Eight gifts of $3,500, all','through the PAC of the','AI Policy Network, a lobby')): text(xw-46,985+i*116,t,108,600,INK,True,'rs')
for v,c,a,b,e in ((sa,RUST,f'${sa:,.0f}','8 at Anthropic,','last gift Oct. 2'),(sl,BLUE,f'${sl:,.0f}',"8 through the PAC,",'none at Anthropic')): text(x1+36,Y(v)+50,a,124,600,c,True); text(x1+36,Y(v)+134,b,62,660,c); text(x1+36,Y(v)+210,e,62,660,c)
y=3010; rule(y); text(100,y+100,"Risch's joint fund, July 1 to October 14: who gave the money",84,740)
xm=100+3400*f8/(f8+fo); bar(100,y+160,xm-6,y+330,RUST); bar(xm+6,y+160,3500,y+330,GR); d.text((140,y+258),'85 percent',font=f(130,600,True),fill='#fff',anchor='lm')
text(100,y+425,f'${f8:,.0f} from eight people: seven at Anthropic, one at Jane Street',68,680,RUST); text(3500,y+425,f'${fo:,.0f} from 511 others',68,640,SEC,a='rs')
y=3510; rule(y); text(100,y+95,"Each person's own money, not the employer's. No report says who asked.",72,720)
for i,t in enumerate(("Risch's report calls the eight gifts \"non-directed\": the givers chose Risch, the PAC just passed them on, October 22 to 28.","AIPAC's PAC passed on far more for Risch: 50 gifts, $113,391, from July to November 23. From August 7 to October 20",'606 other people gave Risch $235,980. No record ties a gift to a bill. Source: reports to the Federal Election Commission.')): text(100,y+190+i*80,t,60,470,SEC)
save(y+410)
