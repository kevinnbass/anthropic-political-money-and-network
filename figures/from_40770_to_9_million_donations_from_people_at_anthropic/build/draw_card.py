"""python3 -IB build/draw_card.py [OUT.png] : draws the card out of tables/every_jump.tsv, near_misses.tsv and anthropic_counts.tsv. No number of the card is typed here but the rule's own three."""
import csv,sys
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parent; T=B.parent/'tables'; W,L,RR=3600,110,3490
tab=lambda n:list(csv.DictReader((T/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
PAPER,INK,SEC,MUTE,RULE,RUST,NEW,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b','#f3e6dc'
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(str(B/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
im=Image.new('RGB',(W,5200),PAPER); d=ImageDraw.Draw(im)
def t(x,y,s,z,w=550,c=INK,a='l',serif=False,room=None):
    n=d.textlength(s,font=font(z,w,serif)); room=room or (RR-x if a=='l' else x-L)
    if n>room: sys.exit(f'too wide by {n-room:.0f}: {s}')
    d.text((x,y),s,fill=c,font=font(z,w,serif),anchor=a+'s'); return n
J=tab('every_jump.tsv'); N={r['company']:r for r in tab('near_misses.tsv')}; C={r['what']:int(r['count']) for r in tab('anthropic_counts.tsv')}
R=J[:11]; own=R[0]; mil=lambda v:f'${int(v)/1e6:.1f} million'
if own['company']!='Anthropic' or not 20<=len(J)-1<=27: sys.exit('the first row or the two dozen')
nx=max(int(r['dollars_in_2026_dollars']) for r in J[1:])
t(L,262,f"From ${C['dollars_2024']:,} to ${C['dollars_2026']//10**6} million",262,600,serif=True); t(L,532,'in one election.',262,600,RUST,serif=True)
t(L,674,'Donations to politicians from people who list the company as their employer.',90,480,SEC)
d.line((L,724,RR,724),fill=INK,width=5); X=1850; full=RR-X; P=1330; sc=full/int(own['dollars'])
y=808; t(L,y,'The election of the jump',80,560,MUTE); t(P,y,'people',80,560,MUTE); t(X,y,'the two years before, then the jump',80,560,MUTE); y+=34
for r in R:
    A=r is own; h=290 if A else 204; q,v=(int(r['dollars_before']),int(r['dollars'])) if A else (int(r['dollars_before_in_2026_dollars']),int(r['dollars_in_2026_dollars'])); c=RUST if A else INK
    if A: d.rectangle((0,y,W,y+h),fill=BAND)
    elif r is not R[1]: d.line((L,y,RR,y),fill=RULE,width=3)
    m=y+h/2; name=r['company']
    if A: t(L,m+4,name,150,740,c); t(L,m+96,f"{r['trade']}, {r['election']}",84,560,c); t(P,m-8,f"{r['people_before']} to",92,640,c); t(P,m+92,f"at least {r['people']}",84,640,c,room=X-P-20)
    else: t(L,m-2,name,94,680,c,room=P-L-20); t(L,m+80,f"{r['trade']}, {r['election']}",76,500,MUTE,room=P-L-20); t(P,m+34,f"{r['people_before']} to {r['people']}",92,600,c,room=X-P-20)
    a,b,z=(50,128,34) if A else (36,80,34); top=m-(a+b+z)/2; w=max(10,q*sc)
    d.rectangle((X,top,X+w,top+a),fill=MUTE); t(X+w+22,top+a/2+(25 if A else 23),f'${q:,}',74 if A else 66,600,SEC)
    e=X+v*sc; k=top+a+z; d.rectangle((X,k,e,k+b),fill=RUST if A else NEW)
    if A: t(e-40,k+b/2+42,mil(v),118,760,'#ffffff','r')
    else: t(e+26,k+b/2+33,mil(v),92,720,c)
    y+=h
d.line((L,y+6,RR,y+6),fill=INK,width=5); y+=24
AH,PA,QE=N['Andreessen Horowitz'],N['Palantir'],N['Quinn Emanuel']; g=lambda r:f"${int(r['dollars_before_in_2026_dollars'])/1e6:.2f} to ${int(r['dollars_in_2026_dollars'])/1e6:.1f} million"
if nx>=2.45e6 or int(AH['people'])>=30: sys.exit('a sentence of the foot')
for s,z,w,c in(('About two dozen companies jumped like this in 26 years.',112,740,INK),(f'Nobody else passed ${nx/1e6:.1f} million by this rule:',112,740,INK),
 ('30 people or more, from under $250,000 to over $1 million, in gifts of $1,000 and up.',82,560,SEC),
 (f"Just outside, in 2024: Palantir, {g(PA)}; Quinn Emanuel,",82,560,SEC),
 (f"{g(QE)}; Andreessen Horowitz, {g(AH)}, under 30 people.",82,560,SEC),
 ("Anthropic in the dollars of its own days, all others in 2026 dollars. The largest are shown.",76,480,SEC),
 ("It is each person's own money. Joint funds in; super PACs, parties, company PACs out.",76,480,SEC),
 ('Source: Federal Election Commission, files to 2024, all reports of 2025 and 2026 to Dec. 30, 2026.',76,480,MUTE)):
    y+=z+32; t(L,y,s,z,w,c)
im=im.crop((0,0,W,int(y+58))); o=Path(sys.argv[1]) if len(sys.argv)>1 else B.parent/'CARD.png'; im.save(o)
if len(sys.argv)<2:
    for p in(390,430,1000): im.resize((p,round(im.height*p/W)),Image.Resampling.LANCZOS).save(B.parent/f'preview{p}.png')
print(im.size,round(im.height/W,3))
