"""python3 -IB build/draw_second.py OUT.png : who of the first givers of three campaigns had given to Jay Shooster in Florida before. Every number comes out of ../tables."""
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
T=rows('the_first_days.tsv'); assert [t['campaign'] for t in T]==['Manny Rutinel','Alex Bores','Scott Wiener']
P,R,COLS=74,30,40
text(M,250,'First they gave to Jay Shooster.',170,680,INK,True)
text(M,450,'Then to three sponsors of AI laws.',170,680,RUST,True)
text(M,610,'Each dot is one person who gave in the first days of a campaign for Congress.',80,500,SEC)
text(M,715,"Red: had given in Florida before, to Shooster's race or a committee beside it.",80,500,SEC)
y=790
for t,days,law in zip(T,('first five days','first day','first day'),("Colorado's AI law","New York's AI law","California's AI law")):
    a,n=int(t['of_them_gave_in_florida_before']),int(t['people_named']); rule(y)
    x=text(M,y+215,f'{a} of {n}',200,680,RUST,True)+60
    text(x,y+120,f"{t['campaign']}, {law}",88,680); text(x,y+215,f"{days}, {t['percent_of_the_dollars']} percent of the dollars",80,500,SEC)
    y=dots(M,y+280,[RUST]*a+[GRAY]*(n-a),COLS,P,R)+75
rule(y)
s=[int(t['of_them_list_anthropic']) for t in T]; assert s==[2,4,3]
text(M,y+125,'Of the red dots two, four and three list Anthropic.',80,600)
text(M,y+230,'Politico: Shooster bundled gifts from those old donors, and from many others.',80,500)
text(M,y+335,"The reports don't say who was asked. Each person's own money.",80,500)
text(M,y+455,'Source: Federal Election Commission; Florida Division of Elections',80,450,MUTE)
save(round(y+540))
