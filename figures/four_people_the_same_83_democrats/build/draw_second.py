"""python3 -IB build/draw_second.py OUT.png : the second picture, the 83 as a grid of names, from tables/the_83.tsv"""
import csv,sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
E=Path(__file__).resolve().parent.parent; F=str(E/'build/fonts')+'/'
def f(s,w,serif=False):
    x=ImageFont.truetype(F+('newsreader.woff2' if serif else 'inter.woff2'),s); x.set_variation_by_axes([w,48] if serif else [26,w]); return x
R=list(csv.DictReader(open(E/'tables/the_83.tsv'),delimiter='\t')); assert len(R)==83
LAST={'Robert White, Jr.':'White','Raymond E. Smith, Jr.':'Smith','Oliver G. Gilbert III':'Gilbert','Frederick Douglas Haynes III':'Haynes','Richard Ojeda II':'Ojeda','Marni von Wilpert':'von Wilpert','Darializa Avila Chevalier':'Avila Chevalier','Katy Padilla Stout':'Padilla Stout','Sarah Trone Garriott':'Trone Garriott'}
im=Image.new('RGB',(3600,4330),'#faf9f5'); d=ImageDraw.Draw(im); INK,SEC,RUST='#141413','#4a4843','#9a3e20'
d.text((100,60),'Four people. The same 83 Democrats.',font=f(196,600,True),fill=INK); d.text((100,262),'Only one lists Anthropic.',font=f(196,600,True),fill=RUST)
d.text((100,500),'Each name got $10,000 through the PAC of Rep. Sara Jacobs, November 13 to 16, 2026:',font=f(66,560),fill=SEC)
x=100
for l,c,t in (('A',RUST,'$7,000  Anthropic'),('B','#1d4e6b','$1,000  Trajectory Labs'),('C','#8a6a00','$1,000  no employer'),('D',INK,'$1,000  Jane Street')):
    d.ellipse((x,620,x+84,704),fill=c); d.text((x+42,662),l,font=f(54,740),fill='#fff',anchor='mm'); d.text((x+104,662),t,font=f(62,640),fill=INK,anchor='lm'); x+=104+f(62,640).getlength(t)+70
assert x<3600,x
d.line((100,770,3500,770),fill=INK,width=5)
S=sorted(R,key=lambda r:(r['state'],r['district'])); y0,h=800,150
for i,r in enumerate(S):
    X=100+(i//21)*860; y=y0+(i%21)*h; n=LAST.get(r['member'],r['member'].split()[-1]); dist=r['state']+('' if r['district']=='00' else '-'+str(int(r['district'])))
    col=RUST if n in('Wiener','Rutinel','Irwin') else INK
    s=74
    while f(s,680).getlength(n)>800: s-=2
    d.text((X,y+8),n,font=f(s,680),fill=col); d.text((X,y+94),dist,font=f(44,560),fill=SEC)
    for j,c in enumerate((RUST,'#1d4e6b','#8a6a00',INK)): d.ellipse((X+190+j*50,y+100,X+226+j*50,y+136),fill=c)
b=y0+21*h+20; d.line((100,b,3500,b),fill=INK,width=5)
for k,t in enumerate(('Red: got AI laws through their states. The one new Democrat missing: Eric Jones, called Nov. 13.','An employer stands for one person and that person\'s own money. No record found says who made the list.','Sources: Federal Election Commission, report 2053516; Clerk of the House, December 17, 2026.')): 
    ft=f(62 if k<2 else 52,600 if k==0 else 500); assert ft.getlength(t)<3420,t; d.text((100,b+30+k*88),t,font=ft,fill=INK if k==0 else SEC)
im.save(sys.argv[1])
