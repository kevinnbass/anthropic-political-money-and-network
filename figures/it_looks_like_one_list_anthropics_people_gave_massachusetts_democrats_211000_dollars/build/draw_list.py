"""Picture 3, the list: 19 names in four blocks, 17 people in columns, one dot a gift. Drawn by payouts-desk, checked by payouts-supervisor."""
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, table, require

A = table('the_list')
X16 = table('the_sixteen_and_everybody_else')
N = list(A[0])[1:20]
title = ['17 people at Anthropic.', '19 names, block by block.']
W,H,L,R=3000,3600,86,2914
PAPER,INK,SEC,MUTE,RULE,RUST,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#f3e6dc'
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(BUILD/'fonts'/('newsreader.woff2' if serif else 'inter.woff2'),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f


def render():
    im=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(im)
    def t(x,y,s,size=54,w=550,c=INK,a='l',serif=False,width=None):
        while width and d.textlength(s,font=font(size,w,serif))>width: size-=1
        d.text((x,y),s,fill=c,font=font(size,w,serif),anchor=a+'s'); return d.textlength(s,font=font(size,w,serif))
    def line(y,c=INK,x0=L,x1=R,w=3): d.line((x0,y,x1,y),fill=c,width=w)
    t(L,160,title[0],172,600,INK,serif=True)
    t(L,330,title[1],172,600,RUST,serif=True,width=R-L)
    t(L,412,'Gifts to Massachusetts Democrats, deposited August 7 to November 14, 2026, while the state is writing its AI law.',50,450,SEC,width=R-L)
    line(450)
    B=[(0,6),(6,11),(11,16),(16,19)]
    role={'Karen Spilka':'Senate president','Ronald Mariano':'House speaker','Aaron Michlewitz':'negotiates the AI law','Barry R. Finegold':'negotiates the AI law','Michael J. Rodrigues':'negotiates the AI law','Michael Rush':'offered the audits','Maura T. Healey':'Governor','Kimberley Driscoll':'Lt. Governor'}
    nm={'Barry R. Finegold':'Barry Finegold','Committee for a Democratic Senate Pol Action Comm.':'Senate Democrats\' fund','House Victory Fund Political Action Committee':'House Democrats\' fund','Michael J. Rodrigues':'Michael Rodrigues','William N. Brownsberger':'William Brownsberger','Mark James Cusack':'Mark Cusack','Michael J. Finn':'Michael Finn','Nicholas P. Collins':'Nicholas Collins','Democratic State Committee':'State Democratic Party','Maura T. Healey':'Maura Healey'}
    sh=lambda a:tuple(any(float(a[k] or 0) for k in N[p:q]) for p,q in B)
    G=[((1,1,1,1),5),((1,1,1,0),4),((1,1,0,0),2),((1,0,0,0),3),((1,0,0,1),1),((0,0,0,1),2)]
    P=[[a for a in A if tuple(map(int,sh(a)))==s] for s,_ in G]; require([len(p) for p in P]==[n for _,n in G],'groups')
    cw,gap,x0=84,80,1088; X=[]; x=x0
    for p in P: X.append(x); x+=cw*len(p)+gap
    top=830; rh=82; bg=34; Y=[]; y=top
    for p,q in B: Y.append(y); y+=rh*(q-p)+bg
    bot=y-bg
    # heads
    what=[('gave to','all 19'),('gave to','16'),('to','11'),('to','6'),('to','9'),('to','3')]
    for i,p in enumerate(P):
        c=X[i]+cw*len(p)/2
        t(c,590,str(len(p)),124,650,RUST,'m',True); t(c,650,'person' if len(p)==1 else 'people',46,600,INK,'m')
        for j in range(len(p)):
            m=X[i]+cw*j+cw/2; d.ellipse((m-15,684,m+15,714),fill=INK); d.pieslice((m-29,718,m+29,790),180,360,fill=INK)
    t(L,590,'The 19 names',84,600,INK,serif=True); t(L,650,'They come in four blocks.',46,500,SEC)
    t(L,700,'One column is one person.',46,500,SEC); t(L,750,'One dot is one gift.',46,500,SEC)
    miss=0
    for b,(p,q) in enumerate(B):
        h=rh*(q-p); d.rounded_rectangle((L,Y[b],x0-34,Y[b]+h),18,fill='#efeadf')
        for r,k in enumerate(N[p:q]):
            yy=Y[b]+rh*r+rh/2; ro=role.get(k); law=ro and 'negotiates' in ro
            z=t(L+30,yy+17,nm.get(k,k),50,680,RUST if law else INK)
            if ro: t(L+30+z+20,yy+17,ro,41,500,RUST if law else SEC,width=x0-34-L-50-z-16)
        for i,g in enumerate(P):
            x1,x2=X[i],X[i]+cw*len(g)
            if G[i][0][b]:
                d.rounded_rectangle((x1-10,Y[b],x2+10,Y[b]+h),22,fill=RUST)
                for j,a in enumerate(g):
                    for r,k in enumerate(N[p:q]):
                        m,yy=x1+cw*j+cw/2,Y[b]+rh*r+rh/2
                        if float(a[k] or 0): d.ellipse((m-17,yy-17,m+17,yy+17),fill=PAPER)
                        else: miss+=1; d.ellipse((m-17,yy-17,m+17,yy+17),outline=PAPER,width=5)
            else: d.rounded_rectangle((x1-10,Y[b],x2+10,Y[b]+h),22,outline=RULE,width=4)
    require(miss==1,'one gap'); whole=sum(all(bool(float(z[k] or 0))==bool(float(z[N[p]] or 0)) for k in N[p:q]) for z in A for p,q in B); require((whole,len(A)*len(B))==(67,68),'67 of 68')
    sums=[sorted({float(z['dollars_to_these']) for z in p}) for p in P]; require(sums==[[22000],[5000,9357.14,10000],[10000],[5000],[12000],[7000]],'sums'); k0,_,ke=list(X16[0])[:3]; require((sum(int(z[ke]) for z in X16),max(int(z[k0]) for z in X16 if int(z[ke])))==(2294,5),'everybody else')
    # sums
    yy=bot+92; t(L,yy,'Each of them gave',56,680)
    S=['$22,000','$5,000 to $10,000','$10,000','$5,000','$12,000','$7,000']
    for i,s in enumerate(S): t(X[i]+cw*len(P[i])/2,yy,s,45,720,RUST,'m')
    t(L,yy+66,'Is that the most the law allows?',46,500,SEC)
    for i in range(6): t(X[i]+cw*len(P[i])/2,yy+66,'yes' if i!=1 else 'one sum, split evenly',44,550,SEC,'m',width=cw*len(P[i])+gap-10)
    y=yy+116; line(y)
    mid=1500
    t(L,y+100,'All of a block, or none of it',74,680); t(L,y+262,'67 of 68',150,600,RUST,serif=True)
    t(L+640,y+190,'17 people, 4 blocks, 68 choices.',46,500,SEC,width=700); t(L+640,y+250,'Once, one name is missing: the ring.',46,500,SEC)
    t(mid+80,y+100,'And everybody else in the state?',74,680,width=R-mid-80); t(mid+80,y+262,'5 at most',130,600,INK,serif=True)
    t(mid+720,y+190,'2,294 others gave to the first 16',46,500,SEC); t(mid+720,y+250,'in the same months. None had six.',46,500,SEC,width=R-mid-720)
    d.line((mid+20,y+40,mid+20,y+280),fill=RULE,width=4)
    y+=316; line(y)
    t(L,y+66,'We read the blocks off the gifts. No record found says who made a list. Anthropic told the Boston Globe',46,650,width=R-L)
    t(L,y+122,'that the gifts "are personal and not company-directed". Six more gifts, $6,000, went outside this pattern.',46,500,SEC,width=R-L)
    t(L,y+178,'Sources   Massachusetts campaign finance office (OCPF), gifts July 31 to December 28, 2026; General Laws chapter 55, section 7A; Boston Globe.',44,450,MUTE,width=R-L)
    im = im.crop((0, 0, W, int(y+225)))
    return {'CARD_3.png': im, 'preview390_3.png': im.resize((390, round(im.height*390/W)), Image.Resampling.LANCZOS), 'preview1000_3.png': im.resize((1000, round(im.height*1000/W)), Image.Resampling.LANCZOS)}


if __name__ == '__main__':
    require(sys.argv[1:] == ['--write'], 'Use draw_list.py --write')
    for name, image in render().items():
        image.save(ROOT/name)
