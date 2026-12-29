"""Draw one dated dot per receipt, then the comparison blocks, allocations and Record."""
from calendar import month_abbr
from collections import Counter, defaultdict
from math import hypot, sqrt
from datetime import date, timedelta
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, T, table, require, digest, sources

W,H=3000,3750
L,R=90,W-90
PAPER,INK,SEC,MUT,RULE='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
RUST,GRAY='#9a3e20','#77736a'
FONTS=('inter.woff2','newsreader.woff2')
start,end=400,2280
X,BASE,STEP=114,2620,42
LEFT,DAY=870,138
TOP=904
HEIGHTS=(460,202,162,162,220,154)
BOTTOM=TOP+sum(HEIGHTS)
labels,boxes,marks,bars,dots,totals=[],[],[],[],[],[]
blocks=table('12_day_blocks')
rolling=table('every_')
gifts=table('the_12')
people=table('wickers')
senators=table('senators')
record=table('record')
bills=table('the_three')
usual=table('the_usual')
first,last,total,donors,dem=blocks[0]
before,during=list(senators[0])[1:3]
direct_key='of_it_straight_to_a_senators_campaign_or_pac'
peak=max(blocks,key=lambda r:int(r[total]))
dt=date.fromisoformat
a,b=dt(peak[first]),dt(peak[last])
filed=dt(record[0]['day'])
span=(b-a).days+1
year=a.year
period=a.strftime('%B ')+str(a.day)+' to '+str(b.day)
begin=dt(rolling[0][first])
months=(year-begin.year)*12+a.month-begin.month
names={r[next(iter(r))]:r for r in senators}
scott,wicker=[next(k for k in names if k.endswith(suffix)) for suffix in (' Scott',' Wicker')]
landed=table('where_it')
sums={r['receiver']:int(r['dollars']) for r in landed}
party=next(v for k,v in sums.items() if '(NRSC)' in k)
pacs=sum(v for k,v in sums.items() if 'PAC' in k)
amendments=table('the_chip')
early,repeated,combined=sorted({dt(r['day']) for r in amendments})
refiled=sum(r['day']==str(repeated) and any(r['what'].split(' Act')[0]==q['what'].split(' Act')[0] for q in amendments if q['day']==str(early)) for r in amendments)
company=Counter(r['employer_as_printed'] for r in people).most_common(1)[0][0]
number={1:'one',2:'two',3:'three',4:'four',5:'five',6:'six'}
three=number[len(bills)]
number[9]='nine'
def cash(v):
    return f'${round(Decimal(v)):,}'
def amount(rows):
    return sum(Decimal(g['dollars']) for g in rows)
def pretty(day):
    return day.strftime('%B ')+str(day.day)
def display(k):
    return k.replace(' F. ',' ')
headline=f"{company}'s people gave Republican senators and their party {cash(round(int(peak[total]),-3))} in {span} days."
subtitle=f"{period}, {year}. In those weeks senators were trying to put {three} chip control bills into the Senate's defense bill."
prior=sum(int(r[before]) for r in senators)
direct=int(next(r[direct_key] for r in rolling if r[first]==str(a)))
joint=int(peak[total])-direct
chair=table('public_record')[-1]
release=dt(chair['day'])
foot=(f"These are gifts of people who list {company} as their employer, their own money, and legal. "
      f"The {span} days were picked after the gifts had been counted. "
      f"{cash(party)} landed at the party's Senate committee (NRSC), "
      f"{cash(pacs)} at {number[sum('PAC' in k for k in sums)]} other PACs in senators' joint funds. Every dollar is in the table. "
      f"Straight to a senator's campaign or PAC came only {cash(direct)}. "
      "No paper found says who asked for the money or links it to the bills.")
usual_count=list(usual[0])[1].split('_')[3]
@lru_cache(None)
def font(sz,w,ser=False):
    f=ImageFont.truetype(str(BUILD/'fonts'/FONTS[ser]),sz)
    f.set_variation_by_axes([w if b'eight' in a['name'] else a['maximum'] for a in f.get_variation_axes()])
    return f

def radius(dollars):
    return 7.0*sqrt(float(dollars)/1000)

def first_funds():
    """Keep distinct filing lines even when their public fields are identical."""
    require(len(gifts)==49 and amount(gifts)==Decimal('674892.55'),'49 receipts, $674,892.55')
    path=T/'the_12_days.tsv'
    require(digest(path)==sources()[path.name]['sha256'] and gifts==table('the_12'),
            'original receipts changed, missing or doubled')
    by_fund=defaultdict(list)
    for i,g in enumerate(gifts):
        by_fund[g['first_receiver']].append(i)
    def fund(prefix):
        key,=[k for k in by_fund if k.startswith(prefix)]
        return key
    team,tim,tom,dan,camp,pac,ted=map(fund,['ONE TEAM','TIM ','COTTON ','SULLIVAN ','WICKER ','RESPONSIBILITY ','TED '])
    def senator(surname):
        key,=[k for k in names if k.endswith(' '+surname.title())]
        return key
    cotton,sullivan,cruz=map(senator,[tom.split()[0],dan.split()[0],ted.split()[1]])
    campaign,pac_sum=[cash(amount(gifts[i] for i in by_fund[key])) for key in (camp,pac)]
    joint_name,=[k for k in names if k.startswith(team.title())]
    rows=[
        (team.title(),'The party and its senators',joint_name,[team]),
        (tim.title(),'Joint fund, later shares unknown',scott,[tim]),
        (tom.title(),cotton+'’s joint fund',cotton,[tom]),
        (dan.title(),sullivan+'’s joint fund',sullivan,[dan]),
        (display(wicker)+', campaign and PAC',f'{campaign} to campaign, {pac_sum} to PAC',wicker,[camp,pac]),
        (ted.title().replace(' For ',' for '),'Straight to the campaign',cruz,[ted])]
    groups=[]
    for title,detail,key,funds in rows:
        ids=[i for k in funds for i in by_fund[k]]
        value=amount(gifts[i] for i in ids)
        require(round(value)==int(names[key][during]),'row sum '+title)
        groups.append((title,detail,ids,value))
    require(sorted(i for _,_,ids,_ in groups for i in ids)==list(range(len(gifts))) and
            sum(row[-1] for row in groups)==Decimal('674892.55'),'missing or doubled receipt in rows')
    return groups

def draw():
    groups=first_funds()
    for track in (labels,boxes,marks,bars,dots,totals):track.clear()
    im=Image.new('RGB',(W,H),PAPER)
    d=ImageDraw.Draw(im)
    def text(x,y,t,s=56,w=550,c=INK,align='l',ser=False,limit=None):
        features=None if ser else ['tnum']
        while limit and font(s,w,ser).getlength(t,features=features)>limit:
            s-=1
            require(s>=42,'width '+t)
        kw=dict(font=font(s,w,ser),anchor=align+'s',features=features)
        box=d.textbbox((x,y),t,**kw)
        boxes.append((box,t,s))
        d.text((x,y),t,fill=c,**kw)
        labels.append(t)
        return box
    def rect(x,y,r,b,c):
        box=tuple(map(round,(x,y,r,b)))
        im.paste(c,box)
        marks.append(box)
    def rule(y,x=L,r=R,c=INK,h=4):
        rect(x,y,r,y+h,c)
    def head(i,y,t):
        text(L,y,str(i),73,740,SEC)
        text(L+88,y,t,73,735)
    def disk(x,y,r):
        # Supersample the exact radius, including the smallest campaign gift.
        k=6
        size=int(r)+4
        mask=Image.new('L',(2*k*size,)*2,0)
        lo,hi=round(k*(size-r)),round(k*(size+r))-1
        ImageDraw.Draw(mask).ellipse((lo,lo,hi,hi),fill=255)
        mask=mask.resize((2*size,)*2,Image.Resampling.LANCZOS)
        im.paste(RUST,(x-size,y-size),mask)
        marks.append((x-r,y-r,x+r,y+r))

    line1,line2=headline.split(' and ',1)
    text(L,132,line1,158,650,ser=True,limit=R-L)
    text(L,295,'and '+line2,151,650,RUST,ser=True,limit=R-L)
    text(L,378,subtitle,59,510,SEC,limit=R-L)
    rule(start)
    head(1,500,f'The {span} days, gift by gift')
    text(R,503,f'{cash(peak[total])} from {peak[donors]} people',99,670,RUST,'r',True)
    x=text(L,594,f'One rust dot per gift from a person at {company}. Area shows dollars.',48,610,limit=1460)[2]+54
    examples=sorted({Decimal(g['dollars']) for g in gifts if not Decimal(g['dollars'])%1})
    for v in (examples[0],examples[5],examples[-2]):
        r=radius(v)
        disk(round(x+r),572,r)
        x=text(round(x+2*r)+18,588,cash(v),48,590,SEC)[2]+32
    text(R,590,'Gray bars for other dates.',47,540,SEC,'r',limit=R-x)
    rule(636,c=RULE,h=3)

    # Each upright starts the day's column, so no rule runs through a gift.
    text(LEFT-32,700,pretty(repeated),55,750,align='r')
    text(LEFT-32,758,number[refiled].title()+' chip bills filed again',53,610,SEC,'r')
    text(LEFT-32,813,'as amendments',53,610,SEC,'r')
    x=LEFT+DAY+32
    text(x,700,pretty(combined),55,750)
    text(x,758,wicker.split()[-1]+' files one amendment',53,610,SEC)
    text(x,813,'with all '+three,53,610,SEC)
    text(R,709,f'Joint funds took in {cash(joint)}',58,680,align='r')
    text(R,782,f'The first {cash(amount(g for g in gifts if g["day"]==str(a)))} came in on {pretty(a)}.',49,540,SEC,'r')
    top=TOP
    bottom=BOTTOM
    right=LEFT+span*DAY
    text(L,top-22,'Who took the gift first',49,650,SEC)
    text(LEFT-32,top-22,a.strftime('%B'),50,660,SEC,'r')
    text(R,top-22,'Total',49,650,SEC,'r')
    for n in range(span):
        x=LEFT+DAY*n
        day=a+timedelta(days=n)
        if day in (repeated,combined):
            rect(x-2,657,x+2,bottom,SEC)
        else:
            rect(x-1,top,x+2,bottom,RULE)
        text(x+DAY//2,top-22,str(day.day),54,690,align='m')
    rule(top,c=MUT,h=3)
    for row,((title,detail,ids,value),height) in enumerate(zip(groups,HEIGHTS,strict=True)):
        base=top+height
        mid=top+height//2
        text(L,mid-3,title,60,705,limit=LEFT-L-25)
        text(L,mid+57,detail,49,510,SEC,limit=LEFT-L-20)
        text(R,mid+27,cash(value),78,720,RUST,'r',limit=R-right-15)
        totals.append(value)
        if base<bottom:rule(base,c=RULE,h=3)
        days=defaultdict(list)
        for i in ids:
            days[dt(gifts[i]['day'])].append(i)
        for day,indices in days.items():
            x=LEFT+(day-a).days*DAY
            # Pack centered shelves from the baseline up, largest gifts first.
            shelf=[]
            y=base-13
            def place(shelf,y):
                left=x+(DAY-sum(2*r for i,r in shelf)-7*(len(shelf)-1))/2
                for i,r in shelf:
                    cx,cy=round(left+r),round(y-r)
                    require(x+5<cx-r and cx+r<x+DAY-5 and cy-r>top+6,'dot outside '+title+' '+str(day))
                    disk(cx,cy,r)
                    dots.append((i,row,cx,cy,r))
                    left+=2*r+7
                return y-2*max(r for i,r in shelf)-7
            for i in sorted(indices,key=lambda i:-Decimal(gifts[i]['dollars'])):
                r=radius(gifts[i]['dollars'])
                if shelf and sum(2*s+7 for j,s in shelf)+2*r>DAY-16:
                    y=place(shelf,y)
                    shelf=[]
                shelf.append((i,r))
            place(shelf,y)
        top=base
    require(sorted(i for i,*_ in dots)==list(range(len(gifts))) and
            sum(totals)==Decimal('674892.55'),'missing or doubled gift')
    for row,(_,_,ids,value) in enumerate(groups):
        seen=[i for i,n,*_ in dots if n==row]
        require(sorted(seen)==sorted(ids) and amount(gifts[i] for i in seen)==totals[row]==value,
                'wrong first receiver or total')
    rule(end)
    head(2,2355,f'The biggest {span} days since {begin:%B %Y}')
    text(L,2435,f'All of the {months} months before: {cash(prior)}',66,650)
    prior_start=begin+timedelta(days=span)
    prior_end=a-timedelta(days=1)
    text(L,2501,f'{prior_start:%b} {prior_start.day}, {prior_start.year} – {prior_end:%b} {prior_end.day}, {year}',49,530,SEC)
    text(L,2570,f'One bar is {span} days, {len(blocks)} bars in a row',48,530,SEC)
    def pos(i):return X+i*STEP
    def top_of(r):
        value=int(r[total])
        return BASE-max(1,round(280*value/int(peak[total]))) if value else BASE
    for i,r in enumerate(blocks):
        x,y=pos(i),top_of(r)
        c=RUST if r==peak else GRAY
        bars.append((x,y,c))
        if y<BASE:rect(x-17,y,x+17,BASE,c)
        rect(x-1,BASE+4,x+2,BASE+14,GRAY)
    rule(BASE,L,pos(len(blocks)-1)+22,SEC,4)
    start_date=dt(blocks[0][first])
    dates=[start_date+timedelta(days=i) for i in range(len(blocks)*span)]
    def midpoint(ds):
        return round(X-STEP/2+STEP*(dates.index(ds[0])+len(ds)/2)/span)
    for yr in sorted(set(t.year for t in dates)):
        yd=[t for t in dates if t.year==yr]
        text(midpoint(yd),2730,str(yr),51,720,align='m')
        for mo in sorted(set(t.month for t in yd)):
            md=[t for t in yd if t.month==mo]
            text(midpoint(md),2678,month_abbr[mo],43,550,SEC,'m')
    split=round(X-STEP/2+STEP*dates.index(date(year,1,1))/span)
    rect(split-2,BASE+20,split+2,2730,RULE)
    winners=sorted(range(len(blocks)),key=lambda i:-int(blocks[i][total]))[:5]
    for rank,i in enumerate(winners):
        r=blocks[i]
        u,v=dt(r[first]),dt(r[last])
        label=f'{u:%b} {u.day}–'+(f'{v:%b} ' if v.month!=u.month else '')+str(v.day)
        x,y=pos(i),top_of(r)
        if rank in (0,4):
            t=2349 if rank==0 else 2480
            color=RUST if rank==0 else INK
            text(x-42,t,label,48,590,color,'r')
            text(x-42,t+63,cash(r[total]),62,735,color,'r')
            if rank:rect(x-1,t-29,x+2,y-9,GRAY)
        else:
            t=2342+64*(rank-1)
            left=text(R,t,label+'  '+cash(r[total]),48,655,SEC,'r',limit=525)[0]
            rect(x-1,t-17,x+2,y-9,GRAY)
            rule(t-18,x,left-14,GRAY,3)
    rule(2754)
    head(3,2825,f'Where the gifts of {period} landed')
    recipients=sorted([k for k in sums if k!='together'],key=lambda k:-sums[k])
    for i,k in enumerate(recipients):
        col,row=divmod(i,6)
        x=L+col*735
        y=2882+49*row
        label=display(k).split(', a PAC')[0]
        if '(NRSC)' in k:label='Party ('+k.split('(')[1]
        if k==scott:label=k+'’s fund'
        if ', a PAC' in k:label+=' PAC'
        text(x,y,label,47,555,SEC,limit=438)
        text(x+685,y,cash(sums[k]),48,705,align='r')
    x=1565
    text(x,2883,'The two chairmen',51,705)
    text(R,2883,period,48,650,SEC,'r')
    text(x,2938,f'Before · {begin:%B %Y} to {pretty(prior_end)}, {year}',47,560,SEC)
    banking,={r['committee'].split(',')[0] for r in bills}
    armed=table('public_record')[0]['paper'].split(' ',1)[1]
    for i,(k,committee) in enumerate([(scott,banking),(wicker,armed)]):
        y=3002+i*61
        text(x,y,display(k)+("'s fund" if not i else ''),49,705,limit=350)
        text(x+(375 if not i else 319),y,committee+' chairman',45,560,SEC,limit=(440 if not i else 495))
        text(R-235,y,cash(names[k][before])+' before',45,590,SEC,'r')
        text(R,y,cash(sums[k]),50,710,RUST,'r')
    hot,={dt(gifts[i]['day']) for i in groups[4][2]}
    election,={r['election_as_printed'][1:] for r in people}
    text(x,3124,f"{wicker.split()[-1]}'s came all on {pretty(hot)}. Not on the ballot until {election}.",48,570,limit=R-x)
    rule(3150)
    head(4,3223,number[round(float(usual[0]['times']))].title()+' times the usual')
    photo=1800
    text(L,3283,f'Median of {usual_count} spans of {span} days, April to September {year}',47,530,SEC)
    text(1050,3340,'Usual',48,640,SEC,'r')
    text(1455,3340,period,48,640,SEC,'r')
    text(1710,3340,'Ratio',48,640,SEC,'r')
    for i,r in enumerate(usual):
        side,normal,observed,ratio=r.values()
        label=side.split(' and ')[0]+(' + party funds' if i==0 else ' + party fund') if i<2 else side.split(',')[0]
        y=3393+i*54
        text(L,y,label,48,580,limit=715)
        text(1050,y,cash(normal),49,610,SEC,'r')
        text(1455,y,cash(observed),49,705,align='r')
        text(1710,y,ratio+'×',50,735,RUST if i==0 else INK,'r')
    for i,r in enumerate(record):
        with Image.open(BUILD/(r['page']+'.png')) as pic:
            width=R-photo
            crop=pic.resize((width,round(pic.height*width/pic.width)),Image.Resampling.LANCZOS)
            y=[3175,3384][i]
            im.paste(crop,(photo,y))
            marks.append((photo,y,R,y+crop.height))
    text(photo,3502,record[0]['paper']+' · '+pretty(filed)+f', {year} · '+', '.join(r['page'] for r in record),46,580,SEC,limit=R-photo)
    rule(3520)
    for j,line in enumerate([foot[:foot.index(cash(party))].strip(),
                             foot[foot.index(cash(party)):foot.index('Straight')].strip(),
                             foot[foot.index('Straight'):]]):
        text(L,3567+48*j,line,42,530,limit=R-L)
    text(L,3714,f"Sources   Federal Election Commission reports  ·  Congressional Record  ·  Senate records  ·  {chair['paper']}, {release:%b}. {release.day}, {release.year}",42,550,MUT,limit=R-L)
    check_layout()
    return im

def check_layout():
    def overlaps(a,b):
        return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])
    errors=[]
    for i,(a,t,s) in enumerate(boxes):
        if a[0]<50 or a[2]>W-50 or a[1]<25 or a[3]>H-22 or s<42:errors.append(('edge',a,t))
        for b,u,_ in boxes[:i]:
            if overlaps(a,b):errors.append(('overlap',a,t,b,u))
        for b in marks:
            if overlaps(a,b):errors.append(('mark',a,t,b))
    for mark in marks:
        require(0<=mark[0]<mark[2]<=W and 0<=mark[1]<mark[3]<=H,'mark bounds '+str(mark))
    for j,(_,_,x,y,r) in enumerate(dots):
        for _,_,xx,yy,rr in dots[:j]:
            require(hypot(x-xx,y-yy)>r+rr+4,'touching gifts')
        for (l,t,right,b),label,_ in boxes:
            require(hypot(max(l-x,x-right,0),max(t-y,y-b,0))>r+8,'dot by '+label)
    require(not errors,'layout '+str(errors))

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
