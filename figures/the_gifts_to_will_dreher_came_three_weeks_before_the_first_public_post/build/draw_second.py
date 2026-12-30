"""python3 -IB build/draw_second.py OUT.png : who had given to Will Dreher before and after April 28, 2026. Every number comes out of ../tables."""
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
A,B_,C,_=rows('before_and_after.tsv'); n=lambda r:(int(r['of_them_from_the_ai_world']),int(r['people_who_gave_dreher'])); (a0,a1),(b0,b1),(c0,_)=n(A),n(B_),n(C)
dreher=[g for g in rows('every_gift_on_the_map.tsv') if g['receiver']=='Will Dreher']; assert len({g['person'] for g in dreher if g['day']<='2026-05-03'})==b0==21 and len({g['person'] for g in dreher if g['day']<='2026-05-20'})==c0==24
P,R,COLS=118,46,25
text(M,250,'The gifts came first.',156,680,INK,True)
text(M,450,'The public post came three weeks later.',156,680,RUST,True)
text(M,615,"Each dot is one person who gave to Will Dreher, who ran for Washington's State",80,500,SEC)
text(M,720,'House on rules for AI. Red: from the AI world.',80,500,SEC)
rule(795)
x=text(M,1060,f'{a0} of {a1}',240,680,MUTE,True)+70
text(x,1045,'April 11 to 27, 2026, the first givers',88,600)
y=dots(M,1150,[RUST]*a0+[GRAY]*(a1-a0),COLS,P,R)+90
rule(y)
x=text(M,y+265,f'{b0} of {b1}',240,680,RUST,True)+70
text(x,y+250,'April 28 to May 3, the next six days',88,600)
y=dots(M,y+355,[RUST]*b0+[GRAY]*(b1-b0),COLS,P,R)+90
rule(y)
text(M,y+150,'May 21: the first post I found from outside the campaign that asks',88,680,RUST)
text(M,y+265,f'for gifts to Dreher. By then {c0} people from the AI world had given.',88,680,RUST)
rule(y+335)
text(M,y+460,'AI world: the person lists an AI company, an AI safety group or a grant giver of',80,500)
text(M,y+565,"that field. Each person's own money, not the employer's.",80,500)
text(M,y+685,"Source: Washington Public Disclosure Commission, LessWrong",80,450,MUTE)
save(round(y+770))
