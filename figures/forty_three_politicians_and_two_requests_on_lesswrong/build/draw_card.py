"""python3 -IB build/draw_card.py [OUT.png] : draws the card out of the tables of this page. One dot is one wave.
Stops when a word leaves its column, two boxes touch, or the words typed here don't agree with the tables."""
import csv,collections,sys
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
E=Path(__file__).resolve().parent.parent; F=E/'build/fonts'
W=3600; PAPER,INK,SEC,MUTE,RULE,RUST,BLUE='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b'
@lru_cache(None)
def font(size,w=550,serif=False):
    f=ImageFont.truetype(str(F/('newsreader.woff2' if serif else 'inter.woff2')),size); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
def tw(s,size,w=550,serif=False): return font(size,w,serif).getlength(s)
def tab(n): return list(csv.DictReader((E/'tables'/n).read_text().rstrip('\n').split('\n'),delimiter='\t',quoting=csv.QUOTE_NONE))
L,R=100,3500
rows=tab('waves.tsv')
names={r['politician'] for r in rows}; asked={r['politician'] for r in rows if r['money_asked_for_on_LessWrong']=='yes'}; texts=sum(int(r['posts'])+int(r['comments']) for r in tab('what_was_searched.tsv'))
if len(names)!=43 or len(asked)!=2 or texts!=207864 or min(int(r['people']) for r in rows)!=4: sys.exit('REFUSED: the words of the card and the tables do not agree')
MON=['January','February','March','April','May','June','July','August','September','October','November','December']
# columns: x, width; blocks of time
C=[(100,560),(720,640),(1420,520),(1950,500),(2490,525),(3025,475)]
B=[('2024',100,560),('2025',720,640),('Jan. to June 2026',1420,1010),('July to Dec. 2026',2490,1010)]
im=Image.new('RGB',(W,4500),PAPER); d=ImageDraw.Draw(im); boxes=[]
def put(x,y,t,size,w=550,fill=INK,serif=False,right=None):
    b=d.textbbox((x,y),t,font=font(size,w,serif))
    if right and b[2]>right: sys.exit(f'REFUSED: "{t}" runs {b[2]-right:.0f} pixels out of its column')
    for o in boxes:
        if b[0]<o[2] and o[0]<b[2] and b[1]<o[3] and o[1]<b[3]: sys.exit(f'REFUSED: "{t}" touches "{o[4]}"')
    boxes.append((*b,t)); d.text((x,y),t,font=font(size,w,serif),fill=fill); return b
def wrap(t,size,w,width):
    out=[];l=''
    for x in t.split():
        n=(l+' '+x).strip()
        if tw(n,size,w)<=width: l=n
        else: out.append(l); l=x
    return out+[l]
def dot(cx,cy,r,fill,n=None,size=46):
    k=4; q=Image.new('L',(int(2*r*k)+8,)*2,0); ImageDraw.Draw(q).ellipse((4,4,2*r*k+4,2*r*k+4),fill=255); q=q.resize((int(2*r)+2,)*2,Image.LANCZOS)
    im.paste(fill,(int(cx-r-1),int(cy-r-1)),q)
    if n: d.text((cx,cy+1),str(n),font=font(size,700),fill='#fff',anchor='mm')
put(L,70,'43 politicians got waves of gifts.',212,600,INK,True,R)
put(L,290,'Two were asked for on LessWrong.',212,600,RUST,True,R)
y=570
for t in ('LessWrong is a forum where the AI safety world talks in public.','All 207,864 posts and comments, January 2024 to December 29, 2026.'):
    put(L,y,t,72,450,SEC,right=R); y+=92
y+=30; d.line((L,y,R,y),fill=INK,width=5); top=y
y+=44
put(L,y,'SAID IN PUBLIC ON LESSWRONG',58,700,INK); y+=100
for n,x,w in B: put(x,y,n,84,700,INK,right=x+w)
y+=124
# column -> (kind, day, words): ask = a public request for money, say = an adviser's own sentence
T={0:[('ask','July 14','two Senate candidates, not over AI'),('say','Dec. 2','“privately”, if you give $25,000 or more')],
   1:[('ask','Oct. 20','Alex Bores'),('say','Oct. 20','“most of those opportunities are sensitive”'),('ask','Oct. 22','Scott Wiener')],
   2:[('say','March 28','“we only need to tell a small set of donors”'),('say','June 25','“even in the absence of a public blogpost”')],
   3:[('ask','April 27','Alex Bores'),('ask','May 21','Will Dreher, a state race'),('ask','June 18','Jamie Joyce, by a reader')],
   4:[('say','Dec. 23','“advises its members on political giving”')],
   5:[('ask','Aug. 12','Ed Case, in jest, not over AI')]}
y0=y; low=y; vtop=y-124
for i,(x,w) in enumerate(C):
    y=y0
    for k,day,t in T[i]:
        put(x,y,day+(': asks for' if k=='ask' else ': an offer' if day=='Dec. 2' else ': adviser'),56,700,BLUE if k=='ask' else RUST,right=x+w); y+=70
        for l in wrap(t,62,600,w-24): put(x,y,l,62,600,INK,right=x+w); y+=74
        y+=32
    low=max(low,y)
vmid=low-20
y=low+6; d.line((L,y,R,y),fill=INK,width=5); mid=y
y+=44; b=put(L,y,'WAVES OF GIFTS',58,700,INK)
x=b[2]+70
for col,t in((BLUE,'asked for on LessWrong'),(RUST,'not asked for there')):
    dot(x+34,y+34,34,col); q=put(x+86,y-2,t,62,600,INK); x=q[2]+80
put(x,y,'number = people in the wave',58,450,SEC,right=R)
y+=110; y0=y; vlow=y
rows.sort(key=lambda r:(r['first_day'],r['last_day']))
mo=lambda r:(int(r['first_day'][:4]),int(r['first_day'][5:7]))
def column(r):
    a,b=mo(r)
    return 1 if a==2025 else (2 if b<=4 else 3) if b<=6 else 4 if b<=8 else 5
G=collections.defaultdict(list)
for r in rows: G[column(r)].append(r)
if sum(map(len,G.values()))!=len(rows): sys.exit('REFUSED: a wave is lost')
put(100,y0,'Gifts of 2024',62,500,SEC,right=660); put(100,y0+78,'weren’t counted.',62,500,SEC,right=660)
low=y; n=0; P=100
for c,g in sorted(G.items()):
    x,w=C[c]; y=y0; last=None
    for r in g:
        if mo(r)!=last:
            if last: y+=18
            put(x,y,MON[mo(r)[1]-1],56,700,SEC,right=x+w); y+=84; last=mo(r)
        yes=r['money_asked_for_on_LessWrong']=='yes'; dot(x+40,y+38,40,BLUE if yes else RUST,r['people'],44 if len(r['people'])<3 else 38); n+=1
        put(x+94,y+4,{'Ben Ray Luján':'Luján','Shelley Moore Capito':'Capito'}.get(r['politician'],r['politician'].split(' ',1)[1]),58,600,INK,right=x+w); y+=P-12
    low=max(low,y)
for x in (690,1390,2460): d.line((x,vtop,x,vmid),fill=RULE,width=4); d.line((x,vlow,x,low),fill=RULE,width=4)
y=low+36; d.line((L,y,R,y),fill=INK,width=5); y+=34
put(L,y,'The donors are public. The recommendations mostly aren’t.',88,700,INK,right=R); y+=122
for t in ('For 39 of these 43 I found no record of who recommended them to people in AI. Asking, advising and giving are legal.',
          'One wave: four or more people from the AI world within a week, some at Anthropic, $500 and up. Federal races only.',
          'AI world: they list an AI company, a safety group, a grant giver or Jane Street, on this gift or another. It’s their own money.'):
    put(L,y,t,54,450,SEC,right=R); y+=74
put(L,y+8,'Sources   Federal Election Commission; LessWrong',50,450,MUTE,right=R); y+=100
im=im.crop((0,0,W,y)); im.save(sys.argv[1] if len(sys.argv)>1 else E/'CARD.png',optimize=True)
print('DRAWN',im.size,f'{len(rows)} waves {len(names)} politicians {texts} texts')
