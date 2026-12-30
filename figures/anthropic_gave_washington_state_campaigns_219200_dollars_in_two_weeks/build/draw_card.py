"""python3 -IB build/draw_card.py OUT.png : draws the card from tables/."""
import csv,sys
from datetime import date
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
E=Path(__file__).resolve().parent.parent
def rows(n): return list(csv.DictReader((E/f'tables/{n}.tsv').read_text().splitlines(),delimiter='\t',quoting=csv.QUOTE_NONE))
W,H,M=3600,4330,120
BG,INK,RUST,BLUE,GRAY,LINE,FILL='#faf9f5','#141413','#9a3e20','#1f5478','#55534d','#141413','#e4e1d8'
def font(kind,size,weight):
    f=ImageFont.truetype(str(E/f'build/fonts/{kind}.woff2'),size)
    f.set_variation_by_axes([min(32,max(14,size/3)),weight] if kind=='inter' else [weight,min(72,size/3)]); return f
I=lambda s,w=500:font('inter',s,w)
N=lambda s,w=600:font('newsreader',s,w)
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
def t(x,y,s,f,c=INK,a='ls'):
    d.text((x,y),s,font=f,fill=c,anchor=a); b=d.textbbox((x,y),s,font=f,anchor=a)
    assert b[0]>=M-12 and b[2]<=W-M+12,('too wide',s,b); return b
C=rows('every_check_on_anthropics_own_lists'); total=sum(int(r['dollars']) for r in C); first=[r for r in C if r['day']=='2026-10-20']
assert len({r['who_got_it'] for r in first})==len(first) and {r['dollars'] for r in first}=={'1200'}
t(M,250,'Anthropic gave Washington State campaigns',N(162))
t(M,430,f'${total:,} in 14 days. Before that, $0.',N(162),RUST)
t(M,545,'The company\'s own money, added up day by day, from its own reports to the state. January to November 2026.',I(62,450),GRAY)
d.line((M,605,W-M,605),fill=LINE,width=5)
# 1: the line in time
X0,X1,Y0,Y1=M+10,2640,1560,850
a,b=date(2026,1,1),date(2026,11,30); X=lambda q:X0+(q-a).days/(b-a).days*(X1-X0); Y=lambda v:Y0-v/total*(Y0-Y1)
day=lambda s:date.fromisoformat(s)
steps=[]; v=0
for q in sorted({r['day'] for r in C}): v+=sum(int(r['dollars']) for r in C if r['day']==q); steps.append((day(q),v))
p=[(X0,Y0)]; last=Y0
for q,v in steps: p+=[(X(q),last),(X(q),Y(v))]; last=Y(v)
p.append((X1,last)); d.polygon(p+[(X1,Y0)],fill=FILL)
el=day('2026-11-03')
for y in range(int(Y1)-170,int(Y0),44): d.line((X(el),y,X(el),y+24),fill=GRAY,width=6)
d.line((X0,Y0,X1,Y0),fill=LINE,width=5); d.line(p,fill=INK,width=20,joint='curve')
for m in range(1,12):
    x=X(date(2026,m,1)); d.line((x,Y0,x,Y0+22),fill=LINE,width=5); t(x+(6 if m>1 else 0),Y0+92,date(2026,m,1).strftime('%b.').replace('May.','May').replace('Jun.','June').replace('Jul.','July').replace('Sep.','Sept.'),I(58,500))
x=X(steps[0][0])
t(x-50,790,'October 20',I(74,650),INK,'rs')
for k,s in enumerate((f'{len(first)} checks in one day,',f'to {len(first)} state lawmakers')): t(x-50,925+k*130,s,N(130),INK,'rs')
t(x-50,1150,'$1,200 each, 19 to Democrats, 14 to Republicans',I(66,500),GRAY,'rs')
t(X(el)+26,730,'Nov. 3: election',I(66,600),GRAY)
t(M+10,1500,'$0 from Anthropic',N(120),INK)
t(X1+40,Y1+60,f'${total:,}',N(170),INK)
t(X1+40,Y1+155,f'{len(C)} checks,',I(70,600),INK); t(X1+40,Y1+240,'Oct. 20 to Nov. 2',I(70,600),INK)
d.line((M,1710,W-M,1710),fill=LINE,width=5)
g=40
# 2: the limit
LC=[r for r in C if r['who_got_it']=='The Leadership Council']; assert [(r['day'],r['dollars']) for r in LC]==[('2026-10-21','7500'),('2026-10-27','32500')]
t(M,1835,'The state stopped enforcing its limit. Then Anthropic gave more.',I(88,680))
w=(W-2*M-2*g)/3
for k,(q,big,l1,l2) in enumerate((('October 21','$7,500','from Anthropic to the','Senate Republicans\' fund'),('October 22','Limit not enforced','The state stops enforcing its','$7,500 limit for the last 3 weeks'),('October 27','$32,500 more','from Anthropic to the','same fund'))):
    x=M+k*(w+g); d.rectangle((x,1900,x+w,2330),fill=FILL if k==1 else '#ffffff',outline=LINE,width=5)
    t(x+w/2,1990,q,I(70,650),GRAY if k==1 else INK,'ms'); t(x+w/2,2140,big,N(124 if k==1 else 146),INK if k==1 else RUST,'ms')
    t(x+w/2,2222,l1,I(60,500),INK,'ms'); t(x+w/2,2296,l2,I(60,500),INK,'ms')
t(M,2412,'The days are Anthropic\'s. Both Republican funds received all of it after October 22. Other donors went over $7,500, too.',I(56,500),GRAY)
d.line((M,2470,W-M,2470),fill=LINE,width=5)
# 3: four equal checks
F=rows('the_four_funds'); assert {r['from_anthropic'] for r in F}=={'40000'} and all(sum(int(c['dollars']) for c in C if c['who_got_it'].lower()==r['fund'].lower())==40000 for r in F)
t(M,2595,'Each party has a fund for each chamber. All four got the same.',I(88,680))
w=(W-2*M-3*g)/4
for k,r in enumerate(F):
    x=M+k*(w+g); c=BLUE if 'Democrats' in r['whose_fund'] else RUST
    d.rectangle((x,2660,x+w,3030),fill=c); t(x+w/2,2870,'$40,000',N(184),'#ffffff','ms')
    t(x+w/2,2980,r['whose_fund'],I(72,600),'#ffffff','ms')
O={r['company']:round(float(r['all_four'])) for r in rows('four_companies_and_the_four_funds_2026')}
t(M,3125,f"All four funds, all of 2026: Anthropic ${O['Anthropic']:,}, Amazon ${O['Amazon']:,}, Google ${O['Google']:,}, Microsoft ${O['Microsoft']:,}.",I(62,560))
d.line((M,3190,W-M,3190),fill=LINE,width=5)
# 4: the lobbyist's report
S=rows('the_six_lawmakers_of_the_ai_tax_line'); assert len(S)==6 and all(r['dollars']=='1200' for r in S) and sorted(r['day'] for r in S)==['2026-10-20']*5+['2026-12-03']
b=t(M,3440,'“AI Tax”',N(230),INK); x=b[2]+90
d.rectangle((M-6,3466,b[2]+6,3490),fill='#e8c13a')
t(x,3295,'The issue in Anthropic\'s lobbyist report for October. It names six:',I(66,600))
t(x,3385,', '.join(r['lawmaker'].split()[-1] for r in S)+'.',I(66,450))
t(x,3475,'All six got $1,200 from Anthropic: five on October 20,',I(66,680),INK)
t(x,3565,'Reeves received it December 3.',I(66,680),INK)
d.line((M,3640,W-M,3640),fill=LINE,width=5)
MS=[r for r in rows('four_companies_and_the_four_funds_2026') if r['company']=='Microsoft'][0]['everything_in_the_state_file_2026']
for k,s in enumerate(('Companies may give in Washington State, and others give to both parties, too.',
 f'Microsoft gave far more there in 2026: ${float(MS)/1e6:.1f} million, most of it to one political committee.',
 'No record we found says why a check was sent. The report doesn\'t say what the "AI Tax" is.',
 'One lawmaker, who got no check, plans a tax on data centers and AI use.',
 'Two lawmakers\' campaigns later refunded the $1,200.')): t(M,3740+k*90,s,I(70,620 if k==0 else 480),INK if k==0 else GRAY)
t(M,4225,'Source: Washington State Public Disclosure Commission, reports L3c 2074491 and 2077425, L2 2074578, Interpretation 26-01; data.wa.gov.',I(50,450),GRAY)
im.save(sys.argv[1],optimize=True)
