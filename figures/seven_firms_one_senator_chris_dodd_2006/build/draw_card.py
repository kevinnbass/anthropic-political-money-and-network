"""python3 -IB build/draw_card.py [OUT.png] : draws the card out of the tables. One dot is one gift. No number of the card is typed here."""
import csv,datetime,sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parent; T=B.parent/'tables'
tab=lambda n:list(csv.DictReader((T/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
W,L,RR=3600,100,3500
PAPER,INK,SEC,MUTE,RULE,RUST='#faf9f5','#141413','#4a4843','#6f6b62','#e1dcd0','#9a3e20'
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(str(B/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
im=Image.new('RGB',(W,5200),PAPER); d=ImageDraw.Draw(im)
def t(x,y,s,z=54,w=550,c=INK,a='l',serif=False,width=None):
    n=z
    while width and d.textlength(s,font=font(n,w,serif))>width: n-=1
    if n<z*.8: sys.exit('too long for its box: '+s)
    d.text((x,y),s,font=font(n,w,serif),fill=c,anchor=a+'s'); return d.textlength(s,font=font(n,w,serif))
def dash(x,y,e,c):
    while y<e: d.line((x,y,x,min(y+22,e)),fill=c,width=6); y+=38
R=tab('employers_with_20_or_more_people.tsv'); G=tab('every_gift_from_these_employers.tsv'); A=tab('all_gifts_to_dodd_by_week.tsv'); S=tab('all_gifts_to_dodd.tsv')
mon=lambda q:(lambda k:k-datetime.timedelta(k.weekday()))(datetime.date.fromisoformat(q)); K=[mon(a['week_begins']) for a in A]
P=Counter((g['employer'],mon(g['day'])) for g in G)
t(L,190,'274 people at seven firms',212,600,serif=True); t(L,404,'gave to the next Banking chairman.',212,600,RUST,serif=True,width=RR-L)
t(L,524,"One dot is one person's gift to Chris Dodd, Democrat of Connecticut, by week, November 8 to December 31, 2006.",60,480,SEC,width=RR-L)
d.line((L,556,RR,556),fill=INK,width=4)
x0=1390; cw=(RR-x0)/8; pitch=30; r=12.5; per=int((cw-20)//pitch); top=930; y=top; n=0; last=None
def grid(y,e):
    for j in range(1,8): d.line((x0+cw*j,y+6,x0+cw*j,e-6),fill='#efebe1',width=3)
for j,k in enumerate(K):
    q=max(k,datetime.date(2006,11,8)); t(x0+cw*(j+.5),850,f"{q:%b}. {q.day}",50,700,INK,'m')
t(L,850,'employer',50,700); t(1330,850,'people, dollars',50,700,INK,'r')
t(x0+cw*4,900,'week that begins on',48,520,MUTE,'m')
for z in R:
    if z['kind']!=last:
        yf=y
        d.line((L,y,RR,y),fill=INK,width=4); a,b={'finance':('SEVEN FINANCE FIRMS',''),'other':('TO COMPARE','every other employer with 20 or more people')}[z['kind']]; q=t(L,y+60,a,48,760)
        if b: t(L,y+114,b,48,500,SEC)
        y+=138 if b else 82; last=z['kind']
    hot=z['employer'].startswith('AIG'); c=RUST if hot else INK; h=max(184,46+pitch*max(-(-P[z['employer'],k]//per) for k in K)); d.line((L,y,RR,y),fill=RULE,width=3); grid(y,y+h)
    t(L,y+58,z['employer'],58,700,c,width=760); t(L,y+112,z['trade'],48,520,MUTE,width=700); t(L,y+164,f"{z['people_before_the_election']} gave in 2005-06 before the election",48,520,MUTE)
    t(1330,y+58,z['people'],58,760,c,'r'); t(1330,y+110,f"${int(z['dollars']):,}",50,560,SEC,'r')
    for j,k in enumerate(K):
        for i in range(P[z['employer'],k]):
            cx=x0+cw*j+16+r+pitch*(i%per); cy=y+h-22-r-pitch*(i//per); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=RUST if hot else '#4a4843'); n+=1
    y+=h
if n!=len(G): sys.exit('a gift without a dot')
d.line((L,y,RR,y),fill=INK,width=4); t(L,y+62,'All gifts to Dodd',54,700); q=S[1]; t(1330,y+62,f"{int(q['people']):,}",54,760,INK,'r'); t(1330,y+114,f"${int(q['dollars']):,}",50,560,SEC,'r'); t(L,y+110,'everybody the report names',48,520,MUTE)
for j,a in enumerate(A): t(x0+cw*(j+.5),y+62,a['gifts'],54,640,SEC,'m'); t(x0+cw*(j+.5),y+110,'gifts',48,520,MUTE,'m')
y+=138; xa=x0+cw*(1+4.5/7)
dash(x0-8,580,930,INK); dash(x0-8,930,y-140,INK); q=t(x0+18,622,'Nov. 7',54,760); t(x0+36+q,622,'election that gives the Democrats the Senate',54,480,SEC)
dash(xa,660,800,RUST); dash(xa,930,yf-8,RUST); q=t(xa+18,704,'Nov. 17',54,760,RUST); t(xa+36+q,704,'AIG unit\'s boss emails colleagues: Dodd is "next in line"',54,480,RUST,width=RR-xa-40-q)
t(RR,780,'January 2007: Dodd chairs the Senate Banking Committee',52,600,INK,'r')
f=[z for z in R if z['kind']=='finance']; pe=sum(int(z['people']) for z in f); do=sum(int(z['dollars']) for z in f)
d.line((L,y,RR,y),fill=INK,width=4); y+=80
t(L,y,f"{pe} people at the seven firms, ${do:,}. Only the AIG email is known.",64,760,width=RR-L); y+=74
t(L,y,'No record found says who asked at the other six. In all of 2003 and 2004 about 150 people at these firms had given to Dodd.',52,560,SEC,width=RR-L); y+=66
t(L,y,"On January 11, 2007 Dodd announced a run for president. An employer line is one person's own money, not the employer's.",52,560,SEC,width=RR-L); y+=64
t(L,y,'Sources   Federal Election Commission, gifts of 2003 to 2006; Hot Air and Sunlight Foundation, March 30, 2009, on the email; Senate Banking Committee.',46,500,MUTE,width=RR-L); y+=48
im=im.crop((0,0,W,int(y))).resize((3000,round(y*3000/W)),Image.Resampling.LANCZOS); o=Path(sys.argv[1]) if len(sys.argv)>1 else B.parent/'CARD.png'; im.save(o)
if len(sys.argv)<2:
    for s in(390,430,1000): im.resize((s,round(im.height*s/3000)),Image.Resampling.LANCZOS).save(B.parent/f'preview{s}.png')
print(im.size,n,'dots')
