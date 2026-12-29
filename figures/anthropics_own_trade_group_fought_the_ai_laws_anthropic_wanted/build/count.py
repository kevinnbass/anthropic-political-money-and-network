"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs Poppler and LibreOffice Writer)"""
import hashlib, html, io, re, subprocess, sys, zipfile
from pathlib import Path
O = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(O / 'build'))
from collections import Counter
import evidence
from PIL import Image, ImageChops

# Check inputs before rendering, including edits which leave a plausible total.
manifest=(O/'MANIFEST.sha256').read_text().splitlines()
listed=set()
for line in manifest:
    h,name=line.split('  ',1)
    listed.add(name)
    path=O/name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=h:
        print('FAULT changed or missing file',name)
        print('count: FAIL')
        sys.exit(1)
required={'sources.tsv','README.md','LIMITS.md','ALT.txt','CARD.png'} | {
    'tables/'+p.name for p in (O/'tables').iterdir() if p.is_file()}
if not required.issubset(listed):
    print('FAULT incomplete manifest')
    print('count: FAIL')
    sys.exit(1)
import draw_card, notes
from datetime import date
F = []
def ok(x, w):
    if not x: F.append(w)
def rows(n):
    L = [l.split('\t') for l in (O / n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    ok(all(len(r) == len(L[0]) for r in L), n + ': a line with too few or too many cells')
    return [dict(zip(L[0], r)) for r in L[1:]]
fix = str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'})
norm = lambda t: re.sub(r'[\W_]+', '', t.translate(fix)).lower()
S, B, L, Q = rows('sources.tsv'), rows('tables/the_four_bills.tsv'), rows('tables/left_out.tsv'), rows('tables/quotations.tsv')
AD = {s['source_id']: s['address'] for s in S}
T, LI, AL = ((O / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
TITLE = "Anthropic's own trade group fought the AI laws Anthropic wanted"
# the count, worked out from the words in the papers and not from the card
YES, NO = {'support', 'proponent'}, {'oppose', 'opposition', 'opponent', 'oppose unless amended'}
split = [r for r in B if r['anthropic_in_the_paper'].lower() in YES and r['technet_in_the_paper'].lower() in NO]
ok(len(B) == len(split) == 4 and len({r['state'] for r in B}) == 3, 'four bills in three states, yes against no')
ok(sum(r['what_became_of_it'].startswith('signed on') for r in B) == 3, 'three are law')
for r in B:
    ok((r['card_anthropic'], r['card_technet']) == ('YES', 'NO'), 'the card: ' + r['bill'])
    ok((r['card_technet_under'] == 'Oppose Unless Amended') == ('unless' in r['technet_in_the_paper'].lower()), 'conditional opposition: ' + r['bill'])
    ok(r['bill'] in AL and r['bill'] in LI+T, 'alt or page: '+r['bill'])
    for side,who in [('anthropic',draw_card.ant),('technet',draw_card.net)]:
        ok(draw_card.stance(r,who)==r[side+'_in_the_paper'], 'list position: '+r['bill']+' '+who)
        subset=[e for e in draw_card.selected(r) if e['organization'].lower().startswith(who.lower())]
        ok([e['source'] for e in subset]==r[side+'_source'].split(', '), 'paper order: '+r['bill'])
        for e in subset:
            ok(e['period'].split(',')[0] in r[side+'_day'] and e['period'][-4:] in r[side+'_day'], 'day: '+r['bill'])
    line = next((l for l in T.split('\n') if l.startswith(f"| {r['state']}, {r['bill']} | {r['what_it_does']} |")), '')
    for c in ('anthropic_in_the_paper', 'anthropic_day', 'technet_in_the_paper', 'technet_day', 'what_became_of_it'):
        ok(r[c] in line, f"{r['bill']}: {c} is not on the page")
    for c in ('anthropic_source', 'technet_source', 'source_of_that'):
        for k in r[c].split(', '): ok('(' + AD[k] + ')' in line, f"{r['bill']}: no link to {k}")
for r in L:
    ok(all(r[c] in T for c in ('bill', 'anthropic', 'technet', 'why_it_is_not_among_the_four')), 'left out: ' + r['bill'])
for q in Q:
    ok('"' + q['words'] + '"' in T, q['id'] + ' is not on the page')
ok(T.startswith('# ' + TITLE + '\n') and f'![{AL.strip()}](CARD.png)' in T and ' '.join(draw_card.HEAD).translate(fix) == TITLE and TITLE in AL, 'the title')
ok('continuous membership' in AL and 'positions may predate' in draw_card.FOOT,'limits')
for q in rows('tables/passages.tsv'):
    ok(q['text'] in T and q['mark'] in q['text'], 'marked words '+q['bill'])
for s in S:
    ok('(' + s['address'] + ')' in T, 'a source without a link: ' + s['source_id'])
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256_of_the_saved_file']), 'the hash of ' + s['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)', T + LI):
    ok(a in AD.values() if a.startswith('http') else (O / a).exists(), 'an address: ' + a)
for x in ('Every day of the membership', 'What Anthropic pays TechNet', 'Why TechNet stood against a bill', 'That Anthropic wanted both answers', 'That SB 53 got a flat no'):
    ok(x in LI, 'a limit: ' + x)
w = re.search(r'\bsecret|\bon purpose\b|\bbought\b|\bcoordinat|\bhypocri|\billegal|\blied?\b|\b(he|him|his|she|her|hers)\b', re.sub(r'\]\([^)]*\)', ']', T + LI + AL), re.I)
ok(not w, 'a word that must not stand: ' + (w[0] if w else ''))
sides=[
  ('S3',{'Support':56,'Opposition':5,'Oppose Unless Amended':4}),
  ('S5',{'support':27,'oppose':13,'neutral':32}),
  ('S7',{'Proponent':5,'Opponent':7}),
  ('S9',{'Proponent':1,'Opponent':4,'No Position On Merits':2}),
  ('S8',{'Proponent':14,'Opponent':3}),
  ('S12',{'SUPPORT':9,'OPPOSITION':5})]
for k,counts in sides:
    cnt=Counter(e['position'] for e in draw_card.entries if e['source']==k and e['bill']!=L[-1]['bill'])
    ok(cnt==counts,k+' position counts')
    print(k,sum(cnt.values()),'entries',dict(cnt))
ok([r['bill'] for r in B]==['SB 53','LB 1083','SB 315','AB 1405'],'bill order and numbers')
ok([r['bill'] for r in B]==[r['bill'] for r in draw_card.rec],'topic order')
for k, pages in [('S3',['27','29']),('S5',['297','298']),('S12',['6','7'])]:
    fields=[r for r in draw_card.crops if r['source']==k]
    ok(len(fields)==4,k+' field count')
    for who,page in zip([draw_card.ant,draw_card.net],pages):
        pair=[r for r in fields if r['who']==who]
        ok({(r['field'],r['page']) for r in pair}=={('position',page),('principal',page)},k+' crop pages')
        for r in pair:
            with Image.open(O/'tables'/r['image']) as patch:
                ok(patch.size==(int(r['width']),int(r['height'])),k+' dimensions')
ok(len(draw_card.crops)==12,'six image pairs')
ok(all(len(t['topic'].split())==6 for t in draw_card.rec),'six words per bill')
ok([r['topic_source'] for r in draw_card.rec]==['S3','S23','S11','S12'],'bill descriptions')
ok([r['paper_day_or_paired_hearings'] for r in draw_card.rec]==[r['anthropic_day'] for r in B[:3]]+['August 27, 2026'],'caption dates')
ok(len(draw_card.AGREEMENT.split())==5 and draw_card.AGREEMENT in AL,'five-word agreement')
ok('Oppose Unless Amended' in AL and B[0]['technet_in_the_paper']=='Oppose Unless Amended','conditional opposition')
ok(notes.lists() in T and notes.supplement()==(O/'tables'/'counts.svg').read_text(),'README lists and chart')
expected=[(k,day,org,pos,org+'|'+pos) for k,day in [('S7','2026-05-13'),('S8','2026-05-26')]
          for org,pos in [('Anthropic','Proponent'),('TechNet','Opponent')]]
ok([tuple(t.values()) for t in draw_card.slips]==expected,'Illinois export fields')
ok([e['date'] for e in draw_card.timeline]==['2024-06-06','2025-09-29','2026-04-17','2026-07-06','2026-09-09','2026-12-24'],'timeline dates')
ok([e['source'] for e in draw_card.timeline]==['S1','S22','S6','S11','S15','S2'],'timeline sources')
ok([e['event'] for e in draw_card.timeline]==['new member','signed','died','signed','signed','still listed'],'timeline events')
for i,e in enumerate(draw_card.timeline):
    dt=date.fromisoformat(e['date'])
    if 0<i<len(draw_card.timeline)-1:
        r=B[i-1]
        ok(e['label']==r['bill'] and e['source']==r['source_of_that'] and
           e['event']+' on '+dt.strftime('%B %-d, %Y')==r['what_became_of_it'],'bill history '+r['bill'])
    else:
        ok(e['label']==draw_card.ant and (dt.strftime('%B %-d, %Y')==draw_card.I['announced'] if not i else e['date']==draw_card.I['listed']),'membership endpoint')
    ok(draw_card.short(dt.strftime('%B %-d')) in AL,'alt date '+e['date'])
ok({who:draw_card.side(B[1],who) for who in draw_card.orgs}=={'Amazon':'oppose','Anthropic':'support','Apple':'neutral','TechNet':'oppose'},'member comparison')
ok(all(draw_card.side(L[-1],org)=='support' for org in ['TechNet','Anthropic']),'agreement')
ok(draw_card.I['listed']==S[1]['saved'] and draw_card.I['announced']=='June 6, 2024','member dates')
im=draw_card.draw()
n=draw_card.difference(im)
print(n, 'pixels of the card differ')
ok(n == 0, 'the card')
ok(im.width==3000 and 3000<=im.height<=3750,'card shape')
for w in (390,430,1000,1200):
    preview=Image.open(O/f'preview{w}.png')
    expected=im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
    ok(preview.size==expected.size and not ImageChops.difference(preview,expected).getbbox(),f'preview {w}')
if '--papers' in sys.argv:
    folder=Path(sys.argv[sys.argv.index('--papers')+1])
    evidence.check(folder)
    have = {s['sha256_of_the_saved_file']:folder/s['file'] for s in S}
    def read(p):
        b = p.read_bytes()
        if b[:4] == b'%PDF': return subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, check=True).stdout.decode('utf-8', 'replace')
        if b[:2] == b'PK': b = zipfile.ZipFile(io.BytesIO(b)).read('word/document.xml').replace(b'</w:p>', b'\n').replace(b'<w:br/>', b'\n')
        t = b.decode('utf-8', 'replace')
        return html.unescape(re.sub(r'<[^>]+>', '' if '<w:' in t[:3000] else ' ', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', t))) if '<' in t[:3000] else t
    X = {}
    for s in S:
        p = have.get(s['sha256_of_the_saved_file']); ok(p, 'no copy of ' + s['source_id']); X[s['source_id']] = read(p) if p else ''
    ok('Anthropic' not in X['S24'] and all(x in X['S24'] for x in ('OpenAI', 'NVIDIA', 'ITI Members')), 'the list of ITI')
    for q in Q: ok(norm(q['words']) in norm(X[q['source_id']]), q['id'] + ' is not in its paper')
    def lists(t):
        """heading -> names below it, for the lists at the end of a California analysis"""
        d, h = {}, None
        for l in (re.sub(r'\s+', ' ', z).strip() for z in t.split('\n')):
            m = re.match(r'(?i)(support if amended|oppose unless amended|support|opposition|oppose)(:? ?\(verified ?([\d/]+)\))?:?$', l)
            if m: h = (m[1].lower(), m[3]); d[h] = []
            elif re.match(r'(?i)(arguments in|analysis prepared)', l): h = None
            elif h and l: d[h].append(l.lower())
        return d
    under = lambda s, h, day, who: any(x.startswith(who) for x in lists(X[s]).get((h, day), []))
    ok(under('S3', 'support', None, 'anthropic') and under('S3', 'oppose unless amended', None, 'technet') and not under('S3', 'support', None, 'technet'), 'SB 53, Assembly')
    ok(under('S4', 'opposition', '9/9/25', 'technet'), 'SB 53, Senate')
    ok(under('S12', 'support', '8/25/26', 'anthropic') and under('S12', 'opposition', '8/25/26', 'technet'), 'AB 1405')
    ok(under('S14', 'opposition', None, 'technet'), 'AB 1405 in 2025')
    ok(under('S18', 'oppose', None, 'technet') and under('S19', 'support', '8/30/26', 'anthropic') and not re.search('technet', X['S19'], re.I), 'SB 813')
    ok(under('S21', 'opposition', '8/28/24', 'technet'), 'SB 1047')
    def reg(bill, who): return [m[1] for m in re.finditer(r'(?m)^ *' + bill + r' .*\b' + who + r'.*? (support|oppose|neutral)\s*$', X['S5'])]
    ok(reg('LB1083', 'Anthropic') == ['support'] and reg('LB1083', 'TechNet') == ['oppose'], 'LB 1083')
    ok(all(reg('LB1083', z) == ['oppose'] for z in ('Google', 'Meta Platforms', 'Amazon')), 'LB 1083, the three others')
    ok(reg('LB1185', 'Anthropic') == reg('LB1185', 'TechNet') == ['support'], 'LB 1185')
    slip = lambda s, who, side, day: any(who in l and f'|{side}|' in l and day in l for l in X[s].split('\n'))
    for s, d in (('S7', '2026-05-13'), ('S8', '2026-05-26')): ok(slip(s, '|Anthropic|', 'Proponent', d) and slip(s, '|TechNet|', 'Opponent', d), 'SB 315, ' + d)
    ok(slip('S9', '|TechNet|', 'Opponent', '2026-05-20') and slip('S7', '|OpenAI|', 'Proponent', '2026-05-13'), 'SB 315, May 20, and OpenAI')
    for z in ('SB53\t.*2025-09-29.*Approved by the Governor', 'AB1405\t.*2026-09-09.*Approved by the Governor'): ok(re.search(z, X['S15']), 'signed: ' + z[:6])
    ok(re.search(r'Apr 17, 2026\s+Indefinitely postponed', X['S6']), 'Nebraska'); ok('104-0538' in X['S11'] and '7/06/2026' in X['S11'], 'Illinois, the law')
    ok('June 6, 2024' in X['S1'] and 'technet.org/membership/anthropic' in have[S[1]['sha256_of_the_saved_file']].read_text(encoding='utf-8', errors='replace'), 'the member')
    r = have[S[15]['sha256_of_the_saved_file']].read_text(encoding='utf-8'); g = lambda k: re.findall(rf'<{k}>(\d+)<', r)
    dues = [int(m) for m in re.findall(r'<Desc>(?:MEMBERSHIP|SUPPLEMENTAL) DUES</Desc>.*?<TotalRevenueColumnAmt>(\d+)<', r, re.S)]
    ok(len(dues) == 2 and f'${sum(dues):,}' in T and f"${int(g('CYTotalRevenueAmt')[0]):,}" in T, 'the dues'); print(sum(dues), 'dues')
    ok(int(g('DuesAssessmentsAmt')[0])==sum(dues)+1,'Schedule C difference')
    ok('Governor Approved' in X['S11'] and 'Effective Date January 1, 2027' in X['S11'],'approval versus effective date')
    ok(norm('Anthropic supports all three bills') in norm(X['S17']),'Axios')
    for q in rows('tables/passages.tsv'):
        ok(q['text'] in X[q['source']], 'direct excerpt '+q['source'])
    ok(re.search(r'Mar 24, 2026\s+Banking, Commerce and Insurance\s+AM2618\s+filed',X['S6']) and 'removes all of the language from LB 1083' in X['S23'],'Nebraska substitute')
    ok('September 11, 2025' in X['S3'] and 'may not have had time to update' in X['S3'],'Assembly warning')
    ok('2026-09-08' in have[S[16]['sha256_of_the_saved_file']].read_text(),'Axios date')
    ok('TECHNET DEVELOPS POLICY POSITIONS IN COLLABORATION WITH ITS MEMBERS' in r,'membership statement')
    ok('recast the responsibilities' in X['S19'] and '8/26/26' in X['S19'],'SB 813 amendment')
    print(len(S),'source references,',len(have),'distinct papers,',len(Q),'original quotations checked')
print(len(B), 'bills,', len(L), 'left out,', len(Q), 'quotations,', len(S), 'sources')
for x in F: print('FAULT', x)
print('count: FAIL' if F else 'count: PASS')
sys.exit(1 if F else 0)
