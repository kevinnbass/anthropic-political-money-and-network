"""python3 -IB build/v2/draw.py OUT.png : the card CARD__v2.png, out of tables/v2_*.tsv, the page of the release and the three portraits beside this file."""
import sys, json
from pathlib import Path
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V)); from look import *
from PIL import ImageChops
c=Card(4495); y=262
c.t(L,y,'They wrote the AI bill.',194,INK,680,True); c.t(L-4,y+206,'One AI lobby’s PAC reached all three.',194,RUST,680,True)
c.t(L,y+340,'The authors of the SAFE AI Act and the PAC of the AI Policy Network, 2026',90,SEC)
top=680; cw=1070; gap=(RR-L-3*cw)//2; ph=1040
FACE2={'beyer':(.5,.07,.72),'maloy':(.53,.09,.72),'jacobs':(.5,.14,.72)}
cols=[('beyer','Don Beyer','Democrat, Virginia','Through the PAC',BEYER,[('May 3 to June 1.',dict(w=700)),(' Three people who list Anthropic sent $7,000 each. The PAC gave nothing of its own.',{})]),
      ('maloy','Celeste Maloy','Republican, Utah','From the PAC',MALOY,[('June 16.',dict(w=700)),(' The PAC’s own money, one week before a primary.',{})]),
      ('jacobs','Sara Jacobs','Democrat, California','From the PAC',JACOBS,[('Oct. 17 and 21.',dict(w=700)),(f' $5,000 to the campaign, which paid {usd(BACK)} back, and $5,000 to Jacobs’s own PAC.',{})])]
for i,(k,n,p,lab,v,say) in enumerate(cols):
    x=L+i*(cw+gap); c.photo(k,x,top,cw,ph,*FACE2[k]); yy=top+ph+142
    c.t(x,yy,n,138,INK,680,True); c.t(x,yy+108,p,88,SEC,450)
    c.rule(yy+156,x,x+cw,INK,5)
    c.t(x,yy+270,lab,94,INK,700); c.t(x-6,yy+505,usd(v),256,RUST,700,True)
    c.rich(x,yy+645,cw,say,88,1.25)
y=2975
c.rule(y,fill=INK,w=6); y+=140
c.t(L,y,'Then all three put the lobby’s president in their press release',108,INK,700); y+=52
# the page itself: whole sentences, from “With to powerful.” ; what else is on the first line is whitened
J=json.loads((V/'release_page.json').read_text()); Q=J['words']; S=Image.open(V/'release_page.png').convert('RGB')
s=next(k for k in range(len(Q)) if Q[k][0]=='“With' and Q[k+1][0]=='Representatives'); e=next(k for k in range(s,s+80) if Q[k][0].startswith('powerful.'))
assert ' '.join(q[0] for q in Q[s:e+1]).strip('“”')==WORDS,'the page and the table differ'
m=next(k for k in range(s,e) if Q[k][0]=="That's"); pad=10
x0=min(q[1] for q in Q[s:e+1])-pad; x1=max(q[3] for q in Q[s:e+1])+pad; y0=Q[s][2]-6; y1=Q[e][4]+8
crop=S.crop((round(x0),round(y0),round(x1),round(y1))); cd=ImageDraw.Draw(crop)
cd.rectangle([0,0,Q[s][1]-x0-6,Q[s][4]-y0+4],fill=crop.getpixel((2,crop.height//2)) if crop.getpixel((2,crop.height//2))==(255,255,255) else '#ffffff')
mark=Image.new('RGB',crop.size,'#ffffff'); md=ImageDraw.Draw(mark); lines={}
for q in Q[m:e+1]: lines.setdefault(round(q[2]),[]).append(q)
for l in lines.values(): md.rectangle([min(q[1] for q in l)-x0-6,l[0][2]-y0-2,max(q[3] for q in l)-x0+6,l[0][4]-y0+4],fill=MARK)
crop=ImageChops.multiply(crop,mark); bw=RR-L; iw=bw-110; ih=round(crop.height*iw/crop.width)
crop=crop.resize((iw,ih),Image.LANCZOS); h=ih+170
c.d.rectangle([L,y,RR,y+h],fill='#ffffff',outline=RULE,width=4); c.im.paste(crop,(L+55,y+42))
c.t(L+60,y+h-38,'The page at beyer.house.gov, December 2, 2026, name left out. One of six groups quoted.',80,MUTE)
y+=h+128
c.t(L,y,'The reports don’t say what a gift was for. The PAC gave to 20 others, too.',90,INK,600)
c.t(L,y+108,'“List Anthropic”: each person’s own money, not the company’s. Yellow is ours. Sources:',78,MUTE)
c.t(L,y+206,'reports to the Federal Election Commission. Photos: U.S. House, public domain, cropped.',78,MUTE)
print('last baseline',y+206,'of',c.h,'crop',crop.size)
c.save(sys.argv[1])
