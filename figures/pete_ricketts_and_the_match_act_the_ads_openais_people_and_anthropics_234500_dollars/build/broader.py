"""A separate employer screen across electronic reports. Outputs contain committee IDs only."""
import csv, sys, sqlite3, zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from itertools import groupby

def scan(archive,lo,hi):
    db=sqlite3.connect((archive/'index.sqlite').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    sql="""SELECT day, member, filer_id, file_number FROM filings
      WHERE cov_through>='20250101' AND base_form IN ('F3','F3X','F3P')
      AND filer_id NOT IN ('C00401224','C00694323')
      GROUP BY filer_id,cov_from HAVING max(file_number) ORDER BY day"""
    for day,group in groupby(db.execute(sql),lambda t:t[0]):
        if not lo<=day<hi:
            continue
        with zipfile.ZipFile(archive/(day+'.zip')) as z:
            for _,member,cid,report in group:
                with z.open(member) as h:
                    tail=b''
                    while True:
                        buf=h.read(2000000)
                        data,_,tail=(tail+(buf or b'\n')).rpartition(b'\n')
                        if b'anthropic' in data.lower():
                            for row in data.split(b'\n'):
                                if b'anthropic' not in row.lower():
                                    continue
                                f=[v.strip().strip('"').strip() for v in row.decode('latin1').split('\x1c')]
                                if (len(f)<24 or not f[0].startswith('SA') or f[5]!='IND' or
                                    'X' in f[41:43] or not f[23].casefold().startswith('anthropic') or
                                    not '20250101'<=f[19]<='20261123'):
                                    continue
                                money=Decimal(f[20] or '0')
                                if abs(money)>=500:
                                    yield ('before' if f[19]<'20260413' else 'after',cid,report,f[0]),money
                        if not buf:
                            break

def write(archive):
    totals=defaultdict(Decimal)
    for key,money in scan(archive,'20250101','20270101'):
        totals[key]+=money
    print('period','fec_number','report','form','dollars','address',sep='\t')
    for key in sorted(totals):
        print(*key,totals[key],'https://docquery.fec.gov/dcdev/posted/'+str(key[2])+'.fec',sep='\t')

if __name__=='__main__':
    write(Path(sys.argv[1]))
