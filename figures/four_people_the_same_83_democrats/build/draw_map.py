"""python3 -IB build/draw_map.py OUT.png : the map of the four people. Reads build/map/*.tsv, checks the sums, draws."""
import collections,csv,sys
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
H0=Path(__file__).resolve().parent; M=H0/'map'; F=H0/'fonts'
W,H,L,RR=3600,5200,100,3500
PAPER,INK,SEC,MUTE,RULE,RUST,NEW,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b','#f3e6dc'
COL={'A':RUST,'B':NEW,'C':'#8a6a00','D':INK}
KEY=[('A','Anthropic',''),('B','Trajectory Labs',', METR in 2025'),('C','Not Employed',', before that a venture firm'),('D','Jane Street',', a trading firm')]
T=lambda n:list(csv.DictReader(open(M/f'{n}.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
rows,gifts,words=T('rows'),T('gifts'),{r['key']:r['text'] for r in T('words')}
AI={'Scott Wiener','Alex Bores','Manny Rutinel','Greg Casar'}; LAST='The same 83 campaigns'
PER=[('2025-01-01','2025-06-30','2025','Jan.-June','BCD'),('2025-10-20','2025-10-22','Oct. 2025','20-22','BCD'),('2026-03-31','2026-03-31','March 31','2026','A'),('2026-05-11','2026-06-07','May 11 to','June 7','ABCD'),('2026-07-22','2026-07-30','July','22-30','ABCD'),('2026-08-08','2026-08-18','August','8-18','ABCD'),('2026-08-21','2026-08-25','August','21-25','ABCD'),('2026-09-01','2026-09-02','Sept.','1-2','ABCD'),('2026-09-19','2026-09-28','Sept.','19-28','ABD'),('2026-11-13','2026-11-16','Nov.','13-16','ABCD')]
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(str(F/('newsreader.woff2' if serif else 'inter.woff2')),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
im=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(im); tl=lambda s,z,w=550,serif=False:d.textlength(s,font=font(z,w,serif))
def t(x,y,s,size=54,w=550,c=INK,a='l',serif=False,width=None,an='s'):
    full=size
    while width and tl(s,size,w,serif)>width: size-=1
    if size<full*.8: raise SystemExit(f'too long for its box: {s}')
    d.text((x,y),s,fill=c,font=font(size,w,serif),anchor=a+an); return tl(s,size,w,serif)
def dash(x,y1,y2,c=INK,w=6):
    y=y1
    while y<y2: d.line((x,y,x,min(y+22,y2)),fill=c,width=w); y+=38
def slant(x,y,s,size,c=INK):
    f=font(size,560); w=int(d.textlength(s,font=f))+6; h=int(size*1.35); g=Image.new('L',(w,h),0); ImageDraw.Draw(g).text((2,h//2),s,fill=255,font=f,anchor='lm')
    q=g.rotate(45,expand=True,resample=Image.BICUBIC); k=h/2*.7071; im.paste(Image.new('RGB',q.size,c),(int(x-k),int(y-q.height+k)),q)
cell=collections.defaultdict(lambda:collections.defaultdict(float)); used=0
for g in gifts:
    k=[i for i,p in enumerate(PER) if p[0]<=g['day']<=p[1]]
    if len(k)!=1 or g['letter'] not in PER[k[0]][4]: raise SystemExit(f'no place for {g}')
    cell[g['row']][k[0],g['letter']]+=float(g['dollars']); used+=1
for r in rows:
    if abs(sum(cell[r['row']].values())-float(r['total_from_circle']))>.004: raise SystemExit('sum: '+r['row'])
t(L,190,words['title_1'],204,600,serif=True,width=RR-L); t(L,392,words['title_2'],204,600,RUST,serif=True,width=RR-L); t(L,486,words['subtitle'],58,450,SEC,width=RR-L); d.line((L,530,RR,530),fill=INK,width=4)
x=L
for l,a,b in KEY:
    d.ellipse((x,566,x+68,634),fill=COL[l]); t(x+34,601,l,44,760,'#fff','m',an='m'); w1=t(x+84,617,a,50,740,COL[l]); w2=t(x+84+w1,617,b,44,500,SEC); x+=84+w1+w2+54
if x-54>RR: raise SystemExit(f'the key is too wide: {x}')
x0,gap=1045,40; slots=[max(3.7,len(p[4])) if i<3 else max(3.2,len(p[4])) for i,p in enumerate(PER)]; u=(RR-75-x0-gap*(len(PER)-1))/sum(slots); r=u*.455; X={}; edge=[]; x=x0
for k,p in enumerate(PER):
    off=(slots[k]-len(p[4]))/2
    for j,l in enumerate(p[4]): X[k,l]=x+u*(j+off+.5)
    edge.append((x,x+u*slots[k])); x+=u*slots[k]+gap
rh,hh,top=130,74,1010; bot=top+hh+rh*(len(rows)-1)+22+hh+rh+30
a,b=edge[-1]; d.rectangle((a-14,top-12,RR,bot),fill=BAND)
for k,p in enumerate(PER):
    c=RUST if k==len(PER)-1 else INK; m=sum(edge[k])/2; z=46 if k<3 else 52; t(m,926,p[2],z,720,c,'m',width=slots[k]*u+18); t(m,984,p[3],z,720,c,'m',width=slots[k]*u+18)
xe=edge[1][0]-gap/2; xf=edge[-1][0]-gap/2-8
for xx,y,l,s in((xe,722,'Oct. 20, 2025','a blog asks its readers to give to Bores, two days later to Wiener'),): dash(xx,y-42,bot); w=t(xx+20,y,l,52,740); t(xx+38+w,y,s,52,480,SEC)
dash(xf,790-42,bot,NEW); t(xf-18,790,'Nov. 3, 2026  election day',52,740,NEW,'r')
t(L,926,words['before_1'],52,560,SEC,width=560); t(L,984,words['before_2'],52,740,RUST,width=600); t(1000,984,'sum',46,500,SEC,'r')
def head(y,a,b):
    w1=tl(a,50,760); w2=tl(b,44,520); d.rectangle((L-8,y+8,L+w1+w2+44,y+hh-6),fill=PAPER); t(L,y+54,a,50,760); t(L+w1+24,y+54,b,44,520,SEC); 
head(top,'BEFORE THE ELECTION',words['head_1']); y=top+hh; n=0
for r_ in rows:
    name=r_['row']
    if name==LAST: y+=22; head(y,'AFTER THE ELECTION',words['head_2']); d.line((L,y,RR,y),fill=INK,width=4); y+=hh
    d.line((L,y,RR,y),fill=RULE,width=2); base=y+rh-r-10; red=name in AI or name==LAST
    d.rectangle((L-4,y+18,1004,y+rh-6),fill=PAPER)
    t(L,base-22,name,52,660,INK,width=620); t(L,base+22,r_['role'],42,560,RUST if red else MUTE,width=680)
    t(1000,base+4,f"${float(r_['total_from_circle']):,.0f}",52,720,RUST if red else SEC,'r')
    for (k,l),v in cell[name].items():
        m=X[k,l]; n+=1; d.ellipse((m-r,base-r,m+r,base+r),fill=COL[l]); t(m,base+1,l,int(r*1.3),760,'#ffffff','m',an='m'); slant(m+r*.35,base-r*.95,f'${v:,.0f}',28)
    y+=rh
y=bot+36; d.line((L,y,RR,y),fill=INK,width=4); t(L,y+84,words['foot_1'],66,700,width=RR-L); y+=156
for k in('foot_2','foot_3','foot_4'): t(L,y,words[k],50,500,SEC,width=RR-L); y+=64
t(L,y+4,'Sources   '+words['sources'],46,450,MUTE,width=RR-L); end=y+50
im=im.crop((0,0,W,int(end))); o=Path(sys.argv[1]); im.save(o); print(im.size,'dots',n,'gift lines',used)
for px in(390,430): im.resize((px,round(im.height*px/W)),Image.Resampling.LANCZOS).save(o.with_name(f'{o.stem}_{px}.png'))
