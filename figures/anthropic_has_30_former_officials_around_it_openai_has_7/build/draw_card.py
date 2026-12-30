"""Render the four panels and the two review sizes. Pillow and the bundled fonts suffice."""
from pathlib import Path
from collections import Counter
from datetime import date,datetime
from functools import lru_cache
import re,sys
from PIL import Image,ImageDraw,ImageFont,ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parent))
from derive import ROOT,TABLE,read

# The layout is written on a sheet 3000 wide and drawn K times as large.
K=1.2
W,H,L,R=3000,3600,82,2918
k=lambda v:round(v*K)
PAPER,INK,GRAY,MUTED,HAIR='#faf9f5','#141413','#4a4843','#6b685f','#e1dcd0'
RUST,GREEN='#9a3e20','#2f6b4a'
BAR,LEAF='#c8603f',GREEN
YELLOW='#ffe78a'
FAMILIES=('inter','newsreader')
SIZES=dict(title=171,person=52,post=48,group=65,foot=46)
@lru_cache(None)
def font(size,w=500,serif=False):
    assert size>=40
    t=ImageFont.truetype(str(ROOT/'build/fonts'/(FAMILIES[serif]+'.woff2')),k(size))
    t.set_variation_by_axes([w,60] if serif else [32,w])
    return t


people=read(TABLE/'people.tsv')
aliases={r['person']:r['as_printed'] for r in read(TABLE/'printed_names.tsv')}
jobs=read(TABLE/'employees.tsv')
agencies=read(TABLE/'employer_groups.tsv')
e=read(TABLE/'evidence.tsv')[0]
a,b=dict.fromkeys(r['company'] for r in people)
groups=sorted(set(r['group'] for r in people),key=lambda g:-sum(r['group']==g for r in people))
tot=Counter(r['company'] for r in people)
pay=Counter(r['company'] for r in jobs)
def who(c,g):
    return [r for r in people if r['company']==c and r['group']==g]
def person(s):
    return next(r['person'] for r in people if r['role_source']==s)
pc=person('S28')
jc=person('S39')
asof=date.fromisoformat(e['as_of']).strftime('%b. %-d, %Y')
econ=datetime.strptime(e['economy'],'%b %d, %Y').strftime('%B %Y')
without=sum(r['company']==b and r['person']!=pc for r in people)
title=[f'{a} has {tot[a]} former federal', f'officials around it. {b} has {tot[b]}.']
subtitle=f'Directors, trustees, advisers and outside lobbyists in public records through {asof}'
foot=[
    'Working for a company after government is legal.   Same rule for both. All counts are minimums.',
    f'Without {pc.split()[-1]}, {tot[a]} to {without}. {e["excluded"]} isn’t counted, because the papers don’t say if it’s an employee’s job.',
    f'Sources    {b} on {jc}, {e["consultation"]}. {a}’s economic council, {econ}. Lobbying reports, {e["quarter"]}.',
]
colors={a:RUST,b:GREEN}
excerpt=e['quote'].split(', Intelligence Community')[0]
def label(r):
    return re.sub(r'"([^"]+)"',r'“\1”',aliases.get(r['person'],r['person']))

def alt():
    lines=[' '.join(title),subtitle+'.']
    lines.append('Each dot connects one person and a federal post to the company total.')
    for c,hue in [(a,'rust on the left'),(b,'green on the right')]:
        parts=[f'{len(who(c,g))} {g}' for g in groups]
        lines.append(f'{c} ({hue}) has '+', '.join(parts[:-1])+' and '+parts[-1]+'.')
    lines.append(f'Of {len(people)} selected posts, {agencies[0]["total"]} were in the {agencies[0]["employer"]} and {agencies[1]["total"]} in defense or intelligence.')
    lines.append(f'{agencies[2]["total"]} were in Justice, {agencies[3]["total"]} in Energy and Treasury combined and {agencies[4]["total"]} elsewhere.')
    lines.append(f'Found among employees: at least {pay[a]} at {a} and at least {pay[b]} at {b}.')
    lines.append(f'{a}’s {e["title"]} page reads “{excerpt} …”')
    return ' '.join(lines+[' '.join(t.split()) for t in foot])

class Layout:
    def __init__(self):
        self.im=Image.new('RGB',(k(W),k(H)),PAPER)
        self.d=ImageDraw.Draw(self.im)
        self.boxes=[]
    def text(self,x,y,t,size,w=500,col=INK,serif=False,anchor='l',limit=None,mark=False):
        face=font(size,w,serif)
        t=str(t)
        width=face.getlength(t)/K
        box=self.d.textbbox((k(x),k(y)),t,anchor=anchor+'s',font=face)
        if limit and width>limit:raise ValueError(('Too long',round(width-limit),t))
        if min(box[:2])<0 or box[2]>k(W) or box[3]>k(H):raise ValueError((t,box))
        for q,v in self.boxes:
            if min(box[2],q[2])-max(box[0],q[0])>3 and min(box[3],q[3])-max(box[1],q[1])>3:
                raise ValueError(('Overlap',t,v,box,q))
        self.boxes.append((box,t))
        if mark:self.d.rectangle((box[0]-4,box[1]-4,box[2]+5,box[3]+3),fill=YELLOW)
        self.d.text((k(x),k(y)),t,font=face,fill=col,anchor=anchor+'s')
        return x+width
    def rule(self,x,end,y,col=HAIR,width=3):
        self.d.line((k(x),k(y),k(end),k(y)),col,k(width))
    def bar(self,x0,y0,x1,y1,color):
        self.d.rectangle((k(x0),k(y0),k(x1)-1,k(y1)-1),color)
    def flow(self,x0,x1,rows,color):
        """Draw the equal-height source units and taper each into its own labelled row."""
        x0,x1=k(x0),k(x1)
        rows=[(k(a),k(b)) for a,b in rows]
        s=3
        left=min(x0,x1)-54
        top=int(min(min(p) for p in rows))-60
        bottom=int(max(max(p) for p in rows))+60
        layer=Image.new('RGB',((abs(x1-x0)+108)*s,(bottom-top)*s),PAPER)
        d=ImageDraw.Draw(layer)
        def loc(x,y):return (round((x-left)*s),round((y-top)*s))
        def tint(pct):
            return tuple(round(int(PAPER[i:i+2],16)*(1-pct)+int(color[i:i+2],16)*pct) for i in (1,3,5))
        sign=1 if x1>x0 else -1
        for y0,y1 in rows:
            path=[]
            for step in range(101):
                t=step/100
                u=t*t*(3-2*t)
                x=x0+(x1-x0)*t
                y=y0*(1-u)+y1*u
                path.append((x,y,25*(1-u)+6*u))
            d.polygon([loc(x,y-rad) for x,y,rad in path]+[loc(x,y+rad) for x,y,rad in path[::-1]],tint(.54))
            d.rectangle([loc(min(x0,x0-46*sign),y0-27),loc(max(x0,x0-46*sign),y0+27)],color)
            d.ellipse([loc(x1-17,y1-17),loc(x1+17,y1+17)],fill=color)
        self.im.paste(layer.resize((layer.width//s,layer.height//s),Image.Resampling.LANCZOS),(left,top))
    def heading(self,n,x,y,t,size):
        self.text(x,y,str(n),size,720)
        self.d.line((k(x+size*.95),k(y-size*.76),k(x+size*.95),k(y+size*.06)),fill=MUTED,width=5)
        xx=x+round(size*1.32)
        self.text(xx,y,t,size,730,limit=R-xx)
    def main(self):
        T=self.text
        T(L,181,title[0],SIZES['title'],650,RUST,True,limit=R-L)
        x=T(L,364,'officials around it. ',SIZES['title'],650,RUST,True)
        T(x,364,title[1].split('it. ')[1],SIZES['title'],650,GREEN,True,limit=R-x)
        T(L,475,subtitle,62,490,GRAY,limit=R-L)
        self.rule(L,R,518,INK,5)
        self.heading(1,L,640,'Not employees',85)
        T(1448,638,a,96,730,RUST,anchor='r')
        T(1693,657,tot[a],154,680,RUST,True,'r')
        T(1757,657,tot[b],154,680,GREEN,True)
        T(1902,638,b,96,730,GREEN)
        self.rule(L,1695,699)
        self.rule(1755,R,699)
        for c in (a,b):
            y=694
            src=800
            links=[]
            for ig,g in enumerate(groups):
                data=who(c,g)
                start=L if c==a else 1990
                if ig:
                    self.rule(start,1388 if c==a else R,y)
                T(start,y+68,f'{len(data)}  {g}',SIZES['group'],730,colors[c])
                y+=85
                for idx,r in enumerate(data):
                    name=label(r)
                    if c==a:
                        T(L,y+47,name,SIZES['person'],680,limit=570)
                        T(687,y+47,r['post'],SIZES['post'],455,GRAY,limit=726)
                        links.append((src,y+30))
                        y+=61
                    else:
                        T(start,y+48,name,55,690)
                        T(start,y+99,r['post'],49,450,GRAY,limit=R-start)
                        links.append((src,y+54))
                        y+=116
                    src+=47
                y+=14
                src+=9
            self.flow(1657 if c==a else 1793,1460 if c==a else 1945,links,BAR if c==a else LEAF)
            assert len(links)==tot[c] and y<(2935 if c==a else 1945),(c,y)
    def employers(self):
        x=1770
        T=self.text
        y=1950
        self.rule(x,R,y,INK,5)
        top=agencies[0]
        self.heading(2,x,y+95,f'{top["total"]} of {len(people)} posts at the {top["employer"]}',66)
        T(x,y+184,'One post per person',48,600,GRAY)
        T(2602,y+184,a,48,670,RUST,anchor='r')
        T(2798,y+184,b,48,670,GREEN,anchor='r')
        T(R,y+184,'All',48,670,anchor='r')
        for i,row in enumerate(agencies):
            yy=y+266+77*i
            u,v=int(row[a]),int(row[b])
            self.rule(x,R,yy-55)
            T(x,yy,row['employer'],49,560,limit=553)
            x0=2345
            if u:self.bar(x0,yy-33,x0+u*10,yy-6,BAR)
            if v:self.bar(x0+u*10,yy-33,x0+(u+v)*10,yy-6,GREEN)
            T(2602,yy,u,48,680,RUST,anchor='r')
            T(2798,yy,v,48,680,GREEN,anchor='r')
            T(R,yy,row['total'],48,725,anchor='r')
    def payroll(self):
        T=self.text
        x,y=1770,2580
        self.rule(x,R,y,INK,5)
        self.heading(3,x,y+95,'Found among employees',68)
        for j,c in enumerate((a,b)):
            yy=y+205+112*j
            T(x,yy,c,58,700,colors[c])
            self.bar(2100,yy-47,2100+14*pay[c],yy-5,BAR if j==0 else GREEN)
            T(2572,yy,'at least',49,530,GRAY)
            T(R,yy,pay[c],104,680,colors[c],True,'r')
    def proof(self):
        T=self.text
        y=2948
        self.rule(L,R,y,INK,5)
        self.heading(4,L,y+95,f'{a}’s {e["title"]}',66)
        T(R,y+95,'Read '+asof,46,550,GRAY,anchor='r')
        prefix,first,line2,last=re.fullmatch(
            r'(.*?includes )(.*?)( as well as .*?from the )(.*)',excerpt).groups()
        x=T(L,y+212,'“'+prefix,88,560,INK,True)
        T(x,y+212,first,88,600,INK,True,mark=True)
        x=T(L,y+310,line2.lstrip(),88,560,INK,True)
        T(x,y+310,last+' …”',88,600,INK,True,mark=True)
        self.rule(L,R,3318,INK,4)
        for i,line in enumerate(foot):
            T(L,3404+i*69,line,52 if i==0 else SIZES['foot'],685 if i==0 else 480,INK if not i else GRAY,limit=R-L)
def draw():
    s=Layout()
    s.main()
    s.employers()
    s.payroll()
    s.proof()
    return s.im
def preview(card,w):
    return card.resize((w,round(card.height*w/card.width)),Image.Resampling.LANCZOS)
def difference(im,path=ROOT/'CARD.png'):
    with Image.open(path) as file:
        if im.size!=file.size:return im.width*im.height
        d=ImageChops.difference(im,file.convert('RGB'))
    r,g,b=d.split()
    return im.width*im.height-ImageChops.lighter(ImageChops.lighter(r,g),b).histogram()[0]
if __name__=='__main__':
    card=draw()
    if '--write' in sys.argv:
        card.save(ROOT/'CARD.png')
        (ROOT/'ALT.txt').write_text(alt()+'\n',encoding='utf8')
        for w in (390,1000):preview(card,w).save(ROOT/f'preview{w}.png')
    else:
        assert difference(card)==0
        print('card: PASS')
