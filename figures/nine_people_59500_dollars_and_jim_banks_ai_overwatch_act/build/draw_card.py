"""One dot per receipt, with weekly stacks and a separate scale for April."""
from calendar import month_abbr
from collections import Counter
from datetime import date, timedelta, datetime
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
import sys
import re
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, table, dt, amount, at_company, require

W,H=3000,3750
L,R=90,W-90
PAPER,INK,SEC,MUT,RULE='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
RUST,RED,GREEN,HILITE='#9a3e20','#b04130','#2f6b4a','#ffeb89'
FONTS=('inter.woff2','newsreader.woff2')
start,end=438,2340
bases=(1150,1988)
labels,boxes,marks,dots,bars,filings=[],[],[],[],[],[]
info={r['field']:r['value'] for r in table('bill_and')}
gifts=table('the_20')
weeks=table('week_by')
periods=table('three_')
april=table('who_else')
employers=table('employers')
bills=table('banks_chip')
total=periods[-1]
begin,finish=dt(total['first_day']),dt(total['last_day'])
year=finish.year
a,b=[dt(periods[1][k]) for k in ('first_day','last_day')]
name=info['name']
last=name.split()[-1]
company=Counter(g['employer_as_printed_that_day'] for g in gifts if at_company(g)).most_common()[0][0]
nwords='zero one two three four five six seven eight nine ten'.split()
number=lambda n:nwords[int(n)]
def cash(v):
    return f'${round(Decimal(v)):,}'
def pretty(d):
    m=d.strftime('%B') if 4<=d.month<=7 else ('Sept.' if d.month==9 else d.strftime('%b.'))
    return m+' '+str(d.day)
def dayx(d):
    return L+round((R-L)*((d-date(d.year,1,1)).days+.5)/365)
def when(r):
    return dt(r['day'])
def span(r):
    return [g for g in gifts if r['first_day']<=g['day']<=r['last_day']]
def measure(r):
    return r['what_banks_filed'].split(' Act')[0]+' Act'
other=sum(int(w[k]) for w in weeks for k in w if k.startswith('all_other'))
amt=int(april[0]['dollars'])
min_gift=re.search(r'\d+',april[1]['who'])[0]
fraction=round(100*amt/Decimal(april[4]['dollars']))
delta=(b-a).days//7
headline=f"{cash(amt)} in {number(delta)} weeks for {name}. Then came the chip bill."
subtitle=f"People from {company} and the AI safety world, gifts to {last}'s campaign and joint fund, {begin.year} and {year}."
first_bill=when(bills[0])
plan_day=dt(info['plan_day'])
senators=info['senator']+' and '+last
foot=(f"These are gifts of people, their own money, and legal. The giver counts when the report of that day or an earlier one prints {company} "
      f"or an AI safety group as employer, or when the person had given {cash(info['pac_minimum'])} or more to a PAC of that field by then. "
      f"All other people who gave {cash(min_gift)} or more sent {last}'s campaign and joint fund about ${other/1e6:.2f} million in the same time. "
      f"{last} had filed the {measure(bills[0])} on {pretty(first_bill)}, {first_bill.year}, before the {first_bill:%B} gifts. "
      "No paper found says that anybody asked for the money or that it was for a bill.")
@lru_cache(None)
def font(sz,w,ser=False):
    f=ImageFont.truetype(str(BUILD/'fonts'/FONTS[ser]),sz)
    f.set_variation_by_axes([w if b'eight' in a['name'] else a['maximum'] for a in f.get_variation_axes()])
    return f

def wrap(t,s,w,width):
    lines=['']
    for word in t.split():
        row=(lines[-1]+' '+word).strip()
        if font(s,w).getlength(row,features=['tnum'])>width:lines.append(word)
        else:lines[-1]=row
    return lines

def draw():
    for track in (labels,boxes,marks,dots,bars,filings):track.clear()
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    def text(x,y,t,s=60,w=520,c=INK,align='l',ser=False,limit=None,minimum=48):
        features=['tnum'] if not ser else None
        while limit and s>minimum and font(s,w,ser).getlength(t,features=features)>limit:s-=1
        f=font(s,w,ser)
        require(not limit or f.getlength(t,features=features)<=limit,'width '+t)
        kw=dict(font=f,anchor=align+'s',features=features)
        boxes.append((d.textbbox((x,y),t,**kw),t,s))
        d.text((x,y),t,fill=c,**kw)
        labels.append(t)
    def rect(a,y,b,h,c):
        box=round(a),y,round(b),y+h
        im.paste(c,box)
        marks.append(box)
    def rule(y,a=L,b=R,c=INK,h=5):rect(a,y,b,h,c)
    lead,rest=headline.split('. ',1)
    text(L,164,lead+'.',166,650,ser=True,limit=R-L)
    text(L,311,rest,150,650,RUST,ser=True,limit=R-L)
    text(L,402,subtitle,59,525,SEC,limit=R-L)
    rule(start)
    sub=sum(int(r['this_world']) for r in periods[:-1])
    share=number(round(10*sub/int(total['this_world'])))
    text(L,542,f"1   Nearly {share} of ten dollars came in {number(len(periods)-1)} short stretches",99,735,limit=R-L)
    text(L,715,cash(total['this_world']),179,665,ser=True)
    text(boxes[-1][0][2]+30,700,f"from {total['people']} people",78,640)
    split=amount(g for g in gifts if at_company(g))
    for j,(color,label,value) in enumerate([(RED,'People at '+company,split),(GREEN,'Others in this count',amount(gifts)-split)]):
        y=633+j*80
        rect(1810,y-43,1850,40,color)
        text(1882,y,label,58,605,color)
        text(R,y,cash(value),62,710,color,'r')
    rule(760,c=RULE,h=4)
    text(L,831,f"One dot per gift, stacked by week. Area shows dollars.",58,560,SEC,limit=1760)
    text(R,831,f"Solid lines mark {last}’s filings.",57,650,SEC,'r',limit=1000)

    for i,base in enumerate(bases):
        yr=begin.year+i
        short=measure(bills[3*i])
        top=base-(180 if not i else 438)
        text(L,top,str(yr),99,730)
        text(382,top,short,55,680,SEC,limit=470)
        right=R if not i else dayx(finish)+4
        rule(base,L,right,SEC,5)
        for m in range(1,13 if not i else finish.month+1):
            x=dayx(date(yr,m,1))-4
            u=dayx(date(yr,m+1,1))-4 if m<12 else R
            rect(x-2,base+5,x+2,17,SEC)
            text((x+min(u,right))//2,base+72,month_abbr[m],52,550,SEC,'m')
        rect(right-2,base+5,right+2,17,SEC)
        # Use daily positions for filings and weekly stacks for gifts.
        for j,row in enumerate(bills[i*3:i*3+3]):
            day=when(row)
            x=dayx(day)
            height=205 if not i else 325
            rect(x-3,base-height,x+3,height,INK)
            rect(x-3,base+93,x+3,151,INK)
            filings.append((x,base,height))
            before=int(row['gifts_of_this_world_in_the_three_weeks_before'][1:])
            leftward=j==0 or (i==1 and j==1)
            tx=x-24 if leftward else x+24
            align='r' if leftward else 'l'
            text(tx,base+148,pretty(day),60,670,SEC,align)
            text(tx,base+234,cash(before),79,740,INK,align)
        x=L if not i else R
        al='l' if not i else 'r'
        text(x,base+151,'Gifts in the three weeks',56,625,SEC,al)
        text(x,base+224,'before each filing',56,625,SEC,al)
    rule(1440,c=RULE,h=4)
    x=dayx(plan_day)
    for offset in range(0,108,27):
        rect(x-2,bases[1]-offset-17,x+2,17,MUT)
    text(x+19,1954,pretty(plan_day),55,660,SEC)
    text(L,2136,senators,55,615,SEC)
    text(L,2210,'announce the plan',55,555,SEC)

    stack=Counter()
    for g in gifts:
        day=when(g)
        idx=(day-begin).days//7
        middle=begin+timedelta(days=idx*7+3)
        x=dayx(middle)
        # Leave a narrow gutter at each filing rule, within the same week.
        for fx,base,_ in filings:
            if base==bases[day.year-begin.year] and abs(fx-x)<41:
                radius=max(round(38*(int(r['dollars'])/3500)**.5) for r in span(weeks[idx]))//2
                x=fx+(1 if x>fx else -1)*max(abs(x-fx),radius+11)
        diameter=round(38*(int(g['dollars'])/3500)**.5)
        y=bases[day.year-begin.year]-stack[idx]-diameter-10
        left=x-diameter//2
        color=RED if at_company(g) else GREEN
        d.ellipse((left,y,left+diameter-1,y+diameter-1),fill=color)
        marks.append((left,y,left+diameter,y+diameter))
        stack[idx]+=diameter+6
        dots.append((x,y,diameter,color))
    unusual,=[g for g in gifts if g['employer_as_printed_that_day']=='Information Requested']
    text(L,1068,pretty(first_bill)+' filing before '+first_bill.strftime('%B')+' gifts',54,595,SEC,limit=875)
    for i,r in enumerate(periods[:-1]):
        u,v=dt(r['first_day']),dt(r['last_day'])
        dates=pretty(u)+(' and ' if i==2 else '–')+(str(v.day) if u.month==v.month else pretty(v))
        x,y,al=[(2057,969,'l'),(797,1704,'r'),(1633,1590,'l')][i]
        text(x,y,cash(r['this_world']),[94,137,118][i],670,INK,al,True)
        text(x,y+77,dates,67,660,INK,al,limit=399 if not i else 600)
        text(x,y+144,r['people']+' people'+('  ·  '+span(r)[0]['receiver'] if i else ''),54,565,SEC,al)
    singles=[g for g in gifts if not any(g in span(p) for p in periods[:-1])]
    for day,(x,y,al) in zip(sorted(set(map(when,singles))),
                            [(1159,1110,'r'),(1344,1023,'l'),(219,1914,'m'),(1888,1896,'m'),(2218,1893,'m')],strict=True):
        text(x,y,cash(amount(g for g in singles if when(g)==day)),56,640,SEC,al)
    text(R,1556,f"{pretty(when(bills[-1]))} counts the same",54,585,SEC,'r',limit=680)
    text(R,1629,f"{number(sum(g['day']==periods[2]['last_day'] for g in gifts))} {pretty(dt(periods[2]['last_day']))} gifts.",54,585,SEC,'r',limit=680)
    text(right,1955,pretty(finish),49,600,SEC,'m')
    prior=next(g for g in gifts if g['giver']==unusual['giver'] and when(g)<when(unusual) and at_company(g))
    text(L,2310,f"{pretty(when(unusual))}: {cash(unusual['dollars'])}, employer left open. The {when(prior):%B} report printed {company}.",51,555,SEC,limit=R-L)
    rule(end)
    col,second=1555,1640
    text(L,2434,'2   '+april[0]['days']+f', {year}',87,740,limit=col-L)
    text(second,2434,'3   The corrected report',87,740,limit=R-second)
    text(L,2514,'Who gave the campaign',59,575,SEC)
    for j,(idx,label) in enumerate([(0,'The '+number(periods[1]['people'])),(3,april[3]['gifts']+' PACs'),
                  (1,'Other people, '+cash(min_gift)+' or more'),(2,'Small gifts with a name')]):
        y=2620+100*j
        v=Decimal(april[idx]['dollars'])
        text(L,y,label,55,655 if not j else 520,limit=620)
        x=750
        width=round(530*v/amt)
        if j==0:
            k=round(width*int(periods[1]['of_it_people_at_anthropic'])/amt)
            rect(x,y-44,x+k,46,RED)
            rect(x+k,y-44,x+width,46,GREEN)
        else:rect(x,y-44,x+width,46,MUT)
        bars.append((x,y-44,width))
        text(col,y,cash(v),58,705,INK,'r')
    text(L,3026,f"The nine gave {fraction} cents of every dollar that",54,675,limit=col-L)
    text(L,3100,"people sent the campaign directly in that whole quarter",54,675,limit=col-L)
    cols=[second,2225]
    for x,label in zip(cols,['First report','Corrected report']):
        text(x,2514,label,56,580,SEC)
    first='employer_in_the_first_report'
    corrected='employer_in_the_corrected_report'
    group={}
    for row in employers:
        if row['receiver']=='campaign':
            key=row[first].split()[0]
            group[key]=row[corrected]
    for j,key in enumerate(sorted(group, key=lambda k:(k!=company.upper(),len(k)))):
        y=2620+j*100
        count=len({g['giver'] for g in span(periods[1]) if g['employer_as_printed_that_day'].upper().startswith(key)})
        label=next(g['employer_as_printed_that_day'].split()[0] for g in gifts if g['employer_as_printed_that_day'].upper().startswith(key)).rstrip(',')
        after=label if group[key].startswith(key) else '“'+group[key].title()+'”'
        rule(y-70,second,R,RULE,3)
        text(second,y,label+' · '+str(count)+(' people' if count>1 else ' person'),55,625,limit=cols[1]-second-28)
        text(cols[1],y,after,55,655,limit=R-cols[1])
    text(second,2920,'Only one other employer was replaced',59,545,SEC,limit=R-second)
    text(second,2994,'this way, a law firm, for one attorney.',59,545,SEC)
    text(second,3100,'No paper says why.',59,665)
    rule(3140)
    text(L,3220,'4   What could be read beforehand',76,735)
    text(R,3217,f"{info['newsletter']} and {info['briefing']}  ·  {pretty(datetime.strptime(info['newsletter_day'],'%B %d, %Y'))}, {year}",48,550,SEC,'r')
    facts=[
        (L,800,[f'{pretty(plan_day)}, {year}:',senators+' announce','plans for a Senate version']),
        (980,1090,[f"The same week: {info['company']}'s {info['role']} meets",
                   f"members of the {info['committee']},",'no paper says who was in the room']),
        (2160,750,[pretty(when(bills[3]))+':',f"{info['sponsor']} introduces {info['number']},",'the '+info['title']])]
    for mid in (870,2040):
        text(mid,3350,'·',85,665,MUT,'m')
    for x,width,lines in facts:
        for j,line in enumerate(lines):
            y=3288+58*j
            if line.endswith(info['title']):
                offset=round(font(54,690).getlength('the '))
                length=round(font(54,690).getlength(line))
                im.paste(HILITE,(x+offset-6,y-47,x+length+12,y+10))
            if j==0 and ': ' in line:
                date_part,body=line.split(': ',1)
                text(x,y,date_part+':',54,690)
                text(boxes[-1][0][2]+13,y,body,54,520)
            else:
                text(x,y,line,54,690 if not j or line.endswith(info['title']) else 520,limit=width)
    rule(3436)
    for i,line in enumerate(wrap(foot,44,515,R-L)):
        text(L,3494+i*53,line,44,515)
    text(L,3707,f"Sources   {info['source']} reports   ·   {info['record']}   ·   Senate bills and amendments",41,555,SEC)
    return im

def check_layout():
    errors=[]
    def overlaps(a,b):
        return min(a[2],b[2])-max(a[0],b[0])>0 and min(a[3],b[3])-max(a[1],b[1])>0
    for i,(a,t,s) in enumerate(boxes):
        if a[0]<50 or a[2]>W-50 or a[1]<30 or a[3]>H-30 or s<40:errors.append(('edge',a,t))
        for b,u,_ in boxes[:i]:
            if overlaps(a,b):errors.append(('overlap',a,t,b,u))
        for b in marks:
            if overlaps(a,b):errors.append(('mark',a,t,b))
    for mark in marks:
        require(0<=mark[0]<mark[2]<=W and 0<=mark[1]<mark[3]<=H,'mark bounds')
    for item in errors:print(item)
    require(not errors,'layout')

def preview(im,w):
    return im.resize((w,round(w*H/W)),Image.Resampling.LANCZOS)

def pictures(im):
    return {'CARD.png':im,**{f'preview{w}.png':preview(im,w) for w in [390,1000]}}

def compare(im):
    for name,pic in pictures(im).items():
        with Image.open(ROOT/name) as old:
            require(pic.size==old.size and ImageChops.difference(pic,old).getbbox() is None,name+' differs')

if __name__=='__main__':
    im=draw()
    print(len(' '.join(labels).split()),'words and numbers')
    if '--write' in sys.argv:
        for n,pic in pictures(im).items():pic.save(ROOT/n)
    check_layout()
    compare(im)
    print('card: PASS')
