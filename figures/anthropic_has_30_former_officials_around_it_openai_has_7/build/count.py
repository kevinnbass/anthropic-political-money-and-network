"""Check the published-format files offline. --papers DIR also reopens the saved citations."""
import argparse
from collections import Counter
from itertools import groupby
from pathlib import Path
import hashlib
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
from derive import ROOT, TABLE, read

def require(ok, problem):
    if not ok:
        raise ValueError(problem)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check(paper_dir):
    sources = read(ROOT / 'sources.tsv')
    refs = {r['address']:r for r in sources}
    require(len(refs) == len(sources) == len({r['source_id'] for r in sources}), 'duplicate source')
    require(all(re.fullmatch('[a-f0-9]{64}', r['sha256']) for r in sources), 'invalid paper hash')
    outside = read(TABLE / 'around_the_company.tsv')
    staff = read(TABLE / 'employees.tsv')
    agency = read(TABLE / 'employers.tsv')
    papers = read(TABLE / 'paper_checks.tsv')
    reports = read(TABLE / 'reports.tsv')
    page = (ROOT / 'README.md').read_text()
    limits = (ROOT / 'LIMITS.md').read_text()
    alt = (ROOT / 'ALT.txt').read_text().strip()
    names = {r['person'] for r in outside}
    public = [r['person'] for r in staff if r['person'] != 'name not printed here']
    require(len(names) == len(outside) and len(public)==len(set(public)) and not names.intersection(public),
            'duplicate in identified names')
    require(len(outside)==len(papers), 'incomplete checks')
    fields = ('paper_with_the_post','paper_with_the_role_today')
    for row in staff:
        require(all(row[k] in refs or row[k]=='the address shows the name' for k in fields),
                'payroll reference missing')
    for i,(r,item) in enumerate(zip(outside,papers),2):
        require(i==int(item['line']) and r['person']==item['person'],f'wrong person on line {i}')
        require([refs[r[k]]['source_id'] for k in fields]==[item['post_source'],item['role_source']],
                f'wrong citation on line {i}')
        require(item['post_text']==r['government_post_as_printed'],f'wrong job on line {i}')
        require(item['checked_role_source']==item['role_source'],
                f'wrong paper on line {i}')
        hits=[line for line in page.splitlines() if line.startswith('| '+r['person']+' |')]
        require(len(hits)==1 and re.findall(r'\]\((https?://[^)]+)\)',hits[0])==[r[k] for k in fields],
                f'README references on line {i}')
    for path in [ROOT/'sources.tsv', *TABLE.glob('*.tsv')]:
        rows=read(path)
        require(all(None not in row and all(v and v.strip() for v in row.values()) for row in rows),
                'empty field in '+path.name)
        require(not re.search(r'/(home|mnt|tmp)/',path.read_text()),'machine path in '+path.name)
        if path.parent==TABLE:
            require('tables/'+path.name in page,'missing table link '+path.name)
    # Recompute both chart tables before checking any stored fingerprints.
    for name,rows in derive.derive().items():
        require((TABLE/name).read_text()==derive.formatted(rows),'derived values differ in '+name)
    a,b = 'Anthropic','OpenAI'
    g = ('advisers','outside lobbyists','directors and trustees')
    n = Counter((r['company'],r['group']) for r in outside)
    totals = Counter(r['company'] for r in outside)
    payroll = Counter(r['company'] for r in staff)
    require(set(n)=={(c,s) for s in g for c in (a,b)} and set(payroll)=={a,b},'unknown group or firm')
    for s in g:
        require(f'| {s.capitalize()} | {n[a,s]} | {n[b,s]} |' in page, 'README count for '+s)
    require(f'not employees** | **{totals[a]}** | **{totals[b]}** |' in page, 'README outside counts')
    require(f'Employees, at least** | **{payroll[a]}** | **{payroll[b]}** |' in page, 'README payroll counts')
    require(f'[{len(staff)} people](tables/employees.tsv), {payroll[a]} at {a} and {payroll[b]} at {b}' in page,
            'payroll paragraph')
    require(f'at least {payroll[b]}, against at least {payroll[a]}' in limits and
            f'all {len(outside)} have left' in limits, 'LIMITS counts')
    for r in agency:
        require(int(r[a])+int(r[b])==int(r['total']), 'employer sum for '+r['employer'])
    require(len(set(x['source'] for x in reports))==len(reports)==15,'report repeated or missing')
    firms=Counter(x['company'] for x in reports if x['kind']=='outside')
    require((firms[a],firms[b])==(9,4),'lobbying firms')
    require('Mercury Public Affairs' in {x['registrant'] for x in reports},'Mercury missing again')
    for c in (a,b):
        require(sum(int(x[c]) for x in agency)==totals[c], 'employer total '+c)
        forms=[r for r in reports if r['company']==c]
        require(sum(int(x['in_outside_group']) for x in forms)==n[c,g[1]],'lobbyist count '+c)
        count=lambda k:sum(int(r[k]) for r in forms)
        print(c, 'outside', [n[c,s] for s in g], '=', totals[c], 'payroll minimum',payroll[c],
              'LD-2 appearances', count('appearances'), 'distinct',count('people'))
    require('Tarun Chhabra' not in names.union(public) and 'Tarun Chhabra' in limits,'exclusion')
    require(3.5*totals[b]<totals[a]<4*totals[b],'almost four times')
    require('almost four times' in page and (page.count('more than four'),(limits+alt).count('more than four'))==(1,0),'old comparison')
    require(sum(r['role_source']=='S33' and r['person']=='Ben Buchanan' for r in papers)==1,'disclosure')
    require(sum(r['person']=='Amaryllis Fox Kennedy' and r['group']==g[0] for r in outside)==1,'adviser overlap')
    require(len(papers)==39 and (totals[a],totals[b])==(31,8),'roster size')
    require((payroll[a],payroll[b])==(25,30),'payroll minima')
    require(len([r for r in staff if r['person']=='name not printed here'])==26,'payroll redactions')
    panel=read(TABLE/'employer_groups.tsv')
    require(len(panel)==5 and all(sum(int(r[c]) for r in panel)==totals[c] for c in (a,b)), 'panel totals')
    require(all(int(r[a])+int(r[b])==int(r['total']) for r in panel),'panel row')
    for c in (a,b):
        group=[r for r in outside if r['company']==c]
        lobby=sum(r['group']==g[1] or 'also a lobbyist' in r['note'] for r in group)
        require(lobby=={a:13,b:4}[c], 'registered lobbyists '+c)
        print(c,lobby,'qualifying outside lobbyists,',n[c,g[1]],'assigned to lobbying')
    require(len([r for r in outside if r['person']=='Paul Christiano' and r['company']==b])==1,'Christiano')
    require(len([r for r in staff if 'the address shows the name' in r.values()])==7,'withheld links')
    require('31 to 7' in limits and '31 to 7' in alt and '30 to 6' not in page+limits+alt,'Christiano comparison')
    print(len(papers),'complete citation pairs.')
    if paper_dir:
        for s in sources:
            path=derive.paper_path(paper_dir,s)
            require(path.is_file() and sha(path)==s['sha256'],'missing or changed paper '+s['source_id'])
        for name,rows in derive.papers(paper_dir).items():
            require((TABLE/name).read_text()==derive.formatted(rows),'paper extraction differs in '+name)
        print(len(sources),'paper hashes verified.',len(papers),'full pairs checked against the cited papers.')
    import draw_card as card
    require(' '.join(card.title)==page.splitlines()[0][2:] and alt==card.alt() and
            '](CARD.png)' in page.split('\n\n')[1] and '(ALT.txt)' in page,'headline or ALT mismatch')
    require(set(card.label(x) for x in card.people)=={re.sub(r'"([^"]+)"',r'“\1”',x['card_name']) for x in papers},
            'printed names differ')
    title=f'{a} has {totals[a]} former federal officials around it. {b} has {totals[b]}.'
    require(alt.startswith(title) and page.startswith('# '+title+'\n'),'title totals')
    require(not re.search(r'\bbought\b|coordinat|\billegal|\bhid\b|\bbribe|influenc|/(home|mnt|tmp)/',page+limits+alt,re.I),
            'unexpected wording or machine path')
    for ref in re.findall(r'\]\(([^)]+)\)',page+limits):
        require(ref in refs or ref in derive.ALSO if ref.startswith('http') else (ROOT/ref).is_file(),'broken reference '+ref)
    im=card.draw()
    require((im.width,im.height)==(3600,4320),'card size')
    require(card.difference(im)==0,'image differs from redraw')
    # Recount the actual solid dots at the two label edges, independently of the loop in the renderer.
    for c,x,end,color in [(a,1460,2935,card.BAR),(b,1945,1940,card.LEAF)]:
        rgb=tuple(bytes.fromhex(color[1:]))
        scan=(im.getpixel((card.k(x),y))==rgb for y in range(card.k(750),card.k(end)))
        dots=sum(1 for solid,span in groupby(scan) if solid and len(list(span))>15)
        require(dots==totals[c],'rendered marks for '+c)
        print(c,dots,'rendered dots')
    for w in (390,1000):
        require(card.difference(card.preview(im,w),ROOT/f'preview{w}.png')==0,f'preview differs at {w}')
    print('Card and both previews match pixel for pixel.')
    # Lock the reviewed input tables and source index.
    for name,digest in {
        'tables/around_the_company.tsv':'33ba7e556e912a9a664b1cf2c9ac31af9358276f87c153ab22c2247ee8bf06cf',
        'tables/employees.tsv':'7bb92fc56a93346575d48ab69646ee2082cef86cec8431e93dd2371890d49429',
        'sources.tsv':'0c8dc1a8a1de8aee62387bc0222c21c03f7802e6d2e5e382faa86f37256b9117'
    }.items():
        require(sha(ROOT/name)==digest,'input differs from reviewed version '+name)
    manifest=ROOT/'MANIFEST.sha256'
    if manifest.exists():
        saved={line[66:]:line[:64] for line in manifest.read_text().splitlines()}
        for name,digest in saved.items():
            require(sha(ROOT/name)==digest,'manifest mismatch '+name)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--papers',type=Path)
    cli.add_argument('--check',action='store_true')
    args=cli.parse_args()
    try:
        require(__debug__,'use Python without optimization')
        check(args.papers)
    except Exception as err:
        print('FAULT',type(err).__name__,str(err))
        print('count: FAIL')
        sys.exit(1)
    print('count: PASS')
