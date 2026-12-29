"""Plot the committee receipts, one quarter of itemized gifts and the Record."""
from calendar import month_abbr
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, table, require

W,H=3000,3750
L,R=90,W-90
PAPER,INK,SEC,MUT,RULE='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
RUST,BAR,PARTY,GRAY='#9a3e20','#a33824','#dc7855','#77736a'
FONTS=('inter.woff2','newsreader.woff2')
start,end=425,2310
X,BASE,STEP=282,1950,46
labels,boxes,marks,bars,dots,pairs=[],[],[],[],[],[]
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
role=table('july_23')
company=Counter(r['employer_as_printed'] for r in people).most_common(1)[0][0]
number={1:'one',2:'two',3:'three',4:'four',5:'five',6:'six'}
three=number[len(bills)]
number[9]='nine'
def cash(v):
    return f'${int(v):,}'
def amount(rows):
    return sum(Decimal(g['dollars']) for g in rows)
def pretty(day):
    return day.strftime('%B ')+str(day.day)
def display(k):
    return k.replace(' F. ',' ')
headline=f"{company}'s people gave Republican senators and their party {cash(round(int(peak[total]),-3))} in {span} days."
subtitle=f"{period}, {year}. In those weeks senators were trying to put {three} chip control bills into the Senate's defense bill."
note=f'{pretty(filed)}: {wicker.split()[-1]} files an amendment with the {three} chip bills'
timeline=[f'{pretty(early)}: all {three} chip bills filed as amendments.',
          f'{pretty(repeated)}: {number[refiled]} of them filed again, the first {cash(amount(g for g in gifts if g["day"]==str(repeated)))} comes in.',
          f'{pretty(combined)}: {wicker.split()[-1]} files one amendment with all {three}.']
prior=sum(int(r[before]) for r in senators)
own=f'Before · their own committees, {begin:%B %Y} to {pretty(a-timedelta(days=1))}, {year}'
direct=int(next(r[direct_key] for r in rolling if r[first]==str(a)))
joint=int(peak[total])-direct
chair=table('public_record')[-1]
release=dt(chair['day'])
scott_line=f"Scott also chaired the NRSC · The party's Senate campaign fund got {cash(party)} through joint funds."
foot=(f"These are gifts of people who list {company} as their employer, their own money, and legal. "
      f"The {span} days were picked after the gifts had been counted. "
      f"{cash(party)} landed at the party's Senate committee (NRSC), "
      f"{cash(pacs)} at {number[sum('PAC' in k for k in sums)]} other PACs in senators' joint funds. Every dollar is in the table. "
      f"Straight to a senator's campaign or PAC came only {cash(direct)}. "
      "No paper found says who asked for the money or links it to the bills.")
usual_count=list(usual[0])[1].split('_')[3]
definition=f'The usual is the middle one of the {usual_count} twelve-day spans from April to September {year}.'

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
    for track in (labels,boxes,marks,bars,dots,pairs):track.clear()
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
    line1,line2=headline.split(' and ',1)
    text(L,132,line1,158,650,ser=True,limit=R-L)
    text(L,300,'and '+line2,151,650,RUST,ser=True,limit=R-L)
    text(L,391,subtitle,59,510,SEC,limit=R-L,minimum=42)
    rule(start)
    def head(i,x,y,value,space,size):
        text(x,y,f'{i}  {value}',size,735,limit=space)
    head(1,L,525,f'The biggest {span} days since {begin:%B %Y}',R-L,97)
    text(L,598,f'{len(blocks)} consecutive blocks of {span} days each',62,540,SEC)
    text(R,598,f'Joint funds took in {cash(joint)} of it.',62,625,SEC,'r')
    pos=lambda i:X+STEP*i
    top=lambda v:BASE-round(int(v)/550)
    for n in range(0,int(peak[total]),200000):
        y=top(n)
        text(X-45,y+19,'$'+(str(n//1000)+'k' if n else '0'),51,570,SEC,'r')
        if not n:rule(y,X-23,R,SEC,4)
        else:
            rule(y,X-23,320,RULE,3)
            rule(y,{200000:1985,400000:2310,600000:1760}[n],R,RULE,3)
    for i,r in enumerate(blocks):
        x=pos(i)
        y=top(r[total])
        color=BAR if r==peak else GRAY
        bars.append((x,y,color))
        if y<BASE:rect(x-17,y,x+17,BASE-y,color)
        if r==peak:rect(x-17,y,x+17,round(party/550),PARTY)
        rect(x-2,BASE+4,x+2,14,GRAY)
    # Months are centered on the part of the month visible on the axis.
    dates=[dt(blocks[0][first])+timedelta(days=i) for i in range(len(blocks)*span)]
    def midpoint(ds):
        return round(X-STEP/2+STEP*(dates.index(ds[0])+len(ds)/2)/span)
    for yr in sorted(set(t.year for t in dates)):
        yd=[t for t in dates if t.year==yr]
        text(midpoint(yd),2090,str(yr),66,715,INK,'m')
        for mo in sorted(set(t.month for t in yd)):
            md=[t for t in yd if t.month==mo]
            text(midpoint(md),2022,month_abbr[mo],49,560,SEC,'m')
    split=round(X-STEP/2+STEP*dates.index(date(year,1,1))/span)
    rect(split-2,BASE+30,split+2,112,RULE)
    winners=sorted(range(len(blocks)),key=lambda i:-int(blocks[i][total]))[:5]
    xp=pos(winners[0])
    text(360,704,f'{period}, {year}  ·  {peak[donors]} people',78,690,RUST)
    rule(top(peak[total]),1610,xp-15,BAR,4)
    text(350,927,cash(peak[total]),245,645,RUST,ser=True)
    text(360,1030,f'Of that, {cash(party)} went to the party (NRSC)',70,710,RUST)
    rule(1006,boxes[-1][0][2]+28,xp-17,PARTY,5)
    text(360,1136,note,68,660,INK,limit=xp-450)
    rule(1130,boxes[-1][0][2]+24,xp-17,BAR,4)
    text(360,1212,f'All of the {months} months before: {cash(prior)}',66,580,SEC)
    prior_start=begin+timedelta(days=span)
    prior_end=a-timedelta(days=1)
    text(1570,1212,f'·  {prior_start:%b} {prior_start.day}, {prior_start.year} – {prior_end:%b} {prior_end.day}, {year}',48,550,SEC,limit=760)
    text(360,1800,f"The trail for {cash(sums[scott])} ends at {scott}'s joint fund.",48,550,SEC,limit=1340)
    # The same total by receiver, set in the space over the quiet months.
    recipients=sorted([r for r in landed if r['receiver']!='together'],key=lambda r:-int(r['dollars']))
    text(360,1304,f'Where the gifts of {period} landed',61,730)
    for i,r in enumerate(recipients):
        x=360+845*(i//6)
        y=1372+68*(i%6)
        k=r['receiver']
        label=display(k).split(', a PAC')[0]
        if '(NRSC)' in k:label='Party ('+k.split('(')[1]
        if k==scott:label=k+"'s fund"
        text(x,y,label,51,550,SEC,limit=457)
        text(x+(752 if i<6 else 725),y,cash(r['dollars']),52,700,INK,'r')
    for rank,i in enumerate(winners[1:],2):
        r=blocks[i]
        u,v=dt(r[first]),dt(r[last])
        date_label=f'{u:%b} {u.day}–'+(f'{v:%b} ' if v.month!=u.month else '')+str(v.day)
        x,y=pos(i),top(r[total])
        if rank==5:
            text(x-15,y-121,date_label,51,565,SEC,'r')
            text(x-15,y-48,cash(r[total]),64,710,INK,'r')
            d.line([(x,y-153),(x,y-9)],fill=GRAY,width=3)
        else:
            ty=1112-188*(rank-2)
            tx=xp+63
            text(tx,ty,date_label,51,565,SEC,limit=330)
            text(tx,ty+72,cash(r[total]),65,710,limit=323)
            if rank==2:
                d.line([(x,ty+94),(x,y-9)],fill=GRAY,width=3)
            else:
                elbow=2810+73*(rank-3)
                d.line([(boxes[-1][0][2]+14,ty+52),(elbow,ty+52),(elbow,y-31),(x,y-31),(x,y-9)],fill=GRAY,width=3)
    rule(2120,L,R,RULE,4)
    for idx,(x,width,at) in enumerate([(L,806,' filed as'),(982,982,' the first'),(2043,864,' amendment')]):
        a1,a2=timeline[idx].split(at,1)
        text(x,2195,a1,55,680,limit=width)
        text(x,2266,at.strip()+' '+a2.strip(),55,560,SEC,limit=width)
    rule(end)
    col,right=1560,1735
    head(2,L,2394,number[len((scott,wicker))].capitalize()+f' senators had the chip bills in hand',R-L,82)
    campaign_rows=[r for r in gifts if r['first_receiver']==display(wicker).split()[-1].upper()+' FOR SENATE']
    campaign=amount(campaign_rows)
    pac=Decimal(sums[wicker])-campaign
    text(L,2466,own,54,590,SEC,limit=1650)
    rule(2636,L,1728,RULE,3)
    for i,(key,committee) in enumerate([(scott,'Banking'),(wicker,'Armed Services')]):
        y=2552+i*146
        text(L,y,display(key),70,730)
        text(704,y,committee+' chairman',52,570,SEC,limit=630)
        text(1728,y-11,cash(names[key][before])+' before',50,590,SEC,'r')
        text(L,y+67,'All '+three+' bills went to Banking.' if not i else f'Filed the {pretty(filed)} amendment.',50,530,SEC,limit=700)
        text(852,y+67,period,51,640,SEC)
        text(1728,y+67,cash(sums[key]),77,665,RUST,'r',True)
    text(L,2828,f"{wicker.split()[-1]}’s campaign got {cash(campaign)} and the PAC got {cash(pac)}, all on {pretty(dt(campaign_rows[0]['day']))}.",49,545,SEC,limit=1650)
    prior_party=next(int(r[before]) for k,r in names.items() if 'given directly' in k)
    text(L,2895,scott_line+' It had '+cash(prior_party)+' before.',55,565,limit=R-L)
    photo=1800
    for i,r in enumerate(record):
        with Image.open(BUILD/(r['page']+'.png')) as pic:
            width=R-photo
            im2=pic.resize((width,round(pic.height*width/pic.width)),Image.Resampling.LANCZOS)
            y=[2420,2640][i]
            im.paste(im2,(photo,y))
            marks.append((photo,y,R,y+im2.height))
    text(photo,2768,record[0]['paper']+'  ·  '+pretty(filed)+f', {year}',52,580,SEC,limit=R-photo)
    text(photo,2823,'Pages '+' and '.join(r['page'] for r in record),48,540,SEC)
    rule(2930,L,L+col)
    rule(2930,right,R)
    head(3,L,3005,"One day at "+wicker.split()[-1]+"'s campaign",col,74)
    head(4,right,3005,number[round(float(usual[0]['times']))].title()+' times the usual',R-right,74)
    hot=Counter(r['day'] for r in people).most_common(1)[0][0]
    red=[r for r in people if r['day']==hot]
    gray=[r for r in people if r['day']!=hot]
    employers=Counter(r['employer_as_printed'] for r in red)
    own_firm=max(employers)  # one giver's own firm: the card doesn't print its name
    quarter=dt(hot).replace(day=1)
    stop=quarter.replace(month=quarter.month+3)-timedelta(days=1)
    def qx(day):return L+23+round((col-46)*(day-quarter).days/(stop-quarter).days)
    baseline=3270
    stack=Counter()
    for r in people:
        day=r['day']
        x=qx(dt(day))
        h=round(17*(float(r['dollars'])/3500)**0.5)
        y=baseline-stack[day]-h-10
        color=BAR if day==hot else GRAY
        d.ellipse((x-h//2,y,x-h//2+h-1,y+h-1),fill=color)
        marks.append((x-h//2,y,x-h//2+h,y+h))
        stack[day]+=h+4
        dots.append((x,y,h,color))
    rule(baseline,L,L+col,SEC,3)
    for t,align in [(quarter,'l'),(quarter.replace(month=quarter.month+1),'m'),(stop.replace(day=1),'m'),(stop,'r')]:
        text(qx(t),3325,t.strftime('%b ')+str(t.day),48,560,SEC,align)
    for day in sorted(set(r['day'] for r in gray)):
        current=dt(day)
        x=qx(current)
        v=amount([r for r in gray if r['day']==day])
        if current.month==quarter.month:
            y=3143 if v>1000 else 3236
            text(x-29,y,cash(v),48,625,SEC,'r')
        else:
            text(x,3237,cash(v),48,625,SEC,'m' if current<stop else 'r')
    for j,(what,group) in enumerate([(pretty(dt(hot)),red),('Other days',gray)]):
        text(550,3088+76*j,f'{what}  ·  {len(group)} gifts from people',50,670,RUST if not j else SEC,limit=790)
        text(L+col,3088+76*j,cash(amount(group)),73,710,RUST if not j else SEC,'r')
    election=red[0]['election_as_printed'][1:]
    count=sum(r['employer_on_july_23']==company for r in role)
    text(L,3380,f'{len(red)} gifts from {number[len(role)]} people, {number[count]} of them list {company}.',53,650,limit=col)
    text(L,3434,'   ·   '.join(f'{k} {v} gifts' if k==company else f'{"own firm" if k==own_firm else k} {v}' for k,v in sorted(employers.items(),key=lambda pair:(-pair[1],pair[0]))),50,540,SEC,limit=col)
    text(L,3492,f"{wicker.split()[-1]} isn't on the ballot until {election}.",55,650)
    for i,row in enumerate(usual[:2]):
        side,normal,observed,ratio=row.values()
        y=3066+i*174
        text(right,y,side,49,675,limit=R-right,minimum=41)
        for j,(caption,v) in enumerate([('Usual',normal),(period,observed)]):
            by=y+56+j*53
            x=right+315
            w=round(440*int(v)/int(peak[total]))
            color=BAR if j else GRAY
            text(right,by,caption,48,570,SEC,limit=290,minimum=43)
            rect(x,by-35,x+w,32,color)
            if i==0 and j==1:
                k=round(w*party/int(v))
                rect(x+w-k,by-35,x+w,32,PARTY)
            pairs.append((x,by-35,w,color))
            text(R-125,by,cash(v),49,690,INK,'r')
            if j:text(R,by,ratio+'×',49,730,RUST,'r')
    for i,t in enumerate(wrap(definition,46,525,R-right)):
        text(right,3434+54*i,t,46,525,SEC)
    rule(3520)
    for j,line in enumerate([foot[:foot.index(cash(party))].strip(),
                             foot[foot.index(cash(party)):foot.index('Straight')].strip(),
                             foot[foot.index('Straight'):]]):
        text(L,3570+46*j,line,42,530,limit=R-L,minimum=40)
    text(L,3709,f"Sources   Federal Election Commission reports  ·  Congressional Record  ·  Senate records  ·  {chair['paper']}, {release:%b}. {release.day}, {release.year}",40,550,MUT,limit=R-L,minimum=40)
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
