"""Rebuild the display tables and source excerpts from the saved papers, offline.
python3 -IB build/evidence.py PAPERS [--write]
"""
from pathlib import Path
from hashlib import sha256
from datetime import date, datetime

from xml.etree import ElementTree as ET
import csv, os, tempfile, io, subprocess, sys, re, zipfile, html
from PIL import Image
O=Path(__file__).resolve().parents[1]
T=O/'tables'

def read(path):
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))

def generate(folder):
    src={s['source_id']:s for s in read(O/'sources.tsv')}
    paths={k:folder/s['file'] for k,s in src.items()}
    for k,p in paths.items():
        if sha256(p.read_bytes()).hexdigest()!=src[k]['sha256_of_the_saved_file']:
            raise ValueError('Source hash mismatch '+k)
    out={}
    def save(name,columns,rows):
        out[name+'.tsv']=('\n'.join('\t'.join(map(str,r)) for r in [columns.split(),*rows])+'\n').encode()
    def paragraphs(key):
        with zipfile.ZipFile(paths[key]) as doc:
            body=doc.read('word/document.xml').decode()
        return [html.unescape(re.sub('<[^>]+>','',p)).strip() for p in body.replace('<w:br/>','</w:p>').split('</w:p>')]
    def txt(key):
        return re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',paths[key].read_text()))
    def pdf(key,*opts):
        return subprocess.check_output(['pdftotext',*map(str,opts),str(paths[key]),'-']).decode()
    bills=read(T/'the_four_bills.tsv')
    a,b,c,d=bills
    other=read(T/'left_out.tsv')[-1]
    qs={r['id']:r for r in read(T/'quotations.tsv')}
    ant,net=qs['Q2']['who'],qs['Q1']['who']
    names=[(html.unescape(n),src['S2']['saved'],'S2') for n in re.findall('itemid="[^"]+/membership/[^"]+" content="([^"]+)"',paths['S2'].read_text())]
    assert ant in [r[0] for r in names]
    save('members','name listed source',names)
    announcement=re.search(r'(\w+ \d+, \d{4}) \| Member Announcements',txt('S1'))[1]
    title=(O/'README.md').read_text().splitlines()[0][2:]
    save('identity','title company group announced release listed roster reporter clerk legislature',[(title,ant,net,announcement,'S1',src['S2']['saved'],'S2',src['S10']['what'].split(',')[0],src['S5']['what'].split(', ')[1],src['S7']['what'].split(',')[0])])
    # Extract outcomes by bill from the two state histories and the California data.
    history=paths['S15'].read_text().splitlines()
    assert paths['S15']==paths['S22']
    def approval(r):
        match,=[l.split('\t') for l in history if l.split('\t')[0].endswith(r['bill'].replace(' ',''))
                and 'Approved by the Governor' in l]
        return date.fromisoformat(match[2].split()[0]).isoformat()
    ne=re.search(r'(\w+ \d+, \d{4}) Indefinitely postponed',txt('S6'))[1]
    il=re.search(r'(\d+/\d+/\d+) Senate Governor Approved',txt('S11'))[1]
    outcomes=[approval(a),datetime.strptime(ne,'%b %d, %Y').date().isoformat(),
              datetime.strptime(il,'%m/%d/%Y').date().isoformat(),approval(d)]
    timeline=[(datetime.strptime(announcement,'%B %d, %Y').date().isoformat(),ant,'new member','S1')]
    for r,day in zip(bills,outcomes):
        event='died' if r==b else 'signed'
        assert r['what_became_of_it']==event+' on '+date.fromisoformat(day).strftime('%B %-d, %Y')
        timeline.append((day,r['bill'],event,r['source_of_that']))
    timeline.append((src['S2']['saved'],ant,'still listed','S2'))
    save('timeline','date label event source',timeline)
    doc=paragraphs('S3')
    s=' '.join(doc)
    q=qs['Q2']['words']
    assert q in s and 'TechNet jointly write' in s and 'may not have had time to update' in s
    joint=next(l for l in doc if l.startswith(a['bill']+' should focus')).split('—')[0]
    with zipfile.ZipFile(paths['S3']) as z:
        assert datetime.strptime(a['anthropic_day'],'%B %d, %Y').date().isoformat() in z.read('docProps/core.xml').decode()
    npr=paths['S10'].read_text()
    concern=npr.split('AI safety compliance ')[1].split(',')[0]
    pub=re.search(r'Published (\w+ \d+, \d{4})',npr)[1]
    save('passages','bill who text mark day source',[
         (a['bill'],ant,q,q[q.index('pass'):],a['anthropic_day'],'S3'),
         (a['bill'],qs['Q3']['who'],joint,joint.split('on ')[-1].split(',')[0],a['technet_day'],'S3'),
         (c['bill'],net,concern,concern,pub,'S10')])
    senate=paragraphs('S12')
    verified=datetime.strptime(d['anthropic_day'],'%B %d, %Y').strftime('%-m/%-d/%y')
    assert sum('Verified'+verified in l for l in senate)==2
    floor=re.search(r'(\d+/\d+/\d+) \d+:\d+:\d+',' '.join(senate))[1]
    assert 'AI Auditor Registry' in ' '.join(senate)
    assert 'annual independent third-party audits' in txt('S11')
    assert 'public safety and child protection plan' in pdf('S23','-layout')
    assert 'clearly and conspicuously publish on its internet website a frontier AI framework' in s
    assert 'removes all of the language' in pdf('S23','-layout')
    # Six-word editorial summaries tied to the specified provisions.
    topics=['Large AI developers publish safety plans','Originally required public chatbot safety plans','Requires independent AI audits every year','Creates a registry of AI auditors']
    assert all(len(t.split())==6 for t in topics)
    records=['Assembly analysis','Lobbying register','Witness slips','Senate analysis']
    save('records','bill topic topic_source paper position_sources paper_day_or_paired_hearings',[(r['bill'],topic,k,record,r['technet_source'],when) for r,topic,k,record,when in zip(bills,topics,['S3','S23','S11','S12'],records,[a['anthropic_day'], b['anthropic_day'],c['anthropic_day'],datetime.strptime(floor,'%m/%d/%y').strftime('%B %-d, %Y')])])
    entries=[]
    def add(r,k,when,org,side,page=''):
        entries.append((r['bill'],k,when,org,side,page))
    for r,k,lines in [(a,'S3',doc),(d,'S12',senate)]:
        h=None
        for l in lines:
            m=re.fullmatch(r'(Support|Opposition|Oppose Unless Amended)(?::.*)?',l,re.I)
            if m:h=m[1]
            elif h and l.startswith(('Analysis Prepared','ARGUMENTS IN')):break
            elif h and l:add(r,k,r['anthropic_day'],l,h)
    for page,body in enumerate(pdf('S5','-layout').split('\f'),1):
        for line in body.splitlines():
            for r in (b,other):
                if line.strip().startswith(r['bill'].replace(' ','')+' '):
                    principal,side=re.split(r'\s{2,}',line.strip())[-2:]
                    assert side in ('support','oppose','neutral')
                    add(r,'S5',b['anthropic_day'],principal,side,page)
    for k in c['technet_source'].split(', '):
        for row in csv.DictReader(paths[k].read_text().splitlines(),delimiter='|'):
            assert re.sub('^SB0*','SB ',row['Legislation'])==c['bill']
            day=date.fromisoformat(row['ScheduledDateTime'].split()[0]).strftime('%B %-d, %Y')
            if day in [x+', '+c['technet_day'][-4:] for x in re.split(', | and ',c['technet_day'])[:-1]]:
                # Keep only target organizations in this public count of slips.
                who=row['Representation'] or row['Firm']
                add(c,k,day,who if who in [ant,net] else '',row['Position'])
    save('entries','bill source period organization position pdf_page',entries)
    # The two Nebraska fields are real PDF crops. Skip the blank gap between columns.
    crops=[]
    for who in (ant,net):
        row,=[e for e in entries if e[0]==b['bill'] and e[3].startswith(who)]
        pg=row[-1]
        root=ET.fromstring(pdf('S5','-f',pg,'-l',pg,'-bbox'))
        words=root.findall('.//{*}word')
        first,=[w for w in words if w.text.startswith(who)]
        line=sorted([w for w in words if w.get('yMin')==first.get('yMin')],key=lambda w:float(w.get('xMin')))
        assert line[0].text==row[0].replace(' ','') and line[-1].text==row[4]
        fields=[line[line.index(first):-1],line[-1:]]
        assert ' '.join(w.text for w in fields[0])==row[3]
        for label,field in zip(['principal','position'],fields):
            x,y=[float(field[0].get(q)) for q in ('xMin','yMin')]
            right,base=[float(field[-1].get(q)) for q in ('xMax','yMax')]
            scale=16
            box=[int((x-1)*scale),int((y-2)*scale),round((right-x+2)*scale),round((base-y+4)*scale)]
            flags=[arg for k,v in zip(['-x','-y','-W','-H'],box) for arg in (k,str(v))]
            data=subprocess.check_output(['pdftoppm','-singlefile','-f',str(pg),'-l',str(pg),'-r',str(72*scale),*flags,str(paths['S5'])])
            buf=io.BytesIO()
            Image.open(io.BytesIO(data)).convert('L').save(buf,format='PNG')
            filename=who.lower()+'_'+label+'.png'
            out[filename]=buf.getvalue()
            crops.append((who,pg,label,filename,'S5',*box,scale*72))
    # California supplies DOCX files. Render them without editing any text.
    # Keep the render cache outside the entry. Page numbers refer to that rendering.
    work=Path(os.environ.get('CARD_RENDER_DIR') or tempfile.mkdtemp(prefix='card-render-')).resolve()
    work.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,HOME=str(work),XDG_CACHE_HOME=str(work/'cache'))
    subprocess.run(['libreoffice','-env:UserInstallation='+(work/'profile').as_uri(),
                    '--headless','--convert-to','pdf','--outdir',str(work),
                    str(paths['S3']),str(paths['S12'])],check=True,env=env)
    for key,r in [('S3',a),('S12',d)]:
        pdf_path=work/(paths[key].stem+'.pdf')
        layout=ET.fromstring(subprocess.check_output(['pdftotext','-bbox-layout',str(pdf_path),'-']))
        for who in (ant,net):
            org,position=next(e[3:5] for e in entries if e[1]==key and e[3].lower().startswith(who.lower()))
            for label,needle in [('position',position),('principal',org)]:
                matches=[]
                for pg,page in enumerate(layout.findall('.//{*}page'),1):
                    for line in page.findall('.//{*}line'):
                        line_text=' '.join(w.text for w in line)
                        if line_text==needle or line_text.startswith(needle+': (Verified'):
                            field=line[:len(needle.split())]
                            matches.append((pg,field))
                (pg,field),=matches
                x,y=[float(field[0].get(q)) for q in ('xMin','yMin')]
                right,base=[float(field[-1].get(q)) for q in ('xMax','yMax')]
                box=[int((x-1)*scale),int((y-.4)*scale),round((right-x+2)*scale),round((base-y+.8)*scale)]
                flags=[arg for k,v in zip(['-x','-y','-W','-H'],box) for arg in (k,str(v))]
                data=subprocess.check_output(['pdftoppm','-singlefile','-f',str(pg),'-l',str(pg),'-r',str(72*scale),*flags,str(pdf_path)])
                buf=io.BytesIO()
                Image.open(io.BytesIO(data)).convert('L').save(buf,format='PNG')
                filename=key.lower()+'_'+who.lower()+'_'+label+'.png'
                out[filename]=buf.getvalue()
                crops.append((who,pg,label,filename,key,*box,scale*72))
    # Two paired Illinois hearings. Preserve adjacent export columns verbatim.
    slips=[]
    for key in c['anthropic_source'].split(', '):
        for line in paths[key].read_text().splitlines()[1:]:
            fields=line.split('|')
            if fields[3] in (ant,net):
                slips.append((key,fields[6].split()[0],fields[3],fields[4], '|'.join(fields[3:5])))
    save('slips','source date representation position excerpt',slips)
    save('crops','who page field image source left top width height dpi',crops)
    return out

def check(folder,write=False):
    for name,data in generate(folder).items():
        dest=T/name
        if write:dest.write_bytes(data)
        elif dest.read_bytes()!=data:raise ValueError('Re-extraction differs: '+name)
    print('Source tables and PDF crops '+('written' if write else 'verified'))
if __name__=='__main__': check(Path(sys.argv[1]),'--write' in sys.argv)
