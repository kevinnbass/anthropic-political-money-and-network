"""Check the self-contained entry. With --papers, also reconstruct from the original reports."""
from pathlib import Path
import csv,sys,hashlib,argparse,subprocess,re
from decimal import Decimal as D
E=Path(__file__).resolve().parents[1]
def check(test,msg):
 if not test:raise SystemExit('count: FAIL — '+msg)
def rows(k):return list(csv.DictReader((E/k).open(),delimiter='\t'))
def table(k):return rows('tables/'+k+'.tsv')
def total(rows,key):return sum(D(x[key]) for x in rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
args=argparse.ArgumentParser()
args.add_argument('--check',action='store_true');args.add_argument('--papers');args=args.parse_args()
g=table('gifts');m=table('allocations');a=table('annual');p=table('repayments');r=table('reports');loans=table('loans')
cols=['P2022','G2024','race2030','PAC']
check(len(g)==len({i['receipt'] for i in g})==7 and len(m)==len({x['memo_line'] for x in m})==28,'receipt and memo counts')
for i in g:
 linked=[v for v in m if v['receipt']==i['receipt']]
 check(total(linked,'share')==D(i['gift'])==sum(D(i[k])for k in cols),'gift split '+i['receipt'])
 for k in cols:
  sub=[v for v in linked if v['purpose']==k or (k=='race2030' and v['purpose'].endswith('2030'))]
  check(total(sub,'share')==D(i[k]),'purpose '+k)
check([total(g,k)for k in ['gift']+cols]==[91000,19500,23100,22600,25800],'gift totals')
debt=[x for x in m if 'DEBT RETIREMENT' in x['memo']]
check(len(debt)==14 and total(debt,'share')==42600 and total([i for i in debt if i['transfer_line']=='1994330:26'],'share')==5800 and total([i for i in debt if i['transfer_date']>'2026-06-24'],'share')==30200,'debt amounts by date')
quarters=table('fund')
check(len(quarters)==2 and [int(i['distinct_name_pairs']) for i in quarters]==[142,185],'individuals')
for i in quarters:
 check(int(i['matching_gifts'])==int(i['among_seven'])+int(i['other_matching_gifts']),'matching gifts')
 check(D(i['P2022'])==2900 and D(i['G2024'])==3300 and int(i['among_seven'])==3,'comparison amounts')
check(total(quarters,'other_matching_gifts')==20,'other gifts')
for q,amount in zip(quarters,[31000,60000]):
 check(total([i for i in g if q['start']<=i['date']<=q['end']],'gift')==amount,'gift dates')
june=[i for i in r if i['end']==quarters[0]['end']]
check(len([i for i in loans if i['as_of']==quarters[0]['end']])==24,'June loans')
check(total(june,'owed_candidate')==D('19952535.69') and total(june,'other_debt')==D('398387.23'),'June creditors')
check(total([i for i in debt if i['transfer_date']<=quarters[0]['end']],'share')==12400,'June allocations')
c,=table('cash')
check(D(c['opening_cash'])-D(c['disbursements'])+D(c['candidate_repayment'])==D(c['opening_less_other_net'])==D('218268.75'),'opening cash')
for i in table('transfer_detail'):
 check(sum(D(i[k])for k in ('seven','other_IND','PAC','other'))==D(i['signed_memos']),'supporting entries '+i['transfer'])
 check(total([x for x in m if x['transfer_line']==i['transfer']],'share')==D(i['seven']),'parent transfer')
for i in table('debt_sources'):check(D(i['positive'])+D(i['negative'])==D(i['signed']),'signed receipts')
check(len(p)==9 and total(p,'amount')==2010000 and total([x for x in p if x['date']<g[0]['date']],'amount')==1900000,'repayment history')
for x in rows('data/itoth.tsv'):
 if x['tran_id'].startswith('SB19'):
  match=[v for v in p if v['filing'].startswith(x['file_num']+':') and v['transaction']==x['tran_id']]
  check(len(match)==1 and D(match[0]['amount'])==D(x['transaction_amt']),'bulk SB19')
for x in rows('data/weball.tsv'):
 y=x['cycle']
 ann=[v for v in a if v['campaign']==y]
 check(total(ann,'lent')==D(x['cand_loans']),'principal '+y)
 check(total([i for i in a if int(y)-1<=int(i['year'])<=int(y)],'repaid')==D(x['cand_loan_repay']),'cycle payments '+y)
 for i in ann:
  check(D(i['repaid'])==total([v for v in p if v['campaign']==y and v['date'][:4]==i['year']],'amount'),'annual repayments')
 sub=[i for i in r if i['campaign']==y]
 check(total(ann,'lent')-total(ann,'repaid')==D(sub[-1]['owed_candidate']),'outstanding principal')
 for i in sub:
  v=[b for b in loans if b['campaign']==y and b['as_of']==i['end']]
  check(total(v,'balance')==D(i['owed_candidate']),'schedule C '+i['report'])
  check(D(i['candidate_repayments'])==total([z for z in p if z['campaign']==y and i['start']<=z['date']<=i['end']],'amount'),'line 19 '+i['report'])
  if i['end']>='2026-06':
   d=[b for b in table('vendors') if b['campaign']==y and b['as_of']==i['end']]
   check(total(d,'balance')+total(v,'balance')==D(i['total_debt']),'C + D '+i['report'])
check(total(a,'lent')==D('21962535.69') and total(a,'repaid')==total(p,'amount'),'loan totals')
for name in ['README.md','LIMITS.md']:
 for link in re.findall(r'\]\(([^)]+)\)',(E/name).read_text()):
  if not link.startswith('https://'):check((E/link).is_file(),'missing '+link)
print('Seven gifts, 28 allocations, nine payments and both campaigns reconcile.',flush=True)
if args.papers:subprocess.run([sys.executable,'-IB',str(E/'data/extract.py'),args.papers],check=True)
subprocess.run([sys.executable,'-IB',str(E/'build/draw_card.py')],check=True)
manifest=(E/'MANIFEST.sha256').read_text().splitlines()
known=set()
for row in manifest:
 h,n=row.split('  ',1);known.add(n);check(digest(E/n)==h,'digest '+n)
check(known=={str(i.relative_to(E))for i in E.rglob('*')if i.is_file() and i.name!='MANIFEST.sha256' and '__pycache__' not in i.parts},'manifest coverage')
print('count: PASS')
