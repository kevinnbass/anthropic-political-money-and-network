"""python3 -IB build/draw_second.py OUT.png : what people had given Will Dreher, day by day, the AI world and everybody else. Every number comes out of ../tables."""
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
DAY=[(iso(r['day']),int(r['new_people_ai_world']),int(r['new_people_everybody_else']),int(r['dollars_ai_world']),int(r['dollars_everybody_else']),int(r['people_who_had_given_before'])) for r in rd('dreher_day_by_day.tsv')]
d0,d1=DAY[0][0],DAY[-1][0]; JUMP,LAST,POST=D(2026,4,28),D(2026,5,3),iso(rd('what_happened_when.tsv')[0]['day'])
S=lambda k,a,b:sum(r[k] for r in DAY if a<=r[0]<=b)
B={(r['from'],r['to']):(int(r['of_them_from_the_ai_world']),int(r['people_who_gave_dreher'])) for r in rd('before_and_after.tsv')}
a0,a1=B['2026-04-11','2026-04-27']; b0,b1=B['2026-04-28','2026-05-03']; c0,_=B['2026-04-28','2026-05-20']
assert (d0,d1,POST)==(D(2026,4,11),D(2026,5,31),D(2026,5,21)) and (a0,a1,b0,b1,c0)==(0,105,21,50,24)
assert (S(1,d0,D(2026,4,27)),S(2,d0,D(2026,4,27)))==(a0,a1) and S(1,JUMP,LAST)==b0 and b0+S(2,JUMP,LAST)+S(5,JUMP,LAST)==b1 and S(1,d0,D(2026,5,20))==c0
G=[g for g in rd('every_gift_on_the_map.tsv') if g['receiver']=='Will Dreher']
for r in DAY:
    if r[0]<=D(2026,5,27): assert r[3]==sum(float(g['dollars']) for g in G if g['day']==r[0].isoformat()),r
jump,ai,ot=S(3,JUMP,LAST),S(3,d0,d1),S(4,d0,d1); assert (jump,ai,ot,S(3,d0,D(2026,4,27)))==(49200,72000,154975,0)
text(100,205,'The AI gifts came first.',188,600,INK,True); text(100,425,'The platform grew. Then came the post.',188,600,RUST,True)
text(100,556,"What people had given Will Dreher for Washington's State House by each day of spring 2026.",70,480,SEC)
text(100,644,'Red: donors who list an AI company, an AI safety group or a grant giver of that field.',70,480,SEC); rule(700)
x0,x1,yb,yt=110,2860,2325,1390; X=lambda t:x0+(t-d0).days/((d1-d0).days+1)*(x1-x0); Y=lambda v:yb-v/ot*(yb-yt)
def steps(k):
    p=[(x0,yb)]; v=0
    for r in DAY:
        if r[k]: p+=[(X(r[0]),Y(v)),(X(r[0]),Y(v+r[k]))]; v+=r[k]
    return p+[(x1,Y(v))]
xj,xp=X(JUMP),X(POST); d.rectangle((xj,1370,X(D(2026,5,4)),yb),fill=(243,230,220,190))
po,pa=steps(4),steps(3); d.polygon(po+[(x1,yb)],fill=(29,78,107,40)); d.polygon(pa+[(x1,yb)],fill=(154,62,32,80))
xg=X(D(2026,5,13)); d.rectangle((xg,Y(131000),xp,yb),fill=(233,190,120,150)); line(po,BLUE,20); line(pa,RUST,26); line([(x0,yb),(x1,yb)],INK,6)
for t,s in ((D(2026,4,11),'April 11'),(JUMP,'April 28'),(D(2026,5,13),'May 13'),(POST,'May 21')): line([(X(t),yb),(X(t),yb+22)],INK,4); text(X(t),yb+90,s,62)
line([(xj,1000),(xj,yb)],INK,4); line([(xp,800),(xp,yb)],INK,10)
for i,(t,w) in enumerate((('April 28:',720),('the first gift',540),('from the AI world',540))): text(xj-40,1060+i*78,t,62,w,a='rs')
text(xp-46,870,'May 21:',76,700,a='rs')
for i,t in enumerate(('Neyman\'s post, the first','I found from outside','the campaign that','asks for gifts')): text(xp-46,985+i*112,t,104,600,INK,True,'rs')
text(x1+36,Y(ot)+50,f'${ot:,}',124,600,BLUE,True); text(x1+36,Y(ot)+134,'all others named,',60,660,BLUE); text(x1+36,Y(ot)+212,'by May 31',62,560,BLUE)
text(x1+36,Y(ai)+50,f'${ai:,}',124,600,RUST,True); text(x1+36,Y(ai)+134,'the AI world,',62,660,RUST); text(x1+36,Y(ai)+212,'by May 31',62,560,RUST)
xm=(X(D(2026,5,4))+xg)/2; text(xm,Y(jump)-238,f'${jump:,}',106,600,RUST,True,'ms'); text(xm,Y(jump)-156,'from 21 people',62,660,RUST,a='ms'); text(xm,Y(jump)-84,'in six days',62,660,RUST,a='ms')
xn=(xg+xp)/2; text(xn,Y(112000),'The',68,740,a='ms'); text(xn,Y(112000)+80,'platform',68,740,a='ms'); text(xn,Y(112000)+160,'grows',68,740,a='ms')
MARK=(154,62,32,38)
def words(y,run,size,step):
    """words of (text, added) set line by line; the added ones stand in rust on a light ground"""
    fo=f(size,560,True); sp=d.textlength(' ',font=fo); x=100; lines=[[]]
    for t,k in run:
        for w in t.split():
            n=d.textlength(w,font=fo)
            if x+n>3490: lines.append([]); x=100
            lines[-1].append((x,w,k,n)); x+=n+sp
    for L in lines:
        A=[(x,n) for x,w,k,n in L if k]
        if A: d.rectangle((A[0][0]-10,y-size*.80,A[-1][0]+A[-1][1]+10,y+size*.27),fill=MARK)
        for k in (False,True):
            q=[(x,w) for x,w,g,n in L if g==k]
            if not q: continue
            for x,w in q: d.text((x,y),w,font=fo,fill=RUST if k else INK,anchor='ls')
            TEXTS.append((' '.join(w for x,w in q),(q[0][0],y-size*.72,q[-1][0]+d.textlength(q[-1][1],font=fo),y+size*.2)))
        y+=step
    return y
V={r['sentence']:r for r in rd('the_two_wordings.tsv')}['promise']; old,new,add=V['as_saved_on_may_13'],V['as_quoted_on_may_21'],V['words_added']; assert new==old[0].lower()+old[1:-1]+add
y=2490; rule(y); text(100,y+105,"The same promise on Dreher's platform",84,740)
text(100,y+230,'May 13, saved copy:',66,740,SEC); y=words(y+345,[('"'+old+'"',False)],112,124)
text(100,y+25,'May 21, quoted in the post. The added words in red:',66,740,RUST); y=words(y+140,[('"... '+old[0].lower()+old[1:-1]+',',False),(add[2:]+'"',True)],112,124)
y-=40; rule(y); text(100,y+92,f'From the AI world: {a0} of {a1} named donors up to April 27, then {b0} of {b1} in six days.',72,720)
for i,t in enumerate(("Each person's own money, not the employer's. No record I found shows that anybody asked for the added words. AI was",
  "already the platform's first point on May 13. No copy I found shows it before these gifts. I made the AI world rule after",
  'I saw the gifts. An earlier post may stand where I could not search. Sources: state gift file, Internet Archive, LessWrong.')): text(100,y+178+i*74,t,60,470,SEC)
save(y+375)
