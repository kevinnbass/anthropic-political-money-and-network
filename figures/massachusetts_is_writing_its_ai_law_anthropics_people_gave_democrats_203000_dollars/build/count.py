"""Check the private-record-free extracts, optional local evidence and all image pixels."""
import argparse
import re
import sys
from collections import Counter
from datetime import date, datetime
from decimal import Decimal as D
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import ROOT, T, DETAIL, STRIP, rows, table, digest, require, evidence
from recount import recount, PATTERNS


def total(records):
    return sum((D(r['dollars']) for r in records), D(0))


def unique(records, key='giver'):
    return {r[key] for r in records}


def equal(actual, expected, what):
    require(actual == expected, what + ' differs')


def check(args):
    g = table('every_gift_since_july_31')
    b = table('who_got_it')
    s = table('the_negotiators')
    a = table('august_12')
    e = table('before_july_31')
    equal(total(g), D('203446.42'), 'receipt total')
    equal((len(g),len(unique(g)),len(unique(g,'receiver'))), (209,23,20), 'counts')
    require(all('2026-07-31' <= r['day'] <= '2026-12-28' and
                re.fullmatch('M[0-9]{2}',r['giver']) and
                re.search(PATTERNS['anthropic'],r['employer_as_printed'].lower()) for r in g),
            'receipt fields')
    variant = [r for r in g if r['employer_as_printed']=='Anthropic Pmb']
    equal((len(variant),total(variant),unique(variant,'report_number_at_the_state')),
          (1,D(1000),{'1043858'}),'employer spelling')
    equal(len(b),20,'recipient count')
    equal(unique(b,'receiver'),unique(g,'receiver'),'recipients')
    for r in b:
        v = [q for q in g if q['receiver']==r['receiver']]
        days = unique(v,'day')
        equal((len(v),len(unique(v)),total(v),min(days),max(days)),
              (int(r['gifts']),int(r['givers']),D(r['dollars']),r['first_day'],r['last_day']),
              'recipient detail')
    equal(Counter(r['party'] for r in s),{'Democrat':4,'Republican':2},'parties')
    names = unique(s,'negotiator')
    eq = [r for r in g if r['receiver'] in names]
    rush = [q for q in g if q['receiver']=='Michael Rush']
    equal((len(rush),total(rush),min(unique(rush,'day')),max(unique(rush,'day'))),
          (11,D('9241.05'),'2026-08-12','2026-09-16'),'Rush')
    require('Michael Rush' not in names,'Committee membership')
    equal(total(eq),D('38410.74'),'conference')
    equal(total(g)-total(eq),D('165035.68'),'outside the conference committee')
    fiola = [q for q in eq if q['receiver']=='Carole Fiola']
    equal(Counter((q['day'],D(q['dollars'])) for q in fiola),
          {('2026-11-04',D(1000)):2,('2026-11-16',D(1000)):2},'Fiola dates')
    equal(max(min(q['day'] for q in eq if q['receiver']==name) for name in unique(eq,'receiver')),
          '2026-11-04','last campaign to receive a gift')
    equal(total(r for r in eq if r['day']<='2026-11-15'),D('36410.74'),'November 15')
    equal(max(unique(eq,'day')),'2026-11-16','last conference gift')
    shares = []
    for r in s:
        v = total(q for q in eq if q['receiver']==r['negotiator'])
        equal(v>0,r['party']=='Democrat','conference receipt')
        for c in PATTERNS:
            equal(D(r[f'people_at_{c}_since_july_31']),v if c=='anthropic' else D(0),'employer')
        shares.append(round(v*100/D(r['all_people_since_july_31']),1))
    equal(shares,list(map(D,['6.9','7.0','0','12.1','5.5','0'])),'individual shares')
    equal((len(e),total(e),len(unique(e,'receiver'))),(12,D(111000),2),'earlier gifts')
    require(not names.intersection(unique(e,'receiver')) and max(unique(e,'day'))<'2026-07-31',
            'earlier recipients')
    housing = [q for q in e if q['receiver'].startswith('Abundant Housing Massachusetts ')]
    equal((len(housing),unique(housing,'day'),total(housing)),(1,{'2026-07-24'},D(100000)),'housing PAC')
    campaign = [q for q in e if q['receiver']=='Burhan Azeem' and q['office_in_the_file']=='Senate']
    equal((len(campaign),total(campaign)),(11,D(11000)),'earlier Senate gifts')
    daily = Counter()
    for q in g:
        daily[date.fromisoformat(q['day'])] += D(q['dollars'])
    equal([(day.isoformat(),value) for day,value in sorted(daily.most_common(4))],
          [('2026-08-10',D(32000)),('2026-08-12',D('73357.10')),
           ('2026-09-16',D(16000)),('2026-09-21',D('12241.08'))],'four largest days')
    equal((len(daily), max(daily,key=daily.get)),(24,date(2026,8,12)),'gift dates')
    equal(total(q for q in g if '2026-08-07'<=q['day']<='2026-08-26'),D('136142.84'),'August window')
    equal(total(q for q in g if q['day']>'2026-08-26'),D('66303.58'),'later gifts')
    v = [q for q in g if q['day']=='2026-08-12']
    equal((len(v),len(a),total(v)),(93,10,D('73357.10')),'August 12')
    equal(total(q for q in v if datetime.strptime(q['report_filed'],'%m/%d/%Y').date()
                <= date(2026,8,28)),D('63428.55'),'August filings')
    for rid,value in [('1041994','4928.55'),('1042991','5000')]:
        equal(total(q for q in v if q['report_number_at_the_state']==rid),D(value),'September filing')
    cols = set(a[0])-{'giver','all'}
    equal((len(cols),cols,unique(a)),(11,unique(v,'receiver'),unique(v)),'grid labels')
    for row in a:
        this = [q for q in v if q['giver']==row['giver']]
        equal(D(row['all']),total(this),'row total')
        for k in cols:
            equal(D(row[k]),total(q for q in this if q['receiver']==k),'grid cell')
    equal(sum(all(D(r[k]) for r in a) for k in cols),6,'common columns')
    low,extra = divmod(450000,7)
    equal((low,extra),(64285,5),'seven equal shares to the cent')
    equal(sum(Counter(r[k] for k in cols)=={'642.86':5,'642.85':4,'500.00':2} for r in a),
          3,'repeated amounts')
    print('209 gifts, 23 people, 20 recipients, $203,446.42. Conference $38,410.74.')
    print('August 12, 93 gifts, 110 grid cells, $73,357.10.')
    src = rows(ROOT/'sources.tsv')
    equal({r['file'] for r in src if r['file'].endswith('.tsv')},{p.name for p in T.glob('*.tsv')},'table list')
    for r in src:
        name = r['file']
        if name.endswith('.tsv'):
            equal(digest(T/name),r['sha256'],name)
        if name.endswith('.zip'):
            if args.archive:
                equal(digest(args.archive),r['sha256'],'archive')
        elif args.papers and name != DETAIL.name:
            equal(digest(args.papers/name),r['sha256'],name)
    if args.papers:
        text, strip = evidence(args.papers)
        equal(text,DETAIL.read_text(encoding='utf-8'),'passages')
        equal(strip.tobytes(),Image.open(STRIP).tobytes(),'amendment line')
        print('Papers, dates, parties, wording and crop match.')
    if args.archive:
        recount(args.archive,g,e,s)
        print('State archive matches the two periods, employer comparisons and all individual totals.')
    import draw_card
    page = (ROOT/'README.md').read_text(encoding='utf-8')
    equal(page.splitlines()[0],'# '+' '.join(draw_card.title),'headline')
    for day,value in daily.most_common(4):
        require(draw_card.md(day)+' ('+draw_card.cash(value,True)+')' in page,'Daily total in page')
    require(draw_card.deck in page and len((ROOT/'ALT.txt').read_text(encoding='utf-8'))<1000,'deck or ALT')
    equal(len(eq),43,'dots of the six')
    for words in ('bars start at zero','Darker cells'):
        require(words not in page,'old picture on the page')
    for name,im in draw_card.render().items():
        with Image.open(ROOT/name) as saved:
            equal((saved.size,saved.mode),(im.size,im.mode),name)
            require(ImageChops.difference(saved,im).getbbox() is None,'Image differs: '+name)
    print('Card and both previews match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check',action='store_true',help='Run checks (default)')
    p.add_argument('--papers',type=Path)
    p.add_argument('--archive',type=Path)
    try:
        check(p.parse_args())
    except (ValueError,KeyError,ArithmeticError) as exc:
        sys.exit('count: FAIL — '+str(exc))
