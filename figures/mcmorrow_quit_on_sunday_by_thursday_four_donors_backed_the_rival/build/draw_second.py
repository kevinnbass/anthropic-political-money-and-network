"""python3 -IB build/draw_second.py OUT.png : the 193 people who had given McMorrow $7,000, and who of them gave El-Sayed $7,000 in the nine days after McMorrow quit. Every number comes out of ../tables."""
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
V={r['when']:r for r in rows('what_the_193_gave_el_sayed.tsv')}; N=V['July 5 to 14, 2026']; B=V['before July 5']
# who_moved_by_employer.tsv has two columns called of_them_7000: the third is to McMorrow, the last is to El-Sayed. So by position.
E_=[l.split('\t') for l in (ROOT/'tables/who_moved_by_employer.tsv').read_text().rstrip('\n').split('\n')][1:]
assert {r[0] for r in E_}=={'Anthropic','Coefficient Giving','Google','Jane Street','Trajectory Labs','everybody else'}
g={r[0]:int(r[2]) for r in E_}; m={r[0]:int(r[4]) for r in E_}; rest,gone=g.pop('everybody else'),m.pop('everybody else'); ours,moved=sum(g.values()),sum(m.values())
n=int(N['people_who_gave_mcmorrow_7000']); six=int(N['gave_el_sayed_7000']); less=int(N['gave_him_3500_to_6999'])+int(N['gave_him_less'])
assert ours+rest==n and moved+gone==six and [m[k] for k in ('Anthropic','Google','Jane Street','Trajectory Labs','Coefficient Giving')]==[3,1,1,1,0] and (six,less,int(B['gave_el_sayed_7000']))==(6,2,1)
P=118; R=46; COLS=25
text(M,250,f'When McMorrow quit, six of {n}',158,680,RUST,True)
text(M,440,'maximum donors gave the rival $7,000',158,680,INK,True)
text(M,610,"Each dot is one person who had given Mallory McMorrow $7,000 for Michigan's",80,500,SEC)
text(M,715,'Senate race. Red dots gave Abdul El-Sayed $7,000 in the nine days after July 5.',80,500,SEC)
rule(790)
x=text(M,1110,f'{moved} of {ours}',300,680,RUST,True)+70
text(x,960,'who list Anthropic, Google, Jane Street,',88,600); text(x,1075,'Trajectory Labs or Coefficient Giving',88,600)
y=dots(M,1200,[RUST]*moved+[GRAY]*(ours-moved),COLS,P,R)
rule(y+95); y+=95
x=text(M,y+320,f'{gone} of {rest}',300,680,MUTE,True)+70
text(x,y+285,'others who had given that much',88,600)
y=dots(M,y+410,[RUST]*gone+[GRAY]*(rest-gone),COLS,P,R)+90
rule(y)
text(M,y+125,'The six: three list Anthropic, one Google, one Jane Street, one Trajectory Labs.',80,600)
text(M,y+230,'Two others gave El-Sayed less then. One other gave $7,000 in May 2025.',80,500)
rule(y+295)
text(M,y+415,'I chose these employers after I had seen the gifts.',80,700)
text(M,y+525,"Each person's own money, not the employer's. Source: federal campaign reports",80,450,MUTE)
save(round(y+610))
