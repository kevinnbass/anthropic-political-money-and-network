"""python3 -IB build/draw_card.py [OUT.png] : draws the card out of tables/companies_on_the_card.tsv, every_cluster_on_the_card.tsv, by_trade.tsv, every_employer_with_a_cluster.tsv and paid_back_later.tsv. No number of the card is typed here."""
import csv,datetime,math,sys
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parent; T=B.parent/'tables'
tab=lambda n:list(csv.DictReader((T/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
W,L,RR=3600,100,3500
PAPER,INK,SEC,MUTE,RULE,RUST,BAND,GRAY='#faf9f5','#141413','#4a4843','#6f6b62','#e1dcd0','#9a3e20','#f3e6dc','#8a867b'
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(str(B/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
R=tab('companies_on_the_card.tsv'); D=tab('every_cluster_on_the_card.tsv'); A=tab('every_employer_with_a_cluster.tsv'); BK=tab('paid_back_later.tsv')
im=Image.new('RGB',(W,5200),PAPER); d=ImageDraw.Draw(im)
def t(x,y,s,z=54,w=550,c=INK,a='l',serif=False,width=None):
    n=z
    while width and d.textlength(s,font=font(n,w,serif))>width: n-=1
    if n<z*.8: sys.exit('too long for its box: '+s)
    d.text((x,y),s,font=font(n,w,serif),fill=c,anchor=a+'s'); return d.textlength(s,font=font(n,w,serif))
WORD='none one two three four five six'.split(); bank=max(int(r['politicians_and_funds']) for r in A if r['gifts_from_dollars']=='1000' and (r['employer'] in {q['employer'] for q in tab('by_trade.tsv') if q['trade']=='Banks'} or 'BANK' in r['employer'].upper()))
t(L,206,f"People at Anthropic: {R[0]['politicians_and_funds']} politicians.",212,560,serif=True,width=RR-L); t(L,412,f'At any bank: {WORD[bank]} at most.',206,560,RUST,serif=True,width=RR-L)
t(L,506,'One dot: five or more people from one company gave the same politician $1,000 or more each',60,480,SEC,width=RR-L)
t(L,580,'within three days. The bigger the dot, the more dollars. Gifts to federal campaigns, 2025 and 2026.',60,480,SEC,width=RR-L)
d.line((L,626,RR,626),fill=INK,width=4)
X0,X1=1010,2330; a,b=datetime.date(2025,1,1).toordinal(),datetime.date(2026,11,30).toordinal(); x=lambda q:X0+(datetime.date.fromisoformat(q).toordinal()-a)/(b-a)*(X1-X0); rad=lambda v:max(11,math.sqrt(v)*.118)
C1,C2,C3=2660,3075,RR
def head(c,p,q): t(c,704,p,46,640,SEC,'r'); t(c,754,q,46,640,SEC,'r')
head(C1,'politicians','and funds'); head(C2,'dollars','in the dots'); head(C3,'people who gave','$1,000 or more')
for m,n in(('2025-01-01','Jan. 2025'),('2025-07-01','July'),('2026-01-01','Jan. 2026'),('2026-07-01','July')): t(x(m),754,n,46,560,SEC)
y=780; n=0; last=None; bands=[]
for r in R:
    if r['group']!=last:
        if last is not None:
            d.line((L,y,RR,y),fill=INK,width=4); s,note={'eleven closest':('THE ELEVEN CLOSEST','everybody else with seven or more politicians and joint funds'),'chosen because readers ask':('BANKS, A HEDGE FUND, MORE TECH','chosen by hand, the names people ask about')}[r['group']]
            k=t(L,y+62,s,50,760); t(L+k+26,y+62,note,46,500,SEC); y+=84; d.line((L,y,RR,y),fill=RULE,width=3)
        last=r['group']
    own=r['group']=='Anthropic'; small=r['group'].startswith('chosen'); h=176 if own else 90 if small else 124
    if own: d.rectangle((L-20,y,RR+20,y+h),fill=BAND)
    c=RUST if own else INK; m=y+h/2
    if small: k=t(L,m+18,r['company'],54,680,c); t(L+k+20,m+18,r['trade'],44,500,MUTE)
    else: t(L,m,r['company'],78 if own else 58,700,c,width=X0-L-40); t(L,m+(60 if own else 46),r['trade'],44,540,RUST if own else MUTE)
    S=[z for z in D if z['company']==r['company']]
    for z in sorted(S,key=lambda z:-int(z['dollars'])):
        q=rad(int(z['dollars'])); q=min(q,h/2+6); d.ellipse((x(z['first_day'])-q,m-q,x(z['first_day'])+q,m+q),fill='#b4644a' if own else GRAY,outline=PAPER,width=4); n+=1
    v,u=int(r['politicians_and_funds']),int(r['dollars']); z=78 if own else 60
    t(C1,m+22,str(v),z,760,c if v else MUTE,'r'); t(C2,m+22,f'${u:,}',z-6,740 if u else 560,c if u else MUTE,'r'); t(C3,m+22,r['people_who_gave_1000_or_more'],z-6,560,c if own else SEC,'r')
    bands.append((int(y)+4,int(y+h)-10)); y+=h; d.line((L,y,RR,y),fill=RULE,width=3)
for q in('2025-01-01','2025-07-01','2026-01-01','2026-07-01'):
    for yy in (k for p,q2 in bands for k in range(p,q2,26)):
        if im.getpixel((int(x(q)),yy)) in((250,249,245),(243,230,220)): d.line((x(q),yy,x(q),yy+10),fill='#cfc9bb',width=3)
if n!=len(D): sys.exit('a cluster without a row')
hi=[r for r in A if r['gifts_from_dollars']=='1000']; lo={r['employer']:int(r['politicians_and_funds']) for r in A if r['gifts_from_dollars']=='500'}
own=int(R[0]['dollars']); nx=max((r for r in hi if r['employer']!='Anthropic'),key=lambda r:int(r['dollars'])); six=sorted(r['employer'] for r in hi if r['politicians_and_funds']=='6')
over=sorted(((v,k) for k,v in lo.items() if v>lo['Anthropic']),key=lambda q:(-q[0],q[1])); short={'BGR Group':'BGR','Cornerstone Government Affairs':'Cornerstone','Fidelity Investments':'Fidelity','NextEra Energy':'NextEra'}
if len(over)!=2 or {k for _,k in over}!={'BGR Group','Brownstein Hyatt'} or len({r['politician'] for r in BK if r['company']=='Anthropic'})!=3: sys.exit('the foot says two lobbying firms and three campaigns')
back=sum(int(r['dollars']) for r in BK if r['company']=='Anthropic')
d.line((L,y+6,RR,y+6),fill=INK,width=4); y+=88
t(L,y,f"Anthropic's people: ${own/1e6:.2f} million this way. The next company: ${int(nx['dollars']):,} ({nx['employer']}, a law firm).",64,760,width=RR-L); y+=78
t(L,y,'Count gifts from $500 up and two pass them: '+', '.join(f'{short.get(k,k)} {v}' for v,k in over)+f". Anthropic {lo['Anthropic']}. Both are lobbying firms.",52,560,SEC,width=RR-L); y+=68
t(L,y,'Six politicians each: '+', '.join(short.get(k,k) for k in six)+f'. Three campaigns later paid ${back:,} back to people at Anthropic.',52,560,SEC,width=RR-L); y+=68
t(L,y,"An employer line is one person's own money, not the employer's. Anthropic says its employees' gifts are \"personal and not company-directed\".",52,560,SEC,width=RR-L); y+=66
t(L,y,'Sources   Federal Election Commission, all electronic reports filed by Dec. 30, 2026, before money paid back; Boston Globe, Aug. 28, 2026.',46,500,MUTE,width=RR-L); y+=50
im=im.crop((0,0,W,int(y))).resize((3000,round(y*3000/W)),Image.Resampling.LANCZOS); o=Path(sys.argv[1]) if len(sys.argv)>1 else B.parent/'CARD.png'; im.save(o)
if len(sys.argv)<2:
    for s in(390,430,1000): im.resize((s,round(im.height*s/3000)),Image.Resampling.LANCZOS).save(B.parent/f'preview{s}.png')
print(im.size,n,'dots')
