"""python3 -IB build/draw_first.py OUT.png : the seven firms by week, one dot a person. Counts from tables/seven_firms.tsv, seven_firms_by_week.tsv and the_two_periods.tsv."""
import csv,sys,datetime
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent.parent; FO=H/'build/fonts'; W,L,RR=3600,110,3490
PAPER,INK,SEC,MUTE,RULE,RUST,NEW,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b','#f3e6dc'
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(FO/('newsreader.woff2' if serif else 'inter.woff2'),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
im=Image.new('RGB',(W,5200),PAPER); d=ImageDraw.Draw(im)
def t(x,y,s,z,w=550,c=INK,a='l',serif=False,room=None):
    n=d.textlength(s,font=font(z,w,serif)); room=room or (RR-x if a=='l' else x-L)
    if n>room: sys.exit(f'too wide by {n-room:.0f}: {s}')
    d.text((x,y),s,fill=c,font=font(z,w,serif),anchor=a+'s'); return n
def save(y):
    o=im.crop((0,0,W,int(y))); o.save(sys.argv[1])
    print(o.size,round(o.height/W,3))
rows=lambda n:list(csv.DictReader(open(H/'tables'/n),delimiter='\t'))
F=[r.rstrip('\n').split('\t') for r in open(H/'tables/seven_firms.tsv')][1:]
F.sort(key=lambda r:(not r[0].startswith('AIG'),-int(r[1]))); P={(r['firm'],r['week_from_monday']):int(r['people']) for r in rows('seven_firms_by_week.tsv')}
t(L,255,'An AIG boss asked for $2,100.',240,600,serif=True); t(L,515,'Then 34 people gave it.',240,600,RUST,serif=True)
t(L,665,'Donations to Chris Dodd, next head of the Senate Banking Committee,',100,500,SEC); t(L,785,'after the election of Nov. 7, 2006. One dot is one person\'s gift.',100,500,SEC)
d.line((L,850,RR,850),fill=INK,width=5)
K=[datetime.date(2006,11,6)+datetime.timedelta(7*i) for i in range(8)]; x0=1290; cw=(RR-x0)/8; pit=44; r=18; per=6
xa=x0+cw*(1+4.5/7); t(xa+26,965,'Nov. 17: the AIG email',100,720,RUST)
for i,k in enumerate(K):
    if i%2==0: t(x0+cw*i+8,1100,'Nov. 8' if i==0 else f'{k:%b}. {k.day}',84,620,SEC)
t(L,1100,'Week from',84,560,SEC)
y=1150; ys=[]
for f in F:
    m=max(-(-P.get((f[0],str(k)),0)//per) for k in K); h=max(268,60+m*pit); hot=f[0].startswith('AIG'); c=RUST if hot else INK
    if hot: d.rectangle((0,y,W,y+h),fill=BAND)
    d.line((L,y,RR,y),fill=RULE,width=3); t(L,y+112,"AIG's finance unit" if hot else f[0],108,700,c,room=x0-L-20); t(L,y+218,f'{f[1]} people, ${int(f[2]):,}',84,560,SEC,room=x0-L-20)
    ys.append((f,y,h,hot)); y+=h
bot=ys[0][1]+ys[0][2]; yy=990
while yy<bot: d.line((xa,yy,xa,min(yy+26,bot)),fill=RUST,width=7); yy+=46
for f,q,h,hot in ys:
    for i,k in enumerate(K):
        for n in range(P.get((f[0],str(k)),0)):
            cx=x0+cw*i+8+r+pit*(n%per); cy=q+h-34-r-pit*(n//per); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=RUST if hot else NEW)
d.line((L,y,RR,y),fill=INK,width=5)
o={r['what']:r['count'] for r in rows('the_two_periods.tsv')}; T=[int(o[k]) for k in('people','dollars','people_2003_04','dollars_2003_04')]
for s,z,w,c in((f'{T[0]} people from seven firms, ${T[1]:,}, in eight weeks.',112,720,INK),(f'In all of 2003 and 2004 it was {T[2]} people and ${T[3]:,}.',96,560,INK),('The AIG email: "Senator Dodd has asked us for our support."',96,640,RUST),('Who asked at the other six, no record found says. Dodd was about to run for president.',84,500,SEC),('Sources: FEC files 2003 to 2006, by employer; Washington Times, March 30, 2009.',78,480,MUTE)):
    y+=z+38; t(L,y,s,z,w,c)
save(y+60)
