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
    heading(1,502,f'The {sixword} at the table')
    for party,x,shade in [(six[0]['party'],1900,RUST),(six[-1]['party'],R,INK)]:
        n = sum(D(r[col]) for r in six if r['party']==party)
        label(x,502,party+'s '+cash(n),93,650,shade,'r',885,True)
    companies = [k.split('_')[2].title().replace('Openai','OpenAI') for k in others]
    compare = ', '.join(companies[:-1])+' and '+companies[-1]
    label(L,578,'Name',SMALL,640,SEC)
    label(730,578,'Chamber and party',SMALL,640,SEC)
    base,span = 1190,1435
    label(base,578,'People at '+company,SMALL,670,RUST)
    label(R,578,'People at '+compare,SMALL,600,GREEN,'r',1240)
    maximum = max(D(r['dollars']) for r in B)
    def bar(y,v,main):
        px = round(D(v)*span/maximum)
        if px:
            h = 21 if main else 16
            d.rectangle((base,y-h,base+px-1,y+h-1),fill=BAR if main else SEC)
        else:
            d.line((base,y-22,base,y+22),fill=MUTE,width=4)
        label(base+px+24,y+19,cash(v,not main),59 if main else 51,710 if main else 620,
              RUST if main and px else INK,num=True)
    for i,row in enumerate(six):
        y = 638+i*80
        rule(y-40,RULE)
        label(L,y+20,row['negotiator'],60,690,width=634)
        label(730,y+18,row['chamber']+' · '+row['party'],49,520,SEC,width=440)
        bar(y,row[col],True)
        label(R,y+18,cash(sum(D(row[c]) for c in others)),53,680,GREEN,'r',num=True)
    rule(1086)
    label(L,1151,f'The other {len(outside)} recipients',61,700)
    label(R,1150,'People at '+company+'   ·   Same dollar scale',47,570,SEC,'r')
    candidates = {I['candidate']}
    def name_role(row):
        name,role = row['receiver'],row['who']
        if role.startswith('fund'):
            return role[0].upper()+role[1:],''
        if role.startswith('state D'):
            return role[0].upper()+role[1:],''
        if name==sponsor:
            return name,'Senate · offered the audit amendment'
        if role.startswith('state '):
            return name,role.split()[-1]+' candidate' if name in candidates else role.split()[-1]
        return name,role.replace('Lieutenant Governor','Lt. governor').replace('President of the Senate','Senate president').replace('Speaker of the House','House speaker')
    for i,row in enumerate(outside):
        y = 1213+i*67
        rule(y-34,RULE)
        name,role = name_role(row)
        label(L,y+18,name,53,610,width=696 if role else 1060)
        if role:
            label(1150,y+15,role,43,490,SEC,'r',708 if name==sponsor else 360)
        bar(y,row['dollars'],False)
    rule(2279)
    heading(2,2351,'What happened when')
    label(R,2350,f'Gifts by day, {start.year}',49,550,SEC,'r')
    origin = passed.replace(day=1)
    def pos(day):
        return L+round((R-L)*((day-origin).days+.5)/((end-origin).days+1))
    floor = 2589
    for m in range(origin.month,end.month+1):
        day = date(origin.year,m,1)
        x = pos(day)-7
        d.line((x,2557,x,floor+8),fill=RULE,width=3)
        label(x,floor+53,day.strftime('%B'),46,560,SEC)
    rule(floor,MUTE)
    def high(day):
        return floor-round(181*daily[day]/daily[peak])
    for day in daily:
        x = pos(day)
        d.rectangle((x-6,high(day),x+5,floor-1),fill=RUST if day==peak else BAR)
    for day,x,parts in [(passed,L,['Senate','passes its','AI chapter']),
                        (conf,L+211,['House','says no,',sixword+' named'])]:
        label(x,2415,md(day),48,750)
        for i,part in enumerate(parts):
            label(x,2458+i*43,part,42,540,SEC,width=193)
        point = pos(day)
        d.line((x+147,2556,point,2573,point,floor-1),fill=SEC,width=3)
    # The four largest days, in calendar order.
    early,_,sep,late = sorted(day for day,_ in daily.most_common(4))
    label(pos(early)-8,2433,md(early),44,640,SEC,'r')
    label(pos(early)-8,2491,cash(daily[early]),50,700,INK,'r')
    d.line((pos(early)-21,2499,pos(early),high(early)-5),fill=MUTE,width=3)
    label(pos(peak)+28,2433,md(peak),52,680,RUST)
    label(pos(peak)+28,2517,cash(daily[peak]),75,720,RUST)
    for day,offset,leader in [(sep,-23,0),(late,258,-75)]:
        x = pos(day)+offset
        label(x,2433,md(day),46,560,SEC,'m')
        label(x,2506,cash(daily[day]),58,680,INK,'m')
        d.line((x+leader,2520,pos(day),high(day)-7),fill=MUTE,width=3)
    # Find the last campaign among the four to receive a first gift.
    paid = {r['negotiator'] for r in six if D(r[col])}
    last = max((r for r in B if r['receiver'] in paid),key=lambda r:r['first_day'])['receiver']
    gifts = [g for g in G if g['receiver']==last]
    first_day, last_day = [date.fromisoformat(f(g['day'] for g in gifts)) for f in (min,max)]
    subtotal = sum(D(g['dollars']) for g in gifts)
    first_x,last_x = pos(first_day),pos(last_day)
    label(1955,2433,f'{md(first_day)} to {last_day.day}: {last} gets',49,560,SEC)
    label(1955,2506,cash(subtotal),58,700)
    label(items[-1][0][2],2506,f', the last of the {words[len(paid)]}',52,550)
    d.line((first_x,high(first_day)-7,first_x,2530,last_x,2530,last_x,high(last_day)-7),fill=MUTE,width=3)
    for box,s in items:
        for day in daily:
            if box[0] < pos(day)+6 and box[2] > pos(day)-6 and box[1] < floor:
                require(box[3]+5 <= high(day),'Label touches a bar: '+s)
    rule(2671)
    heading(3,2750,f'{md(peak)}: {words[len(A)]} people, one list')
    initial = list(A[0])[1:-1]
    cols = sorted(initial,key=lambda k:-sum(D(a[k])>0 for a in A))
    count = sum(all(D(a[k]) for a in A) for k in cols)
    label(R,2749,f'All {words[len(A)]} gave to the same {words[count]} recipients   ·   Dollars',46,530,SEC,'r',1570)
    roles = {r['receiver']:r['who'] for r in B}
    labels = [roles[k].split()[2]+' fund' if roles[k].startswith('fund') else k.split()[-1] for k in cols]
    widths = [max(190,round(d.textlength(s,font=font(41,610,False)))+18) for s in labels]
    x = L+141
    extra = (R-x-sum(widths))/len(cols)
    label(L,2817,'Code',42,610,SEC)
    values = sorted({D(a[k]) for a in A for k in cols if D(a[k])})
    shades = dict(zip(values,('#f4d9c9','#efbda8','#edb49c',RUST),strict=True))
    for j,(k,s) in enumerate(zip(cols,labels)):
        right = R if j==len(cols)-1 else x+round(widths[j]+extra)
        mid = (x+right)//2
        label(mid,2817,s,42,610,SEC,'m',right-x-6)
        for i,a in enumerate(A):
            y = 2835+52*i
            if not j:
                label(L,y+41,a['giver'],48,620,num=True)
            v = D(a[k])
            if v:
                shade = shades[v]
                d.rectangle((x+2,y,right-2,y+48),fill=shade)
                label(mid,y+41,cash(v,True)[1:],48,590,PAPER if v==values[-1] else INK,'m',right-x-10,num=True)
            else:
                label(mid,y+38,'–',44,450,MUTE,'m')
        x = right
    rule(3375)
    heading(4,3450,'What the bill asks for')
    label(R,3448,f"Amendment {I['amendment']}, offered by Senator {sponsor} · {I['offered']} · page {I['page']}",47,550,SEC,'r')
    strip = Image.open(STRIP).convert('RGB')
    mat = Image.new('RGB',strip.size,PAPER)
    ImageDraw.Draw(mat).rectangle((1744,16,2750,94),fill=YELLOW)
    im.paste(ImageChops.multiply(strip,mat),((W-strip.width)//2,3460))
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
