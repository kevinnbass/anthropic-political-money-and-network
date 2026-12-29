"""Extract card data and the House answer from the supplied copies. No network."""
from pathlib import Path
import argparse, csv, hashlib, html, io, json, re, subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from email.utils import parsedate_to_datetime
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / 'tables'
def rows(f):
    with f.open(encoding='utf8',newline='') as stream:
        items = list(csv.DictReader(stream, delimiter='\t', quoting=csv.QUOTE_NONE))
    assert items and all(None not in r and None not in r.values() for r in items), f.name
    return items

def write_table(path, data):
    with path.open('w',encoding='utf8',newline='') as out:
        wr = csv.DictWriter(out,list(data[0]),delimiter='\t',lineterminator='\n',quoting=csv.QUOTE_NONE,quotechar=None)
        wr.writeheader()
        wr.writerows(data)

def tables():
    return [rows(TAB/(n+'.tsv')) for n in ('the_seven','what_each_is_to_anthropic','what_else_they_say')] + [rows(ROOT/'sources.tsv')]

def text_of(p):
    if p.suffix == '.pdf':
        txt=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
    else:
        txt=p.read_text(encoding='utf8')
        if p.suffix=='.html':
            txt=html.unescape(re.sub('<[^>]+>', ' ', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', txt)))
        if p.suffix=='.json':
            chunks=[]
            def walk(x):
                if isinstance(x,dict):
                    for k,v in x.items():
                        if k=='text' and isinstance(v,str): chunks.append(v)
                        else: walk(v)
                if isinstance(x,list):
                    for y in x: walk(y)
            walk(json.loads(txt))
            txt=' '.join(chunks)
    return ' '.join(txt.replace('\u200b','').split())

def take(pat,s):
    m=re.search(pat,s)
    if not m: raise ValueError('Missing source fragment '+pat)
    return m.group(1)

def house(p):
    # Page containing the actual answer. Render directly from the PDF, retaining all lines.
    pages=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode().split('\f')
    page,= [i for i,a in enumerate(pages,1) if 'I am an outside advisor' in a]
    answer=take(r'(I am an outside advisor.*?in this hearing\.)',' '.join(pages[page-1].split()))
    scale=8
    x,y,w,h=54,627,504,47
    opts=['-f',page,'-l',page,'-singlefile','-r',72*scale,'-x',x*scale,'-y',y*scale,'-W',w*scale,'-H',h*scale,'-png',p]
    image=Image.open(io.BytesIO(subprocess.check_output(['pdftoppm',*map(str,opts)]))).convert('RGB')
    return page,answer,image

def read_papers(folder):
    people,ties,other,sources=tables()
    paths={s['source_id']:folder/s['file'] for s in sources}
    for s in sources:
        p=paths[s['source_id']]
        assert hashlib.sha256(p.read_bytes()).hexdigest()==s['sha256_of_the_saved_file'], 'Different paper '+p.name
    text={k:text_of(p) for k,p in paths.items()}
    hits=0
    for r in people+ties+other:
        for k in ('the_sentence_whole','the_sentence_before','the_sentence_after','words','words_of_the_paper'):
            if k in r:
                assert ''.join(r[k].split()) in ''.join(text[r['source_id']].split()), r[k]
                hits+=1
    print(hits,'passages in',len(paths),'saved papers, all source digests match')
    items=[]
    def add(key,value,refs,where):
        items.append(dict(field=key,value=str(value),source=refs,locator=where))
        return str(value)
    def raw(k):return paths[k].read_text(encoding='utf8')
    def day(s,fmt='%b %d, %Y'): return datetime.strptime(s,fmt).date().isoformat()
    for k,field in [('S1','essay'),('S16','followup')]:
        add(field,take(r'<time dateTime="([^"]+)"',raw(k)),k,'time element, dateTime attribute')
        add(field+'_title',take(r'— (.*?) Dario Amodei Contents',text[k]),k,'page title')
    add('company',take(r'(Anthropic) raises',text['S10']),'S10','release title')
    add('round',take(r'has raised (\$[\d,]+ million) in a Series A',text['S10']),'S10','amount raised, entire Series A')
    add('round_day',day(take(r'Published (\w+ \d+, \d+)',text['S10'])),'S10','published')
    post_day=add('clark_print',day(take(r'Jack Clark (\w+ \d+, \d+)',text['S2'])),'S2','byline')
    speech=take(r'on Saturday the (\d+th of \w+)',text['S2'])
    add('speech',day(speech+' '+post_day[:4],'%dth of %B %Y'),'S2','opening paragraph, year of newsletter')
    add('clark_source',take(r'(Import AI \d+):',text['S2']),'S2','title')
    add('clark_venue',take(r'at the (IMF) meeting',text['S2']),'S2','opening paragraph')
    add('npr',day(take(r'(\w+ \d+, \d+) \d+:\d+am \(NPR\)',text['S3'])),'S3','NPR dateline')
    add('times',take(r'Posted by .*?(\d{4}-\d\d-\d\d)T',text['S4']),'S4','EA Forum repost timestamp and excerpt header')
    add('stake',take(r'(into a nonprofit in early \d+) so that',text['S4']),'S4','spokesman, paragraph after statement')
    add('bbc',take(r'article:published_time" content="(.*?)T',raw('S5')),'S5','Financial Express, article:published_time')
    add('show',take(r'"PublishedUtc":"(.*?)T',raw('S21')),'S21','PublishedUtc')
    add('stamp',take(r'\[([0-9:]+)\] Speaker \d+: '+re.escape(people[5]['the_sentence_whole']),text['S6']),'S6','segment containing sentence')
    add('show_name',take(r'(The Chuck ToddCast) - Omny',text['S21']),'S21','title')
    add('heading',day(take(r'HoldenKarnofsky (\d+th \w+ \d+)',text['S7']),'%dth %b %Y'),'S7','byline, text is an h2')
    assert '<h2>'+people[-1]['the_sentence_whole']+'</h2>' in raw('S7')
    add('job',take(r'has been employed by us since (\w+ \d+)',text['S8']),'S8','Family Members of Our Executive Officers')
    add('house_day',day(take(r'Hearing Date: ([\d/]+)',text['S9']),'%m/%d/%Y'),'S9','hearing date, not signature')
    page,answer,im=house(paths['S9'])
    add('page',page,'S9','one-based page containing the answer')
    add('disclosure',answer,'S9','entire answer on affiliations, original spelling')
    add('group',take(r'contributing \$\d+ million to (Public First Action)',text['S12']),'S12','first announcement')
    for k,name in [('S12','first'),('S13','second')]:
        add(name+'_day',day(take(r'Published (\w+ \d+, \d+)',text[k])),k,'published')
        add(name+'_sum',take(r'donating (?:another )?(\$\d+ million) to Public First Action',text[k]),k,'headline')
    add('total',take(r'bringing our total support to (\$\d+ million)',text['S13']),'S13','first paragraph')
    add('x_local',parsedate_to_datetime(json.loads(raw('S15'))['tweet']['created_at']).astimezone(ZoneInfo('America/Chicago')).date().isoformat(),'S15','created_at in America/Chicago')
    add('x_odds',take(r'(I think the chances of that happening are very low)',text['S15']),'S15','sentence following conditional')
    add('alignment',take(r'(we used that time to advance alignment)',text['S1']),'S1','sentence before the commercial advantage passage')
    add('country',take(r'included (China)',text['S15']),'S15','condition in the first sentence')
    add('nation',take(r'or the (United States)’ lead',text['S1']),'S1','end of the commercial advantage passage')
    add('platform',take(r'on (X),',next(v['what'] for v in sources if v['source_id']=='S15')),'S15','platform in sources.tsv')
    add('chamber',take(r'of the (House) of Representatives',text['S9']),'S9','first paragraph')
    validate(items)
    return items,im

def validate(facts):
    f={i['field']:i['value'] for i in facts}
    p,t,o,s=tables()
    assert [f[k] for k in ('essay','speech','npr','times','bbc','show','heading')]==[a['day'] for a in p], 'statement dates'
    assert [f[k] for k in ('essay','followup','followup','followup','x_local')]==[a['day'] for a in o[:5]],'essay and X dates'
    assert f['followup_title'].startswith(f['essay_title']+', '), 'second essay title'
    amounts = [int(take(r'\$(\d+)',f[k])) for k in ('first_sum','second_sum','total')]
    assert sum(amounts[:2]) == amounts[2], f"announcement sum: {f['first_sum']} + {f['second_sum']} differs from {f['total']}"

    assert f['stake'] in p[3]['the_sentence_after'] and f['job'] in t[-1]['words_of_the_paper']
    for k,row in [('first_sum',t[9]),('second_sum',t[10]),('group',t[8]),('company',p[3])]:
        assert f[k] in str(row), k
    assert t[2]['words_of_the_paper'] in f['disclosure'] and 'I am not representing either entity' in f['disclosure']
    return f

def speakers(f):
    p,t,_,sources=tables()
    cites={s['source_id']:s['what'] for s in sources}
    investor=p[3]['on_the_card'].capitalize()
    round_name=take(r'led its (first round)',p[4]['on_the_card'])
    roles=[p[0]['on_the_card'],p[1]['on_the_card'].capitalize(),p[2]['on_the_card'].capitalize(),
           investor+'|Stake to nonprofit, '+f['stake'].split()[-1],
           'Led the '+f['round']+'|'+round_name,
           f['group']+'|director', 'President’s husband|Joined in '+f['job'].split()[-1]]
    venues=['Essay',f['clark_source'],take(r'with (NPR)',cites['S3'])+'|transcript',
            take(r'(New York Times)',cites['S4'])+'|via '+take(r'(EA Forum)',cites['S4']),
            take(r'(BBC)',cites['S5'])+' via|'+take(r'(Financial Express)',cites['S5']),
            f['show_name'].removeprefix('The ')+'|'+f['stamp'],take(r'(LessWrong)',cites['S7'])+'|heading']
    labels=['slow the pace','go slowly and deliberately','slow down','slow down and stop racing','that process needs to stop','a pause','the world would pause now']
    lines=[]
    for a,role,venue,label in zip(p,roles,venues,labels,strict=True):
        assert label in a['the_sentence_whole'] and len(role.replace('|',' ').split())<=6
        refs=','.join(dict.fromkeys(r['source_id'] for r in t if r['who']==a['who']))
        lines.append(dict(who=a['who'],role=role,day=a['day'],venue=venue,quote=a['the_sentence_whole'],mark=label,
                          source=a['source_id'],tie_sources=refs))
    return lines

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--papers',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    facts,crop=read_papers(args.papers)
    for name,data in [('facts',facts),('speakers',speakers(validate(facts)))]:
        path=TAB/(name+'.tsv')
        if args.write: write_table(path,data)
        assert rows(path)==data
    path=ROOT/'build'/'house-answer.png'
    if args.write:crop.save(path)
    assert Image.open(path).tobytes()==crop.tobytes()
    print('tables and House crop: PASS')
