"""python3 -IB build/draw_second.py OUT.png : what 17 people around Anthropic and AI safety, and 34 at UnitedHealth, had given Marsha Blackburn, day by day. Every number comes out of ../tables."""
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
B=[(iso(r['day']),float(r['their_dollars']),float(r['their_dollars_unitedhealth'])) for r in rd('blackburn_day_by_day.tsv')]
d0,d1=B[0][0],B[-1][0]; TALK=iso(rd('what_happened_when.tsv')[2]['day']); J0,J1=D(2026,6,23),D(2026,7,1); S=lambda k,a,b:sum(r[k] for r in B if a<=r[0]<=b)
G=rd('every_gift_on_the_map.tsv'); P=rd('the_people.tsv'); C={r['what']:r for r in rd('the_whole_count.tsv')}; U={r[0]:r for r in csv.reader(open(T/'other_workplaces.tsv'),delimiter='\t')}; M=rd('who_had_reached_10600_dollars.tsv')
nine=C['June 23 to July 1, 2026']; jump,ai,uh=S(1,J0,J1),S(1,d0,d1),S(2,d0,d1)
assert (d0,d1,TALK)==(D(2025,8,6),D(2026,10,24),D(2026,6,8)) and 'leading talks to override some state AI laws' in rd('what_happened_when.tsv')[2]['what']
assert (jump,ai,round(uh,2),S(1,D(2025,11,14),D(2025,11,24)),S(1,d0,D(2025,11,13)))==(106000,156500,104551.44,40200,0)
assert sum(float(g['dollars']) for g in G)==146200 and ai-146200==5000+5300==S(1,D(2026,4,6),D(2026,4,6))+S(1,D(2026,9,7),D(2026,9,7))
for r in B:
    if r[0] not in (D(2026,4,6),D(2026,9,7)): assert r[1]==sum(float(g['dollars']) for g in G if g['day']==r[0].isoformat()),r
u=U['UnitedHealth']; assert (u[1],float(u[2]),u[5],u[6],float(u[7]))==('34',104551.44,'2026-09-10','17',61500) and S(2,D(2026,9,10),D(2026,9,18))==61500
assert (U['Anthropic'][1],U['Anthropic'][3])==('8','6') and len(P)+2==17
k={}
for g in G:
    if J0<=iso(g['day'])<=J1: k[g['person']]=k.get(g['person'],0)+float(g['dollars'])
c9,c11,o6,o605=sum(v==10600 for v in k.values()),len(k),int(nine['others_with_exactly_10600']),int(nine['other_people']); assert (c9,c11,o6,o605)==(9,11,6,605)
m=[int(r['other_people']) for r in M]; assert (m,sum(m),sum(int(r['people_of_the_circle']) for r in M))==([322,9,96],427,10)
text(100,205,'Blackburn was negotiating AI laws.',190,600,INK,True); text(100,410,'Eleven people gave $106,000 in nine days.',178,600,RUST,True)
text(100,546,"What people had given Senator Marsha Blackburn's campaign for governor of Tennessee by each day.",68,480,SEC)
text(100,634,'Red: 17 people around Anthropic and AI safety. Blue: 34 people at UnitedHealth, who gave together, too.',68,480,SEC); rule(690)
x0,x1,yb,yt=110,2860,2900,1330; X=lambda t:x0+(t-d0).days/((d1-d0).days+1)*(x1-x0); Y=lambda v:yb-v/ai*(yb-yt)
def steps(j):
    p=[(x0,yb)]; v=0
    for r in B:
        if r[j]: p+=[(X(r[0]),Y(v)),(X(r[0]),Y(v+r[j]))]; v+=r[j]
    return p+[(x1,Y(v))]
xt=X(TALK); d.rectangle((X(J0),yt-60,X(D(2026,7,2)),yb),fill=(243,230,220,190))
pu,pa=steps(2),steps(1); d.polygon(pa+[(x1,yb)],fill=(154,62,32,44)); d.polygon(pu+[(x1,yb)],fill=(29,78,107,70))
line([(x0,yb),(x1,yb)],INK,6); line(pu,BLUE,20); line(pa,RUST,26)
for t,s in ((D(2025,9,1),'Sept. 2025'),(D(2025,12,1),'Dec.'),(D(2026,3,1),'March 2026'),(D(2026,6,1),'June'),(D(2026,9,1),'Sept.')): line([(X(t),yb),(X(t),yb+22)],INK,4); text(X(t),yb+90,s,62)
line([(xt,790),(xt,yb)],INK,10)
text(xt-46,860,'June 8, 2026:',76,700,a='rs')
for i,t in enumerate(('Blackburn is reported','leading talks to override','some state AI laws')): text(xt-46,985+i*116,t,108,600,INK,True,'rs')
text(X(D(2026,7,2))+40,Y(151200)+190,f'${jump:,.0f}',124,600,RUST,True); text(X(D(2026,7,2))+40,Y(151200)+274,'from eleven people,',62,660,RUST); text(X(D(2026,7,2))+40,Y(151200)+350,'June 23 to July 1',62,560,RUST)
text(X(D(2025,12,1)),Y(40200)-216,'$40,200',104,600,RUST,True); text(X(D(2025,12,1)),Y(40200)-138,'in November,',62,660,RUST); text(X(D(2025,12,1)),Y(40200)-62,'from four people',62,560,RUST)
for v,c,a,b,e in ((ai,RUST,f'${ai:,.0f}','17 people, 8 of','them at Anthropic'),(uh,BLUE,f'${uh:,.0f}','34 people at','UnitedHealth')): text(x1+36,Y(v)+50,a,124,600,c,True); text(x1+36,Y(v)+134,b,62,660,c); text(x1+36,Y(v)+210,e,62,660,c)
y=3070; rule(y); text(100,y+100,'Who gave exactly $10,600, the legal maximum, in those nine days',84,740)
def units(x,y,n,k,p,rows):
    for i in range(n): a,b=x+i//rows*p,y+i%rows*p; bar(a,b,a+p-5,b+p-5,RUST if i<k else GR)
text(100,y+285,f'{c9} of {c11}',170,600,RUST,True); text(800,y+275,'the red group',68,660); units(1414,y+185,c11,c9,24,5)
text(100,y+490,f'{o6} of {o605}',170,600,SEC,True); text(800,y+480,'everybody else',68,660)
for i in range(o605): a,b=1414+i//7*24,y+365+i%7*24; bar(a,b,a+19,b+19,INK if i<o6 else GR)
y=3650; rule(y); text(100,y+95,"Each person's own money, not the employer's. No report says who asked.",72,720)
for i,t in enumerate(('In the whole campaign 427 others reached $10,600, 322 of them before June 23. June 30 ends a quarter, when campaigns','ask for money. No record says that a gift had to do with the talks. I picked the red group after I saw the gifts. UnitedHealth:','17 people gave $61,500 in nine days of September. Source: Tennessee Registry of Election Finance, to October 24, 2026.')): text(100,y+190+i*80,t,60,470,SEC)
save(y+410)
