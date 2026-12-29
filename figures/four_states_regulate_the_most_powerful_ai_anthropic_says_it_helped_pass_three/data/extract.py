"""Re-extract the four lines and comparison from local sources. No network.
Usage: python3 -IB data/extract.py PAPERS POST.txt
PAPERS holds S1, S4 and S12. For S12 use the HTML file at the cited
revision or the GitHub file view containing that file's rawLines.
"""
from pathlib import Path
import sys, ast, csv, re, json, hashlib, subprocess, io
from xml.etree import ElementTree as ET
from PIL import Image
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / 'tables'

def read(p):
    with p.open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))

def write(name, records):
    with (T / (name + '.tsv')).open('w', encoding='utf-8', newline='') as f:
        out=csv.DictWriter(f, fieldnames=list(records[0]), delimiter='\t',
                           quoting=csv.QUOTE_NONE, quotechar=None, lineterminator='\n')
        out.writeheader()
        out.writerows(records)

def run(*args):
    return subprocess.check_output(list(map(str, args)))

def plain(text):
    return ' '.join(text.replace('’', "'").split())

def require(condition, msg):
    if not condition:
        raise ValueError(msg)

def digest(s):
    return hashlib.sha256(s).hexdigest()

def lines_in_view(d):
    if isinstance(d,dict):
        if 'rawLines' in d:
            return d['rawLines']
        for v in d.values():
            lines=lines_in_view(v)
            if lines:
                return lines

def revenue(p, src, name):
    raw=p.read_bytes()
    if digest(raw)!=src['sha256_of_the_saved_file']:
        script=re.search(rb'<script type="application/json" data-target="react-app.embeddedData">(.*?)</script>',raw)
        raw=('\n'.join(lines_in_view(json.loads(script[1])))+'\n').encode()
    require(digest(raw)==src['sha256_of_the_saved_file'], 'Wrong Ledger revision')
    page=raw.decode()
    row=next(r for r in re.findall('<tr>(.*?)</tr>',page,re.S) if r.startswith(f'<th scope="row">{name}</th>') and '424b4.htm' in r)
    cell=re.findall(r'<td>(.*?)</td>',row,re.S)[-1]
    phrase=re.sub('<[^>]+>', '', cell)
    m=re.fullmatch(r'\$([\d.]+) billion in (\d{4})',phrase)
    write('revenue', [dict(company=name, year=m[2], dollars=int(Decimal(m[1])*10**9),
                      text=phrase, source_id=src['source_id'], column='Revenue', address=src['address'])])

def crops(p, src, q, mark):
    require(digest(p.read_bytes())==src['sha256_of_the_saved_file'], 'Wrong report')
    first,last=map(int,re.search(r'pages (\d+) and (\d+)',q['who']).groups())
    xml=ET.fromstring(run('pdftotext','-f',first,'-l',last,'-bbox',p,'-'))
    words=[]
    for n,page in enumerate(xml.findall('.//{*}page'),first):
        for w in page.findall('.//{*}word'):
            words.append((n,w.text,*[float(w.get(k)) for k in ('xMin','yMin','xMax','yMax')]))
    wanted=q['words'].split()
    # Drop page furniture by picking the exact quoted words, in order.
    i=next(i for i in range(len(words)) if [plain(w[1]) for w in words[i:i+4]]==wanted[:4])
    groups=[]
    for token in wanted:
        for _ in range(5):
            if plain(words[i][1])==token:
                break
            i+=1
        w=words[i]
        require(plain(w[1])==token, 'Quotation not in report')
        # Keep the printed line breaks, with one further cut just after "pass".
        if not groups or w[0]!=groups[-1][-1][0] or w[3]!=groups[-1][-1][3] or groups[-1][-1][1]==mark.split()[-1]:
            groups.append([])
        groups[-1].append(w)
        i+=1
    results=[]
    scale=8
    for j,g in enumerate(groups,1):
        n=g[0][0]
        x=int(g[0][2]*scale)-3
        y=round(g[0][3]*scale)
        width=round(g[-1][4]*scale)+5-x
        height=round((g[0][5]-g[0][3])*scale)
        fn=f'report-{n}-{j}.png'
        b=run('pdftoppm','-f',n,'-l',n,'-singlefile','-png','-r',scale*72,
              '-x',x,'-y',y,'-W',width,'-H',height,p)
        im=Image.open(io.BytesIO(b)).convert('RGB')
        im.save(ROOT/'data'/fn)
        s=' '.join(w[1] for w in g)
        results.append(dict(source_id=q['source_id'],quote=q['id'],page=n,file=fn,
            dpi=scale*72,x=x,y=y,width=width,height=height,marked='yes' if s==mark else 'no',
            words=s,sha256=digest((ROOT/'data'/fn).read_bytes())))
    require(len(results)==4 and sum(r['marked']=='yes' for r in results)==1,'Unexpected line breaks')
    write('report_lines',results)

def main(folder,post):
    sources={r['source_id']:r for r in read(ROOT/'sources.tsv')}
    file=lambda sid: folder/sources[sid]['file']
    q=read(T/'quotations.tsv')[0]
    names=read(T/'who_stood_where.tsv')
    crops(file(q['source_id']),sources[q['source_id']],q,names[0]['words'])
    revenue(file('S12'),sources['S12'],names[0]['who'])
    # The earlier New York definition concerned the developer's aggregate compute costs.
    old=run('pdftotext','-layout',file('S4'),'-').decode()
    old=plain(re.sub(r'(?m)^ *\d{1,2} +','',old))
    phrase=re.search('has spent over (one hundred) million dollars in compute costs in aggregate in training frontier models',old)
    require(phrase and 'five hundred million' not in old,'Wrong earlier text')
    write('previous_law',[dict(state=sources['S4']['what'].split(',')[0],source_id='S4',
         text=phrase[0],compute_dollars={'one hundred':100}[phrase[1]]*10**6,
         inspected_sha256=digest(file('S4').read_bytes()))])
    rule=(ROOT/'data'/'the_rule.py').read_text()
    names=ast.literal_eval(re.search(r'names = (.*)',rule)[1])
    write('states',[dict(state=k, abbreviation=v.upper()) for k,v in names.items()])
    post_text=post.read_text()
    date=re.search(r'through (\w+\. \d+, \d{4})',post_text)[1]
    missing=re.search(r'For (\d+) state bills', (ROOT/'LIMITS.md').read_text())[1]
    write('scope',[dict(through=date,source='Draft reference [2]',missing_texts=missing,
          missing_source='LIMITS.md',first_year=re.search(r'Since (\d{4}), lawmakers',post_text)[1])])

if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
