"""Draws the two pictures of this page out of ../tables/every_gift.tsv and ../tables/receivers.tsv: CARD.png (all 35 rows by day) and CARD_2.png (the 13 rows where eight or more of the 21 gave within three days).
Run: python3 -IB build/draw_card.py [folder for the two pictures; without it the page's own folder, with the previews]"""
import collections,csv,datetime as dt,math,sys
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parent; ROOT=B.parent
PAPER,INK,SEC,MUTE,RULE,RUST,NAVY,SKY,GREY,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b','#3f8fb5','#6b6862','#f2ede1'
R=lambda n:list(csv.DictReader(open(ROOT/'tables'/n,encoding='utf8'),delimiter='\t'))
G=R('every_gift.tsv'); RC={r['row']:r for r in R('receivers.tsv')}
o=lambda s:dt.date.fromisoformat(s).toordinal(); D=dt.date.fromordinal
MON=['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.']
GROUP={**{l:0 for l in 'ABCDEFGHILNQR'},**{l:1 for l in 'KOTU'},'P':2,'S':2,'M':3,'J':3}; COL=[RUST,NAVY,SKY,GREY]
by=collections.defaultdict(list)
for g in G: by[g['row']].append((o(g['day']),g['letter'],float(g['dollars'])))
for v in by.values(): v.sort()
assert len(by)==35 and set(by)==set(RC) and len(GROUP)==21
TOTAL=sum(x[2] for v in by.values() for x in v); N=sum(map(len,by.values()))
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(B/'fonts'/('newsreader.woff2' if serif else 'inter.woff2'),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
class Pen:
    def __init__(s,W,H): s.im=Image.new('RGB',(W,H),PAPER); s.d=ImageDraw.Draw(s.im)
    def w(s,t,z,w=550,serif=False): return s.d.textlength(t,font=font(z,w,serif))
    def t(s,x,y,t,z=54,w=550,c=INK,a='l',serif=False,width=None,an='s'):
        z0=z
        while width and s.w(t,z,w,serif)>width: z-=1
        if z<z0*.8: print('SMALL',z0,'->',z,t)
        s.d.text((x,y),t,fill=c,font=font(z,w,serif),anchor=a+an); return s.w(t,z,w,serif)
    def disc(s,x,y,r,c,l,a=1.0):
        if a<1:
            p=[int(PAPER[i:i+2],16) for i in(1,3,5)]; q=[int(c[i:i+2],16) for i in(1,3,5)]; c='#%02x%02x%02x'%tuple(round(j*a+k*(1-a)) for j,k in zip(q,p))
        S=4; n=int(2*r*S)+8; m=Image.new('L',(n,n),0); ImageDraw.Draw(m).ellipse((4,4,n-5,n-5),fill=255); m=m.resize((n//S,n//S),Image.LANCZOS); s.im.paste(Image.new('RGB',m.size,c),(round(x-m.width/2),round(y-m.height/2)),m)
        s.t(x,y+1,l,int(r*1.3),760,'#ffffff','m',an='m')
    def dash(s,x,y1,y2,c=INK,w=5):
        y=y1
        while y<y2: s.d.line((x,y,x,min(y+22,y2)),fill=c,width=w); y+=38
    def slant(s,x,y,t,z,c=INK,w=560):
        f=font(z,w); wd=int(s.d.textlength(t,font=f))+6; h=int(z*1.35); g=Image.new('L',(wd,h),0); ImageDraw.Draw(g).text((2,h//2),t,fill=255,font=f,anchor='lm'); q=g.rotate(45,expand=True,resample=Image.BICUBIC); k=h/2*.7071
        s.im.paste(Image.new('RGB',q.size,c),(int(x-k),int(y-q.height+k)),q)
def span(a,b):
    a,b=D(a),D(b); return f'{MON[a.month-1]} {a.day}'+('' if a==b else f'-{b.day}' if a.month==b.month else f' - {MON[b.month-1]} {b.day}')+f', {a.year}'
def money(v): return f'${v:,.0f}'
def best(v):
    """most of the 21 in three days running; the first such days; then cut to the days with a gift"""
    n,d=max((len({x[1] for x in v if d<=x[0]<=d+2}),-d) for d in {x[0] for x in v}); w=[x for x in v if -d<=x[0]<=-d+2]; return n,w
def card():
    W=3600; L,RR=100,3500; P=Pen(W,4600); t=P.t
    rows=sorted(((best(v),k) for k,v in by.items() if best(v)[0]>=8),key=lambda z:(-z[0][0],z[0][1][0][0])); assert len(rows)==13
    t(L,190,'21 people. The same names.',204,600,serif=True); t(L,392,'Often within three days.',204,600,RUST,serif=True)
    t(L,488,'One column is one person. One dot is what that person gave on the days shown.',72,450,SEC,width=RR-L); P.d.line((L,536,RR,536),fill=INK,width=5)
    use=collections.Counter(x for (n,w),k in rows for x in {q[1] for q in w}); cols=sorted(GROUP,key=lambda l:(GROUP[l],l in 'S',l in 'J',-use[l],l)); gap=34; x0=1235; u=(3412-x0-gap*3)/21; r=u*.455; X={}; x=x0; g0=0
    for l in cols:
        if GROUP[l]!=g0: x+=gap; g0=GROUP[l]
        X[l]=x+u/2; x+=u
    top=960; rh=212
    for g,a,b in((0,'Anthropic','13 people'),(1,'AI safety groups','4 people')):
        xs=[X[l] for l in cols if GROUP[l]==g]; m=(xs[0]+xs[-1])/2; t(m,top-122,a,86 if g==0 else 62,720,COL[g],'m',width=xs[-1]-xs[0]+u); t(m,top-56,b,60,500,COL[g],'m'); P.d.line((xs[0]-r,top-24,xs[-1]+r,top-24),fill=COL[g],width=8)
    for l,n in(('P','OpenAI'),('S','Google'),('M','Jane Street'),('J','not employed')): P.slant(X[l]-20,top-36,n,50,COL[GROUP[l]],700); P.d.line((X[l]-r,top-24,X[l]+r,top-24),fill=COL[GROUP[l]],width=8)
    t(1165,top-114,'of the 21',62,560,SEC,'r'); t(1165,top-46,'within 3 days',62,560,SEC,'r')
    y=top; shown=0
    for i,((n,w),k) in enumerate(rows):
        P.d.line((L,y,RR,y),fill=RULE if i else INK,width=3)
        if i%2==0: P.d.rectangle((L-20,y+3,RR+30,y+rh-1),fill='#f5f1e7')
        c=RC[k]; t(L,y+92,c['name_on_card'],84,680,width=790); t(L,y+168,c['role_on_card'],56,500,RUST if c['asked_in_public'] else SEC,width=600)
        t(1165,y+104,str(n),124,760,RUST,'r'); t(1165,y+168,span(w[0][0],w[-1][0]).split(',')[0].replace(' - ','-').replace('April','Apr.')+f" '{D(w[0][0]).year%100}",56,680,INK,'r')
        cy=y+rh-r-12; now=collections.defaultdict(float)
        for q in w: now[q[1]]+=q[2]
        ever={q[1] for q in by[k]}
        for l in ever-set(now): P.disc(X[l],cy,r,COL[GROUP[l]],l,.24)
        for l,v in now.items(): P.disc(X[l],cy,r,COL[GROUP[l]],l); P.slant(X[l]+r*.05,cy-r*1.0,money(v),36,INK,600); shown+=1
        y+=rh
    P.d.line((L,y,RR,y),fill=INK,width=5)
    t(L,y+106,'At each of these 13, eight or more of the 21 gave within three days.',92,720,width=RR-L); y+=106
    for s in(f'In all they gave {money(TOTAL)} to 35 names, each of them backed by at least ten of the 21.',
             "For Bores and Wiener a blog asked in public. Nothing here says who chose the names, or that anybody did.",
             "People at some lobbying firms give together even more often. It's their own money, not the employer's."): y+=78; t(L,y,s,64,520,SEC,width=RR-L)
    y+=74; t(L,y,"Pale: gave to that name on other days. The employer is the one a person printed most often. Bores paid half back, and that is out. Ossoff: a joint fund.",50,450,MUTE,width=RR-L)
    y+=62; t(L,y,'Sources   Reports to the Federal Election Commission and to the campaign finance office of Massachusetts, 2025 and 2026.',50,450,MUTE,width=RR-L); y+=50
    print('CARD_2 rows',len(rows),'dots',shown,'dollars on it',round(sum(q[2] for (n,w),k in rows for q in w),2),[(k,n) for (n,w),k in rows]); return P.im.crop((0,0,W,y))
def whole():
    W=6000; L,RR=140,5860; P=Pen(W,9000); t=P.t; d0,d1=o('2025-01-01'),o('2026-12-10'); r=23; st=2*r+3; x0=1330
    t(L,270,'21 people. The same names.',290,600,serif=True); t(L,556,'Often within three days.',290,600,RUST,serif=True)
    for i,s in enumerate((f'One row is one name, one letter is one person, one dot is what that person gave on that day. {N} dots, {money(TOTAL)}.','These 35 names got money from at least ten of the 21, in the order of their busiest week. Busy weeks are drawn wider, and dots of one day stand side by side.')): t(L,682+i*92,s,74,450,SEC,width=RR-L)
    P.d.line((L,820,RR,820),fill=INK,width=6)
    # time: every week as wide as its gifts need
    n=[0]*((d1-d0)//7+1)
    for v in by.values():
        c=collections.Counter(q[0] for q in v); need=collections.Counter()
        for q,k in c.items(): need[(q-d0)//7]+=k
        for i,k in need.items(): n[i]=max(n[i],math.ceil(k/3))
    w=[.45+c*1.0 for c in n]; s=sum(w); e=[x0]
    for q in w: e.append(e[-1]+q/s*(RR-x0-r))
    def sx(d): i=(d-d0)/7; j=int(i); return e[j]+(i-j)*(e[j+1]-e[j])
    def wk(v):
        b=(0,0)
        for i,z in enumerate(v):
            c=len({q[1] for q in v[i:] if q[0]<=z[0]+6})
            if c>b[0]: b=(c,z[0])
        return b[1]
    order=sorted(by,key=lambda k:(wk(by[k]),-len({q[1] for q in by[k]}))); top=1310; rh=152; bot=top+rh*35
    y,m=2025,1; i=0
    while dt.date(y,m,1).toordinal()<=d1:
        a=dt.date(y,m,1).toordinal(); y2,m2=(y,m+1) if m<12 else (y+1,1); b=min(dt.date(y2,m2,1).toordinal(),d1); xa,xb=sx(a),sx(b)
        if i%2: P.d.rectangle((xa,top,xb,bot),fill=BAND)
        z=50; nm=MON[m-1]
        if P.w(nm,z,640)>xb-xa-10: nm=nm[0]
        t((xa+xb)/2,top-26,nm,z,640,INK,'m')
        if m==1 and i: P.d.line((xa,top-80,xa,bot),fill='#b9b3a4',width=4)
        y,m=y2,m2; i+=1
    for j,(d,a,b) in enumerate((('2025-01-27','Jan. 27, 2025','Manny Rutinel starts'),('2025-10-20','Oct. 20','Alex Bores starts, and a blog asks for money in public'),('2025-10-22','Oct. 22','Scott Wiener starts, and the blog asks again'))):
        x=sx(o(d)+.5); yy=910+[152,0,76][j]; q=t(x+16,yy,a,62,740); t(x+34+q,yy,b,62,480,SEC); P.dash(x,yy-46,bot,'#8b8678',4)
    for q,yr in((x0-20,'2025'),(sx(o('2026-01-01')),'2026')): P.d.rectangle((q-8,top-150,q+P.w(yr,72,740)+8,top-84),fill=PAPER); t(q,top-92,yr,72,740,RUST)
    t(x0-40,top-26,'in all',50,500,MUTE,'r')
    moved=0; full=0; tot=0
    for i,k in enumerate(order):
        y=top+rh*i; v=by[k]; c=RC[k]; P.d.line((L,y,RR,y),fill=RULE if i else INK,width=3); hot=c['asked_in_public']; t(L,y+70,c['name'],62,660,width=850); t(L,y+124,c['role'],44,480,SEC,width=850); t(x0-40,y+88,money(sum(q[2] for q in v)),62,720,RUST,'r')
        on=[False]*len(v)
        for a in range(len(v)):
            J=[b for b in range(a,len(v)) if v[b][0]-v[a][0]<=2]
            if len({v[b][1] for b in J})>=3:
                for b in J: on[b]=True
        lane=[-1e9]*3; pts=[]
        for q,f in zip(v,on):
            x=sx(q[0]+.5); free=[j for j in range(3) if lane[j]+st<=x]; j=free[0] if free else lane.index(min(lane)); xx=x if free else lane[j]+st; lane[j]=xx; pts.append([xx,j,q,f,x])
        # a crowd of one day stands around its day, not behind it
        pts.sort(key=lambda p:p[0]); runs=[[pts[0]]]
        for p in pts[1:]: runs[-1].append(p) if p[0]-runs[-1][-1][0]<=st*1.3 else runs.append([p])
        end=x0-st
        for run in runs:
            f=run[0]; q=D(f[2][0]); sh=max(0,min(sum(p[0]-p[4] for p in run)/len(run),f[0]-end-st,f[0]-r-sx(dt.date(q.year,q.month,1).toordinal())))
            for p in run: p[0]-=sh
            end=run[-1][0]
        for j in range(3):
            lim=RR-r
            for p in reversed([p for p in pts if p[1]==j]): p[0]=min(p[0],lim); lim=p[0]-st
        for xx,j,q,f,x in pts: moved=max(moved,abs(xx-x)); full+=f; P.disc(xx,y+6+r+j*(st-1),r,COL[GROUP[q[1]]],q[1],1 if f else .32); tot+=1
    y=bot; P.d.line((L,y,RR,y),fill=INK,width=6); x=L; y+=96
    for g,ls,n_ in((0,'ABCDEFGHILNQR','Anthropic'),(1,'KOTU','AI safety group'),(2,'P','OpenAI'),(2,'S','Google'),(3,'M','Jane Street'),(3,'J','not employed')):
        for l in ls: P.disc(x+28,y-20,28,COL[g],l); x+=62
        x+=14; x+=t(x,y,n_,58,620,COL[g])+56
    t(L,y+124,'At 13 of these names, eight or more of the 21 gave within three days.',110,720,width=RR-L); y+=124
    for s in("For Bores and Wiener a blog asked in public. Nothing here says who chose the names, or that anybody did. People at some lobbying firms give together even more often.",
             "It's their own money, and no employer pays it. The letter shows the employer that a person printed most often. Pale: fewer than three of them within three days."): y+=88; t(L,y,s,66,500,SEC,width=RR-L)
    y+=84; t(L,y,'Paid-back money is out. The sums of Ossoff, Schiff, Lieu, Flanagan and Pappas include joint funds, which share the money with others; $14,000 of Luján went to a PAC. Federal gifts of $500 or more, state gifts of $100 or more.',54,450,MUTE,width=RR-L)
    y+=72; t(L,y,'Sources   Federal Election Commission, reports to Nov. 23, 2026; campaign finance offices of Alaska, California, Maryland and Massachusetts.',54,450,MUTE,width=RR-L); y+=60
    print('CARD rows',len(order),'dots',tot,'full',full,'moved at most px',round(moved)); return P.im.crop((0,0,W,y))
if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT; big=whole(); big.save(out/'CARD.png',optimize=True); card().save(out/'CARD_2.png',optimize=True)
    if len(sys.argv)<2:
        for px in(390,430,1000): big.resize((px,round(big.height*px/big.width)),Image.LANCZOS).save(ROOT/f'preview{px}.png',optimize=True)
