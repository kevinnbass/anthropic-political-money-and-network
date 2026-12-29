"""Draws CARD.png, the time line, and CARD_2.png, the order sheet: one letter is one of the ten people, one dot or cell is one gift."""
import collections
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W,H,L,RR=3600,5200,100,3500
PAPER,INK,SEC,MUTE,RULE,RUST,NEW,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b','#f3e6dc'
F=str(ROOT/'build/fonts')+'/'
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(F+('newsreader.woff2' if serif else 'inter.woff2'),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
tl=lambda s,z,w=550,serif=False:d.textlength(s,font=font(z,w,serif))
def t(x,y,s,size=54,w=550,c=INK,a='l',serif=False,width=None,an='s'):
    while width and tl(s,size,w,serif)>width: size-=1
    d.text((x,y),s,fill=c,font=font(size,w,serif),anchor=a+an); return tl(s,size,w,serif)
def dash(x,y1,y2,c=INK,w=6):
    y=y1
    while y<y2: d.line((x,y,x,min(y+22,y2)),fill=c,width=w); y+=38
def slant(x,y,s,size,c=INK):
    f=font(size,600); w=int(d.textlength(s,font=f))+6; h=int(size*1.35); g=Image.new('L',(w,h),0); ImageDraw.Draw(g).text((2,h//2),s,fill=255,font=f,anchor='lm')
    q=g.rotate(45,expand=True,resample=Image.BICUBIC); k=h/2*.7071; im.paste(Image.new('RGB',q.size,c),(int(x-k),int(y-q.height+k)),q)
A=list(csv.DictReader(open(str(ROOT/'tables')+'/the_ten_people.tsv'),delimiter='\t')); B=list(csv.DictReader(open(str(ROOT/'tables')+'/the_ten_in_the_fall.tsv'),delimiter='\t'))
LET={a['person']:'ABCDEFGHIJ'[i] for i,a in enumerate(A)}; ANT={LET[a['person']] for a in A if a['employer as printed']=='Anthropic'}
G=[]
for q in list(csv.reader(open(str(ROOT/'tables')+'/the_ten_people.tsv'),delimiter='\t'))[1:]:
    G+=[('Daniel Didech',q[4],LET[q[0]],float(q[3])),('Jennifer Gong-Gershowitz',q[6],LET[q[0]],float(q[5]))]
G+=[(b['to'].replace('"',''),b['day'],LET[b['person']],float(b['dollars'])) for b in B]
tot=collections.Counter(); byp=collections.Counter()
for n,_,l,v in G: tot[n]+=v; byp[l]+=v
assert len(G)==34 and sum(tot.values())==462423,(len(G),sum(tot.values()))
ROLE={'Daniel Didech':"the bill’s sponsor in the House",'Jennifer Gong-Gershowitz':'chief co-sponsor in the House','Emanuel Chris Welch':'House speaker, chief co-sponsor','Don Harmon':'Senate president, filed the bill*','Kwame Raoul':'attorney general, can sue under it','Tony McCombie':'chief co-sponsor in the House','Mary Edly-Allen':"the bill’s sponsor in the Senate",'Cristina Castro':'co-sponsor in the Senate','Sue Rezin':'chief co-sponsor in the Senate'}
SH={'Emanuel Chris Welch':'Chris Welch','Jennifer Gong-Gershowitz':'J. Gong-Gershowitz'}
OR=['Daniel Didech','Jennifer Gong-Gershowitz']+[k for k,_ in tot.most_common() if k not in('Daniel Didech','Jennifer Gong-Gershowitz')]; assert set(OR)==set(ROLE),set(OR)^set(ROLE)
col=lambda l: RUST if l in ANT else NEW
def head(a,b,sub): t(L,190,a,204,600,serif=True); t(L,378,b,204,600,RUST,serif=True,width=RR-L); t(L,486,sub,58,450,SEC,width=RR-L); d.line((L,530,RR,530),fill=INK,width=4)
def key(y):
    d.ellipse((L,y-44,L+56,y+12),fill=RUST); w=t(L+76,y,'lists Anthropic (7 people)',52,620); x=L+76+w+60; d.ellipse((x,y-44,x+56,y+12),fill=NEW); t(x+76,y,'lists another employer or none (3 people)',52,620)
def foot(y):
    d.line((L,y,RR,y),fill=INK,width=4); t(L,y+84,'In the state’s file for 2026 every other state or local campaign has $0 from these ten.',66,700,width=RR-L)
    t(L,y+160,'Races for Congress aren’t in that file: at least seven of the ten gave to Illinois candidates there, too. None of the ten gives an address in Illinois.',50,500,SEC,width=RR-L)
    t(L,y+222,'91 of 177 lawmakers sponsored the bill, so many campaigns would fit. No report says who, if anybody, asked the ten.',50,500,SEC,width=RR-L)
    t(L,y+284,'$7,300 is the most that one person may give a candidate for one election where limits apply.   * In 2025, as a one-line change to a loan law.',50,500,SEC,width=RR-L)
    t(L,y+350,'Sources   Illinois State Board of Elections, receipts to December 14, 2026; Federal Election Commission; Illinois General Assembly, SB 315.',46,450,MUTE,width=RR-L); return y+396


def draw(MODE):
    global im,d
    im=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(im)
    if MODE=='T':
        head('The AI bill became law.','Then ten people gave $462,423.','Illinois, 2026. Ten people, seven of them list Anthropic. One letter is one person, one dot is one gift with its dollars, by day.')
        PER=[('07-10','07-15','July 10-15','ABCDEFG','seven people'),('07-25','07-26','July 25-26','ABCDEFG','the same seven'),('08-05','08-12','Aug. 5-12','HIJ','three more'),('08-29','08-29','Aug. 29','HIJ','the same three'),('10-13','10-23','Oct. 13-23','ADEF','the big sums'),('11-07','11-07','Nov. 7','EF','')]
        z0=1080; x0,gap,cut=1190,92,118; u=(RR-60-x0-gap*5-cut)/26; r=u*.42; X={}; ed=[]; x=x0
        for k,p in enumerate(PER):
            for j,l in enumerate(p[3]): X[k,l]=x+u*(j+.5)+(cut if k==0 and l in 'FG' else 0)
            z=x+u*len(p[3])+(cut if k==0 else 0); ed.append((x,z)); x=z+gap
        top=1010; rh=196; bot=top+rh*9
        for k,(p,(a,b)) in enumerate(zip(PER,ed)):
            if k in(0,1): d.rectangle((a-18,top-10,b+58,bot+4),fill=BAND)
            c=RUST if k in(0,1) else INK; t((a+b)/2,906,p[2],60 if k<2 else 52,720,c,'m',width=b-a+gap-6); t((a+b)/2,966,p[4],46,560,c if k<2 else SEC,'m',width=b-a+gap-6)
        five=X[0,'E']+u*.5+cut*.70
        for i,(xx,a,b) in enumerate(((1080,'May 13 and 26','Anthropic and the Secure AI Project, a group that lobbied for it, sign in for the bill'),(1130,'July 6','the governor signs the law'),(five,'July 14-15','that group’s first fundraising entries at the top two'))):
            dash(xx,612+i*68-44,bot if i<2 else 850); w=t(xx+20,612+i*68,a,54,740); t(xx+20+w+18,612+i*68,b,54,480,SEC,width=RR-xx-w-50)
            if i==2: dash(xx,top-6,bot)
        t(L,906,'State file until July 9:',52,560,SEC); t(L,966,'$0 from these ten',56,740,RUST)
        for i,n in enumerate(OR):
            y0=top+rh*i; base=y0+rh-r-18; d.line((L,y0,RR,y0),fill=RULE,width=2); d.rectangle((L-4,y0+18,1066,y0+rh-8),fill=PAPER)
            t(L,base-14,SH.get(n,n),56,680,width=640); t(L,base+38,ROLE[n],42,560,RUST,width=640); t(1050,base+14,f'${tot[n]:,.0f}',60,740,RUST,'r')
            c=collections.Counter()
            for m,q,l,v in G:
                if m!=n: continue
                k=[j for j,p in enumerate(PER) if p[0]<=q[5:]<=p[1]][0]; xm=X[k,l]
                d.ellipse((xm-r,base-r,xm+r,base+r),fill=col(l)); t(xm,base+1,l,int(r*1.25),760,'#fff','m',an='m'); slant(xm+r*.35,base-r*.95,f'${v:,.0f}',36)
        key(bot+74); end=foot(bot+124)
    else:
        head('Ten people. The same two sponsors.','The same sum to both.','Illinois, 2026. Seven of the ten list Anthropic. One column is one person, one row is one politician, in the cell are the dollars.')
        cols='ABCDEFGHIJ'; x0=1090; cw=(RR-x0)/10; X={l:x0+cw*(i+.5) for i,l in enumerate(cols)}; first={}
        for n,q,l,v in G: first[l]=min(first.get(l,'9'),q)
        for l in cols:
            d.ellipse((X[l]-52,580,X[l]+52,684),fill=col(l)); t(X[l],634,l,68,760,'#fff','m',an='m'); q=first[l]; t(X[l],744,('July ' if q[5:7]=='07' else 'Aug. ')+str(int(q[8:])),46,620,col(l),'m')
        t(L,660,'July 6: the law is signed',56,700); t(L,744,'first gift to one of these nine',46,500,SEC); y=780; rh=126
        for bi,ks in enumerate((OR[:2],OR[2:])):
            t(L,y+56,['SUMMER: ALL TEN, TWO SPONSORS OF THE LAW','FALL: FOUR OF THEM, SEVEN MORE POLITICIANS TIED TO IT'][bi],52,760); y+=78
            for l in cols:
                if bi==0: d.rounded_rectangle((X[l]-cw/2+7,y,X[l]+cw/2-7,y+rh*2),18,fill=col(l))
            for n in ks:
                yy=y+rh/2; 
                if bi==1: d.line((L,y,RR,y),fill=RULE,width=2)
                t(L,yy+4,SH.get(n,n),54,680,width=600); t(L,yy+48,ROLE[n],40,560,RUST,width=640); t(1050,yy+20,f'${tot[n]:,.0f}',56,740,RUST,'r')
                for l in cols:
                    v=sum(z for m,q,p,z in G if m==n and p==l)
                    if bi==1 and v: d.rounded_rectangle((X[l]-cw/2+7,y+7,X[l]+cw/2-7,y+rh-7),18,fill=col(l))
                    if v: t(X[l],yy+18,f'{v:,.0f}',58,700,'#fff','m')
                y+=rh
            y+=26
        d.line((L,y,RR,y),fill=INK,width=3); t(L,y+72,'Each gave these nine',60,700)
        for l in cols: t(X[l],y+72,f'${byp[l]:,.0f}',52,740,col(l),'m',width=cw-8)
        key(y+160); end=foot(y+210)
    return im.crop((0,0,W,int(end)))


def pictures():
    for n,m in (('CARD','T'),('CARD_2','S')):
        p=draw(m); yield n+'.png',p
        for w in (390,1000): yield f"preview{w}{n[4:]}.png",p.resize((w,round(p.height*w/W)),Image.Resampling.LANCZOS)


if __name__=='__main__' and '--write' in sys.argv:
    for n,p in pictures(): p.save(ROOT/n)
