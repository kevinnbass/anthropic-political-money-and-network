"""Looks for the four passages in all eleven versions of the prospectus.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[(r['source_id'],r['what'],Path(sys.argv[1])/r['file']) for r in csv.DictReader(open(O/'sources.tsv',encoding='utf-8'),delimiter='\t')]; bad=[]
T={r['day']:r for r in csv.DictReader(open(O/'tables/seven_versions.tsv',encoding='utf-8'),delimiter='\t')}; n=0
K=[('accelerating_our_pace_of_development','accelerating our pace of development'),('does_not_describe_our_own_plans','does not describe our own model development or release timelines'),('considerable_safety_risk','could also pose a considerable safety risk'),('the_lawsuit','a putative class action was filed against us')]
for i,w,p in F:
    d=re.search('(June|July|August|September|October|November) \\d+, 2026',w)
    if 'prospectus' not in w and 'draft' not in w and 'version' not in w: continue
    x=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',p.read_text(encoding='utf-8',errors='replace')))); g=['yes' if k in x else 'no' for _,k in K]; print(d[0],len(x),'signs',g); n+=1; bad+=[d[0]] if g!=[T[d[0]][c] for c,_ in K] or len(x)<900000 else []
bad+=['number of versions'] if n!=11 else []
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
