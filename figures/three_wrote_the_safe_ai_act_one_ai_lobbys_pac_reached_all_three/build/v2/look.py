"""Shared drawing: paper, type, wrapped text with marked words, photographs. 3600 wide."""
import csv
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parent; E=B.parent.parent; W=3600; L=110; RR=W-110
PAPER,INK,SEC,MUTE,RULE,RUST,MARK,PALE='#faf9f5','#141413','#4a4843','#6d695f','#d9d3c5','#9a3e20','#ffe17a','#cfc9ba'
def table(n): return list(csv.DictReader((E/'tables'/f'v2_{n}').read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
@lru_cache(None)
def font(size,w=450,serif=False):
    f=ImageFont.truetype(str(E/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')),size); f.set_variation_by_axes([w,60] if serif else [28,w]); return f
usd=lambda v:f'${v:,.0f}'
class Card:
    def __init__(s,h): s.im=Image.new('RGB',(W,h),PAPER); s.d=ImageDraw.Draw(s.im); s.h=h; s.log=[]
    def w(s,t,size,w=450,serif=False): return font(size,w,serif).getlength(t)
    def t(s,x,y,t,size,fill=INK,w=450,serif=False,a='l'):
        """y is the baseline"""
        f=font(size,w,serif); n=f.getlength(t); x0=x-(n if a=='r' else n/2 if a=='m' else 0)
        assert x0>=60 and x0+n<=W-60 and y<s.h-30,('off the card',t,x0,x0+n,y)
        bb=s.d.textbbox((x0,y),t,font=f,anchor='ls'); s.log.append((bb,t))
        s.d.text((x0,y),t,font=f,fill=fill,anchor='ls'); return n
    def rich(s,x,y,width,segs,size,lead=1.32,serif=False,a='l'):
        """segs: (words, dict(fill,w,mark)); returns the baseline after the last line"""
        toks=[]
        for t,o in segs:
            for i,q in enumerate(t.split(' ')):
                if q: toks.append((q,o,not(i==0 and not t.startswith(' '))))
        sp=font(size,450,serif).getlength(' '); lines=[[]]; cur=0
        for q,o,gap in toks:
            n=font(size,o.get('w',450),serif).getlength(q); g=sp if (gap and lines[-1]) else 0
            if cur+g+n>width and lines[-1]: lines.append([]); cur=0; g=0
            lines[-1].append((q,o,g,n)); cur+=g+n
        for ln in lines:
            tot=sum(g+n for _,_,g,n in ln); xx=x-(tot if a=='r' else 0); x0=xx
            pos=[]
            for q,o,g,n in ln: pos.append((xx+g,g,q,o,n)); xx+=g+n
            for i,(px,g,q,o,n) in enumerate(pos):
                if o.get('mark'):
                    left=px-(g if i and pos[i-1][3].get('mark') else 8); s.d.rectangle([left,y-size*.86,px+n+8,y+size*.27],fill=MARK)
            for px,g,q,o,n in pos: s.t(px,y,q,size,o.get('fill',INK),o.get('w',450),serif)
            y+=size*lead
        return y
    def rule(s,y,x0=L,x1=RR,fill=RULE,w=4): s.d.line([x0,y,x1,y],fill=fill,width=w)
    def photo(s,name,x,y,w,h,cx,top,scale):
        """crop only: cx, top = middle and upper edge of the crop, as parts of the photograph; scale = crop width as part of its width"""
        s.im.paste(Image.open(B/'faces'/f'{name}.png').convert('RGB'),(x,y))      # the official portraits, cropped and made smaller
    def save(s,name):
        def hit(a,b): return min(a[2],b[2])-max(a[0],b[0])>3 and min(a[3],b[3])-max(a[1],b[1])>3
        bad=[(p[1],q[1]) for i,p in enumerate(s.log) for q in s.log[i+1:] if hit(p[0],q[0])]
        assert not bad,('text on text',bad[:6])
        s.im.save(name,optimize=True)
MONEY=table('the_money.tsv'); PAID=table('who_paid_the_pac.tsv'); WENT=table('where_the_140000_went.tsv'); WORDS=table('the_words.tsv')[0]['words']
def got(a,test=lambda r:True): return sum(float(r['dollars']) for r in MONEY if r['author']==a and float(r['dollars'])>0 and test(r))
pac=lambda r:'president' not in r['what']
BEYER,MALOY,JACOBS=got('Don Beyer',pac),got('Celeste Maloy',pac),got('Sara Jacobs',pac); PRES=got('Celeste Maloy')-MALOY
BACK=-sum(float(r['dollars']) for r in MONEY if float(r['dollars'])<0); PEOPLE=sum(int(r['people']) for r in PAID); ANT=next(int(r['people']) for r in PAID if r['employer_as_listed']=='Anthropic')
NUMS={9:'nine',27:'27'}
