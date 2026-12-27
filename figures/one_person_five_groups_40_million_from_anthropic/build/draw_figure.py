"""Draws the figure as one web page and writes its table.  python3 -I build/draw_figure.py  -> build/figure.html, tables/the_69_links.tsv. render_figure.py makes the picture out of it."""
import html,csv
D=str(__import__('pathlib').Path(__file__).resolve().parent)+'/'
A='#e34948'; Y='#d99a00'; G='#128a5e'; B='#2a78d6'; R='#8a7f72'; O='#eb6834'; P='#7a3fb0'; N='#9a9d94'; INK='#191b1a'; MUT='#55584f'; BG='#f7f4ee'
PC={'shoo':'#93278f','carson':'#5b1fa6','stewart':'#b5309a','badillo':'#8a63d2','hadley':'#a78bdc','counsel':'#cf6fb8','digital':'#7d5aa0','gast':'#4b3fb5'}
S=2.2
pipes=[];nodes=[];tags=[]
def M(v): return max(v*S/1e6,3.5)
def path(d,w,c,op=.55,dash=None,arrow=None):
    pipes.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w:.1f}" opacity="{op}"'+(f' stroke-dasharray="{dash}"' if dash else '')+(f' marker-end="url(#{arrow})"' if arrow else '')+' stroke-linejoin="round"/>')
def pipe(x1,y1,x2,y2,w,c,op=.55,k=.5,dash=None,arrow=None):
    m=(x2-x1)*k; path(f'M{x1},{y1} C{x1+m},{y1} {x2-m},{y2} {x2},{y2}',w,c,op,dash,arrow)
def box(x,y,w,h,c,t,body='',ts=25,bs=19,fill=.13,bar=True):
    nodes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{BG}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{c}" opacity="{fill}"/>'+(f'<rect x="{x}" y="{y}" width="8" height="{h}" rx="3" fill="{c}"/>' if bar else '')+
    f'<foreignObject class="b" x="{x+18}" y="{y+8}" width="{w-28}" height="{h-12}"><div xmlns="http://www.w3.org/1999/xhtml"><div class="t" style="font-size:{ts}px">{t}</div><div class="d" style="font-size:{bs}px">{body}</div></div></foreignObject>')
def person(x,y,w,h,c,t,body,bs=17):
    nodes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="#fff" stroke="{c}" stroke-width="4"/><foreignObject class="b" x="{x+16}" y="{y+9}" width="{w-28}" height="{h-14}"><div xmlns="http://www.w3.org/1999/xhtml"><div class="t" style="font-size:20px;color:{c}">{t}</div><div class="d" style="font-size:{bs}px">{body}</div></div></foreignObject>')
dot={'D':(B,'D'),'R':(R,'R'),'N':('#b9bab1','·')}
def pd(p): return f'<i class="p" style="background:{dot[p][0]}">{dot[p][1]}</i>'
def origin(x,y,w,h,p,t,when):
    nodes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{P}" stroke-width="1.6" opacity=".95"/><foreignObject class="b" x="{x+9}" y="{y+6}" width="{w-16}" height="{h-8}"><div xmlns="http://www.w3.org/1999/xhtml" class="o">{pd(p)}<b>{t}</b><span>{when}</span></div></foreignObject>')
def n(k,c=INK): return f'<i class="n" style="background:{c}">{k}</i>'
def tag(x,y,k,t,c,a='start'):
    tags.append(f'<circle cx="{x}" cy="{y}" r="15" fill="{c}"/><text x="{x}" y="{y+5.5}" font-size="{16 if k<100 else 14}" font-weight="700" fill="#fff" text-anchor="middle">{k}</text>'+(f'<text x="{x+21 if a=="start" else x-21}" y="{y+6.5}" font-size="19" font-weight="700" fill="{INK}" stroke="{BG}" stroke-width="6" paint-order="stroke" stroke-linejoin="round" text-anchor="{a}">{t}</text>' if t else ''))
def head(x,t,y=16): tags.append(f'<text x="{x}" y="{y}" font-size="17" font-weight="700" letter-spacing="2.2" fill="{MUT}">{t}</text>')
W=3560
# ---- columns
c0,w0=0,450; c1,w1=600,350; g1,wg1=1060,300; c2,w2=1460,360; g2,wg2=1975,260; c3,w3=2365,345; g3,wg3=2815,285; c4,w4=3170,390
r1,r2,r3=c1+w1,c2+w2,c3+w3
head(c0,'WHERE ANTHROPIC\'S PEOPLE WORKED'); head(c1,'WHO GIVES'); head(c2,'THE TWO HALVES'); head(g2,'WHO SITS IN SEVERAL'); head(c3,'THE PACS'); head(g3,'FIRMS IN COMMON'); head(c4,'WHERE IT GOES')
# ---- money
path(f'M{r1},215 C{r1+90},215 {r1+40},66 {r1+170},66 L{c4},66',M(7452413),A,.6)                              #23
path(f'M{r2},318 C{r2+75},318 {r2+20},118 {r2+110},118 L{g3-60},118 C{g3+190},118 {g3+150},330 {c4},330',M(6575000),B,.62)   #17
pipe(r1,430,c2,430,M(40e6),A,.42)                                                                            #1
pipe(r1,815,c2,560,M(43e6),A,.14); pipe(r1,815,c2,560,3.5,R,.9,.5,'12 9')                                    #2
bus=r2+10
path(f'M{r1},945 L{bus},945 C{bus+250},945 {c3-230},512 {c3},512',M(3154900),A,.7)                           #3
path(f'M{r1},972 L{bus},972 C{bus+230},972 {c3-220},890 {c3},890',3.5,A,.7)                                  #4
path(f'M{r1},997 L{bus},997 C{bus+230},997 {c3-220},1165 {c3},1165',3.5,A,.7)                                #5
path(f'M{r1},1022 L{bus},1022 C{bus+300},1022 {c3-260},1690 {c3},1690',3.5,A,.7)                             #6
path(f'M{r1},1047 L{bus},1047 C{bus+300},1047 {c3-190},1385 {c3+40},1385 L{c4},1385',3.5,A,.75)      #25
path(f'M{r1},1480 C{r1+80},1480 {r1+15},1097 {r1+120},1097 L{bus},1097 C{bus+300},1097 {c3-190},1410 {c3+40},1410 L{c4},1410',3.5,Y,.9)   #25, Coefficient's staff
path(f'M{r1},1376 C{r1+95},1376 {r1+10},1138 {r1+130},1138 L{c2-80},1138 C{c2+200},1138 {r2-60},1349 {g2-20},1349 L{g2+wg2},1349 C{c3+60},1349 {c3-40},1560 {c3+130},1560 L{g3+wg3-60},1560 C{c4-90},1560 {c4-90},1580 {c4},1580',M(17828800),Y,.5)   #61
path(f'M{r2},858 C{r2+95},858 {r2+50},946 {r2+155},946 C{g2+wg2-40},946 {g2+wg2-20},1026 {c3-20},1026 L{r3+20},1026 C{g3-60},1026 {g3-70},1086 {g3},1086 L{g3+wg3},1086 C{g3+wg3+70},1086 {c4-60},1215 {c4},1215',M(4847448),R,.6)   #62
path(f'M{r1},1262 C{r1+90},1262 {r1+20},1072 {r1+130},1072 L{bus},1072 C{bus+280},1072 {c3-240},548 {c3},548',3.5,N,.95)  #7
pipe(r2,420,c3,450,M(1e6),G,.65)                                                                             #14
pipe(r2,560,c3,785,M(15398985),B,.5)                                                                         #12
pipe(r2,645,c3,1125,M(7935068),R,.55)                                                                        #13
path(f'M{r3-40},592 L{r3-40},690',M(4239000),B,.6)                                                           #15
path(f'M{r3},560 C{r3+75},600 {r3+75},1050 {r3},1100',3.5,R,.8)                                              #16
pipe(r3,775,g3,765,M(19068111),B,.55); pipe(g3+wg3,765,c4,795,M(18417061),B,.55)                             #18,19
pipe(r3,1190,g3,1180,M(7880855),R,.6); pipe(g3+wg3,1180,c4,1075,M(7880855),R,.6)                             #20
pipe(r1,1900,c2,1880,M(12729600),Y,.62)                                                                      #8
pipe(r1,1612,c2,1520,M(3e6),Y,.7)                                                                            #9
pipe(r1,2410,c4,2400,M(48731143),Y,.38)                                                                      #10
pipe(r3,1700,c4,1740,3.5,B,.8); pipe(r3,1716,c4,1765,3.5,R,.8); pipe(r3,1885,c4,1800,3.5,R,.6)               #21,22
path(f'M{r2},1790 C{r2+180},1790 {c3-180},1735 {c3},1735',3.5,G,.7)   # ARI's own PAC
path(f'M{g3},1290 C{g3-55},1290 {g3-60},935 {r3},935',3.5,B,.75)                                             #26
path(f'M{r1},2340 L{c4-120},2340 C{c4-40},2340 {c4-90},2006 {c4},2006',3.5,P,.7,'3 9')  #57
# ---- firms in common: orange, dashed
def fl(x1,y1,x2,y2,k=.5): pipe(x1,y1,x2,y2,3.6,O,.85,k,'11 8')
for y in (1262,1412,1530): fl(r1,690,g1,y,.6)
for y in (1262,1412): fl(g1+wg1,y,c2,1760+ (y-1262)//8,.6)
fl(g1+wg1,1735,c2,1800,.5)
fl(r3,455,g3,455); fl(r3,850,g3,500,.5); fl(r3,865,g3,905); fl(r3,880,g3,1015)
path(f'M{r2},370 C{r2+60},370 {r2+30},146 {r2+130},146 L{r3+20},146 C{g3-20},146 {g3-60},615 {g3},615',3.2,O,.75,'11 8')   #50 Alta
for y,z in ((455,500),(615,540),(905,600),(1015,640)): fl(g3+wg3,y,c4,z)
fl(g3+wg3,1150,c4,945,.5)                                                                                    #51
path(f'M{g3+wg3-40},690 C{g3+wg3+10},640 {g3+wg3+40},575 {c4},570',3.6,O,.85,'11 8')                         #47
# ---- people: purple
def pl(x1,y1,x2,y2,c,w=3.6,k=.5,op=.9): pipe(x1,y1,x2,y2,w,c,op,k)
L_,R_=g2,g2+wg2
pl(L_,1200,r2,760,PC['carson'],6); pl(L_,1215,r2,1470,PC['carson'],6); pl(L_,1235,r2,1740,PC['carson'],6); pl(R_,1185,c3,480,PC['carson'],6); pl(R_,1205,c3,830,PC['carson'],6)
pl(L_,450,r2,700,PC['stewart'],5); pl(R_,440,c3,425,PC['stewart'],5); pl(R_,465,c3,1210,PC['stewart'],5)
path(f'M{g2+90},385 L{g2+90},340',5,PC['stewart'],.9); path(f'M{g2+40},385 C{g2-26},340 {g2-26},240 {g2},205',5,PC['stewart'],.9)
pl(L_,610,r2,725,PC['counsel']); pl(R_,600,c3,570,PC['counsel']); pl(R_,615,c3,745,PC['counsel']); pl(R_,630,c3,1235,PC['counsel'])
pl(L_,745,r2,790,PC['badillo']); pl(R_,735,c3,580,PC['badillo']); pl(R_,755,c3,810,PC['badillo'])
pl(R_,850,c3,535,PC['hadley']); pl(R_,865,c3,1255,PC['hadley'])
pl(L_,1430,r2,820,PC['digital']); pl(L_,1445,r2,1500,PC['digital']); pl(L_,1465,r2,1770,PC['digital'])
pl(L_,1755,r2,1540,PC['gast']); pl(L_,1775,r2,1830,PC['gast']); pl(R_,1755,c3,1655,PC['gast']); pl(R_,1775,c3,1865,PC['gast'])
pl(L_,1610,r2,1880,PC['shoo']); path(f'M{R_},1580 C{R_+120},1580 {c3-160},1440 {c3+60},1440 L{c4},1440',3.6,PC['shoo'],.9)
# where people came from -> Anthropic
rows=[('D','Tarun Chhabra, Biden\'s security council','head of national security policy, then an adviser',41),('D','Ben Buchanan, Biden\'s AI adviser','adviser by June 2025, also a Johns Hopkins professor',41),('D','Elizabeth Kelly, Biden\'s AI Safety Institute','on staff since March 2025',41),
('D','Sen. Patty Murray\'s legislative director, then Biden\'s White House to Jan. 2025','lobbyist since early 2026',40),('D','Rep. Derek Tran\'s office to Jan. 2026; before that Biden\'s Pentagon','lobbyist since early 2026',40),
('D','Rep. Derek Kilmer, Senate Judiciary Committee, Biden\'s Justice Department and DEA','lobbyist, early 2024 to end of 2025',40),('D','Rep. Jay Inslee\'s office, 2001 to 2006','lobbyist since late 2025',40),
('R','Chris Liddell, deputy chief of staff to Trump','on Anthropic\'s board since Feb. 13, 2026',41),('R','Trump\'s White House and housing department; House committees to Aug. 2024','lobbyist since early 2025',40),('R','George W. Bush\'s White House','lobbyist since spring 2025',40),
('R','Chief of staff to Reps. McMorris Rodgers and Laurel Lee, to Apr. 2025','lobbyist since spring 2025',40),('R','Reps. Griffin and French Hill, Sen. Boozman','lobbyist since summer 2026',40),('R','Sens. Martinez and Risch','lobbyist since summer 2026',40),('R','Republican staff, House Financial Services Committee, 2007 to 2012','lobbyist since early 2026',40),
('R','Anthropic\'s HIRED lobbyists: 15 from Republican offices','4 from Democratic ones, 1 from both, by their own forms',40)]
y=34
for i,(p,t,w,k) in enumerate(rows):
    h=73 if len(t)>46 else 53
    origin(c0,y,w0,h,p,t,w); pl(w0,y+h/2,c1,215+i*31,B if p=='D' else R if p=='R' else '#b9bab1',4,.5,.8); y+=h+6
y+=26; head(c0,'BETWEEN COEFFICIENT GIVING AND ANTHROPIC',y); y+=12
fund=[('Holden Karnofsky','co-ran the fund to July 2023, at Anthropic since Jan. 2025. Husband of its president, Daniela Amodei'),('Luke Muehlhauser','leads the fund\'s AI policy grants. Unpaid on Anthropic\'s board until May 2024'),
('Zachary Robinson','handled 13 of the fund\'s grants, none on AI. A trustee of Anthropic from 2023 to Jan. 2026'),('Catherine Olsson','handled 11 of the fund\'s AI grants, then on Anthropic\'s staff'),('Dario Amodei and Chris Olah','the fund\'s advisers in 2016, founders of Anthropic')]
tx=w0+82; y0=y
for i,(t,w) in enumerate(fund):
    h=78 if len(w)>66 else 58
    nodes.append(f'<rect x="{c0}" y="{y}" width="{w0}" height="{h}" rx="8" fill="#fff" stroke="{P}" stroke-width="1.6"/><foreignObject class="b" x="{c0+11}" y="{y+6}" width="{w0-20}" height="{h-7}"><div xmlns="http://www.w3.org/1999/xhtml" class="o"><b>{t}</b><span>{w}</span></div></foreignObject>'); path(f'M{w0},{y+h/2} L{tx},{y+h/2}',4,P,.8); y+=h+7
path(f'M{c1},1640 C{tx},1640 {tx},1620 {tx},1560 L{tx},800 C{tx},740 {tx+10},716 {c1-4},716',7,P,.8,None,'ap')
y+=24; head(c0,'THE AIDES BEHIND TWO STATE AI LAWS',y); y+=12
for p,t,w in (('D','Alex Bores\'s legislative director','led the drafting of New York\'s RAISE Act, advised Bores\'s campaign. Now at the Alliance for Secure AI'),('D','Andrew Gounardes\'s legislative director','the Senate sponsor of that act. Now policy director at the Secure AI Project'),('D','Scott Wiener\'s aide','lead staffer for California\'s SB 53. Now at Encode, a sponsor of that law')):
    origin(c0,y,w0,78,p,t,w); tags.append(f'<circle cx="{w0-22}" cy="{y}" r="15" fill="{P}"/><text x="{w0-22}" y="{y+5.5}" font-size="16" font-weight="700" fill="#fff" text-anchor="middle">55</text>'); y+=86
KY=y+14
# aides, neighbors
nodes.append(f'<foreignObject class="b" x="{c0}" y="{KY}" width="{w0}" height="{2478-KY}"><div xmlns="http://www.w3.org/1999/xhtml" class="ag"><b>What to keep in mind</b><p>With the nonprofit\'s own ads counted, about 60 cents of its dollar went to the Democratic side.</p><p>Anthropic\'s own money for state politics: $3.8M to Democrats, $3.6M to Republicans, $1.1M of it from forms that print a Florida address for Anthropic. Without those it\'s 61 to 39. Its lobbyists lean Republican: six of ten in-house, 15 of 20 hired.</p><p>We found no paper that ties a gift to a vote. No filing says whose money paid for which ad. Anthropic says that its gifts can\'t be used in elections.</p><p>The rival super PAC network, Leading the Future, gave $24.5M to its arm for Democrats and $25.5M to its arms for Republicans. By the New York Times (May 30, 2026) Carson and tech executives, "including some at Anthropic", began in summer 2025 to discuss how to oppose it.</p><p>The Alliance for Secure AI is suing Anthropic. A shared bookkeeper, pollster or lobbyist is a weak tie. We found no money between Public First\'s half and ARI\'s half. They share people.</p></div></foreignObject>')
# ARI's people
head(g1,'WHERE ARI\'S PEOPLE WORKED',2134); head(g1+8*233,'AND WHERE ONE WENT',2200)
ari=[('D','Sen. Amy Klobuchar\'s chief of staff','lobbyist since early 2024',42),('D','Reps. DeGette and Brownley, to Feb. 2025','lobbyist, spring 2025 to spring 2026',42),('R','Senate Republican Policy Committee; Trump\'s Transportation Department','lobbyist since early 2025',42),('N','White House budget office, Senate homeland security committee','lobbyist, 2024 to spring 2025',42),('N','Senate energy committee','lobbyist since summer 2025',42),
('D','Samantha Power\'s director of operations at USAID','chief of staff since May 2025',45),('D','Tim Ryan, former Democratic congressman','one of six advisers, no official authority',58),('N','Commerce\'s export control bureau','policy director, off the page by Nov. 25, 2026',58),('D','Went to Sen. Hickenlooper','a hired lobbyist of 2024, the senator\'s chief of staff since Sept. 3, 2024',69)]
for i,(p,t,w,k) in enumerate(ari):
    x=g1+i*233; origin(x,2212,224,118,p,t,w); pl_x=c2+30+i*40
    path(f'M{x+116},2212 C{x+116},2150 {pl_x},2170 {pl_x},2110',4,B if p=='D' else R if p=='R' else '#b9bab1',.8)
# ---- boxes
box(c1,160,w1,600,A,'Anthropic','The company. Announced $20 million for Public First Action on Feb. 12, 2026 and $20 million on July 21. It says that both "cannot be used to influence the election of any candidate for federal, state, or local office".'
 f'<p>{n(40,A)}<b>Its own lobbying team:</b> ten people since 2024, all from Congress or a White House. Cost: $100,000 a quarter in early 2024, $2,110,000 in summer 2026.</p><p>{n(24,A)}<b>Its own PAC:</b> $15,000 to each party committee for Congress.</p><p>{n(60,A)}<b>From their own pockets</b> its 32 lobbyists, 31 of them at hired firms, gave $373,350 to Democrats and $579,165 to Republicans while they worked for it.</p><p>None of the ten was ever on a lobbying report of ARI.</p>',30)
box(c1,774,w1,122,N,'Givers it doesn\'t name','Carson: "we raised 43 million from individuals." That is for the whole network, by Carson\'s word',22)
box(c1,910,w1,304,A,'People who list Anthropic as employer','Their own money for the elections of 2026: $17.4M, of it $6.3M to the Democratic side, $3.9M to the Republican side, $5.5M to super PACs. Six people gave $3,359,900 to the three super PACs, 76 cents of every dollar that named people gave there.<br/>'+f'{n(65,A)}<b>All 74 new House Democrats</b> have gifts from them, none of the 33 new Republicans. 23 of the 74 only from one researcher, after the election',22,17)
box(c1,1228,w1,78,N,'Ten other named people','$1,048,200 to the three super PACs',21)
box(c1,1320,w1,112,Y,'Dustin Moskovitz, Cari Tuna',f'{n(61,Y)}Their own money, Sept. 14 to 21, 2026: $17.8 million',21)
box(c1,1446,w1,1024,Y,'Coefficient Giving','Formerly Open Philanthropy, funded above all by Dustin Moskovitz and Cari Tuna.'
 f'<p>{n(53,Y)}<b>They were early investors in Anthropic,</b> $15 to $25 million by the New York Times. Moskovitz: "Our Anthropic shares are entirely in our foundation - no personal benefit."</p><p>{n(8,Y)}<b>It pays most of Carson\'s lobbying group:</b> 96 cents of every dollar ARI got in gifts in 2025 came from its action fund, 83 cents over 2024 and 2025.</p><p>{n(52,P)}<b>Its people and Anthropic\'s:</b> three who handled its grants went to Anthropic later. A fourth sat on Anthropic\'s board while at the fund.</p><p>{n(57,P)}<b>And a Democratic AI group:</b> a co-founder of Tomorrow Together worked at Coefficient before.</p><p>{n(10,Y)}<b>$48.7 million to political nonprofits on the Democratic side</b> from 2020 to 2025. We found none to a Republican-side one.</p>',30,22)
box(g1,1186,wg1,158,O,'Kountoupes Denham',f'{n(36,O)}Five lobbyists on papers of both since 2024. Latest quarter: ARI paid $90,000, Anthropic $60,000. {pd("D")}Durbin\'s whip office {pd("R")}McMorris Rodgers, Young',19,17)
box(g1,1360,wg1,104,O,'Navigators Global',f'{n(37,O)}Three lobbyists: for ARI to Sept. 2024, for Anthropic since 2026',19,17)
box(g1,1480,wg1,104,O,'Vogel, then Thorn Run',f'{n(38,O)}One lobbyist: AI Policy Network to 2025, Anthropic since',19,17)
box(g1,1660,wg1,150,O,'Neil Hill, Mindset',f'{n(43,O)}For ARI only. {pd("D")}Two from Sen. Cantwell {pd("D")}Rep. Robin Kelly {pd("R")}Trump\'s deputy chief of staff',19,17)
origin(c2,150,w2,102,'D','Rep. Josh Harder\'s office, to Jan. 29, 2026','the nonprofit\'s Democratic political director, announced Feb. 12'); path(f'M{c2+170},252 L{c2+170},272',4,B,.85)
def role(k,c,t): return f'<p class="r">{n(k,c)}{t}</p>'
box(c2,272,w2,600,G,'Public First Action','The nonprofit, formed Nov. 26, 2025.<br/><b style="color:#191b1a">71 cents of every dollar it gave to political committees went to the Democratic side, 26 to its Republican PAC.</b>'
 +role(27,PC['carson'],'<b>Brad Carson</b>, president. Julie Carson, secretary')+role(28,PC['stewart'],'<b>Chris Stewart</b>, treasurer')+role(32,PC['counsel'],'<b>General counsel</b>, once at Covington')+role(31,PC['badillo'],'<b>Jorge Badillo</b> keeps its records')+role(33,PC['digital'],'<b>ARI\'s digital director</b> put up its first news posts, Nov. 25, 2025')
 +role(56,P,'Its staff worked for two of the PACs: $75,053 of staff time. Its spokesperson\'s firm was paid by Public First, $45,000'),28)
box(c2,1420,w2,186,G,'CRI, ARI\'s sister charity','Center for Responsible Innovation, since Jan. 2024'+role(27,PC['carson'],'<b>Carson</b>, president')+role(29,PC['gast'],'<b>Gastfriend</b>, executive director'),24)
box(c2,1622,w2,490,G,'ARI','Americans for Responsible Innovation, the lobbying group, since fall 2023'+role(27,PC['carson'],'<b>Carson</b>, president')+role(29,PC['gast'],'<b>Gastfriend</b>, executive director')+role(33,PC['digital'],'<b>Its digital director</b>, also at the charity\'s site and at Public First Action\'s launch')
 +role(42,G,'Seven lobbyists of its own since 2024: two from Democrats\' offices, one from a Republican one, four without a party. Its hired ones: six and six')
 +f'<p>{n(60,G)}<b>From their own pockets</b> 15 lobbyists, 14 of them at hired firms, gave $339,110 to Democrats and $112,898 to Republicans while they worked for ARI. Eight also worked for Anthropic</p>',30)
person(g2,160,wg2,84,'#6f6f69','AI Policy Network',f'{n(39,O)}Stewart\'s firm lobbies for it',17)
person(g2,256,wg2,104,'#6f6f69','Alliance for Secure AI',f'{n(54,PC["stewart"])}its client Jan. to Sept. 2026. Stewart advises it',16.5)
person(g2,384,wg2,146,PC['stewart'],'Chris Stewart',f'{n(28,PC["stewart"])}{pd("R")}Former Republican congressman, Utah. President of the lobbying firm Skyline Capitol',17)
person(g2,560,wg2,104,PC['counsel'],'The general counsel',f'{n(32,PC["counsel"])}{pd("R")}Lindsey Graham\'s 2016 campaign, then Republican Senate staff',17)
person(g2,692,wg2,104,PC['badillo'],'Jorge Badillo',f'{n(31,PC["badillo"])}{pd("D")}Treasurer of Ann Kirkpatrick\'s campaign' if False else f'{n(31,PC["badillo"])}The Money Wheel, bookkeepers for Democrats',17)
person(g2,816,wg2,84,PC['hadley'],'M\'Liss Hadley',f'{n(30,PC["hadley"])}treasurer of two of the PACs',17)
person(g2,1110,wg2,204,PC['carson'],'Brad Carson',f'{n(27,PC["carson"])}{pd("D")}Democratic congressman from Oklahoma, 2001 to 2005. Obama\'s Army and Pentagon to 2016. <b>Leads five of the eight</b> and links the two halves',16.5)
person(g2,1384,wg2,104,PC['digital'],'ARI\'s digital director',f'{n(33,PC["digital"])}three bodies, one account name',17)
person(g2,1500,wg2,206,PC['shoo'],'Jay Shooster',f'{n(63,PC["shoo"])}{pd("D")}Fundraiser. Paid for 2025: $125,000 by ARI, $125,000 by the AI Policy Network, $25,000 by Encode. Named head of Rutinel\'s finance committee; with Eric Neyman gathered gifts for Bores. Hiring one is ordinary',15.5)
person(g2,1722,wg2,96,PC['gast'],'Eric Gastfriend',f'{n(29,PC["gast"])}all four bodies of ARI\'s half',17)
box(c3,400,w3,192,G,'Public First','The main super PAC, registered Dec. 12, 2025. Led by Carson and Stewart. Treasurer Hadley. Badillo\'s firm paid $45,000. Affiliated with the next two'+f' {n(35,G)}',24)
box(c3,690,w3,282,B,'Jobs and Democracy PAC','For Democrats, registered Nov. 25, 2025. 98% of its money came from the two Public First bodies. Led by Carson. Treasurer Badillo, whose firm it paid $80,000.<br/>'+f'{n(34,G)}The same mail address as Public First: 1319 F St NW, Suite 301',24)
box(c3,1080,w3,214,R,'Defending Our Values PAC','For Republicans, registered Nov. 25, 2025. Led by Stewart. Treasurer Hadley. All three PACs repaid the same general counsel for the same website software in one week of February',24)
box(c3,1610,w3,180,G,'ARI\'s PAC','Since Dec. 11, 2024. Treasurer Gastfriend. 26 cents of every dollar came from people who list Anthropic, 8 from METR\'s and 7 from Redwood Research\'s',24)
box(c3,1828,w3,122,G,'RI PAC','Mar. 2024 to July 2025, closed. Its tie to ARI is its treasurer, Gastfriend',24)
box(c3,1972,w3,180,B,'Elevate America',f'{n(64,G)}$6.7M in 2026 to committees on the Democratic side, among them the groups behind Bores, Wiener and Rutinel. No paper names who stands behind it. Same mail suite as Public First. No money between them found',22,17.5)
box(g3,398,wg3,148,O,'The Money Wheel',f'{n(46,O)}Signs for 85 committees: 21 marked Democratic, none Republican, 62 without a party',20,17)
box(g3,562,wg3,106,O,'Alta CPA Group',f'{n(50,O)}The nonprofit\'s tax return; also Demand Justice',20,17)
box(g3,684,wg3,164,B,'Bryson Gillette',f'{n(47,O)}{pd("D")}Led by Bill Burton of Obama\'s 2008 campaign and White House. It places the ads',20,17)
box(g3,862,wg3,92,O,'Blue Rose Research',f'{n(48,O)}$90,000 from the PAC',20,17)
box(g3,968,wg3,92,O,'GBAO Strategies',f'{n(49,O)}$366,900 from the PAC',20,17)
box(g3,1112,wg3,134,R,'Republican firms',f'{n(51,O)}86% of this PAC\'s money to firms, none to Democratic ones. Guidant leads',20,17)
box(g3,1262,wg3,100,B,'Stronger Together PA','Its givers: Future Forward\'s PAC, SEIU, House Majority PAC',19,16)
box(c4,30,w4,200,N,'Both parties, for state politics',f'{n(23,A)}National groups: $2.49M to Republican ones, $1.5M to Democratic ones. {n(67,A)}<b>In the states: $2.3M to Democrats, $1.48M of it to California\'s party.</b> $1.1M to Republicans. Employees\' own: {n(66,A)}$950,000 to the Democratic governors, {n(68,A)}$625,000 to New York\'s Democrats',24,16.5)
box(c4,240,w4,196,B,'Five outside committees, all on the Democratic side','Abundant Future $3.5M · Latino Victory Fund $2.0M · The Statehouse Fund $525K · Commonwealth Together $500K · UnidosUS Action $50K. Much of it was spent in fights between Democrats',22)
box(c4,446,w4,248,B,'Democratic committees and groups that pay the same firms','<b>Blue Rose:</b> Senate Majority PAC $3.3M, the party\'s House committee $883K, its Senate committee $212K. <b>GBAO:</b> both of these. <b>The Money Wheel:</b> 21 marked Democratic. <b>Bryson Gillette:</b> $1.9M from Talarico for Texas. <b>Alta:</b> Demand Justice',22)
box(c4,698,w4,164,B,'Ads in Democrats\' races: $18.4M','Alex Bores $15.0M · Valerie Foushee $1.6M · Brian Poindexter $512K · Colin Allred $400K · Bob Brooks $250K · against Republican Gabe Evans $599K',22)
box(c4,876,w4,104,R,'Republicans pay the same firms','Guidant: $385,500 from the House Republicans\' committee',22)
box(c4,994,w4,136,R,'Ads in Republicans\' races: $7.9M','Eight races: De La Cruz, Maloy, Marques, Mealer, Singer, Hern, Cowan and Sen. Ricketts',22)
box(c4,1144,w4,140,R,'The nonprofit\'s own ads',f'{n(62,R)}At least $4.8M on ads that name members of Congress, 95% of it on Republicans, 18 of them named',22)
box(c4,1298,w4,190,B,'Three Democrats\' campaigns','Bores, Scott Wiener and Manny Rutinel. 68 people who list Anthropic gave $682,912, 23 who list Coefficient $265,970. Some of it was paid back',22)
box(c4,1502,w4,160,B,'Four national committees, Democratic side','Future Forward\'s PAC $8.0M · Senate Majority PAC $8.0M · Democratic Grassroots Victory Fund $1.2M · DSCC $620K. Sept. 14 to 21, 2026',22)
box(c4,1676,w4,268,N,'Candidates of both parties','ARI\'s PAC: $199,000 to Democrats, $204,500 to Republicans; to national party committees $22,500, Democratic ones only. RI PAC: $37,200 and $49,900.<br/>'+f'{n(59,G)}ARI was one of 21 endorsers of Valerie Foushee\'s bipartisan AI bill of January. ARI\'s PAC gave Foushee $2,000 in July and September',22)
box(c4,1958,w4,96,B,'Tomorrow Together','$6.5M of ads against six Republicans. No donors named; Coefficient isn\'t one, by the co-founder',19,16)
box(c4,2064,w4,82,B,'Who Decides','Bores\'s group for 2028, $30M planned',19,16)
box(c4,2156,w4,314,Y,'Political nonprofits on the Democratic side','$46.2M of it to Accountable Justice Action Fund.<br/>'+f'{n(11,Y)}That fund gave the Working Families Party PAC at least $3.6M. That PAC also worked for two of Jobs and Democracy PAC\'s candidates',22)
# ---- numbers on the pipes
tag(r1+60,205,23,'',A); tag(1206,66,23,'',A); tag(1240,66,67,'The company\'s own money: $3.8M to the Democratic side, $3.6M to the Republican side',A); tag(2330,118,17,'$6.6M to the Democratic side',B)
tag(r1+46,430,1,'$40M announced, to the nonprofit',A); tag(r1+46,800,2,'$43M, by Carson\'s word',R)
tag(1100,945,3,'$3.15M, of it $1M from CEO Dario Amodei',A); tag(c3-28,890,4,'',A); tag(c3-28,1165,5,'',A); tag(c3-28,1690,6,'',A); tag(2770,1385,25,'$683K',A); tag(2900,1410,25,'$266K',Y); tag(r1+150,1138,61,'$17.8M of Moskovitz\'s and Tuna\'s own',Y); tag(g3+150,1086,62,'',R); tag(r1+62,1240,7,'',N)
tag(r2+30,420,14,'$1M',G); tag(r2+30,566,12,'$15.4M',B); tag(r2+30,652,13,'$7.9M',R); tag(r3-40,641,15,'$4.2M',B,'end'); tag(r3+55,820,16,'',R)
tag(r3+48,775,18,'',B); tag(g3+wg3+36,782,19,'',B); tag(r3+52,1186,20,'',R); tag(r1+46,1902,8,'$12.7M in two years',Y); tag(r1+46,1606,9,'$3M',Y); tag(r1+60,2410,10,'$48.7M to the Democratic side, 2020 to 2025',Y)
tag(2560,1440,63,'for Bores and Rutinel',PC['shoo']); tag(r3+230,1726,21,'',B); tag(r3+230,1842,22,'',R); tag(g3-46,1236,26,'$13,500',B,'end'); tag(tx,960,52,'',P); tag(r1+60,2340,57,'a co-founder of Tomorrow Together worked at Coefficient',P)
tag(w0+70,352,40,'',P); tag(w0+62,126,41,'',P); tag(1500,2150,42,'',P); tag(2150,2168,45,'',P); tag(2440,2172,58,'',P); tag(2700,2172,69,'',P); 
svg=f'<svg width="{W}" height="2480" viewBox="0 0 {W} 2480"><defs><marker id="ap" markerWidth="5" markerHeight="5" refX="3" refY="2.5" orient="auto"><path d="M0,0 L5,2.5 L0,5 Z" fill="{P}"/></marker></defs>{"".join(pipes)}{"".join(nodes)}{"".join(tags)}</svg>'
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Money and people on one map</title><style>
*{{box-sizing:border-box}}html,body{{margin:0;background:{BG};width:3660px}}body{{padding:40px 50px 34px;font-family:Arial,Helvetica,sans-serif;color:{INK}}}
.k{{font-size:21px;letter-spacing:3px;color:{MUT};font-weight:700}}h1{{font-size:128px;letter-spacing:-4px;line-height:1.05;margin:12px 0 14px;max-width:3400px}}.sub{{font-size:29px;line-height:1.34;color:{MUT};margin:0 0 20px;max-width:3400px}}
.lg{{display:flex;gap:34px;flex-wrap:wrap;font-size:23px;margin:0 0 26px;align-items:center}}.lg span{{display:inline-flex;gap:10px;align-items:center}}.lg i{{width:34px;height:15px;border-radius:4px}}
.t{{font-weight:700;line-height:1.1;color:{INK}}}.d{{line-height:1.27;color:{MUT};margin-top:4px}}.d p{{margin:7px 0 0}}.d b{{color:{INK}}}.d p.r{{margin:5px 0 0}}
.n{{display:inline-block;min-width:25px;height:22px;border-radius:12px;color:#fff;font:700 14px/22px Arial;text-align:center;margin-right:6px;padding:0 4px;vertical-align:1px}}
.p{{display:inline-block;width:20px;height:20px;border-radius:50%;color:#fff;font:700 13px/20px Arial;text-align:center;margin-right:6px;vertical-align:1px}}
.o{{font-size:17.5px;line-height:1.17}}.o b{{color:{INK}}}.o span{{color:{MUT};display:block;margin-top:1px;font-size:16.5px}}
.ag{{font-size:19px;line-height:1.3;color:{MUT}}}.ag>b{{color:{INK};font-size:22px}}.ag p{{margin:9px 0 0}}
.f{{font-size:19px;line-height:1.42;color:{MUT};margin:20px 0 0}}
</style></head><body><div class="k">WHO GIVES · THE EIGHT GROUPS · WHO SITS WHERE · WHERE IT GOES</div>
<h1>One person. Five groups. $40 million from Anthropic</h1>
<p class="sub"><b>Brad Carson leads five of these eight groups. President of three, by their tax returns. The other two are super PACs. No FEC filing names Carson there; the New York Times calls Carson &quot;the co-head of Public First&quot;, and of the network Carson says &quot;I actually run that as well&quot;. Anthropic announced its $40 million for one of them, Public First Action, and says that it can't be used to influence elections.</b> Of every dollar that Public First Action gave to political committees, 71 cents went to the Democratic side. Thick pipes are money. Purple is people who hold, or held, a post or a contract at both ends. Thin lines from a white card show where somebody worked before, blue for Democratic offices, brown for Republican ones. Orange dashes: a firm both ends pay.</p>
<div class="lg"><span><i style="background:{A}"></i>Anthropic and its people</span><span><i style="background:{Y}"></i>Coefficient Giving</span><span><i style="background:{G}"></i>Carson's groups</span><span><i style="background:{B}"></i>Democratic side</span><span><i style="background:{R}"></i>Republican side</span><span><i style="background:{P}"></i>People</span><span><i style="background:{O}"></i>Firm in common</span><span style="color:{MUT}">Pipe width: 2.2 pixels a million dollars, thin ones are drawn wider than they are. Numbers: the rows of the table in the repository</span></div>
{svg}
<p class="f"><b>Sources:</b> the committees' own FEC reports, newest version of each; tax returns of the nonprofits; IRS Form 8872; the campaign registers of ten states and New York; the federal lobbying register, asked on Dec. 26, 2026; House and Senate payrolls; statements of organization; the groups', the fund's and Anthropic's own pages; Fortune, Politico, Transformer and Inside Political Money for single jobs. "People who list Anthropic" print it as employer on the gift. As of Dec. 27, 2026.</p></body></html>'''
open(D+'figure.html','w',encoding='utf-8').write(page)
# ---- table
L=list(csv.DictReader(open(D+'links_in.tsv',encoding='utf-8'),delimiter='\t'))
for l in L:
    if l['n']=='6': l['what']='$110,000 from 17 people after $5,000 of refunds, of $420,475 from everybody'; l['usd']='110000'; l['source']='FEC reports; your public page who_gives_to_the_pac_of_the_ai_rules_group'
FIX={'2':dict(to='The whole network',what='About $43 million from individuals, by Brad Carson\'s own account, for the whole network. Most of the givers aren\'t named; the named gifts of 3, 4, 5 and 7 may be inside it'),
'17':dict(day='Apr. 13 to Oct. 27, 2026',source='FEC reports 2011820, 2047581, 2000860, 2009185, 2059224; IRS 8872'),'22':dict(what='$37,200 to Democrats and $49,900 to Republicans, 2024 and 2025. Its FEC statement names no parent body; the tie to ARI is its treasurer',usd='87100',day='2024 and 2025'),
'23':dict(what='$2,485,000 to the Republican side (GOPAC $1,135,000, governors $850,000, attorneys general $300,000, legislatures $200,000) and $1,500,000 to the Democratic side (governors $750,000, legislatures $500,000, attorneys general $250,000)',usd='3985000',day='Mar. 30 to Oct. 21, 2026',source='IRS form 8872; your public page anthropic_gave_to_both_sides_of_the_state_elections'),
'25':dict(what='68 people who list Anthropic gave $682,912 and 23 who list Coefficient or Open Philanthropy $265,970, before refunds; after them at most $571,112 and $217,230. Their own money',day='Apr. 27, 2023 to Nov. 13, 2026'),
'46':dict(what='Keeps the books of Public First Action, Public First and Jobs and Democracy PAC. Its two treasurers sign for 85 federal committees: 21 marked Democratic, none Republican, 62 without a party')}
FIX.update({'19':dict(what='$18,417,061: for Bores $15,034,048, Foushee $1,621,658, Poindexter $512,484, Allred $399,676, Brooks $249,750; against Republican Gabe Evans $599,445. A digital ad for Poindexter of $57,720 was refunded on Apr. 27 and isn\'t in it',usd='18417061')});FIX.update({'38':dict(what='At the Vogel Group and on the AI Policy Network\'s own report, since Dec. 2025 at Thorn Run for Anthropic'),'39':dict(what='Skyline Capitol still lobbies for the AI Policy Network; its work for the Alliance\'s action arm ended on Sept. 30, 2026'),'31':dict(what='keeps the nonprofit\'s records; his firm paid $45,000 by Public First; treasurer of Jobs and Democracy PAC, which paid the firm $80,000'.replace('his firm','the firm'))})
for l in L: l.update(FIX.get(l['n'],{}))
def add(k,kind,a,b,what,day,src): L.append(dict(n=k,kind=kind,frm=a,to=b,what=what,usd='',day=day,source=src))
add(52,'people','Coefficient Giving (then Open Philanthropy)','Anthropic','Holden Karnofsky: co-ran the fund to July 23, 2023, on its board to Jan. 6, 2025, at Anthropic since that month, husband of its president Daniela Amodei. Zachary Robinson: 13 grants, none on AI, one of the first five trustees, to Jan. 2026. Catherine Olsson: 11 AI grants, then staff. Luke Muehlhauser: leads its AI policy grants and stayed there; on Anthropic\'s board until May 2024, unpaid and without shares by own word. Dario Amodei and Chris Olah: technical advisers of the fund in 2016','2016 to 2026','the fund\'s own grant list and tax returns; Fortune, Feb. 13, 2025; MIRI, Sept. 6, 2016; Anthropic\'s own pages')
add(53,'money, sum unknown','Dustin Moskovitz and Cari Tuna','Anthropic','Early investors, $15 million to $25 million of the $124 million of the first round, by two people in the New York Times. Moskovitz, March 30, 2026: "Our Anthropic shares are entirely in our foundation - no personal benefit."','2021','New York Times, Nov. 19, 2026; Moskovitz on Bluesky')
add(54,'people','Chris Stewart','Alliance for Secure AI','Stewart\'s firm lobbied for its action arm from January to Sept. 30, 2026, $90,000; Stewart sits on its advisory board','2026','lda.gov; the Alliance\'s own page')
add(55,'people','Aides of Alex Bores, Andrew Gounardes and Scott Wiener','Alliance for Secure AI, Secure AI Project, Encode','Gounardes\'s former legislative director is policy director at the Secure AI Project. Bores\'s legislative director led the drafting of the RAISE Act, advised the campaign, now at the Alliance (page of Sept. 28, 2026). Wiener\'s lead staffer for SB 53 is at Encode','2025 and 2026','both groups\' own pages; Transformer, Dec. 5, 2025')
add(56,'shared staff','Public First Action','Jobs and Democracy PAC, Defending Our Values PAC, Public First','Staff time of $39,985.04 and $35,067.63 given in kind. Its spokesperson\'s firm gets $5,000 a month from Public First','Mar. to Oct. 2026','FEC reports 1975047, 1997889, 2056821; Public First\'s reports')
add(57,'people','Coefficient Giving','Tomorrow Together','A co-founder worked at Coefficient before. By that co-founder Coefficient isn\'t among its donors','2025 and 2026','Transformer, Dec. 1, 2026')
add(58,'people','Tim Ryan; a former adviser at Commerce\'s export control bureau','ARI','One of six advisers; policy director until the page of Nov. 25, 2026 no longer had the name','2025 and 2026','ARI\'s own pages, saved copies')
add(60,'gifts of lobbyists','Lobbyists named by ARI and by Anthropic','Politicians and party committees','Own money, January 2024 to June 2026: ARI\'s 15 gave $339,110 to Democrats and $112,898 to Republicans, Anthropic\'s 32 gave $373,350 and $579,165. Counted only while the group named the person. All gifts of the same people: ARI\'s $453,260 and $333,423, Anthropic\'s $956,660 and $1,294,177. Eight people stand in both sums, so never add them; one gave $238,010 of ARI\'s $339,110','2024 to June 2026','federal gift reports (LD-203), piece 127')
add(59,'dates','ARI and ARI\'s PAC','Valerie Foushee','ARI was one of 21 endorsers of Foushee\'s bipartisan bill on AI education (Jan. 21, 2026, listed by the alphabet). ARI\'s PAC gave Foushee $1,000 on July 7 and $1,000 on Sept. 15. Jobs and Democracy PAC\'s ads for Foushee: Feb. 19 to 23','2026','Foushee\'s release; FEC reports 2020738, 2024915')
add(61,'money to the party\'s side','Dustin Moskovitz and Cari Tuna, their own money','Four national committees on the Democratic side: two super PACs, a joint fund, the DSCC','$17,828,800: Future Forward\'s PAC $8,000,000, Senate Majority PAC $8,000,000, Democratic Grassroots Victory Fund $1,208,600, DSCC $620,200','Sept. 14 to 21, 2026','FEC reports 2027605, 2027629, 2033533, 2033001')
add(63,'people and money','Jay Shooster and Shooster\'s firm','ARI, AI Policy Network, Encode; campaigns of Rutinel and Bores','For 2025: Shooster\'s firm $125,000 from ARI and $25,000 from Encode, Shooster in person $125,000 from the AI Policy Network. Announced in Jan. 2025 as head of Manny Rutinel\'s finance committee; Politico names Shooster and Eric Neyman for much of Bores\'s first-day money; by unnamed people in the New York Times (Nov. 25, 2025) Carson consulted Shooster on the super PACs. To hire a fundraiser is ordinary','2025 and 2026','tax returns for 2025; Politico, Nov. 6, 2026; New York Times, Nov. 25, 2025')
add(62,'ads','Public First Action','Its own ads','At least $4,847,448 billed (high count $8.1 million), $4,606,483 of it on ads that name 17 Republicans; an 18th, Marsha Blackburn, is named without a cost on paper','2026','stations\' public files; FEC form 9 of Mar. 10, 2026')
add(64,'same mail suite','Elevate America','Committees on the Democratic side','$6,685,000 net in 2026, and $100,000 to Defending Digital Campaigns, which serves both parties: Somos PAC $2,200,000, GrowUSA (for Wiener) $2,000,000, Dream NYC (for Bores) $1,150,000, House Majority PAC $500,000, State + Local Election Alliance $375,000, LCV Victory Fund $250,000, The Impact Fund $100,000, Fighting for Michigan PAC $100,000, Democratic Party of South Carolina $10,000. It prints 1319 F St NW, Suite 301, as Public First does, a mail suite of the bookkeeper\'s clients. No paper names who stands behind it, and none shows money between it and the eight','June 3 to Oct. 20, 2026','FEC reports 2000744, 1994102, 2035257, 2055377, 2038529, 2040125, 2059179')
add(66,'money to the party\'s side','People who list Anthropic as employer','Democratic Governors Association','$950,000 of their own from six people: four of $200,000, one of $100,000, one of $50,000. None found to a Republican state group','Sept. 1 to 28, 2026','IRS form 8872 no. 9776686')
add(65,'money to the party\'s side','People who list Anthropic as employer','All 74 new Democrats of the House','$1,419,827 after refunds; none of the 33 new Republicans has a gift from them. 23 of the 74 have it only from one researcher, who gave to 83 Democrats on Nov. 13, 2026. Google\'s people reach 67 and 4','to Nov. 23, 2026','your public page every_new_house_democrat_and_anthropic')
add(67,'money to both sides','Anthropic, the company','Parties, politicians and their committees in ten states','$2,324,713 to Democrats: California $1,976,000 (the state party $1,475,000, five county parties $225,000, 55 lawmakers $266,200, the attorney general $9,800), Illinois $227,900, Washington $68,800, Maryland $34,963, Georgia $13,300, Arkansas $2,500, Indiana $1,250. $1,142,700 to Republicans: Tennessee $530,000, Florida $415,000, Washington $65,500, Arkansas $50,000, Georgia $42,200, Illinois $22,000, Nebraska $10,000, Indiana $8,000. Not every state could be searched; two California checks of $12,800 came back; $75,000 through ActBlue to two New York county parties (one of them proven) isn\'t in it','2026, as registered by Dec. 21','your public page anthropic_state_money_by_party')
add(68,'money to the party\'s side','People who list Anthropic as employer, or work there by other papers','Democrats in New York politics','$625,000 of their own from eleven people: state committee $225,000, Speaker Heastie\'s PAC $100,000, two campaign committees $73,000 each, Attorney General James $32,000, five co-sponsors of the RAISE Act $122,000','Oct. 5 to 28, 2026','your public page eleven_people_at_anthropic_and_new_york_politics_in_october_2026')
add(69,'people','A lobbyist hired for ARI','Senator John Hickenlooper','A lobbyist from a firm with many clients stood on three quarterly reports for ARI in 2024 and became the senator\'s chief of staff on Sept. 3, 2024. Such moves are ordinary: of the 109 people who lobby for Meta 31 had been on Senate pay, of ARI\'s 22 it\'s 10','2024 to Sept. 30, 2026','the Senate\'s payroll; federal lobbying register, piece 137')
for l in L:
    for k in l:
        l[k]=str(l[k] or '').replace("No filing of the two super PACs names Carson","No FEC filing of the two super PACs names Carson").replace("CRI, ARI's charity","CRI, ARI's sister charity").replace(', piece 127','').replace(', piece 137','')
        for r,e in (('ai-safety-nonprofits-funding-record','who_gives_to_the_pac_of_the_ai_rules_group'),('anthropic-political-money-and-network','anthropic_gave_to_both_sides_of_the_state_elections'),('anthropic-political-money-and-network','anthropic_state_money_by_party'),('anthropic-political-money-and-network','eleven_people_at_anthropic_and_new_york_politics_in_october_2026'),('anthropic-political-money-and-network','every_new_house_democrat_and_anthropic')):
            l[k]=l[k].replace('your public page '+e,f'https://github.com/kevinnbass/{r}/tree/main/figures/{e}')
L.sort(key=lambda l:int(l['n']))
with open(D+'../tables/the_69_links.tsv','w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,list(L[0]),delimiter='\t'); w.writeheader(); w.writerows(L)
print(len(L),'links')
