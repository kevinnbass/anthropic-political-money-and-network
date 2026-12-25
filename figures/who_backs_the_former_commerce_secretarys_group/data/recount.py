"""Counts the names in both interviews again and looks for every backer on the group's own pages.
python3 -I data/recount.py FOLDER"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); S=[r['file'] for r in rd('sources.tsv')]
def text(f):
    t=(P/f).read_text(encoding='utf-8',errors='replace'); return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t))))
pb,np,r6,ro,ab=(text(f) for f in S[:5]); pb=pb[pb.find('Read the Full Transcript'):pb.find('Listen to this Segment')]; np=np[np.find('AYESHA RASCOE, HOST'):np.find('Transcript provided by NPR')]
for r in rd('tables/the_search.tsv'):
    a,b=np.count(r['name']),pb.count(r['name']); print(r['name'],a,b)
    if (str(a),str(b))!=(r['times_on_npr'],r['times_on_pbs']): bad.append(r['name'])
n=0
for r in rd('tables/the_backers.tsv'):
    for t,c in ((r6,'release_of_june_25'),(ro,'release_of_october'),(ab,'list_on_the_page_about')):
        if r[c]!='-':
            n+=1
            if r['backer'] not in t: bad.append(r['backer'])
print(n,'marks for the backers looked up')
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
