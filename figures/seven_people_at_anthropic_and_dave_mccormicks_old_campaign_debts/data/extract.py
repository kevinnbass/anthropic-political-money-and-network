"""Rebuild the public tables from original filings and two public FEC bulk extracts."""
from pathlib import Path
import csv,io,sys,json,hashlib,zipfile,re
from collections import Counter,defaultdict
from datetime import datetime,date
from decimal import Decimal as D
E=Path(__file__).resolve().parents[1]
A,B,J,H='C00800623 C00851980 C00852012 C00851998'.split()
years={A:'2022',B:'2024'}
def read(p):
 return list(csv.DictReader((E/p).open(encoding='utf8'),delimiter='\t'))
def day(d,fmt='%Y%m%d'):return datetime.strptime(d,fmt).date().isoformat()
def tab(h,rs):
 s=io.StringIO();w=csv.writer(s,delimiter='\t',lineterminator='\n');w.writerow(h.split());w.writerows(rs);return s.getvalue()
def load(folder):
 src=read('sources.tsv')
 paths=json.load(sys.stdin) if folder=='-' else {}
 for s in src:
  name=s['file'];p=E/name if name.startswith('data/') else Path(paths.get(name,Path(folder)/name))
  b=p.read_bytes()
  assert hashlib.sha256(b).hexdigest()==s['sha256'],name
  if name.endswith('.fec'):
   yield name[:-4],{i:[x.strip(' "') for x in line.rstrip(b'\r').decode('utf8','replace').split('\x1c')] for i,line in enumerate(b.split(b'\n'),1) if line}
  elif s['id']=='S7':
   cm={x[0]:x for x in (v.decode('latin1').split('|') for v in zipfile.ZipFile(p).read('cm.txt').splitlines())}
   assert cm[J][8]=='J' and cm[H][8]=='D' and cm[H][13]=='MCCORMICK'
   assert cm[A][14]==cm[B][14]=='S2PA00661'
  elif s['id']=='S2':
   assert all(k in b for k in (b'2025-12-17',b'McCormick',b'cloud infrastructure service',b'Remote Access Security Act'))
  elif s['id']=='S9':
   assert 'Contributions can be designated for debt retirement only if net debt exists' in re.sub(r'\s+',' ',re.sub('<[^>]*>','',b.decode()))
def make(folder):
 reports=dict(load(folder));out={}
 def put(name,h,rs):out[name+'.tsv']=tab(h,rs)
 tx={f'{n}:{i}':r for n,t in reports.items() for i,r in t.items() if r[0].startswith(('SA','SB')) and len(r)>40}
 # The receipt is counted once. Match memo allocations by transaction stem, date and name in memory.
 gifts={k:r for k,r in tx.items() if r[0]=='SA11AI' and r[1]==J and r[42]!='X' and r[5]=='IND' and r[23] in ('ANTHROPIC','ANTHROPIC PBC')}
 people={tuple(r[7:9]) for r in gifts.values()}
 assert len(people)==len(gifts)==7
 for r in tx.values():
  if tuple(r[7:9]) in people and r[19]>='20250101':
   assert not r[0].startswith(('SB20','SB28')) and D(r[20] or 0)>=0 and not re.search('REDESIG|REATTRIB|REFUND',' '.join(r[42:]),re.I)
 gr=[];memos=[];target=set()
 for k,r in sorted(gifts.items(),key=lambda x:x[1][19]):
  amounts=Counter();dates=set()
  for l,b in tx.items():
   if b[0]!='SA12' or b[42]!='X' or b[2].split('.')[1:2]!=r[2].split('.')[1:2] or b[19]!=r[19] or b[7:9]!=r[7:9]:continue
   n=l.split(':')[0]
   (i,p),=[(i,x) for i,x in reports[n].items() if x[0]=='SA12' and x[2]==b[3]]
   assert p[6]=='TEAM MCCORMICK' and p[25]==J and not p[42]
   assert ('DEBT RETIREMENT' in b[43])==(b[17] in ('P2022','G2024'))
   dest=b[17] or 'PAC'
   assert b[1]=={'P2022':A,'G2024':B,'P2030':B,'G2030':B,'PAC':H}[dest]
   amounts[dest]+=D(b[20]);dates.add(day(p[19]));target.add(l)
   memos.append([day(r[19]),k,dest,b[20],l,b[2],day(p[19]),f'{n}:{i}',p[2],p[20],b[43]])
  assert sum(amounts.values())==D(r[20]) and len(dates)==1
  gr.append([day(r[19]),k,r[2],r[23],r[20],amounts['P2022'],amounts['G2024'],amounts['P2030']+amounts['G2030'],amounts['PAC'],dates.pop()])
 # Compare only the two campaign entries, without disclosing other contributors.
 assert all(r[17:19]==['',''] and r[42:44]==['',''] for r in gifts.values())
 pair=sorted([('P2022',max(row[5] for row in gr)),('G2024',max(row[6] for row in gr))])
 grouped=defaultdict(list)
 def matchkey(v):return (v[2].split('.')[1],v[19],*v[7:9])
 for n in ('1994330','1994332','2023982','2023986'):
  parents={v[2] for v in reports[n].values() if v[0]=='SA12' and not v[42] and v[25]==J}
  for v in reports[n].values():
   if v[0]=='SA12' and v[42]=='X' and v[3] in parents and 'DEBT RETIREMENT' in v[43]:
    grouped[matchkey(v)].append((v[17],D(v[20])))
 fund=[]
 for n in ('1994328','2023983'):
  hdr=reports[n][2]
  individuals=[v for v in reports[n].values() if v[0]=='SA11AI' and v[5]=='IND' and not v[42] and D(v[20])>0]
  matches=[v for v in individuals if sorted(grouped[matchkey(v)])==pair]
  others=[v for v in matches if tuple(v[7:9]) not in people]
  fund.append([n,day(hdr[13]),day(hdr[14]),len(individuals),len({tuple(v[7:9]) for v in individuals}),
               pair[1][1],pair[0][1],len(matches),len(matches)-len(others),len(others)])
 put('fund','report start end positive_individual_receipts distinct_name_pairs P2022 G2024 matching_gifts among_seven other_matching_gifts',fund)
 put('gifts' ,'date receipt transaction employer gift P2022 G2024 race2030 PAC transferred',gr)
 put('allocations','gift_date receipt purpose share memo_line memo_id transfer_date transfer_line transfer_id net_transfer memo',memos)
 details=[]
 for k,b in tx.items():
  if not (b[0]=='SA12' and b[25]==J and b[1] in (A,B,H) and not b[42] and ('DEBT RETIREMENT' in b[43] or (b[1]==H and b[19] in {v[9].replace('-','')for v in gr}))):continue
  n=k.split(':')[0]
  group=Counter();count=0
  for i,x in reports[n].items():
   if x[0]=='SA12' and x[3]==b[2] and x[42]=='X':
    group['seven' if f'{n}:{i}' in target else ('individuals' if x[5]=='IND' else 'PAC' if x[5]=='PAC' else 'other')]+=D(x[20])
    count+=1
  sent,sid='',''
  if b[1]==H:
   (sent,sid),=[(s,r[24])for s,r in tx.items() if r[0]=='SB22' and r[1]==J and r[6]=='PENNSYLVANIA HONOR' and r[19:21]==b[19:21]]
  details.append([day(b[19]),b[17] or 'PAC',k,b[20],count,group['seven'],group['individuals'],group['PAC'],group['other'],sum(group.values()),sent,sid,b[1]])
 put('transfer_detail','date purpose transfer net memo_count seven other_IND PAC other signed_memos Honor_outgoing Honor_id_sent receiver_id',sorted(details))
 receipts=[];pays=[];loans=[];vendors=[];sources=defaultdict(Counter);xfers=[];team={};incoming=defaultdict(list)
 for n,t in reports.items():
  f=t[2];cid=f[1]
  if cid==J:
   for i,r in t.items():
    if r[0]=='SB22' and r[24] in years and not r[41]:team[r[24],day(r[19])]=(r[20],f'{n}:{i}')
  if cid not in years:continue
  y=years[cid];end=day(f[16]);balance=other=paid=D(0)
  for i,r in t.items():
   loc=f'{n}:{i}'
   if r[0]=='SC/10':
    assert r[6:8]==['MCCORMICK','DAVE']
    balance+=D(r[20])
    loans.append([y,end,loc,r[2],r[16],day(r[21]),*r[18:21],D(r[18])-D(r[19])-D(r[20])])
   if r[0]=='SD10':
    other+=D(r[19] or 0)
    if end in ('2026-06-30','2026-09-30'):vendors.append([y,end,loc,r[4],r[2],*r[16:20]])
   if r[0]=='SB19A':
    assert r[7:9]==['MCCORMICK','DAVE'] and r[22]=='REPAYMENT OF LOAN' and not r[41]
    paid+=D(r[20]);pays.append([day(r[19]),y,r[17],r[20],loc,r[2]])
   if r[0] in ('SA12','SA15') and r[25]==J and not r[42]:
    incoming[cid,day(r[19])].append((loc,r[17],D(r[20])))
   if end<'2025' or not r[0].startswith(('SA11','SA12')) or 'DEBT RETIREMENT' not in r[43]:continue
   if r[0]=='SA12' and r[42]=='X':kind='Memo shares'
   elif r[0]=='SA12':kind='Net transfers'
   elif not r[42]:kind='Direct'
   else:continue
   group=('Seven' if loc in target else r[5]) if kind!='Net transfers' else r[6]
   c=sources[(y,r[17],kind,group,n)]
   c['positive' if D(r[20])>=0 else 'negative']+=D(r[20]);c['rows']+=1
  assert paid==D(f[48])==D(f[50]),n
  if end>='2025':assert balance+other==D(f[31]),n
  receipts.append([y,day(f[15]),end,n,f[0],f[57],f[45],f[40],f[48],balance,other,f[31],f[61]])
 put('reports','campaign start end report form opening_cash receipts new_candidate_loans candidate_repayments owed_candidate other_debt total_debt closing_cash',sorted(receipts))
 put('loans','campaign as_of line id election issued principal cumulative_as_filed balance unexplained_difference',sorted(loans))
 put('vendors','campaign as_of line creditor id opening incurred paid balance',sorted(vendors))
 put('debt_sources','campaign election measure source report entries positive negative signed',[[*k,c['rows'],c['positive'],c['negative'],c['positive']+c['negative']]for k,c in sorted(sources.items())])
 for r in read('data/itoth.tsv'):
  cid=r['cmte_id'];dt=day(r['transaction_dt'],'%m%d%Y');amt=r['transaction_amt'];loc=r['file_num']+':'+r['tran_id']
  if cid==J:team[r['other_id'],dt]=(amt,loc)
  else:
   assert r['other_id']=='S2PA00661' and r['tran_id'].startswith('SB19')
   match=[p for p in pays if p[4].split(':')[0]==r['file_num'] and p[5]==r['tran_id']]
   if match:assert match[0][0]==dt and D(match[0][3])==D(amt)
   else:pays.append([dt,years[cid],r['transaction_pgi'],amt,r['file_num']+':bulk',r['tran_id']])
 for (cid,dt),(amount,loc) in team.items():
  received=incoming.get((cid,dt)) or (incoming.get((cid,'2024-09-18')) if dt=='2024-09-19' else []) or []
  net=sum(a for _,_,a in received)
  if dt>='2025':assert net==D(amount),(cid,dt,net,amount)
  elif received:assert int(net)==int(amount)
  xfers.append([dt,years[cid],amount,'whole dollars' if dt<'2025' else 'cents',loc,net if received else '',', '.join(l+' '+e+' '+str(a)for l,e,a in received)])
 put('team','sent campaign amount precision sender_line_or_id received receiver_lines',sorted(xfers))
 for p in pays:
  d=date.fromisoformat(p[0]);same=[];near=[]
  for r in sorted(xfers):
   if p[1]!=r[1]:continue
   dt=date.fromisoformat(r[0]);s=r[0]+' $'+r[2]
   if dt.isocalendar()[:2]==d.isocalendar()[:2]:same.append(s)
   if abs((dt-d).days)<=8:near.append(s)
  p.extend([' | '.join(same) or 'none',' | '.join(near) or 'none'])
 put('repayments','date campaign election amount filing transaction same_week_team within_8_days_team',sorted(pays))
 annual=[]
 for yr in range(2021,2027):
  for y in years.values():
   # Use the first appearance of each loan. Later reports reduce the second Friends principal.
   first={}
   for r in sorted(loans): 
    if r[0]==y:first.setdefault(r[3],r)
   principal=sum(D(r[6]) for r in first.values() if int(r[5][:4])==yr)
   payments=sum(D(p[3]) for p in pays if int(p[0][:4])==yr and p[1]==y)
   annual.append([yr,y,principal,payments])
 put('annual','year campaign lent repaid',annual)
 q=tx['1994330:26'];r=tx['1994330:95']
 f=reports['1994330'][2]
 assert D(f[56])-D(f[48])==D(f[46]) and D(f[54])+D(f[55])==0
 put('cash','committee start end opening_cash disbursements candidate_repayment other_net_disbursements opening_less_other_net',[
  [q[1],day(f[15]),day(f[16]),f[57],f[56],f[48],f[46],D(f[57])-D(f[46])]])
 put('excerpts' ,'line schedule date party amount words',[
 ['1994330:26',q[0],day(q[19]),q[6],q[20],q[43]],
 ['1994330:95',r[0],day(r[19]),r[7]+' / '+r[8],r[20],r[22]]])
 # Display forms from filed labels and the bill as introduced.
 put('labels','field text source',[
 ['senator',(r[8]+' '+r[7]).title().replace('Mcc','McC'),'1994330:95'],
 ['joint',q[6].title().replace('Mcc','McC'),'1994330:26'],
 ['pac',reports['1999922'][2][2].title(),'1999922:2'],
 ['employer',gr[0][3].title(),gr[0][1]],
 ['bill','S. 3519','S2'],['introduced','2025-12-17','S2'],
 ['committee22',reports['1994330'][2][2].title().replace('Mcc','McC').replace('For','for'),'1994330:2'],
 ['committee24',reports['1994332'][2][2].title().replace('Mcc','McC').replace('Of','of'),'1994332:2']])
 return out
if __name__=='__main__':
 for name,s in make(sys.argv[1]).items():
  path=E/'tables'/name
  if '--write' in sys.argv:path.write_text(s)
  else:assert path.read_text()==s,name
 print('source reconstruction: PASS')
