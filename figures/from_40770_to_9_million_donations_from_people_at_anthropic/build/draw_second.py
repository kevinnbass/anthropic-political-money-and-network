"""python3 -IB build/draw_second.py [OUT.png] : Anthropic against the next biggest jump, out of tables/every_jump.tsv and near_misses.tsv"""
import csv,sys
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent.parent; FO=H/'build/fonts'; W,L,RR=3600,110,3490
PAPER,INK,SEC,MUTE,RULE,RUST,NEW,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b','#f3e6dc'
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(FO/('newsreader.woff2' if serif else 'inter.woff2'),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
im=Image.new('RGB',(W,5200),PAPER); d=ImageDraw.Draw(im)
def t(x,y,s,z,w=550,c=INK,a='l',serif=False,room=None):
    n=d.textlength(s,font=font(z,w,serif)); room=room or (RR-x if a=='l' else x-L)
    if n>room: sys.exit(f'too wide by {n-room:.0f}: {s}')
    d.text((x,y),s,fill=c,font=font(z,w,serif),anchor=a+'s'); return n
def save(y):
    o=im.crop((0,0,W,int(y))); f=Path(sys.argv[1]) if len(sys.argv)>1 else H/'CARD_2.png'; o.save(f)
    print(o.size,round(o.height/W,3))
rows=lambda n:list(csv.DictReader(open(H/'tables'/n),delimiter='\t'))
J=rows('every_jump.tsv'); a,g=J[0],J[1]; N={r['company']:r for r in rows('near_misses.tsv')}; mi=lambda r,k,n:f"${int(r[k])/1e6:.{n}f}"
if (a['company'],g['company'],g['election'])!=('Anthropic','Google','2012'): sys.exit('the two largest')
B4,AF='dollars_before_in_2026_dollars','dollars_in_2026_dollars'; near=lambda n:f"{n}, {mi(N[n],B4,2)} to {mi(N[n],AF,1)} million"
t(L,270,'From $40,770 to $9 million',262,600,serif=True); t(L,540,'in one election.',262,600,RUST,serif=True)
t(L,690,'Donations to politicians from people who list Anthropic as',104,500,SEC); t(L,815,'their employer, and the next biggest jump by the rule below.',104,500,SEC)
d.line((L,880,RR,880),fill=INK,width=5); x0=L; full=RR-L-0; top=int(a['dollars']); sc=full/top
def pair(y,name,c,years,ppl,vals,labs,h,band=False):
    if band: d.rectangle((0,y-20,W,y+2*h+610),fill=BAND)
    t(L,y+140,name,150,720,c); y+=190
    for i in(0,1):
        t(L,y+105,f'{years[i]}: {ppl[i]}',104,560,SEC); y+=145
        w=max(10,vals[i]*sc); hh=h if i else h; d.rounded_rectangle((x0,y,x0+w,y+hh),10 if w>30 else 2,fill=c if i else MUTE); d.rectangle((x0,y,x0+min(w/2,12),y+hh),fill=c if i else MUTE)
        inside=w>full*.8
        t(x0+w-50 if inside else x0+w+40,y+hh/2+58,labs[i],170 if i else 130,740,'#ffffff' if inside else c if i else INK,'r' if inside else 'l'); y+=hh+35
    return y
y=pair(930,'Anthropic',RUST,('2023 and 2024','2025 and 2026'),(f"{a['people_before']} people",f"at least {a['people']} people"),(int(a['dollars_before']),top),(f"${int(a['dollars_before']):,}",f'${top/1e6:.1f} million'),190,True)
y=pair(y+95,'Google, the next biggest',NEW,('2009 and 2010','2011 and 2012'),(f"{g['people_before']} people",f"{g['people']} people"),(int(g[B4]),int(g[AF])),(f'{mi(g,B4,2)} million',f'{mi(g,AF,1)} million'),150)
y+=25; d.line((L,y,RR,y),fill=INK,width=5)
for q,z,w,c in(('A jump: 30 or more people, from under $250,000 to over $1 million.',96,680,INK),(f"Just outside, in 2024: {near('Palantir')};",88,520,SEC),(near('Quinn Emanuel')+';',88,520,SEC),(near('Andreessen Horowitz')+', from fewer than 30 people.',88,520,SEC),("Gifts of $1,000 or more, each person's own money. All but Anthropic in",78,480,SEC),('2026 dollars. Joint funds in; super PACs, parties and company PACs out.',78,480,SEC),('Source: Federal Election Commission, files to 2024, all reports since to Dec. 30.',78,480,MUTE)):
    y+=z+36; t(L,y,q,z,w,c)
save(y+60)
