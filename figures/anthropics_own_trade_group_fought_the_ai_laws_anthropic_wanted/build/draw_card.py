"""Draw or compare the card offline. Use --write to save the PNGs."""
from pathlib import Path
from functools import lru_cache
from datetime import date

import sys, csv
from PIL import Image,ImageDraw,ImageFont,ImageChops
O=Path(__file__).resolve().parents[1]
T=O/'tables'
PAPER,INK,SEC,MUT,HAIR='#faf9f5','#141413','#4a4843','#69655d','#d8d2c5'
GREEN,RUST,MARK='#2f6b4a','#9a3e20','#ffdf76'
W,H,M=3000,3700,110
R=W-M
X=1550
CW=R-X
def table(name):
    with (T/(name+'.tsv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))
I,=table('identity')
A,B,C,D=table('the_four_bills')
bills=[A,B,C,D]
other=table('left_out')[-1]
rec=table('records')
entries=table('entries')
ant,net=I['company'],I['group']
h1,h2=I['title'].replace("'","’").split(' fought ')
HEAD=(h1,'fought '+h2)
def short(day):
    return day.replace('September','Sept.').replace('August','Aug.').replace('December','Dec.')
def datestr(iso):
    return short(date.fromisoformat(iso).strftime('%B %-d, %Y'))
def selected(r):
    return [e for e in entries if e['bill']==r['bill']]
def stance(r,org):
    return next(e['position'] for e in selected(r) if e['organization'].lower().startswith(org.lower()))
timeline=table('timeline')
laws=sum(e['event']=='signed' for e in timeline)
states=len(set(r['state'] for r in bills))
members=[r['name'] for r in table('members')]
orgs=[net]+[m for m in members if any(r['organization'].startswith(m) for r in selected(B))]
def side(r,who):
    return next((e['position'] for e in selected(r) if e['organization'].startswith(who)),'—')
NUM=('zero','one','two','three','four','five')
FOOT=f'{A["bill"]} positions may predate amendments. Both were neutral on {B["state"]}’s later draft.'
LIMIT='The records don’t show continuous membership or which members sought these positions.'
AGREEMENT=f'Both backed {B["state"]}’s {other["bill"]}.'
SOURCES=f'{A["state"]} legislative analyses  ·  {B["state"]} {I["clerk"]}  ·  {I["legislature"]}  ·  State bill histories  ·  {net}'
crops=table('crops')
slips=table('slips')
panels=tuple(str(i) for i,_ in enumerate((bills,timeline),1))
@lru_cache(None)
def font(size,weight=550,serif=False):
    assert size>=40
    f=ImageFont.truetype(str(O/'build'/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')),size)
    f.set_variation_by_axes([weight if b'eight' in a['name'] else min(size,a['maximum']) for a in f.get_variation_axes()])
    return f
def length(s,f):
    return f.getlength(s)
def fit(t,maxw,size,w=550,serif=False):
    while size>=40:
        f=font(size,w,serif)
        if length(t,f)<=maxw:return f
        size-=1
    raise ValueError(t)
def draw():
    im=Image.new('RGB',(W,H),PAPER)
    g=ImageDraw.Draw(im)
    words=[]
    bounds=[]
    def text(x,y,s,f,ink=INK,mark='',anchor='ls'):
        words.extend(s.split())
        box=g.textbbox((x,y),s,font=f,anchor=anchor)
        if box[0]<M-12 or box[2]>R+12 or box[3]>H:raise ValueError((s,box))
        for old,label in bounds:
            if min(old[2],box[2])>max(old[0],box[0]) and min(old[3],box[3])>max(old[1],box[1]):
                raise ValueError(('text overlap',label,s))
        bounds.append((box,s))
        if mark and mark in s:
            before=s.split(mark)[0]
            a=x+length(before,f)
            g.rectangle((a-3,y-f.size*.76,a+length(mark,f)+3,y+f.size*.14),fill=MARK)
        g.text((x,y),s,font=f,fill=ink,anchor=anchor)
    def rule(y,c=HAIR,w=4,x=M,z=R):
        g.line((x,y,z,y),fill=c,width=w)
    def heading(y,i,s,f,color=INK):
        text(M,y,panels[i],font(71,720),MUT)
        g.line((M+85,y-60,M+85,y+1),fill=HAIR,width=6)
        text(M+136,y,s,f,color)

    def paper(x,y,r,who):
        # Two fields from the same record. In California the heading and
        # the organization are separated by other entries, marked here by … .
        pieces=[v for v in crops if v['who']==who and v['source']==r['anthropic_source']]
        pos=stance(r,who)
        org=next(e['organization'] for e in selected(r) if e['organization'].lower().startswith(who.lower()))
        if r==C:
            excerpt,={e['excerpt'] for e in slips if e['representation']==who}
            assert excerpt==org+'|'+pos
            line='“'+excerpt.replace('|','  |  ')+'”'
            text(x+24,y+33,line,fit(line,CW-48,101,530,True),mark=pos)
            return
        assert len(pieces)==2
        words.extend((org+' '+pos).split())
        gap=100 if r!=B else 75
        size=min({A["bill"]:132,B["bill"]:151,D["bill"]:133}[r["bill"]],
                 int((CW-gap-50)/sum(int(v['width'])/int(v['height']) for v in pieces)))
        chips=[]
        for v in pieces:
            with Image.open(T/v['image']) as original:
                chip=original.convert('RGB').resize((round(original.width*size/original.height),size),Image.Resampling.LANCZOS)
            if v['field']=='position':
                tint=Image.new('RGB',chip.size,'white')
                ImageDraw.Draw(tint).rectangle((0,size*.14,chip.width,size*.85),fill=MARK)
                chip=ImageChops.multiply(chip,tint)
            chips.append(chip)
        left=x+22
        top=y-size//2
        for j,chip in enumerate(chips):
            im.paste(chip,(left,top))
            if not j and r!=B:
                text(left+chip.width+gap//2,y+size//4,'…',font(69,580),MUT,anchor='ms')
            left+=chip.width+gap
        assert left-gap<=x+CW

    hf=fit(HEAD[1],R-M,190,650,True)
    text(M,193,HEAD[0],hf)
    text(M,368,HEAD[1],hf,RUST)
    sub=f'{ant} and its trade group, {net}, split on {NUM[len(bills)]} AI bills in {NUM[states]} states.'
    heading(500,0,sub,fit(sub,R-M-140,86,570),SEC)
    rule(560,INK,6)
    for x,who,label,col in [(M,ant,A['card_anthropic'],GREEN),(X,net,A['card_technet'],RUST)]:
        text(x+328,694,who,font(109,770),col)
        text(x,694,label,font(109,820),col)
        g.line((x+265,609,x+265,695),fill=HAIR,width=5)
        rule(750,col,10,x,x+CW)
    height=505
    for i,(r,rr) in enumerate(zip(bills,rec)):
        y=750+i*height
        label=r['state']+'   '+r['bill']
        text(M,y+122,label,font(88,770))
        text(M+940,y+122,rr['topic'],fit(rr['topic'],R-M-940,82,530),SEC)
        for x,who in ((M,ant),(X,net)):
            g.rectangle((x,y+179,x+CW,y+363),fill='white')
            paper(x,y+271,r,who)
        day=short(rr['paper_day_or_paired_hearings']).split(', no')[0].removeprefix('the ')
        src=rr['paper']+'  ·  '+day
        if r==C:
            src+='  ·  '+net+' also opposed it on '+next(e['period'].split(',')[0] for e in selected(r) if e['source'] not in r['anthropic_source'].split(', '))
        else:
            pages=[v['page'] for v in crops if v['source']==r['anthropic_source'] and v['field']=='principal']
            src+='  ·  pp. '+('–' if int(pages[1])==int(pages[0])+1 else ' and ').join(pages)
            if r==D:src+='  ·  Lists verified '+short(r['anthropic_day'])
        text(M,y+447,src,font(62,540),MUT)
        if r!=D:rule(y+height)
    base=750+len(bills)*height
    rule(base,INK,6)
    heading(base+138,1,f'{NUM[laws].capitalize()} of the {NUM[len(bills)]} became law',font(101,750))
    days=[datestr(e['date']) for e in timeline]
    tops=[e['label'] for e in timeline]
    bottoms=[e['event'] for e in timeline]
    xs=[M+round((R-M)*(j+.5)/len(days)) for j in range(len(days))]
    axis=base+314
    rule(axis,'#a59f94',6,xs[0],xs[-1])
    for x,when,top,bt in zip(xs,days,tops,bottoms):
        text(x,axis-52,when,font(60,590),SEC,anchor='ms')
        g.ellipse((x-17,axis-17,x+17,axis+17),fill=INK)
        text(x,axis+113,top,font(74,765),anchor='ms')
        text(x,axis+194,bt,font(64,540),SEC,anchor='ms')
    rule(base+585,INK,5)
    text(M,base+676,AGREEMENT,font(60,750))
    x=M+length(AGREEMENT,font(60,750))+45
    text(x,base+676,FOOT,fit(FOOT,R-x,56,530),SEC)
    text(M,base+759,LIMIT,fit(LIMIT,R-M,56,530),SEC)
    text(M,base+852,SOURCES,fit(SOURCES,R-M,51,520),MUT)
    print(sum(s!='·' for s in words),'words and numbers')
    return im

def difference(im):
    old=Image.open(O/'CARD.png').convert('RGB')
    if old.size!=im.size:return W*H
    r,g,b=ImageChops.difference(old,im).split()
    return W*H-ImageChops.lighter(ImageChops.lighter(r,g),b).histogram()[0]

if __name__=='__main__':
    card=draw()
    if '--write' in sys.argv:
        card.save(O/'CARD.png')
        for w in (390,430,1000,1200):
            card.resize((w,round(w*H/W)),Image.Resampling.LANCZOS).save(O/f'preview{w}.png')
    else:
        n=difference(card)
        print('card: FAIL' if n else 'card: PASS')
        sys.exit(int(bool(n)))
