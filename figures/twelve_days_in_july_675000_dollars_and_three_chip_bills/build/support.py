"""Rebuild only nonidentifying aggregates. Never export an individual filing."""
import argparse
import csv
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import T, require, rows, table

def save(name, data, write):
    path=T/name
    if write:
        with path.open('w',newline='') as out:
            writer=csv.DictWriter(out,fieldnames=data[0],delimiter='\t',lineterminator='\n')
            writer.writeheader()
            writer.writerows(data)
    require(rows(path)==[{k:str(v) for k,v in r.items()} for r in data],name)

def senate(gifts,write):
    senators=set('Schiff Padilla Kim Luján Schatz Masto Hollen Coons Reed Rosen Hickenlooper Ossoff Gillibrand Rochester Hassan Kelly Warner Murray Blumenthal Wyden Baldwin'.split())
    daily=Counter()
    coded=rows(gifts)
    for row in coded:
        if not ('2026-04-01'<=row['day']<='2026-09-30' and row['side']=='Democratic'):continue
        if row['committee']=='DSCC' or (row['member_of_congress'] or '-').split()[-1] in senators:
            daily[row['day']]+=Decimal(row['dollars'])
    data=[]
    for i in range(183):
        d=str(date(2026,4,1)+timedelta(days=i))
        data.append(dict(day=d,dollars=f'{daily[d]:.2f}'))
    save('democratic_senate_daily.tsv',data,write)

def reports(folder,write,landed=False):
    # Read the indicated .fec files locally, either loose or in the FEC's daily archives.
    def filed(num,day,prefix=b'SA'):
        name=str(num)+'.fec'
        src=folder/name
        if src.exists():
            data=src.read_bytes()
        else:
            with zipfile.ZipFile(folder/(day+'.zip')) as z:data=z.read(name)
        return [line.decode('latin-1').rstrip('\r').split('\x1c')
                for line in data.split(b'\n') if line.startswith(prefix)]
    def listed(num,day):
        return [x for x in filed(num,day) if 'ANTHROPIC' in x[23].upper()]
    def total(items):
        return sum(Decimal(x[20]) for x in items)
    campaign=filed(2025759,'20261015')
    direct=[x for x in campaign if x[0]=='SA11AI']
    require(Counter((x[19],x[23],x[20],x[17]) for x in direct)==
            Counter((r['day'].replace('-',''),r['employer_as_printed'],r['dollars'],r['election_as_printed']) for r in table('wickers')),'campaign extract')
    require(len({tuple(x[7:9]) for x in direct if x[19]=='20260723'})==6,'July 23 group')
    traders=[x for x in direct if x[19]=='20260716' and 'TRADER' in x[24].upper()]
    require(len({tuple(x[7:9]) for x in traders})==2,'occupations')
    transfers=[x for x in campaign if x[0]=='SA12' and 'WICKER' in x[6].upper() and x[19]=='20260928']
    pac=[x for x in campaign if x[0]=='SA11C']
    require(all(x[17].endswith('2030') for x in pac),'PAC designations')
    later=listed(2039608,'20261023')
    party=[x for x in listed(2038496,'20261022') if x[19]=='20260717' and 'MOODY' in x[43].upper()]
    fund=[x for x in listed(2026647,'20261015') if x[7:9]==party[0][7:9] and x[20]==party[0][20]]
    require(len(party)==len(fund)==len(later)==1,'single receipts')
    data=[]
    for num,label,group in [(2025759,'Two traders',traders),(2025759,'Transfer from Wicker joint fund',transfers),
                            (2025759,'PAC receipts marked 2030',pac),(2039608,'One gift to Wicker Victory Committee',later),
                            (2038496,'NRSC share from Ashley Moody Victory Fund',party),(2026647,'Same receipt at Ashley Moody Victory Fund',fund)]:
        days={x[19] for x in group}
        data.append(dict(report=num,description=label,day=next(iter(days)) if len(days)==1 else '2026 Q3',dollars=total(group)))
    save('report_totals.tsv',data,write)
    # Check the original receipts against the first receiver, excluding memo entries.
    actual=Counter()
    people=set()
    for n in [2024256,2026545,2022366,2023863,2025655,2025716,2025759]:
        for row in filed(n,'20261015'):
            x=[v.strip('"') for v in row]
            if (x[0]=='SA11AI' and x[23].upper().startswith('ANTHROPIC') and
                '20260713'<=x[19]<='20260724' and (len(x)<=42 or x[42]!='X')):
                actual[n,x[1],x[19],Decimal(x[20])]+=1
                people.add(tuple(v.upper() for v in x[7:9]))
    expected=Counter((int(Path(r['report']).stem),r['committee_id'],r['day'].replace('-',''),Decimal(r['dollars']))
                     for r in table('the_12'))
    require(actual==expected and len(people)==20,'July receipts by date, first committee, dollars and report')
    print('All July receipt lines and the July group size match the seven original reports.')

    if not landed:return
    # Check the committee amounts. A later memo's date can differ from the first receipt.
    dates={2004604:'20260806',2044451:'20261030',2053194:'20261202',2026951:'20261016',
           2027137:'20261016',2027109:'20261016',2030243:'20261019',2032982:'20261020',
           2008793:'20260820',2021271:'20261014'}
    grand=Decimal(0)
    legal=Decimal(0)
    shares=Counter()
    for row in table('where_it')[:-1]:
        subtotal=Decimal(0)
        for url in row['reports'].split():
            n=int(Path(url).stem)
            day=dates.get(n,'20261015')
            if n==2044451:
                notice=[x for x in filed(n,day,b'F65') if len(x)>18 and x[18].upper()=='ANTHROPIC']
                require(len(notice)==2 and all(x[16]=='20261029' and Decimal(x[17])==3500 for x in notice),'October notice')
                subtotal+=sum(Decimal(x[17]) for x in notice)
                continue
            lines=filed(n,day)
            for x in lines:
                if len(x)<=24 or 'ANTHROPIC' not in x[23].upper() or 'PHILANTHROP' in x[23].upper():continue
                if n in (2026655,2026650):
                    if x[19] not in ('20260806','20260817','20260902') or 'ONE TEAM' not in x[43].upper():continue
                elif not '20260713'<=x[19]<='20260724':continue
                if n in (2025655,2026545,2025759,2025716) and x[0]!='SA11AI':continue
                if n==2053194:
                    require(x[19]=='20260715' and Decimal(x[20])==5000 and any(
                        y[2]==x[3] and y[19]=='20261029' and 'ONE TEAM' in y[6].upper() for y in lines),'October transfer')
                if n in (2032982,2008793):
                    memo=x[43].upper()
                    if 'LEGAL' in memo:legal+=Decimal(x[20])
                    shares[next(k for k in ('ONE TEAM','COTTON','SULLIVAN') if k in memo)]+=Decimal(x[20])
                subtotal+=Decimal(x[20])
        require(round(subtotal)==int(row['dollars']),'allocation '+row['receiver'])
        grand+=subtotal
    require(shares=={'ONE TEAM':Decimal('194892.55'),'COTTON':8500,'SULLIVAN':7000}
            and legal==Decimal('93711.56') and grand==Decimal('674892.55'),'NRSC and all destinations')
    print('All destination amounts match the reports, including the legal account and October shares.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--gifts',type=Path)
    ap.add_argument('--filings',type=Path)
    ap.add_argument('--write',action='store_true')
    ap.add_argument('--landed',action='store_true',help='also check reports in the allocation table')
    args=ap.parse_args()
    if args.landed and not args.filings:ap.error('--landed needs --filings')
    if args.gifts:senate(args.gifts,args.write)
    if args.filings:reports(args.filings,args.write,args.landed)
