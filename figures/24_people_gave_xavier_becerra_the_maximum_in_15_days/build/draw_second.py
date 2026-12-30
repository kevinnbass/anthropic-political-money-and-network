"""python3 -IB build/draw_second.py OUT.png : the people who had given Becerra $39,200, before and in the 15 days before the primary. Every number comes out of ../tables."""
import csv,sys
from collections import Counter
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
PAPER,INK,SEC,MUTE,RULE,RUST,GRAY='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#bdb8ac'
W,M,S=3200,130,3      # width, margin; dots are drawn three times as large and made smaller, so that their edges are smooth
MIN=80                # no letter smaller than this: 10.7 px at 430 px
def rows(n): return list(csv.DictReader((ROOT/'tables'/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
def font(size,w=500,serif=False):
    assert size>=MIN; f=ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')),size); f.set_variation_by_axes([w,60] if serif else [28,w]); return f
im=Image.new('RGB',(W,4000),PAPER); d=ImageDraw.Draw(im)
def text(x,y,s,size,w=500,c=INK,serif=False,room=None):
    """draws one line with its baseline at y and stops when it doesn't fit"""
    f=font(size,w,serif); n=f.getlength(s); assert x+n<=(room or W-M)+2,('too wide',s,round(x+n)); d.text((x,y),s,font=f,fill=c,anchor='ls'); return x+n
def rule(y): d.rectangle((M,y,W-M,y+3),fill=RULE)
def dots(x,y,colors,cols,pitch,r):
    """one dot a person, row by row; x and y are the upper left corner; gives back the lower edge"""
    n=-(-len(colors)//cols); w,h=cols*pitch,n*pitch; b=Image.new('RGB',(w*S,h*S),PAPER); e=ImageDraw.Draw(b)
    for i,c in enumerate(colors):
        a,o=(i%cols*pitch+r)*S,(i//cols*pitch+r)*S; e.ellipse((a-r*S,o-r*S,a+r*S,o+r*S),fill=c)
    im.paste(b.resize((w,h),Image.LANCZOS),(x,y)); return y+(n-1)*pitch+2*r
def save(y):
    assert y<=W*1.25,('too tall',y); im.crop((0,0,W,y)).save(sys.argv[1])
C={r['what']:r['number'] for r in rows('the_counts.tsv')}; T=rows('the_36_at_the_maximum.tsv')
circle=[r for r in T if r['person']!='not of the circle']; anth=[r for r in circle if r['employer_as_printed'].startswith('Anthropic')]
n22=int(C['people who had given Becerra $39,200 or more by May 17, 2026'])
E_=rows('the_counts.tsv'); i=next(i for i,r in enumerate(E_) if r['what'].startswith('people who had given Becerra $39,200 or more by May 17')); assert E_[i+1]['what']=='of them from the circle'; c22=int(E_[i+1]['number'])
n36,n24,n12=len(T),len(circle),len(anth); assert (n36,n24,n12)==(int(C['people who gave Becerra $39,200, May 18 to June 1, 2026']),24,int(C['of the 24, list Anthropic'])) and all(r['dollars']=='39200' for r in T) and C['first gift to Becerra']=='2025-04-02'
X=1300; P=149; R=60; COL=1250
text(M,250,f'{n24} people from one circle',164,680,RUST,True)
text(M,440,'gave Becerra the maximum in 15 days',164,680,INK,True)
text(M,610,"Xavier Becerra won California's race for governor. Each dot is one person who",80,500,SEC)
text(M,715,'had given $39,200 or more. By law $39,200 is the most for one election.',80,500,SEC)
rule(790)
text(M,925,'Before: April 2, 2025, to May 17, 2026',96,700)
text(M,1270,f'{c22} of {n22}',270,680,MUTE,True,COL); text(M,1395,'came from the circle',96,600,SEC,room=COL)
dots(X,1070,[RUST]*c22+[GRAY]*(n22-c22),12,P,R)
rule(1500)
text(M,1635,'The next 15 days, May 18 to June 1, 2026',96,700)
text(M,2270,f'{n24} of {n36}',270,680,RUST,True,COL); text(M,2395,'came from the circle',96,600,RUST,room=COL)
y=1840
for k,s,c in ((n12,'list Anthropic',RUST),(n24-n12,'others from the circle',RUST),(n36-n24,'from outside the circle',GRAY)):
    text(X,y,f'{k} {s}',88,600,c if c==RUST else SEC); y=dots(X,y+42,[c]*k,12,P,R)+145
rule(2700)
text(M,2830,'The circle: people who list an AI company, a group around AI safety or effective',80,500)
text(M,2935,'altruism, or Jane Street, or who had already given $1,000 or more to both',80,500)
text(M,3040,'authors of the AI laws of New York and California, Alex Bores and Scott Wiener.',80,500)
rule(3110)
text(M,3235,"Each person's own money, not the employer's. No record says who asked for it.",80,700)
text(M,3345,"Source: California Secretary of State, all campaign reports, December 12, 2026",80,450,MUTE)
save(3440)
