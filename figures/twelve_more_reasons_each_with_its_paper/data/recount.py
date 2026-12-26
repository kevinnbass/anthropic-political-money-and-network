"""Counts the words that this page counts.  python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; Z=Path(sys.argv[1]); L=list(csv.DictReader(open(O/'sources.tsv',encoding='utf-8'),delimiter='\t')); bad=0
def rd(a): return re.sub(r'\s+',' ',html.unescape((Z/[r['file'] for r in L if a in r['address']][0]).read_text(encoding='utf-8',errors='replace')))
for what,a,w,n in (('"safety" in S. 3150','BILLS-119s3150is','safety',0),('"priority" in S. 3150','BILLS-119s3150is','priority',3),('the sentence in the rules of January','20260120-constitution','positions of official scientific or government bodies',1),('the sentence in the rules of December 21','20261221-constitution','positions of official scientific or government bodies',0),('the shares with one vote, in the prospectus','424b4','7,730,103,996',None)):
    k=len(re.findall(re.escape(w),rd(a),re.I)); ok=k==n if n is not None else k>0; print(what+':',k,ok); bad+=not ok
print('recount: PASS' if not bad else 'recount: FAIL'); sys.exit(bool(bad))
