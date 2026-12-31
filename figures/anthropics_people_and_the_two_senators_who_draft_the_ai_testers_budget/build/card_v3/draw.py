"""python3 -IB build/card_v3/draw.py NEW_FOLDER : draws CARD.png there from chart_rows.tsv, the_first_eight.tsv and indian_tribe.tsv; stops when a number differs"""
import sys
import datetime as dt, collections
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
B=Path(__file__).resolve().parent; O=Path(sys.argv[1]); O.mkdir(exist_ok=True)
PAPER,INK,SEC,MUT,HAIR,ACC,ACCT,GREY,LIGHT='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#c96442','#9a3e20','#8d897d','#8d897d'
S=1; W,H=3000,3900; mx=135
im=Image.new('RGB',(W,H),PAPER); D=ImageDraw.Draw(im)
def font(n,s,w):
    f=ImageFont.truetype(str(B.parent/'fonts'/n),s); f.set_variation_by_axes([w if b'eight' in (q['name'] if isinstance(q['name'],bytes) else q['name'].encode()) else min(max(s,q['minimum']),q['maximum']) for q in f.get_variation_axes()]); return f
serif=lambda s,w=640: font('newsreader.woff2',s,w); sans=lambda s,w=400: font('inter.woff2',s,w)
def para(x,y,t,f,width,fill,lh):
    cur=''
    for z in t.split():
        k=(cur+' '+z).strip()
        if D.textlength(k,font=f)>width: D.text((x,y),cur,font=f,fill=fill); y+=lh; cur=z
        else: cur=k
    D.text((x,y),cur,font=f,fill=fill); return y+lh
def tab(n):
    L=[l.split('\t') for l in (B/n).read_text().rstrip('\n').split('\n')]; return [dict(zip(L[0],l)) for l in L[1:]]
rows=tab('chart_rows.tsv'); tot=collections.Counter()
for r in rows: tot[r['line']]+=float(r['dollars'])
assert tot=={'Anthropic':114000,'Southwest Airlines':63250,'Five big tech companies':20500},tot
eight=tab('the_first_eight.tsv'); assert eight[0]['dollars']=='$114,000' and eight[1]['dollars']=='$63,250'
tr=tab('indian_tribe.tsv'); assert len(tr)==15 and sum(int(t['dollars']) for t in tr)==110500
# head
D.text((mx,84),"ANTHROPIC'S PEOPLE AND ITS TESTER'S BUDGET",font=sans(70,600),fill=MUT); D.line((mx,190,W-mx,190),fill=HAIR,width=4)
D.text((mx,224),'Eight people at Anthropic',font=serif(196),fill=INK); D.text((mx,430),'gave two senators $114,000.',font=serif(196),fill=ACCT)
y=para(mx,690,"Jerry Moran and Chris Van Hollen are the top Republican and the top Democrat on the Senate panel that writes the budget for the government office that tests Anthropic's AI.",sans(76),W-2*mx,SEC,100)+34
D.line((mx,y,W-mx,y),fill=INK,width=5)
D.text((mx,y+30),"What each company's people gave to the two, added up",font=sans(76,700),fill=INK)
# lines
x0,x1=mx+230,W-mx-800; top,bot=y+200,y+1200; d0,d1=dt.date(2025,1,1),dt.date(2026,9,30)
X=lambda d:x0+(x1-x0)*(d-d0).days/(d1-d0).days; Y=lambda v:bot-(bot-top)*v/120000
for v in (0,40000,80000,120000):
    D.line((x0,Y(v),x1,Y(v)),fill=INK if v==0 else HAIR,width=4); t=f'${v:,}' if v else '$0'
    t=t.replace(',000','K'); D.text((x0-28,Y(v)),t,font=sans(70),fill=MUT,anchor='rm')
for d,t in ((dt.date(2025,1,1),'Jan. 2025'),(dt.date(2026,1,1),'Jan. 2026'),(d1,'Sept. 2026')):
    D.line((X(d),bot,X(d),bot+18),fill=INK,width=4); D.text((X(d),bot+34),t,font=sans(70),fill=MUT,anchor='la' if d==d0 else 'ra' if d==d1 else 'ma')
ends={}
for n,c,w in (('Five big tech companies',LIGHT,10),('Southwest Airlines',SEC,10),('Anthropic',ACC,20)):
    v=0; pts=[(X(d0),Y(0))]
    for r in sorted((r for r in rows if r['line']==n),key=lambda r:r['day']):
        d=dt.datetime.strptime(r['day'],'%Y%m%d').date(); pts.append((X(d),Y(v))); v+=float(r['dollars']); pts.append((X(d),Y(v)))
    pts.append((X(d1),Y(v))); D.line(pts,fill=c,width=w,joint='curve'); ends[n]=Y(v)
    D.ellipse((x1-18,Y(v)-18,x1+18,Y(v)+18),fill=c,outline=PAPER,width=4)
xl=x1+48
def lab(n,a,b,c,f):
    q=ends[n]; D.text((xl,q),a,font=sans(88,700),fill=c,anchor='lm'); 
    for i,t in enumerate(b): D.text((xl,q+86+i*84),t,font=sans(70,f),fill=SEC,anchor='lm')
lab('Anthropic','$114,000',['Anthropic, 8 people'],ACCT,600)
lab('Southwest Airlines','$63,250',['Southwest Airlines,','33 people'],INK,400)
lab('Five big tech companies','$20,500',['Google, Microsoft, Meta,','Amazon, Apple together'],INK,400)
ap=dt.date(2026,4,17); D.rectangle((X(ap)-690,Y(30000)-135,X(ap)-25,Y(30000)-35),fill=PAPER)
D.text((X(ap)-40,Y(30000)-168),'April 2026:',font=sans(70,600),fill=ACCT,anchor='rm'); D.text((X(ap)-40,Y(30000)-84),'$30,000 for Moran',font=sans(70,600),fill=ACCT,anchor='rm')
D.text((x1-90,Y(114000)+0),'Aug. and Sept. 2026:',font=sans(70,600),fill=ACCT,anchor='rm'); D.text((x1-90,Y(114000)+84),'$84,000 for Van Hollen',font=sans(70,600),fill=ACCT,anchor='rm')
# bars
y=bot+170; D.line((mx,y,W-mx,y),fill=INK,width=5); D.text((mx,y+30),'The five employers whose people gave the two the most',font=sans(76,700),fill=INK); y+=170
SHOW={'KNOWMADICS':'Knowmadics','LEGEND SENIOR LIVING':'Legend Senior Living'}
bx=mx+840; full=W-mx-bx-420
for r in eight[:5]:
    v=int(r['dollars'].strip('$').replace(',','')); hot=r['employer']=='Anthropic'
    D.text((mx,y+42),SHOW.get(r['employer'],r['employer']),font=sans(74,700 if hot else 400),fill=ACCT if hot else INK,anchor='lm')
    b=full*v/114000; D.rectangle((bx,y,bx+b,y+84),fill=ACC if hot else GREY); D.text((bx+b+30,y+42),r['dollars'],font=sans(74,700),fill=ACCT if hot else INK,anchor='lm'); y+=116
y+=26; D.line((mx,y,W-mx,y),fill=HAIR,width=4)
y=para(mx,y+26,f'It is their own money, and it is legal. Not shown: {len(tr)} tribes that the reports list under the employer "Indian Tribe", ${sum(int(t["dollars"]) for t in tr):,} together.',sans(70),W-2*mx,MUT,88)
y=para(mx,y,'Source: 63 reports to the Federal Election Commission, gifts since January 2025.',sans(70,600),W-2*mx,SEC,88)
print('end',y); im=im.crop((0,0,W,int(y)+60)); im.save(O/'CARD.png'); print(im.size,im.size[1]/im.size[0])
for w in (430,1200): im.resize((w,round(im.size[1]*w/W)),Image.LANCZOS).save(f'/tmp/w{w}.png')
