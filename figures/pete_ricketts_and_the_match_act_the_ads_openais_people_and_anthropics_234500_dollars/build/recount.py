"""Compare the public rows with the indexed FEC archives. No personal fields are exported."""
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import csv, hashlib, re, sqlite3, sys, zipfile

root = Path(__file__).resolve().parents[1]
funds = dict(zip(('C00832436','C00832501','C00832949','C00961375','C00962159','C00881003'),
                 ('Pete Ricketts for Senate','American Excellence PAC','Pete Ricketts Victory Fund',
                  'Ricketts Victory','Ricketts Hinson Victory','Ricketts-Schmitt Victory Fund')))
patterns = {'Anthropic':('anthropic',), 'OpenAI':('openai','open ai'),
            'Google':('google','deepmind','alphabet'), 'Microsoft':('microsoft',),
            'Meta':('meta pl','facebook'), 'Amazon':('amazon','aws'), 'Nvidia':('nvidia',),'Apple':('apple',)}

def require(ok,message):
    if not ok:
        raise ValueError(message)

def table(stem):
    with (root/'tables'/(stem+'.tsv')).open() as h:
        return list(csv.DictReader(h,delimiter='\t'))

def fields(raw):
    return [s.strip().strip('"').strip() for s in raw.decode('latin1').split('\x1c')]

def run(archive,write=False):
    conn=sqlite3.connect((archive/'index.sqlite').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    sql="""WITH versions AS (SELECT *, row_number() OVER
           (PARTITION BY filer_id,cov_from ORDER BY file_number DESC) AS version
           FROM filings WHERE filer_id IN (?,?,?,?,?,?) AND cov_from!='')
           SELECT filer_id,cov_from,cov_through,file_number,day,member FROM versions
           WHERE version=1 ORDER BY filer_id,cov_from"""
    inventory=['id\tfund\tstart\tend\treport\tarchive_day\treceipts_line_16\taddress\tsha256']
    items={}
    network={}
    dates=set()
    parent=Counter()
    for cid,start,end,num,day,member in conn.execute(sql,tuple(funds)):
        with zipfile.ZipFile(archive/(day+'.zip')) as z:
            data=z.read(member)
        lines=data.split(b'\n')
        form=fields(lines[1])
        require(form[1]==cid and start in form and end in form,'report header '+str(num))
        address='https://docquery.fec.gov/dcdev/posted/'+str(num)+'.fec'
        receipts=form[45] if cid=='C00832436' else ''
        inventory.append('\t'.join([cid,funds[cid],start,end,str(num),day,receipts,address,hashlib.sha256(data).hexdigest()]))
        entries={i:fields(b) for i,b in enumerate(lines,1) if b.lstrip(b'"').startswith(b'SA')}
        origins={v[2]:v[6].upper() for v in entries.values() if len(v)>6 and v[5]!='IND'}
        for line,v in entries.items():
            if len(v)<24 or v[5]!='IND':
                continue
            person=(v[7].casefold(), re.split(r'\W',v[8].casefold(),maxsplit=1)[0])
            key=(str(num),str(line))
            day=v[19]
            amt=Decimal(v[20])
            org=v[23].casefold()
            company=next((name for name,p in patterns.items() if org.startswith(p)),None)
            if org=='meta':
                company='Meta'
            memo='X' in v[41:43]
            if not memo and 'AIPN PAC' in v[22].upper():
                network[key]=(day,amt,funds[cid],person,v[23])
            if company is None or memo and not v[0].startswith('SA12'):
                continue
            items[key]=(day,amt,funds[cid],person,v[23],company,memo)
            if not memo and 'Victory' in funds[cid]:
                dates.add((day,person))
            if memo and company=='Anthropic':
                parent[origins.get(v[3],'')]+=amt
    public={}
    landed={}
    for key,(day,amt,fund,person,emp,co,memo) in items.items():
        if co=='Anthropic' and (memo or fund in list(funds.values())[:2]):
            landed[key]=items[key]
        if memo and (day,person) in dates:
            continue
        public[key]=items[key]
    codes={}
    def compare(stem,records):
        rows=table(stem)
        require(len(rows)==len(records) and {(r['report'],r['line']) for r in rows}==set(records),stem+' report lines')
        for r in rows:
            key=r['report'],r['line']
            date,amount,fund,identity,employer,*rest=records[key]
            co,memo=rest or ['AIPN',False]
            tag=co,r['giver']
            if memo and 'fund' in r:
                fund+=', share' if 'company' in r else ', share out of One Team Senate Majority'
            require(r.get('company',co)==co and r['day'].replace('-','')==date and Decimal(r['dollars'])==amount
                    and r.get('fund',r.get('receiver'))==fund and codes.setdefault(tag,identity)==identity
                    and r.get('employer_as_printed',employer) in (employer,'self-employed'),stem+' mismatch '+str(key))
    compare('all_companies_by_day',public)
    compare('gifts_of_people_at_anthropic',{k:v for k,v in public.items() if v[5]=='Anthropic'})
    compare('what_reached_the_campaign_and_the_pac',landed)
    compare('through_the_ai_policy_networks_pac',network)
    require([(t,u) for t in codes for u in codes if t<u and t[0]==u[0] and codes[t]==codes[u]]==[(('AIPN','P2'),('AIPN','P6'))],'person codes')
    for r in table('other_companies'):
        company=r['people_listing']
        group=[g for g in public.values() if g[5]==company]
        totals=[sum(g[1] for g in group if (g[0]<'20260413')==side) for side in (True,False)]
        require([len({g[3] for g in group}),*totals]==list(map(Decimal,list(r.values())[1:])),company+' totals')
        print(company,*totals)
    print('Reports',len(inventory)-1,'intake rows',len(public),'received',sum(g[1] for g in landed.values()))
    require(sum(v for k,v in parent.items() if 'ONE TEAM' in k)==34000,'One Team shares')
    require(sum(v for k,v in parent.items() if 'PETE RICKETTS VICTORY FUND' in k)==67000,'victory fund shares')
    report_file=root/'tables'/'reports.tsv'
    text='\n'.join(inventory)+'\n'
    if write:
        report_file.write_text(text)
    require(report_file.read_text()==text,'report inventory')

if __name__=='__main__':
    run(Path(sys.argv[1]),'--write' in sys.argv)
