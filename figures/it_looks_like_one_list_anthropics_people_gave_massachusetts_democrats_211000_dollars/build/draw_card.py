"""The list, person by person and name by name. One dot is one gift, one scale for the whole card."""
import sys
from collections import Counter
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, table, require

W,H,L,R = 3000,3750,86,2914
PAPER,INK,SEC,MUTE,RULE = '#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
RUST,BAND = '#9a3e20','#f3e6dc'
FONTS = ('inter.woff2','newsreader.woff2')
G,A,S,B,X = [table(n) for n in ('every_gift_since_july_31','the_list','the_negotiators','who_got_it','the_sixteen_and_everybody_else')]
I = {r['field']:r['value'] for r in table('senate_and_dates')}
start,end,passed,conf = [date.fromisoformat(I[k]) for k in ('start','end','senate','conference')]
NAMES = list(A[0])[1:20]
company = Counter(r['employer_as_printed'] for r in G).most_common(1)[0][0]
col = 'people_at_'+company.lower()+'_since_july_31'
others = [k for k in S[0] if k.startswith('people_at_') and k!=col]
six = sorted(S,key=lambda r:-D(r[col]))
roles = {r['receiver']:r['who'] for r in B}
total = sum(D(g['dollars']) for g in G)
people = len({g['giver'] for g in G})
words = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
def cash(v,cents=False):
    n = D(v)
    return '$'+(f'{n:,.2f}' if cents and n%1 else f'{n.quantize(D(1),rounding=ROUND_HALF_UP):,}')
def md(day):
    return day.strftime('%B ')+str(day.day)
title = [f"{company}'s people gave Massachusetts Democrats",f"{cash(total.quantize(D('1E3')))}. Looks like one list."]
deck = f"Six lawmakers have been negotiating the state's AI law since {md(conf)}. Gifts of people who list {company}, {md(start)} to {md(end)}, {end.year}."
BLOCKS = (6,5,5,3)
EDGES = [sum(BLOCKS[:n]) for n in range(5)]
def shape(a):
    return tuple(any(D(a[k]) for k in NAMES[p:q]) for p,q in zip(EDGES,EDGES[1:]))
GROUPS = [((True,True,True,True),5),((True,True,True,False),4),((True,True,False,False),2),((True,False,False,True),1),((True,False,False,False),3),((False,False,False,True),2)]
GAPS = (22,26,38,34,22,22)
ORDER = [a for s,n in GROUPS for a in A if shape(a)==s]
require(len(ORDER)==len(A)==17 and all(sum(shape(a)==s for a in A)==n for s,n in GROUPS),'every person gives in the steps of one list')
missing = [(a['giver'],k) for a in A for p,q in zip(EDGES,EDGES[1:]) if any(D(a[k]) for k in NAMES[p:q]) for k in NAMES[p:q] if not D(a[k])]
require(len(missing)==1 and missing[0][1]=="James O'Day",'one missing gift')

@lru_cache(None)
def font(size,weight,serif):
    f = ImageFont.truetype(BUILD/'fonts'/FONTS[serif],size)
    f.set_variation_by_axes([weight,48] if serif else [26,weight])
    return f

def render():
    im = Image.new('RGB',(W,H),PAPER)
    d = ImageDraw.Draw(im)
    items = []
    def keep(box,s):
        require(box[0]>=50 and box[1]>5 and box[2]<W-50 and box[3]<H-8,'Bounds '+s)
        for b,t in items:
            require(min(b[2],box[2])<=max(b[0],box[0]) or min(b[3],box[3])<=max(b[1],box[1]),'Touching type: '+t+' / '+s)
        items.append((box,s))
    def label(x,y,s,size=54,w=550,c=INK,align='l',width=None,serif=False,num=False):
        features = ['tnum'] if num else []
        while width and d.textlength(s,font=font(size,w,serif),features=features)>width:
            size -= 1
        require(size>=41,'Small text '+s+' '+str(size))
        p = dict(font=font(size,w,serif),anchor=align+'s',features=features)
        keep(d.textbbox((x,y),s,**p),s)
        d.text((x,y),s,fill=c,**p)
        return items[-1][0]
    def upright(x,y,s,size,w,c):
        """text that runs upward, x is its middle, y its lower end"""
        f = font(size,w,False)
        n = round(d.textlength(s,font=f))+8
        t = Image.new('L',(n,size+22),0)
        ImageDraw.Draw(t).text((4,size),s,fill=255,font=f,anchor='ls')
        t = t.rotate(90,expand=True)
        at = (round(x-t.width/2),round(y-t.height))
        im.paste(c,at,t)
        keep((at[0]+10,at[1],at[0]+t.width-13,at[1]+t.height),s)
    def rule(y,color=SEC):
        d.line((L,y,R,y),fill=color,width=4)
    def heading(n,y,s,width=None):
        label(L,y,str(n),70,750,RUST)
        label(L+85,y,s,70,725,width=width)
    unit = 12
    drawn = []
    def radius(v):
        return unit*(float(v)/1000)**.5
    def dot(x,y,v):
        k = 4
        n = round(2*radius(v)*k)+2*k
        m = Image.new('L',(n,n),0)
        ImageDraw.Draw(m).ellipse((k,k,n-k-1,n-k-1),fill=255)
        m = m.resize((round(n/k),round(n/k)),Image.Resampling.LANCZOS)
        im.paste(RUST,(round(x-m.width/2),round(y-m.height/2)),m)
        drawn.append(D(v))
    label(L,138,title[0],147,650,INK,width=R-L,serif=True)
    label(L,287,title[1],146,650,RUST,width=R-L,serif=True)
    label(L,368,deck,47,490,SEC,width=R-L)
    rule(399)
    # 1. The list
    heading(1,496,f'{words[len(A)].title()} people, and every one of them gave from the same {len(NAMES)} names')
    x = label(L,574,f'Each row is one person at {company}. Each column is who got the money. One dot is one gift:',50,560,SEC)[2]+60
    for v in (500,1000,5000):
        dot(x+radius(v),558,v)
        x = label(x+2*radius(v)+14,574,cash(v),47,600,SEC)[2]+50
    del drawn[:]
    x0,step,gap = L,96,20
    def cx(n):
        return x0+step*(n+.5)+gap*sum(n>=e for e in EDGES[1:4])
    base = 1056
    short = {'Committee for a Democratic Senate Pol Action Comm.':('Senate fund','of the Democrats'),
             'House Victory Fund Political Action Committee':('House fund','of the Democrats'),
             'Democratic State Committee':('Democratic Party','of the state')}
    say = {'President of the Senate':'Senate president','Speaker of the House':'House speaker','senator, filed the amendment on audits':'offered the audits'}
    grid = base+88
    rows = []
    y = grid+34
    for n,(s,k) in enumerate(GROUPS):
        for _ in range(k):
            rows.append(y)
            y += 55
        y += GAPS[n]
    bottom = y-GAPS[-1]-27
    for n,(p,q) in enumerate(zip(EDGES,EDGES[1:])):
        a,b = cx(p)-step/2+2,cx(q-1)+step/2-2
        d.rectangle((a,base+14,b,bottom+10),fill=BAND)
        label((a+b)/2,base+62,('First '+str(BLOCKS[0])) if not n else f'{BLOCKS[n]} more',47,690,INK,'m')
    for n,k in enumerate(NAMES):
        name,role = short.get(k,(k.replace('Barry R.','Barry').replace('Michael J.','Michael').replace('William N. ','William ').replace('Nicholas P.','Nicholas').replace('Mark James','Mark'),''))
        who = roles[k]
        room = who.startswith('negotiator')
        role = role or ('negotiates the law' if room else say.get(who,who))
        role = {'state House':'House','state Senate':'Senate'}.get(role,role)
        upright(cx(n)-23,base,name,45,740 if room else 620,RUST if room else INK)
        upright(cx(n)+25,base,role,41,620 if room else 500,RUST if room else SEC)
    for a,y in zip(ORDER,rows):
        for n,k in enumerate(NAMES):
            if D(a[k]):
                dot(cx(n),y,a[k])
    require(len(drawn)==sum(D(a[k])>0 for a in A for k in NAMES),'dots of the list')
    right = cx(len(NAMES)-1)+step/2+26
    even = [a for a in ORDER if a['how'].startswith('one sum')]
    full = [cash(a['dollars_to_these']) for a in even if int(a['names'])==16]
    require(full==['$10,000','$10,000','$5,000'],'the three round sums')
    def most(i):
        v = {a['dollars_to_these'] for a in ORDER[i:i+1]}
        return cash(v.pop())
    texts = [
        [(f'5 gave to all {len(NAMES)}: {most(0)} each',56,720,INK),('That is the most the law allows a person',47,540,SEC),('to give to these 19 in one year.',47,540,SEC)],
        [('3 gave to the same 16: exactly',56,720,INK),(f'{full[0]}, {full[1]} and {full[2]}',56,720,RUST),('All split evenly. In both $10,000 splits the',47,540,SEC),('same four got a cent less. A 4th gave to 15.',47,540,SEC)],
        [(f'2 gave to the first 11: {most(9)} each',50,720,INK),('The most the law allows for the 11.',45,540,SEC)],
        [(f'1 gave to the first 6 and last 3: {most(11)}',48,720,INK),('The most the law allows for the 9.',45,540,SEC)],
        [(f'3 gave to the first 6: {most(12)} each',50,720,INK),('The most the law allows for the 6.',45,540,SEC)],
        [(f'2 gave to the last 3: {most(15)} each',50,720,INK),('The most the law allows for the 3.',45,540,SEC)]]
    i = 0
    for (s,k),lines in zip(GROUPS,texts):
        ya,yb = rows[i]-22,rows[i+k-1]+22
        d.line((right-14,ya,right,ya,right,yb,right-14,yb),fill=SEC,width=4)
        high = sum(z[1]+12 for z in lines)-12
        y = (ya+yb)/2-high/2
        for t,z,w,c in lines:
            y += z
            label(right+24,y-6,t,z,w,c,width=R-right-24)
            y += 12
        i += k
    rest = [g for g in G if g['giver'] not in {a['giver'] for a in A} or g['receiver'] not in NAMES]
    second = [a for a in A if 'Karen Spilka' in a['other_gifts']]
    left_out = len(G)-len(drawn)
    require(left_out==6 and len(second)==1 and len(rest)==5 and total-sum(drawn)==6000,'gifts outside the list')
    y = bottom+72
    label(L,y,f"Outside the list: {left_out} more gifts, {cash(total-sum(drawn))}. Four to Carole Fiola (one from an 18th person), one to Burhan Azeem, a second one to Karen Spilka.",46,520,SEC,width=R-L)
    listed = len(drawn)
    # 2. Everybody else
    cut = y+32
    rule(cut)
    most_else = max(int(r[list(X[0])[0]]) for r in X if int(r['everybody_else_july_31_to_december_28']))
    heading(2,cut+84,f'In these five months nobody else gave to more than {words[most_else]} of the first 16')
    k0,ka,ke = list(X[0])[:3]
    many = sum(int(r[ke]) for r in X)
    y = cut+146
    label(L,y,'How many of the first 16?',47,560,SEC)
    label(L,y+64,f'People at {company}',47,690,RUST)
    label(L,y+128,f'Everybody else, {many:,} people',47,640,INK)
    p0,p1 = 1000,R-24
    for r in X:
        n = int(r[k0])
        x = p0+(p1-p0)*(n-1)/15
        label(x,y,str(n),47,600,SEC,'m')
        for key,yy,c in ((ka,y+64,RUST),(ke,y+128,INK)):
            v = int(r[key])
            if v:
                w = d.textlength(f'{v:,}',font=font(46,760,False))
                d.rounded_rectangle((x-w/2-12,yy-46,x+w/2+12,yy+11),12,fill=BAND if c==RUST else '#e9e6dc')
                label(x,yy,f'{v:,}',46,760,c,'m')
            else:
                label(x,yy,'0',47,450,'#a5a197','m')
    # 3. The six at the table
    cut = y+162
    rule(cut)
    paid = [r for r in six if D(r[col])]
    heading(3,cut+88,'At the table: four Democrats got money, two Republicans got $0')
    label(R,cut+88,cash(sum(D(r[col]) for r in six)),70,725,RUST,'r',num=True)
    origin = passed.replace(day=1)
    left,rgt = 730,2600
    def pos(day):
        return left+(rgt-left)*((day-origin).days+.5)/((end-origin).days+1)
    top = cut+230
    heights = [144,144,116,108,62,62]
    floor = top+sum(heights)
    for day,s,side in [(passed,'Senate passes its AI rules','r'),(conf,'Six negotiators named','l')]:
        x = round(pos(day))
        d.line((x,cut+130,x,floor),fill=INK,width=4)
        q = x-18 if side=='r' else x+18
        label(q,cut+162,md(day),47,740,INK,side)
        label(q,cut+214,s,46,560,SEC,side)
    label(R,cut+162,'The days are days of deposit.',46,560,SEC,'r')
    label(R,cut+214,'OpenAI, Google, Microsoft, Amazon, Meta: $0 to all six',46,560,SEC,'r')
    require(all(D(r[k])==0 for r in six for k in others) and len(others)==5,'other companies')
    y = top
    count = 0
    for row,h in zip(six,heights):
        name = row['negotiator'].replace('Barry R.','Barry').replace('Michael J.','Michael')
        foot = y+h-3
        mid = y+h/2-(0 if h<90 else 3)
        if h>90:
            label(L,mid-4,name,52,690,width=600)
            label(L,mid+44,row['chamber']+' · '+row['party'],43,520,SEC)
        else:
            w = label(L,mid+12,name,52,690)[2]
            label(w+16,mid+12,row['party'],43,520,SEC)
        d.line((L,foot+4,R,foot+4),fill=RULE,width=3)
        d.line((left,foot+4,rgt,foot+4),fill=MUTE,width=3)
        days = {}
        for g in sorted((g for g in G if g['receiver']==row['negotiator']),key=lambda g:-D(g['dollars'])):
            days.setdefault(date.fromisoformat(g['day_of_deposit']),[]).append(g['dollars'])
        for day,v in days.items():
            wide = 2 if len(v)>3 else 1
            up = [foot]*wide
            for n,s in enumerate(v):
                c,r = n%wide,radius(s)
                dot(pos(day)+(c*2-wide+1)*unit,up[c]-r,s)
                up[c] -= 2*r
                count += 1
            if len(v)>3:
                label(pos(day)+2*unit+14,min(up)+34,f'{md(day)}: {len(v)} gifts',42,600,SEC)
        label(R,mid+20 if h>90 else mid+16,cash(row[col]),66 if h>90 else 58,720,RUST if days else INK,'r',num=True)
        y += h
    require(count==sum(g['receiver'] in {r['negotiator'] for r in six} for g in G),'dots at the table')
    for m in range(origin.month,end.month+1):
        x = left+(rgt-left)*(date(origin.year,m,1)-origin).days/((end-origin).days+1)
        d.line((x,floor,x,floor+16),fill=SEC,width=3)
        label(x+10,floor+46,date(origin.year,m,1).strftime('%B'),45,560,SEC)
    cut = floor+66
    rule(cut)
    label(L,cut+54,'No record found says who made a list. '+company+' told the Boston Globe that the gifts "'+I['statement']+'".',49,610,width=R-L)
    label(L,cut+104,'The Globe had the gifts of August 7 to 26 first. Most of the money went to people outside the six. No paper here reports a request for money.',46,505,SEC,width=R-L)
    label(L,cut+152,'Sources   Massachusetts campaign finance office (OCPF), General Laws chapter 55 section 7A, Legislature, Boston Globe.',44,490,SEC,width=R-L)
    require(cut+170<H,'length '+str(cut+170))
    render.end = cut+170
    render.listed = listed
    render.words = [t for _,t in items]
    return {'CARD.png':im,**{f'preview{w}.png':im.resize((w,round(H*w/W)),Image.Resampling.LANCZOS) for w in (390,1000)}}


if __name__ == '__main__':
    require(sys.argv[1:]==['--write'],'Use draw_card.py --write')
    for name,image in render().items():
        image.save(ROOT/name)
    print('end',render.end,'words',sum(len(t.split()) for t in render.words))
