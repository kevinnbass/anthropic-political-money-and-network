"""Pictures 2 and 3. Picture 2: one row a politician, one letter a person, one dot a gift with its dollars. Picture 3: the order sheet, one column a person. Drawn by payouts-desk for Kevin, counted again by payouts-supervisor."""
import collections
import datetime
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import BUILD, ROOT, table, require

title_lines = ['Twelve people at Anthropic.', 'Then five more. The same list.']
W,H,L,RR=3600,5200,100,3500
PAPER,INK,SEC,MUTE,RULE,RUST,NEW,BAND='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#9a3e20','#1d4e6b','#f3e6dc'
@lru_cache(None)
def font(s,w=550,serif=False):
    f=ImageFont.truetype(BUILD/'fonts'/('newsreader.woff2' if serif else 'inter.woff2'),s); f.set_variation_by_axes([w,48] if serif else [26,w]); return f
NEWP = ''.join(r['letter'] for r in table('the_letters') if r['new_in_september'] == 'yes')
require(NEWP == 'MNOPQ', 'the five new people')
LET = {r['giver']: r['letter'] for r in table('the_letters')}
SHEET_END = '2026-11-14'
NAMES = {'Barry R. Finegold': 'Barry Finegold', 'Michael J. Rodrigues': 'Michael Rodrigues', 'Nicholas P. Collins': 'Nicholas Collins', 'Michael J. Finn': 'Michael Finn', 'Maura T. Healey': 'Gov. Maura Healey',
         'Kimberley Driscoll': 'Lt. Gov. Kim Driscoll', 'William N. Brownsberger': 'William Brownsberger', 'Mark James Cusack': 'Mark Cusack', 'Committee for a Democratic Senate Pol Action Comm.': "Senate Democrats' fund",
         'House Victory Fund Political Action Committee': "House Democrats' fund", 'Democratic State Committee': 'State Democratic Party'}
ROLE={'Mark James Cusack':'moved to restore the rules','Aaron Michlewitz':'negotiates the law','Barry R. Finegold':'negotiates the law','Michael J. Rodrigues':'negotiates the law','Carole Fiola':'negotiates the law','Karen Spilka':'Senate president','Ronald Mariano':'House speaker','Michael Rush':'moved the audits','Nicholas P. Collins':'moved the audits','Michael Moore':'moved the audits','Michael J. Finn':'committee recommended them','Tricia Farley-Bouvier':'committee recommended them','Maura T. Healey':'signs or vetoes it'}
POST = {'William N. Brownsberger': 'Senate president pro tempore', 'John Lawn': 'chairs health care financing', "James O'Day": 'House division chair', 'Kimberley Driscoll': 'lieutenant governor'}
PART = table('who_handled_the_ai_rules')
_dem = [r for r in PART if r['party'] == 'Democrat']
_paid = {r['lawmaker'] for r in _dem if int(r['gifts_from_people_at_anthropic'])}
DEMOCRATS = 166   # in the legislature, by the rosters of December 29, 2026; count.py counts them
WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four'}
require(_paid == set(ROLE)-{'Maura T. Healey'}, 'the red names')
_other = [k for k in ("James O'Day", 'John Lawn', 'William N. Brownsberger', 'Mark James Cusack') if k not in _paid]
LINE = f'In the legislature {len(_dem)} Democrats had a leading part in the AI rules, and {len(_paid)} got money. Of the {DEMOCRATS-len(_dem)} others, {WORDS[len(_other)]} did.'

MONEY = '$0 until July 30. Then $210,357 from 18 people who list Anthropic as their employer.'


def draw(MODE):
    im=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(im)
    tl=lambda s,z,w=550,serif=False:d.textlength(s,font=font(z,w,serif))
    def t(x,y,s,size=54,w=550,c=INK,a='l',serif=False,width=None,an='s'):
        while width and tl(s,size,w,serif)>width: size-=1
        d.text((x,y),s,fill=c,font=font(size,w,serif),anchor=a+an); return tl(s,size,w,serif)
    def dash(x,y1,y2,c=INK,w=6):
        y=y1
        while y<y2: d.line((x,y,x,min(y+22,y2)),fill=c,width=w); y+=38
    def money(v,cents=True): return '$'+(f'{v:,.2f}' if v%1 else f'{v:,.0f}')
    def slant(x,y,s,size,c=INK):
        f=font(size,560); w=int(d.textlength(s,font=f))+6; h=int(size*1.35); g=Image.new('L',(w,h),0); ImageDraw.Draw(g).text((2,h//2),s,fill=255,font=f,anchor='lm')
        q=g.rotate(45,expand=True,resample=Image.BICUBIC); k=h/2*.7071   # start of the text at the lower left corner
        im.paste(Image.new('RGB',q.size,c),(int(x-k),int(y-q.height+k)),q)
    cell = collections.defaultdict(list)
    for g in table('every_gift_since_july_31'):
        if g['receiver'] != 'Burhan Azeem' and (MODE == 'C' or (g['day_of_deposit'] <= SHEET_END and g['receiver'] != 'Carole Fiola')):
            cell[g['receiver']].append((g['day_of_deposit'], LET[g['giver']], float(g['dollars'])))
    tot = {k: sum(v[2] for v in q) for k, q in cell.items()}
    if MODE == 'C':
        require(round(sum(tot.values())) == 210357 and len({v[1] for q in cell.values() for v in q}) == 18, 'the sum and the people of picture 2')
    def title(sub):
        t(L,190,'Twelve people at Anthropic.',204,600,serif=True); t(L,392,'Then five more. The same list.',204,600,RUST,serif=True); t(L,486,sub,58,450,SEC,width=RR-L); d.line((L,530,RR,530),fill=INK,width=4)
    def foot(y,more=''):
        d.line((L,y,RR,y),fill=INK,width=4)
        t(L,y+84,MONEY if MODE=='C' else LINE,66,700,width=RR-L); y+=160
        if more: t(L,y,more,50,500,SEC,width=RR-L); y+=62
        t(L,y,'We set the parts after seeing the gifts. No record found says who made a list. Anthropic told the Boston Globe that the gifts "are personal and not company-directed".',50,500,SEC,width=RR-L)
        t(L,y+66,'Sources   Massachusetts campaign finance office (OCPF), to December 28, 2026, days of deposit; Legislature, '+('S.2630, H.5527, H.5562, H.5576, S.3224, S.3228' if MODE=='C' else 'bills, amendments and rosters')+'; Boston Globe.',46,450,MUTE,width=RR-L); return y+112
    def ev(z0,step,y0,bot):
        for i,(a,b) in enumerate((('June 22','a House bill has the AI safety rules, outside audits included'),('July 6-8','the House takes them out and passes its bill'),('July 23-24','the Senate votes for the rules, audits included'),('July 30','the House says no, six negotiators'))):
            x=z0+step*i; dash(x,y0+i*66-42,bot); w=t(x+20,y0+i*66,a,54,740); t(x+20+w+18,y0+i*66,b,54,480,SEC)
    n=0
    if MODE == 'C':
        title('One row is one name. One letter is one person at Anthropic, one dot is one gift with its dollars, by day of deposit, 2026.')
        PER=[('2026-08-01','2026-08-11','Aug. 7-10','ABCKL'),('2026-08-12','2026-08-12','August 12','ABCDEFGHIJ'),('2026-08-13','2026-08-31','Aug. 18-26','ABCDEFGK'),('2026-09-01','2026-09-20','Sept. 2-16','KMNOPQ'),('2026-09-21','2026-12-31','Sept. 21 on','123456789')]
        z0=990; x0,gap=1200,64; u=(RR-60-x0-gap*4)/38; r=u*.455; X={}; edge=[]; x=x0
        for k,p in enumerate(PER):
            for j,l in enumerate(p[3]): X[k,l]=x+u*(j+.5)
            edge.append((x,x+u*len(p[3]))); x+=u*len(p[3])+gap
        rh=130; hh=70; top=1010; y=top; rows=[]
        POT=['Democratic State Committee','Committee for a Democratic Senate Pol Action Comm.','House Victory Fund Political Action Committee']; heads=[]
        for k in POT+sorted((k for k in tot if k not in POT),key=lambda k:-tot[k]):
            if k==POT[0]: heads.append((y,'PARTY MONEY','the shared pots')); y+=hh
            elif len(rows)==3: y+=22; heads.append((y,'POLITICIANS','the biggest total first. Red: a leading part in the AI rules')); y+=hh
            rows.append((k,NAMES.get(k,k),k in ROLE,y)); y+=rh
        bot=y
        for k,(p,(a,b)) in enumerate(zip(PER,edge)):
            if k in(1,3): d.rectangle((a-14,top-12,b+34,bot+4),fill=BAND if k==1 else '#e6edf1')
            c=NEW if k==3 else RUST if k==1 else INK
            t((a+b)/2,926,p[2],62 if k in(1,3) else 54,720,c,'m',width=b-a+gap-8); t((a+b)/2,986,['5 people','10 people, 93 gifts','later deposits','5 new people','the rest'][k],48,600 if k in(1,3) else 500,c if k in(1,3) else SEC,'m',width=b-a+gap-6)
        ev(z0,48,612,bot); xs=edge[2][1]+gap/2+4; dash(xs,838,bot,NEW); t(xs-18,850,'Aug. 28',50,740,NEW,'r'); w=t(xs+18,850,'Globe reports the gifts.',50,480,NEW); q=t(xs+36+w,850,'Sept. 1',50,740,NEW); t(xs+50+w+q,850,'primary',50,480,NEW)
        t(L,926,'2026 until July 30:',52,560,SEC); t(L,986,'$0 to all of them',56,740,RUST); t(960,986,'since then',46,500,SEC,'r')
        if True:
            for hy,a,b in heads:
                w1=tl(a,50,760); d.rectangle((L-8,hy+8,L+w1+tl(b,44,520)+40,hy+hh-6),fill=PAPER); t(L,hy+54,a,50,760); t(L+w1+24,hy+54,b,44,520,SEC)
                if hy>top: d.line((L,hy,RR,hy),fill=INK,width=4)
        for i,(key,name,box,y0) in enumerate(rows):
            base=y0+rh-r-10; role=ROLE.get(key) or POST.get(key)
            d.line((L,y0,RR,y0),fill=RULE,width=2)
            d.rectangle((L-4,y0+18,964,y0+rh-6),fill=PAPER)
            t(L,base+(-22 if role else 14),name,52,660,INK if box else SEC,width=520)
            if role: t(L,base+22,role,42,560,RUST if key in ROLE else MUTE,width=590)
            t(960,base+16,f'${tot[key]:,.2f}',52,720,RUST if box else MUTE,'r')
            late=sorted(l for q,l,_ in cell[key] if q>='2026-09-21')
            for q,l,v in cell[key]:
                k=[j for j,p in enumerate(PER) if p[0]<=q<=p[1]][0]; m=X[k,l] if k<4 else X[4,str(late.index(l)+1)]; n+=1
                f=INK if l=='R' else NEW if l in NEWP else RUST
                d.ellipse((m-r,base-r,m+r,base+r),fill=f if box else ('#bd7f66' if f==RUST else '#6f90a4')); t(m,base+1,l,int(r*1.3),760,'#ffffff','m',an='m')
                if l=='R': t(m+r+14,base+14,'18th person',42,600)
                slant(m+r*.35,base-r*.95,money(v),25)
        require(n==218,'218 gifts')
        end=foot(bot+36)
    else:
        title('One column is one person at Anthropic, A to Q. One row is one name. In the cell: the dollars that person gave, deposited August 7 to November 14, 2026.')
        cols='ABCDEFGHIJKLMNOPQ'; x0=1010; gapc=46; cw=(RR-x0-gapc)/17; X={l:x0+cw*(i+.5)+(gapc if i>=12 else 0) for i,l in enumerate(cols)}
        BL=[('Party money',['Democratic State Committee']),('Party money 2',['Committee for a Democratic Senate Pol Action Comm.','House Victory Fund Political Action Committee']),('First',['Karen Spilka','Ronald Mariano','Aaron Michlewitz','Barry R. Finegold']),('5 more',['Michael J. Rodrigues','Michael Rush','William N. Brownsberger','Mark James Cusack','Michael J. Finn']),('5 more',['Nicholas P. Collins','Michael Moore','John Lawn','Tricia Farley-Bouvier',"James O'Day"]),('last',['Maura T. Healey','Kimberley Driscoll'])]
        fst={l:min(q for v in cell.values() for q,z,_ in v if z==l) for l in cols}
        c1,c2=x0,X['L']+cw/2; t((c1+c2)/2,620,'Twelve people, first deposits August 7 to 12',60,700,RUST,'m'); t((X['M']-cw/2+X['Q']+cw/2)/2,620,'Five new people',60,700,NEW,'m'); 
        for l in cols:
            c=NEW if l in NEWP else RUST; q=datetime.date.fromisoformat(fst[l]); d.ellipse((X[l]-46,656,X[l]+46,748),fill=c); t(X[l],703,l,60,760,'#fff','m',an='m'); t(X[l],802,('Aug. ' if q.month==8 else 'Sept. ')+str(q.day),36,640,c,'m')
        t(L,720,'19 names, all $0 until July 30',54,620,SEC,width=x0-L-40); t(960,802,'to Nov. 14',46,500,SEC,'r')
        y=836; rh=100
        S=collections.defaultdict(float)
        for bn,ks in BL:
            if bn in('Party money','First'): t(L,y+46,'PARTY MONEY' if bn!='First' else 'POLITICIANS',48,760); t(L+(380 if bn!='First' else 330),y+46,'the shared pots' if bn!='First' else 'Red: a leading part in the AI rules',42,520,SEC); y+=66
            d.rounded_rectangle((L-20,y,x0-22,y+rh*len(ks)),20,fill='#efeadf')
            for l in cols:
                c=NEW if l in NEWP else RUST; has=[k for k in ks if any(z==l for _,z,_ in cell[k])]
                if len(has)>=max(1,len(ks)-1): d.rounded_rectangle((X[l]-cw/2+5,y,X[l]+cw/2-5,y+rh*len(ks)),16,fill=c)
                else: d.rounded_rectangle((X[l]-cw/2+5,y,X[l]+cw/2-5,y+rh*len(ks)),16,outline=RULE,width=4)
            for k in ks:
                yy=y+rh/2; neg=ROLE.get(k); t(L,yy+(2 if neg or k in POST else 18),NAMES.get(k,k),50,680,width=520)
                if neg or k in POST: t(L,yy+40,neg or POST[k],38,560,RUST if neg else MUTE)
                t(960,yy+18,f'${tot[k]:,.2f}',50,720,RUST if neg else SEC,'r')
                for l in cols:
                    v=[(q,z) for q,p,z in cell[k] if p==l]; 
                    if v:
                        a=v[0][1]; n+=1; S[l]+=a; t(X[l],yy+15,(f'{a:,.2f}' if a%1 else f'{a:,.0f}'),37 if a%1 else 43,700,'#ffffff','m')
                        require(len(v)==1,'one gift a cell')
                    elif any(z==l for kk in ks for _,z,_ in cell[kk]): t(X[l],yy+15,'none',36,600,'#ffffff','m')
                y+=rh
            y+=10 if bn=='Party money' else 24
        t(L,y+58,'Each of them gave',60,700)
        for l in cols: t(X[l],y+56,f'${S[l]:,.0f}' if abs(S[l]-round(S[l]))<.01 else f'${S[l]:,.2f}',36,760,NEW if l in NEWP else RUST,'m',width=cw-6)
        t(L,y+124,'Is that the most the law allows for these names?',46,500,SEC,width=x0-L-40)
        for l in cols: t(X[l],y+122,'split' if l in 'DEFM' else 'yes',44,560,SEC,'m')
        require(n==213 and abs(sum(S.values())-205357.14)<.01,'213 gifts')
        t(L,y+122+66,'The state party, Healey and Driscoll together are an ordinary package: 46 people gave it since July, eight of these 17 among them.',50,500,SEC,width=RR-L)
        end=foot(y+230,'Six more gifts, $6,000, stand outside this sheet. Four went to Carole Fiola, one of the six negotiators.')
    return im.crop((0, 0, W, int(end)))


def files(number, im):
    size = lambda px: im.resize((px, round(im.height*px/W)), Image.Resampling.LANCZOS)
    return {f'CARD_{number}.png': im, f'preview390_{number}.png': size(390), f'preview1000_{number}.png': size(1000)}


def render():
    return files(2, draw('C'))


if __name__ == '__main__':
    require(sys.argv[1:] == ['--write'], 'Use draw_boxes.py --write')
    for name, image in render().items():
        image.save(ROOT/name)
        print(name, image.size)
