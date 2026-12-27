"""Holds this page against its tables.  python3 -IB build/count.py --check"""
import csv,hashlib,re,runpy,shutil,subprocess,sys,tempfile
from datetime import datetime
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]
def ok(x,w):
    if not x: F.append(w)
rows=lambda n:list(csv.DictReader(open(O/'tables'/n,encoding='utf-8',newline=''),delimiter='\t'))
T=(O/'README.md').read_text(encoding='utf-8')
# ---- the references: 1, 2, 3 ... in the order of the post, each with one paper, none left over
R=rows('the_references.tsv'); S=rows('the_sentences.tsv'); seen=[]
for s in S:
    n=[int(x) for x in s['references'].split(',')]; ok(n==sorted(set(n)),'numbers of a sentence: '+s['sentence'][:50])
    for x in n:
        if x not in seen: ok(x==len(seen)+1,f'reference {x} comes too early or too late'); seen.append(x)
ok([int(r['number']) for r in R]==seen==list(range(1,len(R)+1)),'the list of references')
for r in R: ok(f"| {r['number']} | [{r['paper']}]({r['address']}) |" in T and r['address'].startswith('https://'),'the row of reference '+r['number'])
for s in S: ok(s['sentence'] in T,'a sentence of the post: '+s['sentence'][:60])
ok(f'## The {len(R)} references' in T,'the number of references')
# ---- the lobbyists
P=rows('all_122_papers.tsv'); G=rows('the_eight_and_the_seven.tsv'); A=[r for r in G if r['also_for_anthropic']=='yes']
ok(len(P)==122 and sum(r['client']=='Anthropic' for r in P)==80 and sum(r['client']!='Anthropic' for r in P)==42,'the 122 papers')
ok(len(G)==15 and len(A)==8,'the 15 and the eight'); ok(all(r['group_first_paper_filed']<r['anthropic_first_paper_filed'] for r in A),'all eight worked for the group first')
ok({r['lobbyist'] for r in A if '2026Q3' in r['quarters_on_reports_for_both']}=={'MJ Kenny','David Peluso','Leslie Zelenko'},'the three of today')
C=rows('clients_of_the_two_firms.tsv'); B=[r for r in C if r['both']=='1']; ok(len(C)==138 and len(B)==2,'the 138 clients')
N=rows('anthropics_firms.tsv'); W=[r for r in N if r['one_of_the_six_of_that_winter']=='yes']; ok(len(N)==9 and len(W)==6 and sum(r['also_a_firm_of_the_group']=='yes' for r in W)==2,'the six firms of the winter')
D={r['company']:int(r['of_the_15']) for r in rows('other_ai_companies.tsv')}; ok(D=={'Google':2,'Meta':2,'Amazon':2,'OpenAI':0},'the other AI companies')
t=[datetime.fromisoformat(r['filed_washington_time']) for r in P if 'c86e7052' in r['address'] or '53c96e3d' in r['address']]; ok(len(t)==2 and [x.strftime('%H:%M') for x in sorted(t)]==['12:37','12:40'],'the two reports of October')
# ---- the figure: 69 rows, the sums that the page repeats, and its page drawn again
L=rows('the_69_links.tsv'); ok([int(r['n']) for r in L]==list(range(1,70)),'the 69 rows'); U={r['n']:r['usd'] for r in L}
ok(int(U['8'])==2948728+9780872 and round(100*int(U['8'])/(10111501+5235582))==83,"Coefficient Giving's share of the group's gifts"); ok(U['1']=='40000000' and U['2']=='43000000','the 40 and the 43 million')
with tempfile.TemporaryDirectory() as d:
    d=Path(d); (d/'build').mkdir(); (d/'tables').mkdir()
    for n in ('draw_figure.py','links_in.tsv'): shutil.copy(O/'build'/n,d/'build'/n)
    r=subprocess.run([sys.executable,'-IB',str(d/'build'/'draw_figure.py')],capture_output=True,text=True); ok(r.returncode==0,'draw_figure.py: '+r.stderr[-200:])
    ok((d/'build'/'figure.html').read_bytes()==(O/'build'/'figure.html').read_bytes(),"the figure's page"); ok((d/'tables'/'the_69_links.tsv').read_bytes()==(O/'tables'/'the_69_links.tsv').read_bytes(),"the figure's table")
# ---- every file as it was put here
for l in (O/'MANIFEST.sha256').read_text().splitlines():
    h,n=l.split('  ',1); ok((O/n).is_file() and hashlib.sha256((O/n).read_bytes()).hexdigest()==h,'changed: '+n)
print('\n'.join(F)); print('count: '+('PASS' if not F else 'FAIL')); sys.exit(bool(F))
