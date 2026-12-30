"""Draws CARD.png out of ../tables/names.tsv and ../tables/daily_counts.tsv: 25 names, each from 30 days before to 30 days after the three busiest days of the 21, and Alex Bores for comparison.
Run: python3 -IB build/draw_card.py [folder for the picture; without it the page's own folder, with the previews]"""
import collections,csv,sys
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parent; ROOT=B.parent
PAPER,INK,SEC,MUTE,RULE,RED,BLUE,PANEL='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#b04130','#275a82','#eeebe2'
rd=lambda n:list(csv.DictReader(open(ROOT/'tables'/n,encoding='utf8'),delimiter='\t'))
N=rd('names.tsv'); DAY=collections.defaultdict(dict)
for r in rd('daily_counts.tsv'): DAY[r['name']][int(r['days_from_the_wave'])]=(int(r['the_21']),int(r['others']) if r['others'] else None)
SUM=[r for r in N if r['in_the_sum']=='yes']; BORES=next(r for r in N if r['name']=='Alex Bores'); FROM,TO=-30,32
SHORT={'Americans for Responsible Innovation PAC':'Responsible Innovation PAC','Americans for AI Accountability':'AI Accountability PAC'}
T21=sum(int(r['the_21']) for r in SUM); OTH=sum(int(r['others']) for r in SUM); USUAL=sum(float(r['others_usual']) for r in SUM)
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(B/'fonts'/('newsreader.woff2' if serif else 'inter.woff2'),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
W=3600; L,RR=110,3490; im=Image.new('RGB',(W,4500),PAPER); d=ImageDraw.Draw(im)
def t(x,y,s,z=84,w=550,c=INK,a='l',serif=False,width=None):
    z0=z
    while width and d.textlength(s,font=font(z,w,serif))>width: z-=1
    if z<z0*.8: print('SMALL',z0,'->',z,s)
    d.text((x,y),s,fill=c,font=font(z,w,serif),anchor=a+'s'); return d.textlength(s,font=font(z,w,serif))
def strip(r,x,y,day,up,down,h21):
    """red: one step a person, the same step for every name; blue: hangs down, the busiest day of that name is the longest bar"""
    q=DAY[r['name']]; top=max((q[k][1] or 0) for k in range(FROM,TO+1)); top=max(top,1)
    d.rectangle((x+(-FROM)*day,y-up,x+(3-FROM)*day-1,y+down),fill=PANEL)
    for k in range(FROM,TO+1):
        a,b=q[k]; xx=x+(k-FROM)*day
        if a: d.rectangle((xx+1,y-a*h21,xx+day-2,y-1),fill=RED)
        if b: d.rectangle((xx+1,y+4,xx+day-2,y+4+max(3,round(b/top*(down-6)))),fill=BLUE)
    for k in range(FROM,TO+1):   # no line where no report covers the day or the campaign had not begun
        if q[k][1] is not None or q[k][0]: d.line((x+(k-FROM)*day,y+1,x+(k-FROM+1)*day,y+1),fill=INK,width=3)
def numbers(r,x,y,z=92):
    t(x+150,y,r['the_21'],z,760,RED,'r'); w=t(x+205,y,f"{int(r['others']):,}",z,760,BLUE); t(x+205+w+18,y,f"({float(r['others_usual']):,.0f})",round(z*.8),480,SEC)
t(L,200,'These 21 people gave in bursts.',216,600,serif=True); t(L,410,"The other donors didn't move.",216,600,RED,serif=True)
t(L,520,'25 campaigns, PACs and parties, each around the busiest three days of the 21.',84,450,SEC,width=RR-L)
xa=L; w=t(xa,640,'Red, up: ',84,720,RED); w+=t(xa+w,640,'the 21, one step a person.  ',84,480,SEC); w+=t(xa+w,640,'Blue, down: ',84,720,BLUE); t(xa+w,640,"other donors, each name's own scale.",84,480,SEC,width=RR-xa-w)
day=25; X=1080; NX=X+(TO+1-FROM)*day+30; rh=104; top=800; END=X+(TO+1-FROM)*day
t(X,top-26,'30 days before',68,480,MUTE); t(X+(1.5-FROM)*day,top-26,'the 3 days',68,680,INK,'m'); t(END,top-26,'30 days after',68,480,MUTE,'r'); t(NX+135,top-26,'21',72,720,RED,'r'); t(NX+190,top-26,'others (average)',72,720,BLUE,width=RR-NX-190)
rows=SUM; assert len(rows)==25
for i,r in enumerate(rows):
    y=top+i*rh; d.line((L,y,RR,y),fill=RULE if i else INK,width=3)
    strip(r,X,y+70,day,69,32,7.5); t(L,y+79,SHORT.get(r['name'],r['name']),78,620,width=X-L-30); numbers(r,NX-15,y+81,82)
y=top+25*rh; d.line((L,y,RR,y),fill=INK,width=5); by=y+165
strip(BORES,X,by,day,162,140,7.5); t(L,y+110,'Alex Bores',110,720); t(L,y+200,'When there was news,',84,520,SEC); t(L,y+288,'everybody came.',84,520,SEC); numbers(BORES,NX-15,by+42,116)
xb=X+(4-FROM)*day+14; t(xb,y+72,'The campaign starts,',68,520,SEC); t(xb,y+146,'and a blog asks for money.',68,520,SEC,width=END-xb)
y+=320; d.line((L,y,RR,y),fill=INK,width=5)
for x,c,n,a,b in((L,RED,f'{T21}','times one of the 21 gave.','Usual: 3 or 4.'),(1640,BLUE,f'{OTH:,}','times somebody else gave.',f'Average: {USUAL:,.0f}. Median: 1,070.')):
    d.rectangle((x,y+48,x+14,y+232),fill=c); w=t(x+46,y+222,n,240,640,c,serif=True); t(x+46+w+40,y+124,a,78,680,width=RR-x-86-w); t(x+46+w+40,y+216,b,78,520,SEC)
y+=325
for s in("The days were picked because the 21 gave most then. Bores, Wiener and Rutinel aren't in the sums.","AI news seldom moves other big donors, so this doesn't rule it out. Friends or an event would look the same.","I haven't found a record that says who chose these names. It's their own money, and it's legal."): t(L,y,s,78,520,INK,width=RR-L); y+=96
t(L,y+6,'Other donors: $500 or more, outside the AI world. Source: Federal Election Commission, reports to Nov. 23, 2026.',62,450,MUTE,width=RR-L); y+=60
im=im.crop((0,0,W,min(4500,y))); print('CARD',im.size,round(im.height/im.width,3),'names',len(rows),'the 21',T21,'others',OTH,'usual',round(USUAL))
out=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT; im.save(out/'CARD.png',optimize=True)
if len(sys.argv)<2:
    for px in(390,430,1000): im.resize((px,round(im.height*px/im.width)),Image.LANCZOS).save(ROOT/f'preview{px}.png',optimize=True)
