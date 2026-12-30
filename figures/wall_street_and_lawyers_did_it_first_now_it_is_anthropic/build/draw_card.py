"""python3 -I build/draw_card.py : the card from tables/leaders.tsv and tables/dots.tsv (look of the first version, E2)."""
import csv
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent; F=ROOT/'build/fonts'; W,L,RR=3600,100,3500
PAPER,INK,SEC,MUTE,RULE,RUST,BLUE,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b','#f3e6dc'
rows=lambda n:list(csv.DictReader(open(ROOT/'tables'/n),delimiter='\t',quoting=csv.QUOTE_NONE))
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(F/('newsreader.woff2' if serif else 'inter.woff2'),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
im=Image.new('RGB',(W,3400),PAPER); d=ImageDraw.Draw(im)
def t(x,y,q,z=54,w=550,c=INK,a='l',serif=False,width=None,an='s'):
    n=d.textlength(q,font=font(z,w,serif))
    if width and n>width: raise SystemExit(f'too wide by {n-width:.0f}: {q}')
    d.text((x,y),q,fill=c,font=font(z,w,serif),anchor=a+an)
WHO={'BARON & BUDD':('Baron & Budd','trial lawyers, Dallas'),'PMA GROUP':('PMA Group','lobbyists, Washington'),'THORNTON & NAUMES':('Thornton & Naumes','trial lawyers, Boston'),'BLACKSTONE':('Blackstone','Wall Street'),'PAUL WEISS':('Paul Weiss','law firm, New York'),'APOLLO':('Apollo','Wall Street'),'ANTHROPIC':('Anthropic','artificial intelligence')}
t(L,190,'Wall Street and lawyers did it first.',176,600,serif=True,width=RR-L); t(L,382,'Now it is Anthropic.',176,600,RUST,serif=True,width=RR-L)
t(L,476,'One dot is one politician who got $1,000 or more each from five or more colleagues within three days.',56,480,SEC,width=RR-L)
t(L,546,'In the dot: how many colleagues. A ring is a fund that several politicians share. The big number counts both.',56,480,SEC,width=RR-L); d.line((L,590,RR,590),fill=INK,width=4)
y=668; x0=1190; u=62; r=28; rh=150
t(L,y,'Election',46,600,SEC); t(390,y,'Company in first place',46,600,SEC); t(x0-r,y,'The politicians its people reached',46,600,SEC); t(RR,y,'people / dollars, 2026 money',46,600,SEC,'r'); y+=34
D=rows('dots.tsv'); Q=rows('leaders.tsv'); assert len(Q)==14
for q in Q:
    A=q['employer']=='ANTHROPIC'; col=RUST if A else INK; fill=RUST if A else BLUE
    if A: d.rectangle((L-14,y+2,RR+14,y+rh-2),fill=BAND)
    d.line((L,y,RR,y),fill=RULE,width=2); n,k=WHO[q['employer']]; b=y+88
    t(L,b,q['election'],64,740,col); t(390,b-24,n,54,680,col,width=760); t(390,b+26,k,42,540,RUST if A else MUTE,width=760)
    g=sorted(((x['kind']!='politician',-int(x['colleagues'])) for x in D if x['election']==q['election'])); assert sum(not a for a,_ in g)==int(q['politicians']) and len(g)==int(q['politicians'])+int(q['shared_funds'])
    for i,(fund,v) in enumerate(g):
        v=-v; m=x0+u*i; box=(m-r,b-14-r,m+r,b-14+r)
        if fund: d.ellipse(box,fill=PAPER,outline=fill,width=7)
        else: d.ellipse(box,fill=fill)
        t(m,b-13,str(v),30 if v<100 else 24,720,fill if fund else '#fff','m',an='m')
    end=x0+u*(len(g)-1)+r+24; t(end,b+7,str(len(g)),60,760,col); end+=d.textlength(str(len(g)),font=font(60,760)); right=RR-max(d.textlength(q['people']+' people',font=font(50,640)),d.textlength(f"${int(q['dollars_2026']):,}",font=font(44,540))); assert end+30<right,(q,end,right)
    t(RR,b-24,q['people']+' people',50,640,col,'r'); t(RR,b+26,f"${int(q['dollars_2026']):,}",44,540,RUST if A else SEC,'r'); y+=rh
y+=16; d.line((L,y,RR,y),fill=INK,width=4); t(L,y+86,'At Anthropic it went from none to ten politicians in under ten months.',68,700,width=RR-L); y+=160
for q in ['The next fastest since 1995, Global Crossing, took almost sixteen. The five colleagues must have five different last names.',
          'Employers as each giver lists them. The givers are people, not companies. No report says who asked. From $500 up, Brownstein Hyatt leads in 2026.']:
    t(L,y,q,50,500,SEC,width=RR-L); y+=66
t(L,y+4,'Sources   Federal Election Commission, files of individual donations and reports filed to December 27, 2026; Bureau of Labor Statistics.',44,450,MUTE,width=RR-L); y+=54
im=im.crop((0,0,W,y)); im.save(__import__('sys').argv[1] if len(__import__('sys').argv)>1 else ROOT/'CARD.png')
for p in(390,430,1000): im.resize((p,round(im.height*p/W)),Image.Resampling.LANCZOS).save(ROOT/f'preview{p}.png')
print(im.size)
