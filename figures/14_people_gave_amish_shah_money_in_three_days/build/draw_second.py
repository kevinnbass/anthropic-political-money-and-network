"""python3 -IB build/draw_second.py OUT.png : who of the givers to Amish Shah also gave to Bores, Wiener and Rutinel, the 19 with $500 or more in three days beside the 435 before them. Every number comes out of ../tables."""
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
def table(n): return list(csv.DictReader([l for l in (ROOT/'tables'/n).read_text().split('\n') if l and not l.startswith('#')],delimiter='\t',quoting=csv.QUOTE_NONE))
C={r['what']:float(r['number']) for r in table('the_counts.tsv')}; T=table('seven_thousand_each.tsv'); P_=table('the_people.tsv'); G=[g for g in table('every_gift_on_the_map.tsv') if g['receiver']=='Amish Shah']
n=len({g['person'] for g in G}); dollars=sum(float(g['dollars']) for g in G); early=int(C['people who gave Shah $500 or more before April 29, 2026']); one=int(C['of the 435 who gave to all three']); now=int(C['people who gave Shah $500 or more in one gift April 29 to May 1, 2026'])
all3=[p for p in {g['person'] for g in G} if {t['candidate'] for t in T if t['person']==p and float(t['dollars'])==7000}=={'Alex Bores','Scott Wiener','Manny Rutinel'}]
anth=sum(p['group']=='Anthropic' for p in P_); W_=next(r for r in table('who_got_it.tsv') if r['receiver']=='Amish Shah'); others,theirs=int(W_['other_people_same_days']),float(W_['their_dollars'])
assert min(float(g['dollars']) for g in G)>=500 and {g['day'] for g in G}<={'2026-04-29','2026-04-30','2026-05-01'} and (n,len(all3),anth,early,one,now)==(14,14,7,435,1,19) and C['of the 19 who gave to all three']==n
P=84; R=34; COLS=35
text(M,250,f'{n} people gave Shah ${dollars:,.0f}.',142,680,RUST,True)
text(M,430,'All backed the same three other Democrats.',142,680,INK,True)
text(M,600,'Each dot is a person who gave to Amish Shah, who won a House seat in Arizona.',80,500,SEC)
text(M,705,'Red dots also gave to three Democrats behind AI laws: Bores, Wiener and Rutinel.',80,500,SEC)
rule(790)
x=text(M,1110,f'{len(all3)} of {now}',300,680,RUST,True)+70
text(x,960,'people who gave Shah $500 or more',88,600); text(x,1075,'from April 29 to May 1, 2026',88,600)
y=dots(M,1200,[RUST]*len(all3)+[GRAY]*(now-len(all3)),COLS,P,R)+95
rule(y)
x=text(M,y+320,f'{one} of {early}',300,680,MUTE,True)+70
text(x,y+170,'people who gave Shah $500 or more',88,600); text(x,y+285,'before April 29, 2026',88,600)
y=dots(M,y+410,[RUST]*one+[GRAY]*(early-one),COLS,P,R)+90
rule(y)
text(M,y+125,f'Seven of the {n} list Anthropic. By Sept. 22 each had given all three $7,000 apiece.',80,500)
text(M,y+230,f'The report names {others} others in the same three days, ${theirs:,.0f} in all.',80,500)
rule(y+295)
text(M,y+415,"Each person's own money, not the employer's. Who asked isn't on record here.",80,700)
text(M,y+525,'Test chosen after the gifts were seen. Source: Federal Election Commission',80,450,MUTE)
save(round(y+610))
