"""Draws out/2_PICTURE_1.png from papers/the_28_stories.tsv: a bar of 28 equal cells to scale, then the 19 silent stories by name."""
import csv
from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent.parent; B=R/'build'
W,L,RR=3000,135,2865
PAPER,INK,SEC,MUTE,HAIR,ACC,ACCT,MID='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#c96442','#9a3e20','#b9b2a4'
def font(s,w=450,serif=False):
    f=ImageFont.truetype(str(B/('newsreader.woff2' if serif else 'inter.woff2')),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
rows=list(csv.DictReader(open(R/'papers/the_28_stories.tsv',encoding='utf-8'),delimiter='\t',quoting=3))
V='what the reader is told'
none=sorted((r for r in rows if r[V]=='nothing'),key=lambda r:r['day']); half=[r for r in rows if r[V].startswith('only')]; full=[r for r in rows if r[V].startswith('Salesforce')]
n=(len(rows),len(none),len(half),len(full)); assert n==(28,19,1,8),n
few=sum(int(r['times Anthropic is named'])<=2 for r in none); assert few==6,few
im=Image.new('RGB',(W,4200),PAPER); d=ImageDraw.Draw(im)
def t(x,y,s,size,w=450,c=INK,serif=False,a='ls'):
    f=font(size,w,serif); assert x+d.textlength(s,font=f)<=RR+2 or a!='ls',('too wide',s); d.text((x,y),s,fill=c,font=f,anchor=a); return d.textlength(s,font=f)
def para(y,s,size,w,c,lh=1.3):
    f=font(size,w); line=''
    for z in s.split():
        if line and d.textlength(line+' '+z,font=f)>RR-L: d.text((L,y),line,fill=c,font=f,anchor='ls'); y+=size*lh; line=z
        else: line=(line+' '+z).strip()
    d.text((L,y),line,fill=c,font=f,anchor='ls'); return y+size*lh
def rule(y,c=HAIR): d.line((L,y,RR,y),fill=c,width=4)
y=265; t(L,y,'TIME left out its owner',196,650,serif=True); y+=205; t(L,y,'in 19 of 28 Anthropic stories',196,650,ACCT,serif=True)
y=para(y+130,'Marc Benioff owns TIME and runs Salesforce, an investor in Anthropic.',78,600,SEC)
y=para(y,'The 28: every 2026 story with at least one of these names in its web address: Anthropic, its AI Claude, its CEO Dario Amodei.',74,450,SEC)
# the bar: 28 equal cells
y+=20; gap=10; q=(RR-L-27*gap)/28; h=150
for i in range(28):
    x=L+i*(q+gap); d.rectangle((round(x),y,round(x+q),y+h),fill=ACC if i<19 else MID if i==19 else SEC)
y+=h
cx=lambda i:L+i*(q+gap)
t(L,y+88,'19 never mention Benioff or Salesforce',76,700,ACCT)
t(cx(20),y+88,'8 tell of the investment',68,700,SEC)
x19=cx(19)+q/2; d.line((x19,y+8,x19,y+138),fill=MID,width=5)
t(x19,y+202,'1 names both, not the investment',70,500,MUTE,a='ms')
y+=275; rule(y,INK)
y+=100; t(L,y,'The 19 that never mention them',82,700); y+=34
f=font(74,450)
for r in none:
    rule(y); s=r['headline'].replace("'",'’')
    if s.startswith('’Too'): s='‘'+s[1:]
    full_s=s
    while d.textlength(s,font=f)>RR-L-330: s=s.rstrip('…').rsplit(' ',1)[0].rstrip(',.')+'…'
    dd=date.fromisoformat(r['day']); t(L,y+69,dd.strftime('%b ')+str(dd.day),72,600,MUTE); t(L+330,y+69,s,74,450); y+=95
rule(y,INK)
y=para(y+92,'Six of the 19 name Anthropic only once or twice, and some are hard on it. The count shows what the stories leave out, not why.',72,600,SEC,1.28)
y=para(y+4,'Sources: time.com, all addresses of January 1 to December 30, 2026, pages read December 30; Salesforce Ventures. Lynne Benioff is co-owner.',70,450,MUTE,1.28)
im=im.crop((0,0,W,int(y+10))); print(im.size,round(im.height/W,3)); im.save(R/'out/2_PICTURE_1.png')
for w in (390,430,1000): im.resize((w,round(im.height*w/W)),Image.LANCZOS).save(f'/tmp/p{w}.png')
