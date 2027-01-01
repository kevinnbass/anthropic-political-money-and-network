"""python3 -IB build/draw_second.py OUT.png : who gave to Jim Clyburn from October 16 to 18, 2026, nine people from one circle beside 52 others, under Clyburn's own words of July. Every number comes out of ../tables."""
import csv,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
PAPER,INK,SEC,MUTE,RULE,RUST,GRAY,MARK='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#bdb8ac','#fbe38a'
W,M,S,MIN=3200,130,3,80
def table(n): return list(csv.DictReader([l for l in (ROOT/'tables'/n).read_text().split('\n') if l and not l.startswith('#')],delimiter='\t',quoting=csv.QUOTE_NONE))
def font(size,w=500,serif=False):
    assert size>=MIN; f=ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')),size); f.set_variation_by_axes([w,60] if serif else [28,w]); return f
im=Image.new('RGB',(W,4000),PAPER); d=ImageDraw.Draw(im)
def text(x,y,s,size,w=500,c=INK,serif=False,mark=False):
    f=font(size,w,serif); n=f.getlength(s); assert x+n<=W-M+2,('too wide',s,round(x+n))
    if mark: d.rectangle((x-10,y-size*.80,x+n+10,y+size*.26),fill=MARK)
    d.text((x,y),s,font=f,fill=c,anchor='ls'); return x+n
def rule(y): d.rectangle((M,y,W-M,y+3),fill=RULE)
def dots(x,y,n,c,cols,pitch,r):
    k=-(-n//cols); b=Image.new('RGB',(cols*pitch*S,k*pitch*S),PAPER); e=ImageDraw.Draw(b)
    for i in range(n): a,o=(i%cols*pitch+r)*S,(i//cols*pitch+r)*S; e.ellipse((a-r*S,o-r*S,a+r*S,o+r*S),fill=c)
    im.paste(b.resize((cols*pitch,k*pitch),Image.LANCZOS),(x,y)); return y+(k-1)*pitch+2*r
G=[g for g in table('every_gift_on_the_map.tsv') if g['receiver']=='Jim Clyburn']; w=next(r for r in table('who_got_it.tsv') if r['receiver']=='Jim Clyburn')
n=len({g['person'] for g in G}); s=sum(float(g['dollars']) for g in G); a=sum(g['employer_on_this_gift'].startswith('Anthropic') if 'employer_on_this_gift' in g else next(v for k,v in g.items() if 'employer' in k).startswith('Anthropic') for g in G); o,t=int(w['other_people']),float(w['their_dollars'])
assert (n,s,a,o,t)==(9,30000,5,52,4312) and s==float(w['dollars_from_these_people']) and (w['first_day'],w['last_day'])==('2026-10-16','2026-10-18')
text(M,250,'July: Clyburn just learned what ChatGPT is.',141,680,INK,True)
text(M,430,'October: nine people sent $30,000.',141,680,RUST,True)
rule(520)
text(M,650,'July 2026, on a podcast, about ChatGPT:',84,600,SEC)
x=text(M+10,800,'"I didn\'t know what that was',118,560,INK,True,True); text(M+10,960,'until about a week ago"',118,560,INK,True,True)
rule(1050)
text(M,1180,'October 16 to 18, 2026. Gifts to Clyburn\'s campaign:',84,600,SEC)
P,R=112,46; bar=W-2*M; full=bar
x=text(M,1500,f'${s:,.0f}',300,680,RUST,True)+70
text(x,1360,f'from {n} people',100,700); text(x,1480,'Five list Anthropic, one lists OpenAI',84,500,SEC)
d.rectangle((M,1580,M+full,1700),fill=RUST); y=dots(M,1745,n,RUST,26,P,R)+90
x=text(M,y+290,f'${t:,.0f}',300,680,MUTE,True)+70
text(x,y+150,f'from {o} others on these 3 days',100,700); text(x,y+270,'through ActBlue, a donation site for Democrats',84,500,SEC)
d.rectangle((M,y+370,M+round(full*t/s),y+490),fill=GRAY); y=dots(M,y+535,o,GRAY,26,P,R)+90
rule(y)
text(M,y+125,'Before October the campaign had reported no gift of $500 or more',84,500)
text(M,y+235,'from anybody at Anthropic or OpenAI since January 2025.',84,500)
rule(y+300)
text(M,y+420,"Each person's own money. Who asked isn't on record here.",84,700)
text(M,y+535,'One dot, one person. Federal Election Commission; Just the News, July 28, 2026',80,450,MUTE)
y=round(y+620); assert y<=W*1.25,('too tall',y); im.crop((0,0,W,y)).save(sys.argv[1])
