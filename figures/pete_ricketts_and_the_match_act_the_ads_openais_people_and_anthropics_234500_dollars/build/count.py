"""Recompute totals, reconcile receipt identifiers, verify papers and compare every pixel."""
import argparse, csv, sys
from decimal import Decimal as D
from pathlib import Path
from collections import Counter
from PIL import Image, ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import ROOT,T,table,need,digest,extract
from draw_card import pictures,total

def check(papers,archive):
    all_rows=table('all_companies_by_day')
    gifts=table('gifts_of_people_at_anthropic')
    companies=table('other_companies')
    landed=table('what_reached_the_campaign_and_the_pac')
    earlier=table('where_their_money_went_before_the_bill')
    network=table('through_the_ai_policy_networks_pac')
    reports=table('reports')
    info={r['field']:r['value'] for r in table('senate_and_dates')}
    ads=table('the_ads_for_ricketts'); pac=table('the_super_pacs_money'); own,=table('anthropics_own_pac')
    need(total(ads)==262625 and total(pac)==D('8466067.63') and total(r for r in pac if r['from']=='Public First Action')==D('8295067.63') and D(own['dollars'])==2000,'the ads')
    page=(ROOT/'README.md').read_text(encoding='utf8')
    need("another $20 million on July 21. It says that its money can't be used to influence elections. No filing says whose money paid for the ads." in page,'the two announcements')
    older=table('older_reports_2023_2024')
    need(len(older)==21 and sum(int(r['entries of people']) for r in older)==635 and all(r['of the eight companies']=='0' for r in older) and not {r['report'] for r in older}&{r['report'] for r in reports},'older reports')
    left=table('openai_entries_left_out')
    need(len(left)==19 and total(left)==38209 and sum(r['another_version_of_the_same_entry_names_another_employer']=='yes' for r in left)==15 and all(r['another_report_names_another_employer_for_the_same_giver']=='yes' for r in left),'entries left out')
    need(page.splitlines()[0]=="# Anthropic's people gave Pete Ricketts $0. After the chip bill: $234,500.",'headline')
    need(total(gifts)==234500,'gift total differs')
    need(len(all_rows)==35 and len(gifts)==20 and len(companies)==7,'row count')
    need(len(reports)==57 and len({r['id'] for r in reports})==6,'report count')
    ids={r['report'] for r in reports}
    need(sum(D(r['receipts_line_16'] or 0) for r in reports if r['start']>='20250101')==D('15591169.87'),'campaign total')
    def key(r):
        need(r['report'] in ids,'report missing')
        return r['report'],r['line']
    entries={key(r):r for r in all_rows}
    need(len(entries)==len(all_rows),'duplicate gift')
    for c in companies:
        rows=[r for r in all_rows if r['company']==c['people_listing']]
        pair=[total(r for r in rows if (r['day']<info['introduction'])==b) for b in (True,False)]
        need(len({r['giver'] for r in rows})==int(c['people']) and pair==list(map(D,list(c.values())[2:])),'company '+c['people_listing'])
    for r in gifts:
        a=entries[key(r)]
        need(all(a[k]==r[k] for k in ['day','giver','dollars']) and a['company']=='Anthropic'
             and r['fund'].split(' out of')[0]==a['fund'],'receipt mismatch')
    need(sorted((r['day'],D(r['dollars'])) for r in gifts)[:2]==[('2026-05-01',7000)]*2,'May 1')
    need([(r['day'],r['fund']) for r in gifts if D(r['dollars'])==100000]==[('2026-10-05','Ricketts Victory')],'October 5')
    direct=[r for r in gifts if 'share' not in r['fund']]
    need(total(direct)==200500 and total(r for r in gifts if 'One Team' in r['fund'])==34000,'shares')
    dist=Counter()
    for r in direct:
        dist[r['fund']]+=D(r['dollars'])
    need(dist=={'Pete Ricketts for Senate':500,'Pete Ricketts Victory Fund':100000,'Ricketts Victory':100000},'direct breakdown')
    need(len(set(map(key,landed)))==len(landed)==26,'receiving lines')
    need(total(landed)==101500 and total(r for r in landed if r['receiver']=='American Excellence PAC')==48500,'receipts')
    need(total(r for r in landed if key(r) in entries)==34500,'overlap')
    march=[r for r in network if '2026-03-02'<=r['day']<='2026-03-06']
    need(len(set(map(key,network)))==6 and len({r['giver'] for r in march})==5 and total(march)==30000 and total(network)==35000,'conduit')
    need(len({r['fec_number'] for r in earlier})==len(earlier)==178 and total(earlier)==2262397,'earlier gifts')
    need(sum(r['party_in_the_fec_file']=='REP' for r in earlier)==23,'party')
    need(max(r['last_day'] for r in earlier)<info['introduction'],'date boundary')
    wide=table('broader_receipts')
    for side,n,dollars in [('before',181,'2263960.99'),('after',391,'15561936.90')]:
        group=Counter()
        for r in wide:
            if r['period']==side:
                group[r['fec_number']]+=D(r['dollars'])
        need(len(group)==n and sum(group.values())==D(dollars),'broad count '+side)
        if side=='before':
            need(all(int(group[r['fec_number']])==D(r['dollars']) for r in earlier),'earlier committee mismatch')
            need(sum(group[r['fec_number']] for r in earlier)==D('2262422.52'),'earlier cents')
        else:
            need(len(+group)==390,'positive balances')
    with (ROOT/'sources.tsv').open() as f:
        sources=list(csv.DictReader(f,delimiter='\t'))
    need({r['file'] for r in sources if r['file'].endswith('.tsv')}=={p.name for p in T.glob('*.tsv')},'source list')
    for r in sources:
        filename=r['file']
        if filename.endswith('.tsv'):
            need(digest(T/filename)==r['sha256'],'changed '+filename)
        if papers and filename not in ('reports.tsv','senate_and_dates.tsv','broader_receipts.tsv','older_reports_2023_2024.tsv','openai_entries_left_out.tsv','all_companies_by_day.tsv','other_companies.tsv'):
            need(digest(papers/filename)==r['sha256'],'paper '+filename)
    if papers:
        need(extract(papers)==(T/'senate_and_dates.tsv').read_text(),'source extraction')
        print('Saved papers and original tables match')
    if archive:
        import recount
        recount.run(archive)
    for file,expected in pictures():
        with Image.open(ROOT/file) as actual:
            need(actual.size==expected.size and actual.mode==expected.mode and not ImageChops.difference(actual,expected).getbbox(),file)
    print('35 entries, 13 people listing Anthropic, 200500 + 34000 = 234500, received 101500')
    print('count: PASS')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--papers',type=Path)
    parser.add_argument('--archive',type=Path)
    args=parser.parse_args()
    try:
        check(args.papers,args.archive)
    except (ValueError,KeyError,OSError,ArithmeticError) as e:
        sys.exit('count: FAIL — '+str(e))
