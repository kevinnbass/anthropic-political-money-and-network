"""Time runs linearly. Circle centers retain the gift date when stacked."""
import sys, math
from datetime import date,timedelta
from decimal import Decimal as D
from collections import Counter
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,BUILD,table,need
W,H,L,R=3000,3680,86,2914
paper,ink,sec,muted,rule='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0'
rust,clay,green,yellow='#9a3e20','#c8603f','#2f6b4a','#ffeb89'
fonts=('inter.woff2','newsreader.woff2')
@lru_cache(None)
def font(n,w,serif):
    f=ImageFont.truetype(BUILD/'fonts'/fonts[serif],n)
    f.set_variation_by_axes([w,48] if serif else [24,w])
    return f

def cash(x):
    return f'${x:,.0f}' if x==int(x) else f'${x:,.2f}'
def total(rows):
    return sum(D(x['dollars']) for x in rows)
def fmt(d,pattern):
    return date.fromisoformat(d).strftime(pattern)
def draw():
    im=Image.new('RGB',(W,H),paper)
    g=ImageDraw.Draw(im)
    boxes=[]
    def text(x,y,s,n,w=550,c=ink,serif=False,align='l',limit=None):
        s=str(s)
        while True:
            f=font(n,w,serif)
            box=g.textbbox((x,y),s,font=f,anchor=align+'m')
            if not limit or box[2]-box[0]<=limit:break
            n-=1
        need(n>=40 and min(box[:2])>=0 and box[2]<=W and box[3]<=H,'text bounds '+s)
        for left,up,right,down in boxes:
            need(box[2]<=left or box[0]>=right or box[3]<=up or box[1]>=down,'overlap '+s)
        boxes.append(box)
        g.text((x,y),s,font=f,anchor=align+'m',fill=c)
        return box
    def line(y,x=L,end=R,c=rule,width=3):
        g.line((x,y,end,y),fill=c,width=width)
    def heading(n,y,s):
        text(L,y,n,72,730,sec)
        return text(L+89,y,s,72,730)
    v={r['field']:r['value'] for r in table('senate_and_dates')}
    gifts=table('all_companies_by_day')
    anth=table('gifts_of_people_at_anthropic')
    other=table('other_companies')
    prior=table('where_their_money_went_before_the_bill')
    landing=table('what_reached_the_campaign_and_the_pac')
    ads=table('the_ads_for_ricketts')
    pac=table('the_super_pacs_money')
    own,=table('anthropics_own_pac')
    name,bill=v['senator'],v['bill']
    last=name.split()[-1]
    a,o,b,m,f,*zeros=[r['people_listing'] for r in other]
    start,end,cut=map(date.fromisoformat,(v['start'],v['end'],v['introduction']))
    sums={r['people_listing']:list(map(D,list(r.values())[2:])) for r in other}
    money=cash(total(anth))
    text(L,108,f"{o}'s people stopped giving to {last}.",158,650,ink,True,limit=R-L)
    text(L,269,f"{a}'s people gave {money}.",162,650,rust,True,limit=R-L)
    sub="Gifts of people who list these companies as their employer, to the senator's campaign, PAC and joint funds, "
    sub+=start.strftime('%B %Y')+' to '+end.strftime('%B %-d, %Y')+'.'
    text(L,374,sub,49,490,sec,limit=R-L)
    line(420,c=ink)
    heading(1,495,f"First the ads. Then the bill. Then {a}'s people.")
    unit=99/math.sqrt(100000)
    def radius(x):
        return unit*math.sqrt(float(x))
    def disk(x,y,r,color,ring=0):
        k=4;n=round(2*r*k)+2*k
        mask=Image.new('L',(n,n),0);q=ImageDraw.Draw(mask)
        q.ellipse((k,k,n-k-1,n-k-1),fill=255)
        if ring:q.ellipse((k+ring*k,k+ring*k,n-k-1-ring*k,n-k-1-ring*k),fill=0)
        mask=mask.resize((round(n/k),round(n/k)),Image.Resampling.LANCZOS)
        im.paste(color,(round(x-mask.width/2),round(y-mask.height/2)),mask)
    x=L+16
    disk(x,578,16,rust)
    x=text(x+34,578,'One dot is one gift or share. Bigger is more dollars:',50,640)[2]+50
    for n in (1000,7000,100000):
        r=radius(n)
        if n<100000:
            disk(x+r,578,r,sec); x=text(x+2*r+14,578,cash(n),46,560,sec)[2]+44
    text(R,578,f'Rust: people at {a}. Gray: others.',48,560,sec,align='r')
    need(boxes[-1][0]-x>60,'legend too tight')
    def xday(d):
        return round(L+(R-L)*(d-start).days/(end-start).days)
    cutx=xday(cut)
    # The ads
    adday,=set(r['day'] for r in ads)
    spent=total(ads)
    ax=xday(date.fromisoformat(adday)); r=radius(spent)
    disk(ax,820,r,ink,7)
    text(ax,798,'TV ads',58,680,align='m')
    text(ax,862,fmt(adday,'%b. %-d'),50,560,sec,align='m')
    left=text(L,706,cash(spent)+f' of TV ads for {last}',98,640,ink,True)
    pfa=total(r for r in pac if r['from']=='Public First Action'); every=total(pac)
    million=lambda n:'$'+str((n/D(1000000)).quantize(D('0.1')))
    text(L,788,f"{fmt(adday,'%B %-d, %Y')}, two months before the bill, from Defending Our Values, a super PAC.",50,620,limit=ax-r-40-L)
    text(L,850,f'{million(pfa)} million of its {million(every)} million came from Public First Action.',50,620)
    text(L,910,'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.',44,500,sec,limit=ax-r-30-L)
    text(L,962,"It says that its money can't be used to influence elections. No filing says whose money paid for the ads.",44,500,sec,limit=ax-r-30-L)
    line(1006)
    text(cutx-30,1062,cut.strftime('%B %-d, %Y')+f': {last} introduces the {bill}',62,720,align='r')
    bottoms={a:1640,o:1846,b:2116,m:2246,f:2376}
    g.line((cutx,1024,cutx,bottoms[f]),fill=ink,width=5)
    done=0
    def band(company,bottom,color,top):
        marks=[]
        for record in [r for r in gifts if r['company']==company]:
            x=xday(date.fromisoformat(record['day'])); r=radius(record['dollars'])
            y=bottom-r-5
            for xx,yy,rr in sorted(marks,key=lambda t:-t[1]):
                if math.hypot(x-xx,y-yy)<rr+r+3:
                    y=min(y,yy-math.sqrt((rr+r+3)**2-(x-xx)**2))
            need(y-r>top and (x>cutx)==(x-r>cutx) and (x<cutx)==(x+r<cutx),company+' dot '+str(y-r))
            marks.append((x,y,r)); disk(x,y,r,color)
        line(bottom,c=muted)
        return marks
    marks=band(a,bottoms[a],rust,1026); done+=len(marks)
    text(L,1200,'People at '+a,64,720,rust)
    text(L,1330,cash(sums[a][0])+' before the bill',118,650,ink,True)
    text(cutx-40,1470,money+' after it',118,650,rust,True,align='r')
    text(cutx-40,1570,f"{other[0]['people']} people, the first two on "+fmt(anth[0]['day'],'%B %-d'),50,560,sec,align='r')
    peak=max(anth,key=lambda r:D(r['dollars']))
    px,py,pr=max(marks,key=lambda q:q[2])
    text(px,py-24,fmt(peak['day'],'%b. %-d'),44,620,paper,align='m')
    text(px,py+28,f"${D(peak['dollars'])/1000:.0f}K",56,700,paper,align='m')
    for co in (o,b,m,f):
        prev=[bottoms[k] for k in bottoms if bottoms[k]<bottoms[co]][-1]
        done+=len(band(co,bottoms[co],sec,prev))
        y=prev+48
        w=text(L,y,('People at ' if co==o else '')+co,56,700)[2]
        w=text(w+34,y,cash(sums[co][0])+' before the bill',56,560,sec)[2]
        if co==f:text(w+60,y,'('+', '.join(zeros)+f': {cash(sum(sum(sums[n]) for n in zeros))})',48,520,sec)
        text(R,y,cash(sums[co][1])+(' after it' if co==o else ''),56,700,align='r')
    need(done==len(gifts),'missing gift')
    y=bottoms[f]
    for year in range(start.year,end.year+1):
        for month in (1,4,7,10):
            x=xday(date(year,month,1)); g.line((x,y,x,y+(28 if month==1 else 14)),fill=sec,width=4)
        text(xday(date(year,1,1))+(14),y+52,year,54,680)
    line(y+92,c=ink)
    y0=y+92
    first=min(r['first_day'] for r in prior)
    floor=int(total(prior)//100000)/10
    heading(2,y0+62,f"Before the bill {a}'s people gave ${floor} million to {len(prior)} others")
    rep=[r for r in prior if r['party_in_the_fec_file']=='REP']
    text(R,y0+62,f'{len(rep)} Republicans:',46,560,sec,align='r')
    labels=[]
    for r in rep:
        raw=r['committee']
        if raw=='NRSC':short='Senate party (NRSC)'
        elif raw.startswith('BRINGING'): short=''.join(w[0] for w in raw.split()[:-1])+' PAC'
        elif raw.startswith('TEXANS'):short=raw.split()[-2].title()
        elif len(raw.split(' FOR ')[0].split())==1 and raw.split()[0] in ('GUY','TRICIA'):short=raw.split(',')[0].title().replace(' For ',' for ')
        else:short=raw.split(' FOR ')[0].split()[-1].title()
        short={'Lee':'Laurel Lee','Kennedy':'Mike Kennedy'}.get(short,short)
        labels.append((short,D(r['dollars'])))
    labels.append(('And '+name,sums[a][0]))
    for i,(short,num) in enumerate(labels):
        col,row=divmod(i,6)
        x=L+col*722; y=y0+142+row*55
        line(y-28,x,x+662)
        text(x,y,short,47,740 if not num else 570,limit=440)
        text(x+662,y,cash(num),47,690,ink,align='r')
    y1=y0+142+6*55-16
    line(y1,c=ink)
    heading(3,y1+62,'Where the '+money+' went')
    dest=Counter()
    for r in anth:dest[r['fund'].split('share out of ')[-1]]+=D(r['dollars'])
    receipts=Counter()
    for r in landing:receipts[r['receiver']]+=D(r['dollars'])
    direct={g['fund'] for g in anth}
    for k,(fund,val) in enumerate(sorted(dest.items(),key=lambda kv:-kv[1])):
        y=y1+140+56*k
        text(374,y,cash(val),52,730,rust,align='r')
        more={'Ricketts Victory':', shared with the party'}.get(fund,'')
        text(410,y,('shares out of '+fund if fund not in direct else fund)+more,48,580)
    text(1650,y1+62,cash(total(landing))+' of it reached the senator\'s own accounts',60,700,limit=R-1650)
    for k,(fund,val) in enumerate(receipts.items()):
        text(1650,y1+140+k*56,fund,48,580)
        text(R,y1+140+k*56,cash(val),52,730,rust,align='r')
    text(1650,y1+140+2*56,a+"'s own PAC, not in the sum",48,540,sec)
    text(R,y1+140+2*56,cash(D(own['dollars'])),52,680,sec,align='r')
    y2=y1+140+4*56-14
    line(y2,c=ink)
    heading(4,y2+62,'Both companies are for the bill')
    p,q=v['quote'].split(' as part')
    lead='\u201c'+p.split('MATCH')[0]
    n=60; one='\u201c'+p+'\u2026\u201d'
    text(L,y2+140,a+"'s CEO, "+fmt(v['essay'],'%b. %-d, %Y'),46,640,rust)
    x=790
    other_quote='\u201cWe\u2019ve also told Congress we support the Chip Security Act, the AI OVERWATCH Act, and the MATCH Act.\u201d'
    while max(g.textlength(s,font=font(n,540,True)) for s in (one,other_quote))>R-x:n-=1
    face=font(n,540,True); lo=x+g.textlength(lead,font=face)
    g.rectangle((lo-4,y2+110,lo+g.textlength('MATCH',font=face)+4,y2+168),fill=yellow)
    text(x,y2+140,one,n,540,ink,True)
    text(L,y2+212,o+', Nov. 2026',46,640,sec)
    lead2=other_quote.split('MATCH')[0]; lo=x+g.textlength(lead2,font=face)
    g.rectangle((lo-4,y2+182,lo+g.textlength('MATCH',font=face)+4,y2+240),fill=yellow)
    text(x,y2+212,other_quote,n,540,ink,True)
    y3=y2+262
    line(y3,c=ink)
    text(L,y3+38,'Personal gifts, legal. No paper ties a gift to the bill. '+a+"'s people gave far more in all after April 2026.",46,640,limit=R-L)
    text(L,y3+90,last+' led another chip control bill, the '+v['earlier']+', in '+fmt(v['earlier_day'],'%B %Y')+'.',44,520,sec)
    text(R,y3+90,'Sources   FEC  \u00b7  U.S. Senate  \u00b7  the companies',42,540,sec,align='r')
    return im

def pictures():
    card=draw()
    yield 'CARD.png',card
    for width in (390,1000):
        yield f'preview{width}.png',card.resize((width,round(H*width/W)),Image.Resampling.LANCZOS)
if __name__=='__main__':
    if '--write' in sys.argv:
        for filename,img in pictures():
            img.save(ROOT/filename)
