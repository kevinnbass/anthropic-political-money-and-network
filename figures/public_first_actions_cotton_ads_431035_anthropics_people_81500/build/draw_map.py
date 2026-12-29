"""Rebuild the supplied map offline, leaving CARD.png untouched.
Run python3 -IB build/draw_map.py OUTPUT.png. The positions and labels
are in tables/nodes.tsv, links.tsv, copy.tsv, quotes.tsv and days.tsv.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont,ImageOps
from functools import lru_cache
from datetime import date
from collections import Counter, defaultdict
import csv,math,re
from decimal import Decimal
if not __debug__:raise RuntimeError('Checks require Python without optimization')
O=Path(__file__).resolve().parent
W,H=4400,3700
PAPER='#faf9f5';INK='#1e211f'; MUT='#555953'; RULE='#cac9bf'
def table(name):
    with (O.parent/('sources.tsv' if name=='papers' else 'tables/'+name+'.tsv')).open(encoding='utf8') as f:return list(csv.DictReader(f,delimiter='\t'))
def byid(name):return {r['id']:r for r in table(name)}
nodes,links,quotes,days=byid('nodes'),byid('links'),byid('quotes'),table('days')
copy={k:r['text'] for k,r in byid('copy').items()}
colors={'red':('#b83636','#f7e2dd','#c64c48'),'green':('#08694f','#dcece3','#168862'),
        'umber':('#775137','#ede5db','#996e4d'),'gold':('#8c5902','#f8edcf','#c18a18'),
        'violet':('#6b349e','#eee3f4','#834bac'),'gray':('#555954','#efefe9','#888982')}
X=[0,280,1286,2216,3151,4096]
WIDTH=448; SCALE=0.715/1000
def money(x):return f'${int(x):,}'
def reconcile():
    # Only aggregate counts of distinct people are retained.
    # Count original receipts once, then independently sum recipient shares.
    def require(test,what):
        if not test:raise ValueError('Cannot draw: '+what)
    by_date=defaultdict(Counter)
    invoices=table('tv')
    start=min(t['first'] for t in invoices)
    stop=max(t['last'] for t in invoices)
    require((start,stop)==('2026-07-11','2026-07-24'),'invoice dates')
    billed=sum(int(t['gross']) for t in invoices)
    require(len(invoices)==9 and billed==431035,'invoice count or gross')
    staff=[d for d in days if d['link'] in ('personal','joint')]
    direct=[d for d in staff if d['link']=='personal']
    joint=[d for d in staff if d['link']=='joint']
    counts,=table('people')
    a,b,both=[int(counts[k]) for k in ('direct','joint','both')]
    distinct=a+b-both
    require((a,b,both,distinct)==(11,6,1,16),'donor counts')
    require(all(d['route']==('joint' if d in joint else 'direct') for d in staff),'gift route')
    def total(rows):return sum(int(d['dollars']) for d in rows)
    require((len(direct),len(joint),total(direct),total(joint))==(11,7,38500,67500),'gift totals')
    def ref(d):return d['locator'].split()[0]
    gifts={ref(d):d for d in days if d['route']=='joint'}
    require(len(gifts)==sum(d['route']=='joint' for d in days),'duplicate receipt')
    paid=Counter(); destinations=Counter(); staff_split=Counter(); seen=set()
    for s in table('shares'):
        key=s['gift']
        require(key in gifts and s['share_ref'] not in seen,'unknown gift or duplicate allocation')
        seen.add(s['share_ref'])
        d=gifts[key]
        require((s['day'],s['gift_usd'],s['group'])==
                (d['date'],d['dollars'],{'joint':'staff','lj':'lobby','pac2':'ari'}[d['link']]),key)
        amount=int(s['gross_share_usd'])
        require(amount>0 and s['shares_to'] in ('campaign','leadership','America One','NRSC'),'allocation')
        if s['group']=='staff' and start<=s['day']<=stop:
            by_date[s['day']][s['shares_to']]+=amount
        paid[key]+=amount
        destinations[s['shares_to']]+=amount
        if s['group']=='staff':staff_split[s['shares_to']]+=amount
    require(paid=={k:int(d['dollars']) for k,d in gifts.items()},'shares by gift')
    for i,k in enumerate(('campaign','leadership','America One','NRSC')):
        require(destinations[k]==int(links['s'+str(i)]['dollars']),'pipe to '+k)
    window=[d for d in staff if start<=d['date']<=stop]
    expected=[('2026-07-'+str(n),amt) for n,amt in [(17,13500),(18,13500),(22,13500),(24,9500)]]
    require(sorted((d['date'],int(d['dollars'])) for d in window)==expected and
            all(d in joint and links[d['link']]['color']=='red' for d in window) and
            total(window)==sum(paid[ref(d)] for d in window)==50000,'four July gifts')
    require(staff_split=={'campaign':21000,'leadership':22000,'America One':16000,'NRSC':8500},'staff allocation')
    campaign=total(direct)+staff_split['campaign']
    outside=staff_split['America One']+staff_split['NRSC']
    cotton=campaign+staff_split['leadership']
    require(campaign==59500 and cotton==81500 and outside==24500 and
            cotton+outside==total(staff)==106000,'staff balance')
    require(set(by_date)=={d['date'] for d in window},'ad-period allocation dates')
    kept={}
    for day,amount in expected:
        split=by_date[day]
        should={'America One':5000,'NRSC':8500} if day=='2026-07-18' else {
            'campaign':3500,'leadership':5000,'America One':amount-8500}
        require(split==should,'ad-period destinations on '+day)
        kept[day]=split['campaign']+split['leadership']
    during=sum(kept.values())
    require(during==25500 and total(window)-during==outside,'ad-period balance')
    reports=table('campaign')
    receipts=sum(Decimal(r['receipts']) for r in reports)
    require(receipts==Decimal('7495513.60'),'campaign receipts')
    share=Decimal(total(direct))/receipts
    # Keep the source-indexed TSVs readable. Populate numeric slots from the
    # ledger and reject any stale display value before drawing either file.
    def populate(row,key,*values):
        slots=iter(map(str,values))
        updated=re.sub(r'[$]?[0-9]+(?:,[0-9]{3})*(?:[.][0-9]+)?%?',lambda m:next(slots),row[key])
        require(updated==row[key] and next(slots,None) is None,key+' in '+row.get('id','copy'))
        row[key]=updated
    populate(copy,'title',money(billed),money(cotton))
    populate(copy,'deck',distinct,money(total(staff)),money(outside))
    populate(copy,'during',money(total(window)),money(during))
    require(len(window)==4 and copy['during']==f"Four gifts: {money(total(window))}, and {money(during)} of it for Cotton",'gift label')
    require(copy['title']==f"Public First Action's Cotton ads: {money(billed)}. Anthropic's people: {money(cotton)}.",'title')
    require(copy['deck']==f"{distinct} people who list Anthropic gave Cotton's committees {money(total(staff))} of their own money, and {money(outside)} of that went on to two other funds. No paper connects their gifts and the ads.",'deck')
    require(copy['foot1'].endswith(' Other companies lobbied on the bill, too.'),'foot')
    populate(nodes['camp'],'number',money(campaign))
    populate(nodes['lead'],'number',money(staff_split['leadership']))
    populate(nodes['others'],'number',money(outside))
    populate(nodes['fund'],'number',money(total(gifts.values())))
    populate(links['s0'],'label',money(staff_split['campaign']))
    lobby=[d for d in days if d['link'] in ('ld','lj')]
    require(len(lobby)==5 and total(lobby)==11500,'lobbyist receipts')
    populate(nodes['lobby'],'number',money(total(lobby)))
    for j,expected_amount in enumerate((2500,5000,1500)):
        pac=[d for d in days if d['link']=='pac'+str(j)]
        require(len(pac)==1 and total(pac)==expected_amount,'PAC receipt')
    require(len(days)==len(staff)+len(lobby)+3+sum(r['route']=='event' for r in days),'extra receipt')
    populate(nodes['direct'],'name',a)
    require(len({d['dollars'] for d in direct})==1,'direct gift amounts')
    populate(nodes['direct'],'number',money(direct[0]['dollars']))
    populate(nodes['six'],'name',b)
    populate(nodes['six'],'number',len(joint))
    populate(nodes['pfa'],'number',len(invoices))
    populate(nodes['station'],'number',sum(int(t['spots']) for t in invoices))
    first=date.fromisoformat(start);last=date.fromisoformat(stop)
    event,=[d for d in days if d['route']=='event' and d['date']==start]
    require(event['label']==f'TV ads run, {first:%B} {first.day}-{last.day}','ad label')
    begin=date.fromisoformat(min(r['start'] for r in reports))
    end=date.fromisoformat(max(r['end'] for r in reports))
    populate(copy,'foot2',f"${receipts:,.2f}",begin.day,begin.year,end.day,end.year,
             len(direct),f'{share:.2%}',a,date.fromisoformat(max(d['date'] for d in direct)).year)
    print('People',distinct,'Direct',total(direct),'Joint',total(joint),'Total',total(staff),'Campaign',campaign,'Outside',outside)
    print('During ads',sorted((d['date'],paid[ref(d)]) for d in window),total(window))
    print('Campaign plus leadership PAC',cotton,'During ads',kept,'Total',during)
    return start,stop

def validate():
    interval=reconcile()
    papers=byid('papers')
    assert 14<=len(nodes)<=18 and len(quotes)<=2 and H<=W
    # The approved two-sentence deck is 31 words.
    assert len(copy['deck'].split())==31 and len(copy['title'].split())<=12
    import hashlib
    assert hashlib.sha256((O/'portrait.jpg').read_bytes()).hexdigest()==papers['IMG']['sha256']
    for name in ['nodes','links','quotes','days','copy','tv','campaign']:
        for r in table(name):
            assert r['day'] and r['locator']
            assert r['ids'] or (name=='copy' and r['id']=='credit')
            assert all(k in papers for k in r['ids'].split())
    for r in nodes.values():
        assert len(r['caption'].split())<=9
        x,y,w,h=box(r)
        assert 575<y-h/2<y+h/2<2860
    for i in range(1,6):
        stack=sorted((box(r) for r in nodes.values() if int(r['column'])==i),key=lambda b:b[1])
        for a,b in zip(stack,stack[1:]): assert a[1]+a[3]/2+30<b[1]-b[3]/2
        if i<5:assert X[i+1]-X[i]-((510+WIDTH)//2 if i in (2,3) else WIDTH)>WIDTH
    assert len([d for d in days if d['route']=='event']) in (3,4)
    for key,r in links.items():
        if r['kind']=='gift':
            assert int(r['dollars'])==sum(int(d['dollars']) for d in days if d['link']==key),key
        if r['kind']=='invoice':assert int(r['dollars'])==sum(int(t['gross']) for t in table('tv'))
    assert sum(int(r['dollars']) for r in links.values() if r['kind'] in ['up','split'])==sum(int(d['dollars']) for d in days if d['route']=='joint')
    assert sum(int(t['spots']) for t in table('tv'))==int(nodes['station']['number'].split()[0])
    print(len(nodes),'nodes,',len([d for d in days if d['dollars']]),'gifts. All source fields complete.')
    return interval
@lru_cache(None)
def font(size,w=500,family='inter'):
    f=ImageFont.truetype(str(O/'fonts'/(family+'.woff2')),size)
    f.set_variation_by_axes([w if b'eight' in a['name'] else min(max(size,a['minimum']),a['maximum']) for a in f.get_variation_axes()])
    return f
def serif(sz,wt=650):return font(sz,wt,'newsreader')
def fit(t,maxwd,sz,w=550,ser=False):
    lines=t.split('|')
    while True:
        f=(serif if ser else font)(sz,w)
        if max(f.getlength(line) for line in lines)<=maxwd:return f
        sz-=1
def wrap(t,f,maxwd):
    out=[]
    for line in t.split('|'):
        cur=''
        for s in line.split():
            cand=(cur+' '+s).strip()
            if cur and f.getlength(cand)>maxwd:out.append(cur);cur=s
            else:cur=cand
        out.append(cur)
    return out
def text(x,y,t,f,fill=INK,anchor='m',halo=0):
    # Vertical alignment is optical: the centre of capitals is the baseline reference.
    b=f.getbbox('H',anchor='ls')
    D.text((round(x),round(y-(b[1]+b[3])/2)),t,font=f,fill=fill,anchor=anchor+'s',stroke_width=halo,stroke_fill=PAPER)
def lines(x,y,ls,f,fill=INK,lead=None,anchor='m'):
    if lead is None:lead=round(f.size*1.15)
    for i,t in enumerate(ls):text(x,y+(i-(len(ls)-1)/2)*lead,t,f,fill,anchor)
def box(r):
    x=X[int(r['column'])];y=int(r['y']);wd=WIDTH if r['id']!='senator' else 510;h=int(r['height'])
    return x,y,wd,h
def card(r):
    dark,bg,bar=colors[r['color']]
    x,y,w,h=box(r);l=x-w//2;top=y-h//2
    if r['id']=='senator':
        D.rounded_rectangle((l,top,l+w,top+h),25,fill='#fffefa',outline=bar,width=8)
        photo=Image.open(O/'portrait.jpg').convert('RGB')
        photo=ImageOps.fit(photo,(w-16,609),method=Image.Resampling.LANCZOS)
        mask=Image.new('L',photo.size);md=ImageDraw.Draw(mask)
        md.rounded_rectangle((0,0,w-17,640),17,fill=255)
        im.paste(photo,(l+8,top+8),mask)
        text(x,top+687,r['name'],fit(r['name'],w-38,98,750,True),dark)
        text(x,top+778,r['number'],font(52,730),INK)
        text(x,top+851,r['caption'],fit(r['caption'],w-42,48,590),dark)
        return
    D.rounded_rectangle((l,top,l+w,top+h),16,fill=bg)
    D.rounded_rectangle((l,top,l+15,top+h),7,fill=bar)
    xx=x+7;mw=w-50
    name=r['name'];num=r['number'];caption=r['caption']
    fs=fit(name,mw,54,760);fn=fit(num,mw,69,650,True)
    names=name.split('|')
    cs=43
    while True:
        fc=font(cs,520);captionlines=wrap(caption,fc,mw)
        lh=int(fs.size*1.085); lc=int(cs*1.11)
        ht=lh*len(names)+19+fn.size+8+lc*len(captionlines)
        if ht<=h-26 or cs<=34:break
        cs-=1
    offset=y-ht/2
    lines(xx,offset+lh*len(names)/2,names,fs,INK,lh)
    offset+=lh*len(names)+19
    text(xx,offset+fn.size/2,num,fn,dark)
    offset+=fn.size+8
    lines(xx,offset+lc*len(captionlines)/2,captionlines,fc,'#363a35',lc)
    assert ht<=h-16 and min(fs.size,fn.size)>=41, (r['id'],h-ht)
    assert all(fc.getlength(z)<mw+1 for z in captionlines),r['id']
def cubic(a,b,c,d,t):
    return tuple((1-t)**3*a[i]+3*t*(1-t)**2*b[i]+3*t*t*(1-t)*c[i]+t**3*d[i] for i in range(2))
def curve(a,b,c,d):
    return [cubic(a,b,c,d,j/180) for j in range(181)]
def paint_links():
    labels=[]
    for k,r in links.items():
        x1,y1,w1,h1=box(nodes[r['start']]);x2,y2,w2,h2=box(nodes[r['end']])
        ink,_,stroke=colors[r['color']];kind=r['kind']
        if r['dollars']:
            amount=int(r['dollars']);wd=amount*SCALE
            if kind=='invoice':stroke='#147457'
            elif wd<5:stroke=ink
        else:
            amount=0;wd=8 if kind=='person' else 5
            if kind=='relation':stroke='#97968d'
        if kind=='up':
            p=(x1,y1-h1//2);q=(x2,y2+h2//2)
            route=[p,q]
        else:
            p=(x1+w1//2-1,y1+int(r['a']));q=(x2-w2//2+1,y2+int(r['b']))
            mid=(p[0]+q[0])*.5
            route=curve(p,(mid-32,p[1]),(mid+32,q[1]),q)
        mx,my=map(round,((p[0]+q[0])*.5,(p[1]+q[1])*.5))
        if kind=='invoice':
            D.rectangle((p[0],p[1]-wd/2,q[0],p[1]+wd/2),fill=stroke)
        else:
            # Rasterize each pipe at 4x in its own crop so small gifts keep their proportional widths.
            scale=4
            margin=int(wd)+4
            xlo=min(p[0],q[0])-margin; ylo=min(p[1],q[1])-margin
            cw=abs(p[0]-q[0])+2*margin; ch=abs(p[1]-q[1])+2*margin
            m=Image.new('L',(cw*scale,ch*scale),0)
            pts=[((u-xlo)*scale,(v-ylo)*scale) for u,v in route]
            # Fill the two offset curves as one polygon. Butt joints between
            # short strokes would leave hairline gaps on the wide bands.
            a=[];b=[]
            for i,(px,py) in enumerate(pts):
                x0,y0=pts[max(0,i-1)]; x3,y3=pts[min(i+1,len(pts)-1)]
                factor=wd*scale/(2*math.hypot(x3-x0,y3-y0))
                vx,vy=(y3-y0)*factor,(x0-x3)*factor
                a.append((round(px+vx),round(py+vy)))
                b.append((round(px-vx),round(py-vy)))
            ImageDraw.Draw(m).polygon(a+b[::-1],255)
            im.paste(stroke,(xlo,ylo,xlo+cw,ylo+ch),m.resize((cw,ch),Image.Resampling.LANCZOS))
        if kind=='up':
            D.polygon([(q[0]-27,q[1]+36),(q[0]+27,q[1]+36),q],fill=stroke)
        labels.append((k,kind,mx,my,amount,ink,r['label']))
    for k,kind,x,y,amount,ink,label in labels:
        if kind=='invoice':
            text(x,y-47,label,font(46,600),'#ffffff')
            text(x,y+43,money(amount),serif(90,700),'#ffffff')
        elif kind=='up':
            D.rectangle((x-225,y-115,x+225,y+120),fill=PAPER)
            text(x,y-62,money(amount),serif(71,700),ink)
            lines(x,y+40,wrap('Includes '+label,font(39,540),442),font(39,540),MUT,45)
        elif amount:
            f=serif(70,710)
            # Pad the label without erasing neighbouring, thinner routes.
            half=math.ceil(f.getlength(money(amount))/2)
            D.rounded_rectangle((x-half-7,y-38,x+half+7,y+43),radius=27,fill=PAPER)
            text(x,y,money(amount),f,ink)
            if label:
                if k=='s1':text(x-63,y-154,label,font(42,650),MUT,halo=8)
                else:text(x,y-81,label,font(42,650),MUT,halo=8)
        elif kind=='person':
            gap=X[3]-255-(X[2]+WIDTH//2)
            f=fit(label,gap-56,45,690)
            assert max(x+f.getbbox(s,anchor='ms')[2] for s in label.split('|'))<=X[3]-255-24
            lines(x,y+134,label.split('|'),f,ink,55)
        else:
            text(x,y,label,font(42,620),ink,halo=11)
def heading():
    text(80,65,copy['kicker'],font(40,730),MUT,'l')
    text(W-80,65,copy['credit'],font(39,670),MUT,'r')
    t=copy['title']; f=fit(t,W-167,200,690,True)
    text(74,204,t,f,INK,'l')
    rows=copy['deck'].replace('money, and ', 'money,|and ').split('|')
    f=fit('|'.join(rows),W-180,72,525)
    assert len(rows)==2 and ' '.join(rows)==copy['deck']
    lines(81,371,rows,f,INK,80,'l')
    D.line((80,475,W-80,475),fill=RULE,width=4)
    for i,s in enumerate(copy['heads'].split('|'),1):
        text(X[i],538,s,fit(s,515,41,725),MUT)
def callouts():
    r=quotes['ad'];ink=colors[r['color']][0]
    x=3624
    text(x,1013,r['credit'],font(45,700),ink)
    q='“'+r['words']+'”';f=fit(q,1405,83,670,True)
    lines(x,1144,q.split('|'),f,ink,89)
    text(x,1322,copy['warning'],fit(copy['warning'],1400,49,600),MUT)
    r=quotes['law'];ink=colors[r['color']][0]
    x=3115
    text(x,1910,r['credit'],font(41,700),ink)
    q='“'+r['words']+'”';f=fit(q,808,74,640,True)
    lines(x,2103,q.split('|'),f,ink,84)
    f=font(47,515)
    context=wrap(copy['context'].replace('Feb. 12, 2026','Feb._12,_2026'),f,1390)
    context=[s.replace('_',' ') for s in context]
    lines(2932,2620,context,f,INK,61,'l')
def time_strip(start,stop):
    D.line((80,2884,W-80,2884),RULE,width=4)
    text(86,2960,'GIFT DATES',font(41,760),MUT,'l')
    text(86,3050,'Dot size by',font(41,540),MUT,'l')
    text(86,3100,'daily total',font(41,540),MUT,'l')
    x0=420;end=4270
    def dx(d):return x0+(date.fromisoformat(d)-date(2025,1,1)).days*(end-x0)/730
    half=(end-x0)/730/2
    lo=dx(start)-half;hi=dx(stop)+half
    D.rectangle((lo,2897,hi,3197),fill='#c8ead6')
    for y in [2025,2026]:
        xx=dx(f'{y}-01-01')
        text(xx,2970,str(y),serif(66,700),INK,'l')
        for m in (1,4,7,10):
            px=dx(f'{y}-{m:02d}-01')
            D.line((px,3150,px,3198),fill=MUT,width=4)
            if m!=1:text(px,3238,{4:'Apr',7:'Jul',10:'Oct'}[m],font(36,570),MUT)
    D.line((x0,3175,end,3175),fill='#94978e',width=5)
    clusters=Counter()
    for d in days:
        if d['route']!='event':clusters[(d['date'],links[d['link']]['color'])]+=int(d['dollars'])
    dots=[]
    for (day,c),amt in sorted(clusters.items()):
        x=dx(day);r=math.sqrt(amt/3500)*15.5;y=3158-r
        while any((x-qx)**2+(y-qy)**2 < (r+qr+6)**2 for qx,qy,qr in dots):y-=4
        assert y-r>2892
        dots.append((x,y,r))
        D.ellipse((x-r,y-r,x+r,y+r),fill=colors[c][2])
    cut=copy['during'].index(', and ')+1; f=font(50,740)
    for k,part in enumerate((copy['during'][:cut],copy['during'][cut+1:])): text(hi+52,2955+k*66,part,f,colors['red'][0],'l')
    events=[d for d in days if d['route']=='event']
    last=0
    for j,d in enumerate(events):
        pos=dx(d['date']);dt=date.fromisoformat(d['date'])
        if d['date']==start:
            mid=(lo+hi)/2
            D.line((mid,3176,mid,3280),fill=colors['green'][2],width=5)
            f=font(47,740)
            x=mid+128
            assert last+50<x-f.getlength(d['label'])
            text(x,3315,d['label'],f,colors['green'][0],'r')
            last=x
            continue
        D.line((pos,3176,pos,3282),fill=INK,width=4)
        D.ellipse((pos-11,3164,pos+11,3186),fill=INK)
        anchor='m' if j==0 else 'r'
        x=pos+(0 if j==0 else 60)
        text(x,3315,dt.strftime('%b %-d, %Y'),font(44,760),INK,anchor)
        f=font(42,550); width=f.getlength(d['label'])
        left=x-width*{'m':.5,'l':0,'r':1}[anchor]
        assert last+50<left and left+width<W-60, (d['label'],left-last)
        last=left+width
        text(x,3380,d['label'],f,MUT,anchor)
    D.line((80,3450,W-80,3450),RULE,width=4)
    for i in [1,2]:
        s=copy['foot'+str(i)]
        text(80,3525+(i-1)*82,s,fit(s,4230,49,520),INK,'l')
def draw():
    global im,D
    interval=validate()
    im=Image.new('RGB',(W,H),PAPER);D=ImageDraw.Draw(im)
    heading()
    paint_links()
    for r in nodes.values():card(r)
    callouts()
    time_strip(*interval)
    return im

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',nargs='?',type=Path)
    opt=parser.parse_args()
    result=draw()
    if opt.output:
        with opt.output.open('xb') as f:
            result.save(f,format='PNG',compress_level=7)
    else:
        with Image.open(O.parent/'CARD.png') as card:
            assert result.size==card.size and result.mode==card.mode and result.tobytes()==card.tobytes()
        print('All pixels match CARD.png')
