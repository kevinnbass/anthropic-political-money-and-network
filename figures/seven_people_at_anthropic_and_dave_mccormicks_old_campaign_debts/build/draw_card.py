"""Render the figure using the amounts, dates, names and quotations in tables/."""
from PIL import Image,ImageDraw,ImageFont,ImageChops
from functools import lru_cache
import csv,sys
from pathlib import Path
from decimal import Decimal as N
from datetime import date
E=Path(__file__).resolve().parents[1]
W,T=3000,3630
L,R=110,2890
paper,ink,gray,mut,rule='#faf9f5','#141413','#4a4843','#716e66','#dcd7cb'
rust,brick,pale,forest,sage='#9a3e20','#c8603f','#e4aa93','#2f6b4a','#94b9a0'
warm,sand,yellow='#bbb6a9','#d7d2c7','#ffe58a'
def rows(k):return list(csv.DictReader((E/'tables'/(k+'.tsv')).open(),delimiter='\t'))
def numword(v):return 'Zero One Two Three Four Five Six Seven Eight Nine'.split()[v]
def money(v):
 a=N(v);return f'${a:,.0f}' if a==int(a) else f'${a:,.2f}'
def short(dt):
 d=date.fromisoformat(dt);return d.strftime('%b').replace('Sep','Sept')+('. ' if d.month in (9,10,11,12,8) else 'e ' if d.month==6 else 'y ' if d.month==7 else ' ')+str(d.day)
@lru_cache(None)
def font(size,w,ser):
 f=ImageFont.truetype(str(E/'build/fonts'/('newsreader.woff2' if ser else 'inter.woff2')),size)
 f.set_variation_by_axes([w,54] if ser else [27,w]);return f
def draw():
 im=Image.new('RGB',(W,T),paper);d=ImageDraw.Draw(im);boxes=[]
 def text(x,y,msg,size,w=520,c=ink,ser=False,align='l',width=None,highlight=False):
  msg=str(msg)
  while True:
   f=font(size,w,ser)
   x1,y1,x2,y2=d.textbbox((x,y),msg,font=f,anchor=align+'s')
   if width is None or x2-x1<=width:break
   size-=1
  assert size>=48 and x1>=0 and x2<=W and y1>=0 and y2<T,(msg,size,(x1,y1,x2,y2))
  for a,b,h,k,s in boxes:
   assert min(x2,h)-max(x1,a)<=0 or min(y2,k)-max(y1,b)<=0,(msg,s)
  boxes.append((x1,y1,x2,y2,msg))
  if highlight:d.rectangle((x1-8,y1-5,x2+8,y2+5),fill=yellow)
  d.text((x,y),msg,font=f,anchor=align+'s',fill=c)
  return x2
 def line(y,x=L,z=R,c=rule,b=3):d.line((x,y,z,y),fill=c,width=b)
 def panel(k,y,label):
  line(y,c=ink,b=5)
  text(L,y+103,k,84,700,mut)
  return text(L+112,y+103,label,86,720,width=R-L-112)
 g=rows('gifts')
 q=rows('fund')
 names={a['field']:a['text'] for a in rows('labels')}
 who=names['senator'];joint=names['joint'];corp=names['employer']
 a,b,future=[i[-4:] for i in list(g[0])[5:8]];yr=g[0]['date'][:4]
 keys=list(g[0])[5:9]
 def split(i):return [N(i[k]) for k in keys]
 total,old,new,race,pac=[sum(N(v[k]) for v in g) for k in list(g[0])[4:9]]
 jun=q[0]['end'];last=q[-1]['end']
 due=[v for v in rows('reports') if v['end']==jun]
 owed=sum(N(v['owed_candidate']) for v in due)
 full=max(g,key=lambda i:N(i['gift']));mx=N(full['gift'])
 cap=sum(split(full)[:2])
 cash=rows('cash')[0]['opening_cash']
 def bar(i,x,end,y,h):
  pos=x;running=0
  for amt,col in zip(split(i),(rust,brick,forest,warm)):
   running+=amt;edge=x+round((end-x)*running/mx)
   if amt:d.rectangle((pos,y,edge-1,y+h-1),fill=col)
   if pos>x and amt:d.rectangle((pos-3,y,pos+2,y+h-1),fill=paper)
   pos=edge
 text(L,82,' '.join(names['committee22'].upper().split()[-2:])+'     /     '+names['pac'].split()[0].upper(),48,670,mut)
 text(R,82,joint.upper()+'     /     '+yr,48,670,mut,align='r')
 line(117)
 t1=f"{money(old+new)} from {corp}'s people was booked"
 t2="for a senator's old campaign debts."
 size=next(s for s in range(184,110,-1) if max(font(s,655,True).getlength(t) for t in (t1,t2))<=R-L)
 text(L,282,t1,size,655,ink,True)
 text(L,447,t2,size,655,rust,True)
 text(L,568,'Nearly all of those debts are loans from the senator, '+who+':',78,515,gray,width=R-L)
 text(L,659,money(owed)+' on '+short(jun)+', '+yr+'.',78,575,gray)
 panel(1,728,money(cap)+' of this gift was booked for old debts')
 text(R,831,short(full['date'])+'   /   '+money(mx)+' gift',65,610,gray,align='r')
 bar(full,L,R,920,83)
 x=L
 for amt,label,c in zip(split(full),(a+' debt',b+' debt',future+' campaign','Leadership PAC'),(rust,rust,forest,gray)):
  width=round((R-L)*amt/mx)
  text(x,1119,money(amt),103,660,c,True,width=width-14)
  text(x,1204,label,66,590,c,width=width-14)
  x+=width
 alloc=[v for v in rows('allocations') if v['receipt']==full['receipt'] and 'DEBT RETIREMENT' in v['memo']]
 term=alloc[0]['memo'].split('; ')[-1]
 label='“'+term+'”'
 end=text(L,1346,label,66,730,ink,highlight=True)
 text(end+34,1346,'appears on the campaigns’ lines. All '+numword(len(g)).lower()+' receipts omit it.',66,500,gray,width=R-end-34)
 panel(2,1425,numword(len(g))+' people gave '+joint+' '+money(total)+' of their own money')
 others=sum(int(i['other_matching_gifts']) for i in q)
 text(L,1623,'All '+numword(len(g)).lower()+' listed '+corp+' as their employer. The same '+money(cap)+' split appears on '+str(others)+' other gifts.',66,510,gray,width=R-L)
 start,stop=861,2440
 text(L,1746,yr,57,650,mut)
 text(786,1746,'Gift',57,650,mut,align='r')
 text(R,1746,'Old debts',57,670,rust,align='r')
 for x,col,tag in zip((start,1231,1614,2094),(rust,brick,forest,warm),(a,b,future,'PAC')):
  d.rectangle((x,1702,x+47,1745),fill=col)
  text(x+70,1746,tag,58,640,gray)
 for j,v in enumerate(g):
  y=1863+j*110
  line(y-80)
  text(L,y,short(v['date']),70,560)
  text(786,y,money(v['gift']),72,660,align='r')
  bar(v,start,stop,y-57,57)
  if sum(split(v)[:2])==N(v['gift']):
   text(1410,y,'All of it   ·   '+' + '.join(map(money,split(v)[:2])),57,600,rust,width=1010)
  text(R,y,money(sum(split(v)[:2])),72,700,rust,align='r')
 line(2567)
 text(L,2665,'Total',72,720)
 text(786,2665,money(total),73,720,align='r')
 for x,v,c in zip((start,1231,1614,2094),(old,new,race,pac),(rust,rust,forest,gray)):
  text(x,2665,money(v),64,680,c)
 text(R,2665,money(old+new),75,750,rust,align='r')
 pct=round(100*owed/sum(N(v['total_debt']) for v in due))
 panel(3,2744,str(pct)+'% of the debt was owed to '+who.split()[-1])
 text(L,2957,'Campaign',57,640,mut)
 text(R,2847,short(jun)+', '+yr,65,610,gray,align='r')
 text(2075,2957,'To '+who,60,650,rust,align='r')
 text(R,2957,'To other creditors',60,630,gray,align='r')
 dmax=max(N(t['total_debt']) for t in due)
 for j,v in enumerate(due):
  y=3066+j*108
  line(y-78)
  text(L,y,v['campaign'],70,690)
  left=420
  for key,col in [('owed_candidate',rust),('other_debt',warm)]:
   right=left+round(N(v[key])*1025/dmax)
   d.rectangle((left,y-56,right-1,y-1),fill=col)
   left=right
  text(2075,y,money(v['owed_candidate']),68,690,rust,align='r')
  text(R,y,money(v['other_debt']),68,590,gray,align='r')
 line(3233,c=ink)
 text(L,3322,'No filing traces a gift to a loan payment. The '+a+' campaign started '+date.fromisoformat(rows('cash')[0]['start']).strftime('%B')+' with '+money(cash)+'.',62,640,gray,width=R-L)
 text(L,3400,'Gifts for debt are allowed within the giver’s unused limit and the campaign’s net debt for that election.',58,510,gray,width=R-L)
 text(L,3478,who.split()[-1]+'’s cloud bill, '+short(names['introduced'])+', '+names['introduced'][:4]+'. First gift, '+short(g[0]['date'])+', '+yr+'. No paper ties a gift to a vote.',58,510,gray,width=R-L)
 text(L,3562,'FEC filings through '+short(last)+', '+yr+'   /   Quoted entries '+', '.join(v['memo_line'] for v in alloc)+'   /   FEC contribution rules   /   '+names['bill'],52,530,mut,width=R-L)
 return im
if __name__=='__main__':
 im=draw()
 if '--write' in sys.argv:im.save(E/'CARD.png')
 else:assert not ImageChops.difference(im,Image.open(E/'CARD.png')).getbbox()
 print('card: PASS')
