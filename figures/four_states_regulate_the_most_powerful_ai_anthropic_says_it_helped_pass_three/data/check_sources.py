"""Check the papers reopened for the draft, without network access.
python3 -IB data/check_sources.py FOLDER [--write]
The source register preserves its original checksums. This program records
new observations separately. W numbers count data rows of who_stood_where.
"""
import re
import html
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from extract import ROOT, T, read, write, run, digest, plain, lines_in_view
import json

def content(p, sid):
    raw=p.read_bytes()
    if raw.startswith(b'%PDF'):
        t=run('pdftotext','-layout',p,'-').decode()
        if sid=='S1':
            t=re.sub(r'\n\s*\d+\s+Our assessment\s*\n',' ',t)
        if sid in ['S3','S4']:
            t=re.sub(r'(?m)^ *\d{1,2} +','',t)
            t=re.sub(r'(\w)-\n\s*',r'\1',t)
    else:
        if sid in ('S12','S13'):
            m=re.search(rb'<script type="application/json" data-target="react-app.embeddedData">(.*?)</script>',raw)
            if m:
                raw=('\n'.join(lines_in_view(json.loads(m[1])))+'\n').encode()
        t=re.sub(r'(?s)<(script|style).*?</\1>', ' ',raw.decode())
        t=html.unescape(re.sub(r'<[^>]+>', ' ',t))
    return plain(t.replace('\u200b','')), digest(raw)

def verify(folder):
    sources={s['source_id']:s for s in read(ROOT/'sources.tsv')}
    groups=read(T/'who_stood_where.tsv')
    laws={r['source_id']:r for r in read(T/'the_four_laws.tsv')}
    q={r['id']:r['words'] for r in read(T/'quotations.tsv')}
    tests={
        'S1':[q['Q1'], q['Q2']],
        'S3':[laws['S3']['the_line_in_the_laws_own_words'], 'is REPEALED and a new article 44-B',
              'January 1, 2027', 'greater than 10º26'],
        'S4':[read(T/'previous_law.tsv')[0]['text']],
        'S6':[laws['S6']['the_line_in_the_laws_own_words'], 'Approved May 27, 2026',
              'anonymously submit a report','greater than ten to the twenty-sixth power',
              'Effective October 1, 2026', 'Not later than January 1, 2027'],
        'S7':[q['Q3'], 'Develop and publish safety frameworks'],
        'S8':["California's SB 53, New York's RAISE Act, Illinois' SB 315"],
        'S10':[groups[3]['words'],'$500 million in annual revenue', 'will take effect on Jan. 1, 2028'],
        'S11':['1,000,000 monthly users'],
        'S12':[read(T/'revenue.tsv')[0]['text'], 'Illinois signed a third such law in July',
               'From Jan. 1, 2027', 'from a year later', 'a yearly outside audit'],
        'S13':['the most capable AI models 56 5'],
        'S14':[q['Q5']],
        'W8':[groups[7]['words'],'May 22, 2026','beginning on January 1, 2028'],
        'W10':['respectfully oppose SB 5','March 4, 2026'],
        'W11':['urge you to oppose SB 5','March 4, 2026'],
        'W12':['oppose SB 5 in its current form', 'March 3, 2026']
    }
    records=[]
    for sid,phrases in tests.items():
        item=sources.get(sid,{})
        fn=item.get('file',sid.lower()+'.pdf')
        url=item['address'] if item else groups[int(sid[1:])-1]['address']
        text,h=content(folder/fn,sid)
        for phrase in phrases:
            if plain(phrase).casefold() not in text.casefold():
                raise ValueError(f'{sid} missing {phrase}')
        if sid in ('S1','S8') and 'Connecticut' in text:
            raise ValueError(f'{sid} mentions Connecticut')
        match='same' if h==item.get('sha256_of_the_saved_file') else ('different' if item else 'no earlier hash')
        records.append(dict(id=sid, file=fn, compared_with_sources=match, sha256=h,
                            checked_text=' | '.join(phrases), address=url))
    return records

if __name__=='__main__':
    records=verify(Path(sys.argv[1]))
    if '--write' in sys.argv:
        write('paper_checks',records)
    if read(T/'paper_checks.tsv')!=records:
        raise SystemExit('The checked texts or files changed')
    print(len(records),'reopened papers checked')
