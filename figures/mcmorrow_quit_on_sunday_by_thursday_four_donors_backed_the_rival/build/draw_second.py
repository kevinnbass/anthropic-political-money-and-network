"""python3 -IB build/draw_second.py OUT.png : what six people had given McMorrow and then El-Sayed, day by day. Every number comes out of ../tables."""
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
def units(x,y,n,k,w,h):
    """n little blocks, one a person, the first k in rust"""
    for i in range(n): bar(x+i*w,y,x+i*w+w-6,y+h,RUST if i<k else GR)
def save(h): check(h); im.crop((0,0,W,h)).save(sys.argv[1]); print('PASS',W,h,f'{h/W:.2f}',len(TEXTS),'texts')
MC,EL='Mallory McMorrow','Abdul El-Sayed'
R=[(iso(r['day']),r['receiver'],r['people'].split(', '),int(r['dollars_that_day'])) for r in rd('the_six_day_by_day.tsv')]
QUIT=next(iso(r['day']) for r in rd('what_happened_when.tsv') if r['what'].startswith('McMorrow quits')); G=rd('every_gift_on_the_map.tsv')
six={p for r in R if r[1]==EL for p in r[2]}; assert len(six)==6 and QUIT==D(2026,7,5) and QUIT.strftime('%A')=='Sunday' and D(2026,7,9).strftime('%A')=='Thursday' and D(2026,7,14).strftime('%A')=='Tuesday'
for day,who,ps,v in R: assert v==sum(float(g['dollars']) for g in G if g['receiver']==who and iso(g['day'])==day and g['person'] in six)
for p in six:
    for who in (MC,EL): assert sum(float(g['dollars']) for g in G if g['receiver']==who and g['person']==p)==7000
sm,se=(sum(r[3] for r in R if r[1]==w) for w in (MC,EL)); assert (sm,se)==(42000,42000)
assert max(r[0] for r in R if r[1]==MC)==D(2026,6,3) and [(r[0],len(r[2]),r[3]) for r in R if r[1]==EL]==[(D(2026,7,9),4,28000),(D(2026,7,14),2,14000)]
# who_moved_by_employer.tsv has two columns called of_them_7000: the third is to McMorrow, the last is to El-Sayed. So by position.
V={c[0]:(int(c[2]),int(c[4])) for c in (l.split('\t') for l in (T/'who_moved_by_employer.tsv').read_text().rstrip('\n').split('\n')[1:])}
rest,gone=V.pop('everybody else'); ours,moved=sum(v[0] for v in V.values()),sum(v[1] for v in V.values())
N={r['when']:r for r in rd('what_the_193_gave_el_sayed.tsv')}; assert (ours,moved,rest,gone)==(15,6,178,0) and ours+rest==int(N['July 5 to 14, 2026']['people_who_gave_mcmorrow_7000']) and int(N['July 5 to 14, 2026']['gave_el_sayed_7000'])==moved
assert {k:v[1] for k,v in V.items()}=={'Anthropic':3,'Coefficient Giving':0,'Google':1,'Jane Street':1,'Trajectory Labs':1} and int(N['before July 5']['gave_el_sayed_7000'])==1 and int(N['July 5 to 14, 2026']['gave_him_3500_to_6999'])+int(N['July 5 to 14, 2026']['gave_him_less'])==2
text(100,205,'Six donors gave McMorrow $42,000.',186,600,INK,True); text(100,425,'McMorrow quit. El-Sayed got $42,000.',186,600,RUST,True)
text(100,556,"What the same six people had given two Democrats in Michigan's 2026 Senate race.",70,480,SEC)
text(100,644,'Gray: to Mallory McMorrow. Red: to Abdul El-Sayed. Three of the six list Anthropic.',70,480,SEC); rule(700)
MUTE='#6f6a60'
d0,d1=D(2026,3,1),D(2026,7,31); x0,x1,yb,yt=110,2850,2800,1330; X=lambda t:x0+(t-d0).days/(d1-d0).days*(x1-x0); Y=lambda v:yb-v/sm*(yb-yt)
def steps(who,a,b):
    p=[(a,yb)]; v=0
    for day,w,_,m in R:
        if w==who: p+=[(X(day),Y(v)),(X(day),Y(v+m))]; v+=m
    return p+[(b,Y(v))]
xq=X(QUIT); d.rectangle((xq,yt-90,x1,yb),fill=(243,230,220,150)); pm,pe=steps(MC,x0,xq),steps(EL,x0,x1)
d.polygon(pm+[(xq,yb)],fill=(111,106,96,46)); d.polygon(pe+[(x1,yb)],fill=(154,62,32,80)); line([(x0,yb),(x1,yb)],INK,6); line(pm,MUTE,20); line(pe,RUST,26)
for m,t in ((3,'March'),(4,'April'),(5,'May'),(6,'June'),(7,'July')): q=X(D(2026,m,1)); line([(q,yb),(q,yb+22)],INK,4); text(q,yb+90,t,62)
line([(xq,800),(xq,yb)],INK,10); text(xq-46,875,'Sunday, July 5:',76,700,a='rs'); text(xq-46,1005,'McMorrow quits',124,600,INK,True,'rs')
xl=X(D(2026,5,30)); text(xl-60,Y(sm)+50,f'${sm:,}',150,600,MUTE,True,'rs'); text(xl-60,Y(sm)+140,'to McMorrow',66,660,MUTE,a='rs'); text(xl-60,Y(sm)+222,'by June 3',66,560,MUTE,a='rs')
text(690,yb-160,'To El-Sayed:',84,600,RUST,True); text(690,yb-66,'nothing in the reports',84,600,RUST,True)
text(x1+30,Y(se)+50,f'${se:,}',150,600,RUST,True); text(x1+30,Y(se)+140,'to El-Sayed',66,660,RUST); text(x1+30,Y(se)+222,'July 9 to 14',66,560,RUST)
text(x1+30,Y(28000)+20,'Thursday, July 9:',62,660,RUST); text(x1+30,Y(28000)+100,'four people, $28,000',60,560,RUST)
y=2970; rule(y); text(100,y+100,"Of McMorrow's $7,000 donors, who gave El-Sayed $7,000 from July 5 to 14",84,740)
for i,(k,n,s) in enumerate(((moved,ours,'who list Anthropic, Google, Jane Street, Trajectory Labs or Coefficient Giving'),(gone,rest,'other people'))):
    yy=y+300+i*250; text(100,yy,f'{k} of {n}',176,600,RUST if k else SEC,True); units(890,yy-140,n,k,14.6,84); text(890,yy+20,s,64,600)
y=3630; rule(y); text(100,y+95,"Each person's own money, not the employer's. No report says who asked.",72,720)
for i,t in enumerate(('El-Sayed was one of two Democrats left, and both El-Sayed and McMorrow ran on reining in AI. I chose the employers after','I saw the gifts. Of the 178, one had given El-Sayed $7,000 in May 2025, and two gave less in those days. McMorrow refunded','$3,500 to each of the six on August 18. Source: Federal Election Commission, campaign reports.')): text(100,y+190+i*80,t,60,470,SEC)
save(y+410)
