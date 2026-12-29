"""Personal receipts by recipient, day and giver. All bar scales start at zero."""
import sys
from collections import Counter
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, STRIP, table, require

W,H,L,R = 3000,3750,86,2914
PAPER,INK,SEC,MUTE,RULE = '#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
RUST,BAR,GREEN,YELLOW = '#9a3e20','#c8603f','#2f6b4a','#ffeb89'
FONTS = ('inter.woff2','newsreader.woff2')
DATA,SMALL,HEAD = 54,42,70
G = table('every_gift_since_july_31')
A = table('august_12')
S = table('the_negotiators')
B = table('who_got_it')
I = {r['field']:r['value'] for r in table('senate_and_dates')}
start,end,passed,conf = [date.fromisoformat(I[k]) for k in ('start','end','senate','conference')]
company = Counter(r['employer_as_printed'] for r in G).most_common(1)[0][0]
col = 'people_at_'+company.lower()+'_since_july_31'
others = [k for k in S[0] if k.startswith('people_at_') and k != col]
six = sorted(S,key=lambda r:-D(r[col]))
outside = [r for r in B if r['receiver'] not in {s['negotiator'] for s in S}]
sponsor, = [r['receiver'] for r in outside if 'amendment on audits' in r['who']]
total = sum(D(g['dollars']) for g in G)
daily = Counter()
for g in G:
    daily[date.fromisoformat(g['day'])] += D(g['dollars'])
peak = max(daily,key=daily.get)
words = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen'.split()
sixword = words[len(six)]
def cash(v, cents=False):
    n = D(v)
    return '$'+(f'{n:,.2f}' if cents and n%1 else f'{n.quantize(D(1),rounding=ROUND_HALF_UP):,}')
def md(day):
    return day.strftime('%B ')+str(day.day)
title = ['Massachusetts is writing its AI law.',
         f"{company}'s people gave Democrats {cash(total.quantize(D('1E3')))}."]
deck = (f'{sixword.title()} lawmakers have been negotiating it since {md(conf)}, {conf.year}. '
        f'Gifts of people who list {company} as their employer, {md(start)} to {md(end)}, {end.year}.')

@lru_cache(None)
def font(size,weight,serif):
    f = ImageFont.truetype(BUILD/'fonts'/FONTS[serif],size)
    f.set_variation_by_axes([weight,48] if serif else [26,weight])
    return f

def render():
    im = Image.new('RGB',(W,H),PAPER)
    d = ImageDraw.Draw(im)
    items = []
    def label(x,y,s,size=DATA,w=550,c=INK,align='l',width=None,serif=False,num=False):
        features = ['tnum'] if num else []
        while True:
            f = font(size,w,serif)
            if not width or d.textlength(s,font=f,features=features)<=width:
                break
            size -= 1
        require(size>=40, 'Small text '+s+' '+str(size))
        params = dict(font=f,anchor=align+'s',features=features)
        box = d.textbbox((x,y),s,**params)
        require(box[0]>=50 and box[1]>5 and box[2]<W-50 and box[3]<H-8,'Bounds '+s)
        for b,t in items:
            require(min(b[2],box[2])<=max(b[0],box[0]) or min(b[3],box[3])<=max(b[1],box[1]),
                    'Touching type: '+t+' / '+s)
        items.append((box,s))
        d.text((x,y),s,fill=c,**params)
    def rule(y,color=SEC):
        d.line((L,y,R,y),fill=color,width=4)
    def heading(n,y,s):
        label(L,y,str(n),HEAD,750,RUST)
        label(L+85,y,s,HEAD,725)
    label(L,138,title[0],147,650,INK,width=R-L,serif=True)
    label(L,287,title[1],151,650,RUST,width=R-L,serif=True)
    label(L,368,deck,47,490,SEC,width=R-L)
    rule(399)
    # One dot is one gift. Area is dollars, one scale for the whole card.
    unit = 19
    def radius(v):
        return unit*(float(v)/1000)**.5
    def dot(x,y,v):
        r = radius(v)
        k = 4
        n = round(2*r*k)+2*k
        m = Image.new('L',(n,n),0)
        ImageDraw.Draw(m).ellipse((k,k,n-k-1,n-k-1),fill=255)
        m = m.resize((round(n/k),round(n/k)),Image.Resampling.LANCZOS)
        im.paste(RUST,(round(x-m.width/2),round(y-m.height/2)),m)
        drawn.append(D(v))
    drawn = []
    paid = [r for r in six if D(r[col])]
    empty = [r for r in six if not D(r[col])]
    heading(1,502,f"{words[len(paid)].title()} {paid[0]['party']}s got money. {words[len(empty)].title()} {empty[0]['party']}s got $0.")
    label(R,502,'Together '+cash(sum(D(r[col]) for r in six)),62,680,RUST,'r',num=True)
    # The key
    x = L+unit
    dot(x,585,1000)
    label(x+36,601,f'One dot is one gift from a person at {company}. Bigger is more dollars.',50,640)
    x = items[-1][0][2]+110
    for v in (500,1000,5000):
        dot(x,585,v)
        label(x+radius(v)+14,601,cash(v),46,560,SEC)
        x = items[-1][0][2]+85
    del drawn[:]
    companies = [k.split('_')[2].title().replace('Openai','OpenAI') for k in others]
    require(all(D(r[k])==0 for r in six for k in others),'other companies')
    origin = passed.replace(day=1)
    left,right = 730,2560
    def pos(day):
        return left+(right-left)*((day-origin).days+.5)/((end-origin).days+1)
    top = 784
    heights = [262,262,212,136,112,112]
    floor = top+sum(heights)
    for day,s,side in [(passed,'Senate passes the AI rules','r'),(conf,sixword.title()+' negotiators named','l')]:
        x = round(pos(day))
        d.line((x,662,x,floor),fill=INK,width=4)
        q = x-18 if side=='r' else x+18
        label(q,692,md(day),50,740,INK,side)
        label(q,748,s,48,560,SEC,side)
    label(R,692,', '.join(companies)+':',45,560,SEC,'r',1330)
    label(R,748,f'$0 to all {sixword}',50,700,INK,'r')
    y = top
    stacks = {}
    for row,h in zip(six,heights):
        name = row['negotiator']
        base = y+h-14
        mid = y+h/2+4
        label(L,mid-(22 if h<140 else 9),name,56,690,width=600)
        label(L,mid+(27 if h<140 else 41),row['chamber']+' · '+row['party'],44,520,SEC)
        d.line((L,base+5,R,base+5),fill=RULE,width=3)
        d.line((left,base+5,right,base+5),fill=MUTE,width=3)
        gifts = [g for g in G if g['receiver']==name]
        days = {}
        for g in sorted(gifts,key=lambda g:-D(g['dollars'])):
            days.setdefault(date.fromisoformat(g['day']),[]).append(g['dollars'])
        for day,v in days.items():
            wide = 2 if len(v)>3 else 1
            up = [base]*wide
            for n,s in enumerate(v):
                c = n%wide
                r = radius(s)
                dot(pos(day)+(c*2-wide+1)*unit,up[c]-r,s)
                up[c] -= 2*r
            stacks[name,day] = min(up)
        label(R,mid+28,cash(row[col]),78,720,RUST if gifts else INK,'r',num=True)
        big = max(days,key=lambda k:len(days[k]),default=None)
        if big and len(days[big])>3:
            label(pos(big)+2*unit+18,stacks[name,big]+34,f'{md(big)}: {len(days[big])} gifts',44,600,SEC)
        elif big:
            for day in sorted(days):
                label(pos(day)+(-34 if day==min(days) else 34),base-24,md(day),44,560,SEC,'r' if day==min(days) else 'l')
        y += h
    one,two = [sorted((g['day'],g['giver'],g['dollars']) for g in G if g['receiver']==r['negotiator']) for r in six[:2]]
    require(one==two and len({g[1] for g in one})==len(one),'the same gifts')
    line = top+heights[0]
    x = 1690
    d.line((x-34,line-96,x-20,line-96,x-20,line+96,x-34,line+96),fill=SEC,width=4)
    d.rectangle((x-10,line-13,R,line-5),fill=PAPER)
    label(x+8,line-26,f'The same {words[len(one)]} people gave to both,',52,660)
    label(x+8,line+42,f'on the same {words[len({g[0] for g in one})]} days, the same sums.',52,660)
    for n,s in enumerate(['$0 from','January','to '+md(conf)]):
        label(left+4,top+62+n*50,s,43,560,SEC,width=pos(passed)-left-16)
    for m in range(origin.month,end.month+1):
        x = left+(right-left)*(date(origin.year,m,1)-origin).days/((end-origin).days+1)
        d.line((x,floor,x,floor+18),fill=SEC,width=3)
        label(x+10,floor+52,date(origin.year,m,1).strftime('%B'),46,560,SEC)
    # Ten people, one day
    cut = floor+78
    rule(cut)
    heading(2,cut+82,f'{md(peak)}: {words[len(A)]} people at {company}, one list')
    initial = list(A[0])[1:-1]
    cols = sorted(initial,key=lambda k:-sum(D(a[k])>0 for a in A))
    count = sum(all(D(a[k]) for a in A) for k in cols)
    label(L,cut+146,f'Each row is one person. Each column is who got the money. All {words[len(A)]} gave to the first {words[count]}.',49,560,SEC,width=R-L)
    roles = {r['receiver']:r['who'] for r in B}
    labels = [roles[k].split()[2]+' fund' if roles[k].startswith('fund') else k.split()[-1] for k in cols]
    widths = [max(150,d.textlength(s,font=font(42,610,False))+26) for s in labels]
    x0,x1 = L,2215
    extra = (x1-x0-sum(widths))/len(cols)
    head,step = cut+212,47
    d.rectangle((x0,head+20,x0+sum(widths[:count])+extra*count-8,head+22+step*len(A)),fill='#f3e6dc')
    label(2440,head,'Total',42,610,SEC,'r')
    x = x0
    for k,s,w in zip(cols,labels,widths):
        mid = x+(w+extra)/2
        label(mid,head,s,42,610,SEC,'m')
        for i,a in enumerate(A):
            if D(a[k]):
                dot(mid,head+21+step*(i+.5),a[k])
        x += w+extra
    for i,a in enumerate(A):
        label(2440,head+21+step*(i+.5)+16,cash(a['all']),47,640,INK,'r',num=True)
    grid = len(drawn)
    split = [i for i,a in enumerate(A) if any(D(a[k])%1 for k in cols)]
    odd = sorted({a[k] for i,a in enumerate(A) if i in split for k in cols if D(a[k])%1},reverse=True)
    lawmakers = {sum(D(A[i][k])%1>0 for k in cols) for i in split}
    require(split==list(range(split[0],split[-1]+1)) and len(split)==3 and lawmakers=={9} and len(odd)==2,'the three rows')
    ya,yb = head+21+step*split[0]+5,head+21+step*(split[-1]+1)-5
    d.line((2462,ya,2478,ya,2478,yb,2462,yb),fill=SEC,width=3)
    for n,s in enumerate([f'These three: ${odd[0]}',f'or ${odd[1]} to every','lawmaker, $500 to','both funds']):
        label(2497,(ya+yb)/2-56+n*46,s,41,560,SEC,width=R-2497)
    # Everybody else
    cut = head+21+step*len(A)+24
    rule(cut)
    rest = sum(D(r['dollars']) for r in outside)
    heading(3,cut+82,f'{words[len(outside)].title()} others got {cash(rest)}')
    label(R,cut+80,'July 31 to '+md(end)+', the same dots',47,550,SEC,'r')
    candidates = {I['candidate']}
    def short(row):
        name,role = row['receiver'],row['who']
        if role.startswith('state D'):
            return role[0].upper()+role[1:],''
        if role.startswith('fund'):
            return role[0].upper()+role[1:],''
        if name==sponsor:
            return name,'offered amendment '+I['amendment']
        if role.startswith('state '):
            return name,role.split()[-1]+(' candidate' if name in candidates else '')
        return name,{'President of the Senate':'Senate president','Speaker of the House':'House speaker'}.get(role,role)
    def line_of_gifts(row,x0,x1,mid):
        name,role = short(row)
        label(x0,mid+16,name,47,620)
        if role:
            label(items[-1][0][2]+16,mid+15,role,40,500,SEC)
        after = items[-1][0][2]+22
        label(x1,mid+17,cash(row['dollars']),50,680,INK,'r',num=True)
        before = items[-1][0][0]-20
        v = [g['dollars'] for g in sorted((g for g in G if g['receiver']==row['receiver']),key=lambda g:(-D(g['dollars']),g['day']))]
        x = before-sum(2*radius(s) for s in v)
        require(x>=after,'No room for the gifts of '+name+f' {x-after:.0f}')
        for s in v:
            dot(x+radius(s),mid,s)
            x += 2*radius(s)
    first,more = outside[0],outside[1:]
    y = cut+112
    line_of_gifts(first,L,1545,y+48)
    require(D(first['dollars'])>sum(D(r[col]) for r in six),'party and six')
    label(1610,y+65,f'More than all {sixword} negotiators together.',50,600,SEC)
    y += 98
    half = (len(more)+1)//2
    for i,row in enumerate(more):
        c,n = divmod(i,half)
        yy = y+n*56
        x0,x1 = (L,1510) if not c else (1572,R)
        d.line((x0,yy,x1,yy),fill=RULE,width=3)
        line_of_gifts(row,x0,x1,yy+28)
    a12 = sum(D(a[k])>0 for a in A for k in cols)
    require(len(drawn)-a12==len(G) and sum(drawn)-sum(D(a['all']) for a in A)==total,'every gift once in panes 1 and 3')
    cut = y+half*56+14
    rule(cut)
    heading(4,cut+76,'The Senate wants a risk check every 120 days')
    label(R,cut+74,f"Amendment {I['amendment']} by {sponsor} · {I['offered']} · page {I['page']}",44,550,SEC,'r')
    strip = Image.open(STRIP).convert('RGB')
    mat = Image.new('RGB',strip.size,PAPER)
    ImageDraw.Draw(mat).rectangle((1744,16,2750,94),fill=YELLOW)
    im.paste(ImageChops.multiply(strip,mat),((W-strip.width)//2,cut+86))
    rule(3573)
    label(L,3628,'Personal gifts, legal. '+company+' told the Boston Globe that they "'+I['statement']+'".',49,590,width=R-L)
    label(L,3680,"Most of the money went to people outside the "+sixword+". No paper here reports a request for money.",47,505,SEC,width=R-L)
    window = I['window'].split('Aug. ')[1].split()[0]
    label(L,3730,'The Boston Globe had the gifts of August '+window+' to '+I['through']+' first.    Sources   Massachusetts OCPF, Legislature and Boston Globe.',45,490,SEC,width=R-L)
    return {'CARD.png':im,**{f'preview{w}.png':im.resize((w,round(H*w/W)),Image.Resampling.LANCZOS) for w in (390,1000)}}


if __name__ == '__main__':
    require(sys.argv[1:]==['--write'],'Use draw_card.py --write')
    for name,image in render().items():
        image.save(ROOT/name)
