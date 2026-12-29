"""Recount the public extracts and verify the local evidence, drawing and inventory."""
import argparse
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from html import unescape
import json
from pathlib import Path
import re
import sys
from PIL import ImageColor

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,T,BILL,DETAIL,amount,at_company,digest,dt,extract,require,rows,table

INDEX='2ee04022b2f7f9a25f623874fe024ee97b3c7e61cd3dadd9e739eb6fdfd3c878'
REVIEW={'README.md':'a4dade89bf26eb3b41c7bde3dcf39e7221f1025da03e7dc12932a1ad7fb6261e',
        'LIMITS.md':'405607343dd1ef4ce5ba1a976d2a4f8a23c5d5a62c61bc0044acf789aa63e285',
        'ALT.txt':'f8421d714bb8db4088374f8f1d1cbf4377b7eca03e75fc10c00a741a94934db7'}
START,END=dt('2025-01-01'),dt('2026-11-23')
DATES=['2025-08-01','2025-09-02','2025-11-06','2026-04-30','2026-06-24','2026-07-13']


def codes(group):
    return {g['giver'] for g in group}


def employer(g):
    return g['employer_as_printed_that_day']


def count():
    gifts=table('the_20')
    require(len(gifts)==35 and amount(gifts)==130800,'35 gifts must total $130,800')
    require(codes(gifts)=={f'B{i:02d}' for i in range(1,21)},'20 codes')
    require(all(START<=dt(g['day'])<=END and int(g['dollars'])>=200 for g in gifts),'scope')
    require({g['receiver'] for g in gifts}=={'campaign','joint fund'} and
            amount(g for g in gifts if g['receiver']=='campaign')==105800,'receivers')
    require(codes(g for g in gifts if 'PAC' in g['why_counted'])=={'B05','B13','B16'},'PAC codes')
    require(codes(g for g in gifts if employer(g)=='self-employed')=={'B13'},'printed employer')
    opened=[g for g in gifts if employer(g)=='Information Requested']
    require([(g['day'],g['giver'],g['dollars']) for g in opened]==[('2026-08-19','B11','1500')],
            'August employer field')
    later=opened[0]
    prior=[g for g in gifts if g['giver']==later['giver'] and g['day']<later['day'] and at_company(g)]
    require(len(prior)==1 and prior[0]['day']=='2026-04-10' and prior[0]['report'].endswith('/1994865.fec')
            and later['report'].endswith('/2025003.fec') and later['why_counted']==
            'the report leaves the employer open, the April report printed Anthropic','earlier employer report')
    print('August 19, $1,500 checked against the same code on April 10.')
    pick=lambda u,v:[g for g in gifts if u<=dt(g['day'])<=v]
    periods=table('three_stretches')
    groups=[]
    nums=[(30000,5,7000,1,1425,23250),(59500,9,31500,5,7050,0),(25000,3,25000,3,2150,0)]
    for i,(r,expected) in enumerate(zip(periods[:-1],nums,strict=True)):
        group=pick(dt(r['first_day']),dt(r['last_day']))
        groups.append(group)
        red=[g for g in group if at_company(g)]
        require(tuple(map(int,list(r.values())[2:8]))==expected,'stretch columns')
        require((amount(group),len(codes(group)),amount(red),len(codes(red)))==expected[:4],'stretch gifts')
        require({g['receiver'] for g in group}=={'joint fund' if i==2 else 'campaign'},'fund')
    require(list(periods[-1].values())[:4]==[str(START),str(END),'130800','20'],'period total')
    require(sum(map(amount,groups))==114500 and round(100*114500/130800,1)==87.5,'concentration')
    require(codes(groups[1])&codes(groups[2])=={'B12'},'overlap')
    weeks=table('week_by')
    require(len(weeks)==99,'week count')
    for i,w in enumerate(weeks):
        u=START+timedelta(days=7*i)
        v=min(END,u+timedelta(days=6))
        group=pick(u,v)
        red=amount(g for g in group if at_company(g))
        require(list(w.values())[:4]==[str(u),str(v),str(red),str(amount(group)-red)],'week '+str(u))
    sums=[sum(int(w[k]) for w in weeks) for k in list(weeks[0])[2:]]
    require(sums==[67000,63800,646843,583767] and sum(sums[2:])==1230610 and
            sum(sums)==1361410 and round(100*amount(gifts)/sum(sums),1)==9.6,'weekly comparison')
    measures=table('banks_chip')
    require([r['day'] for r in measures]==DATES,'filing dates')
    for r,expected in zip(measures,[0,21000,0,59500,25000,16000],strict=True):
        d=dt(r['day'])
        group=pick(d-timedelta(days=21),d-timedelta(days=1))
        require(amount(group)==expected and list(r.values())[2]=='$'+str(expected),'21 days before '+str(d))
    require(len(group)==2 and {g['day'] for g in group}=={'2026-06-23'},'July overlap')
    print('35 receipts, 20 codes, 99 weeks, three stretches and six filing dates checked.')
    return gifts,groups


def april(groups):
    g=groups[1]
    sums=Counter()
    for r in g:
        sums[r['giver']]+=int(r['dollars'])
    require(Counter(sums.values())=={7000:8,3500:1} and len(g)==17,'April per code')
    a=table('who_else')
    require([r['gifts'] for r in a[:4]]==[str(len(g)),'9','74','7'],'April receipts')
    values=[Decimal(r['dollars']) for r in a[:5]]
    require(values==[amount(g),7050,Decimal('2406.13'),18500,Decimal('201153.48')],'April dollars')
    pct=100*values[0]/values[4]
    require(f'{pct:.1f} percent'==a[5]['dollars']=='29.6 percent' and round(pct)==30,'quarter')
    comparison=table('employers')
    first='employer_in_the_first_report'
    second='employer_in_the_corrected_report'
    actual=Counter((r['receiver'],r['day'],r['dollars'],r[first],r['first_report']) for r in comparison)
    expected=Counter((r['receiver'],r['day'],r['dollars'],employer(r).upper(),r['report'])
                     for r in g+groups[2] if 'PAC' not in r['why_counted'])
    require(actual==expected and len(comparison)==16,'employer row multiplicities')
    for r in comparison:
        after='INFORMATION REQUESTED' if r[first].startswith('ANTHROPIC') else r[first]
        num='2011599' if r['receiver']=='campaign' else '2011598'
        require(r[second]==after and r['corrected_report'].endswith('/'+num+'.fec'),'correction')
    require(Counter(r[second] for r in comparison if r['receiver']=='campaign')==
            {'INFORMATION REQUESTED':9,'ENCODE AI CORPORATION':2,'METR':2},'campaign employers')
    require(len(codes(r for r in g if at_company(r)))==5 and
            len(codes(r for r in g+groups[2] if at_company(r)))==7,'people across both pairs')
    require({r['first_report'].split('/')[-1] for r in comparison}=={'1994865.fec','1994622.fec'},
            'first report pair')
    print('April groups, quarter share and 16 paired employer entries checked.')
    print('The all-lines finding relies on our own two counts over the four complete reports.')


def papers(folder,index):
    docs={}
    for r in index:
        name=r['file']
        if not name or name==DETAIL:
            continue
        path=folder/name
        require(path.is_file() and digest(path)==r['sha256'],'saved file '+name)
        if name.endswith('.json'):
            data=json.loads(path.read_text())
            require(data['filing_uuid'] in r['address'] and data['dt_posted'][:10]==r['day'],'lobbying metadata')
            docs[name]=json.dumps(data['lobbying_activities'])
        else:
            raw=re.sub(r'<(script|style)\b.*?</\1>',' ',path.read_text(),flags=re.I|re.S)
            docs[name]=' '.join(unescape(re.sub(r'<[^>]+>',' ',raw)).split())
    def has(prefix,*phrases):
        key,=[k for k in docs if k.startswith(prefix)]
        for phrase in phrases:
            require(phrase.lower() in docs[key].lower(),key+' missing '+phrase)
    require(extract(folder)==(T/DETAIL).read_text(),'Senate excerpt')
    has(BILL,'April 30, 2026','People\'s Republic of China','30 days','July 10','September 7',
        '60 days','shall deny all licenses','transfer of a restricted integrated circuit')
    for i,n in [(0,3505),(1,3714),(4,6451),(5,6575)]:
        s='CREC-'+DATES[i]
        d=dt(DATES[i])
        has(s,f'{d:%B} {d.day}, {d.year}',f'SA {n}. Mr. BANKS','S. 2296' if i<2 else 'S. 4784',
            'GAIN AI Act of 2025' if i<2 else 'SEC. 1758A. CONTROL OF EXPORTS OF COVERED INTEGRATED CIRCUITS')
    has('CREC-2025-09','Authority to exempt certain countries')
    has('record_','Senate has passed bills of the following','S. 6088','This package includes the AI',
        'OVERWATCH Act, the Chip Security','331 yeas','Roll No. 382')
    has('fgs_', 'February 13, 2026','February 10, Senators Elizabeth Warren','Jim Banks','announced plans to introduce a Senate version',
        'met with members of the Senate Banking Committee')
    has('transformer_', 'Feb 13, 2026','earlier this week','plan to introduce a Senate version','Amodei','met with some Senate Banking Committee members','to advocate for export controls')
    has('banking_', 'Jim Banks')
    has('lawfare_', '42 to 2','one voting present','Jan. 21')
    has('amodei_', 'testing of our AI models','METR')
    has('lda_ari','artificial intelligence and export controls')
    has('lda_encode','preemption','SENATE','HOUSE OF REPRESENTATIVES')
    for q in (1,2):
        has('lda_anthropic_q'+str(q),'H.R.6875 - AI OVERWATCH Act')
    has('elections_', '1994865 18 P2030','1994865 8 G2030')
    print(len(docs),'saved copies verified, including the six original tables.')


def pictures(gifts):
    import draw_card as art
    im=art.draw()
    art.check_layout()
    require(im.size==(3000,3750) and art.end-art.start>im.height/2,'timeline size')
    rgb=ImageColor.getrgb
    counts=Counter()
    for g,(x,y,d,c) in zip(gifts,art.dots,strict=True):
        day=dt(g['day'])
        idx=(day-START).days//7
        mid=START+timedelta(days=7*idx+3)
        center=90+round(2820*(mid.timetuple().tm_yday-.5)/365)
        base=art.bases[day.year-2025]
        require(abs(x-center)<=11 and d==round(38*(int(g['dollars'])/3500)**.5)
                and y==base-counts[idx]-10-d,'weekly stack')
        require(c==(art.RED if at_company(g) else art.GREEN) and im.getpixel((x,y+d//2))==rgb(c),'dot')
        counts[idx]+=d+6
    for day,(x,base,h) in zip(map(dt,DATES),art.filings,strict=True):
        require(x==90+round(2820*(day.timetuple().tm_yday-.5)/365)
                and all(im.getpixel((x,j))==rgb(art.INK) for j in range(base-h,base)),'filing rule')
    plan=dt('2026-02-10')
    x=90+round(2820*(plan.timetuple().tm_yday-.5)/365)
    require(art.plan_day==plan and all(im.getpixel((x,art.bases[1]-1-j))==
            rgb(art.MUT if j%27<17 else art.PAPER) for j in range(108)),'dashed announcement')
    require(im.getpixel((2250,3359))==rgb(art.HILITE),'marked bill title')
    for i,((x,y,w),v) in enumerate(zip(art.bars,[59500,18500,7050,2406.13],strict=True)):
        require(w==round(530*v/59500) and x==750,'bar scale')
        for j in range(w):
            color=art.MUT if i else (art.RED if j<round(530*31500/59500) else art.GREEN)
            require(im.getpixel((x+j,y+10))==rgb(color),'bar color')
    page,limits,alt=[(ROOT/f).read_text() for f in REVIEW]
    require(len(alt)<1000 and limits.startswith('# What this page does not show\n'),'alt or limits')
    require(page.startswith('# '+art.headline+'\n') and art.subtitle in page,'page title')
    words=' '.join(' '.join(art.labels).split())
    require(words.startswith(art.headline+' '+art.subtitle) and art.foot in words,'card wording')
    rule=('The giver counts when the report of that day or an earlier one prints Anthropic or an AI safety '
          'group as employer, or when the person had given $500 or more to a PAC of that field by then.')
    change='No other employer was replaced this way in either corrected report.'
    require(all(t in words and t in page for t in (rule,change,'No paper says why.',
            'What could be read beforehand')),'page and card')
    for phrase in ('Aug. 19: $1,500, employer left open. The April report printed Anthropic.',
                   'Feb. 10 Warren and Banks announce the plan',
                   'Feb. 10, 2026: Warren and Banks announce plans for a Senate version',
                   "The same week: Anthropic's CEO meets members of the Banking Committee, no paper says who was in the room",
                   'April 30: Mr. Banks introduces S. 4456, the AI OVERWATCH Act'):
        require(phrase in words,'card text '+phrase)
    section=page.split('## 3. ')[1].split('## 4. ')[0]
    require(all('https://docquery.fec.gov/dcdev/posted/'+n+'.fec' in section
                for n in ('1994865','2011599','1994622','2011598')),'four public reports')
    require(all('(tables/'+p.name+')' in page for p in T.glob('*.tsv')),'table links')
    for link in re.findall(r'\]\((?!https:)([^)]+)\)',page+limits):
        require((ROOT/link.split('#')[0]).is_file(),'local link '+link)
    art.compare(im)
    print('Checked layout, dot areas, six filing rules, dashed announcement, shared scale and pixels at all three widths.')


def check(args):
    gifts,groups=count()
    april(groups)
    require(digest(ROOT/'sources.tsv')==INDEX,'source index')
    index=rows(ROOT/'sources.tsv')
    by_file={r['file']:r for r in index if r['file']}
    for p in T.glob('*.tsv'):
        require(digest(p)==by_file[p.name]['sha256'],'table '+p.name)
    require(all(by_file[f]['address'] in (ROOT/'README.md').read_text().split('## 4. ')[1].split('## The tables')[0]
                for f in ('fgs_newsletter_20260213.html','transformer_20260213.html',BILL)),'panel 4 sources')
    if args.papers:
        papers(args.papers,index)
    if args.post:
        post=args.post.read_text()
        links=re.findall(r'https://\S+',post)
        require(len(links)==16 and set(links)<={r['address'] for r in index},'post reference addresses')
        require(post.splitlines()[0]==(ROOT/'README.md').read_text().splitlines()[0][2:],'post title')
        print('Post title and 16 reference addresses checked.')
    pictures(gifts)
    for name,h in REVIEW.items():
        require(digest(ROOT/name)==h,'reviewed text '+name)
    files={p.relative_to(ROOT).as_posix():digest(p) for p in ROOT.rglob('*')
           if p.is_file() and '__pycache__' not in p.parts and p.name!='MANIFEST.sha256'}
    lines=(ROOT/'MANIFEST.sha256').read_text().splitlines()
    require(len(lines)==len(files) and {s[66:]:s[:64] for s in lines}==files,'manifest')
    print(len(files),'manifest entries verified.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--papers',type=Path)
    parser.add_argument('--post',type=Path)
    try:
        check(parser.parse_args())
    except Exception as exc:
        print('FAULT',exc)
        print('count: FAIL')
        sys.exit(1)
    print('count: PASS')
