"""Verify the card, its inputs and their saved previews. No network."""
from pathlib import Path
from datetime import date
import argparse
import hashlib
import re
import sys

if not __debug__:
    sys.exit("Checks require Python without -O")
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PIL import Image, ImageChops
import draw_card as art
import prepare
from prepare import ROOT, TAB, rows, tables

# Fixed source and data digests. Regenerating a manifest cannot bless an edited datum.
PINS = {
    'sources.tsv': '6c22318550cda400cfd6e687f4dccb91f1b3e4e81b91a7999db35b2a043eae6e',
    'tables/facts.tsv': '462c63f3e0d65b077f4a44f64d3a9611bb4dafc1f7bceba891a65dd3eeb12d44',
    'tables/speakers.tsv': 'd1cb866e800f56ac624ec88d25bf96c68dd7e4df24fc273df830394110c99809',
    'tables/the_seven.tsv': 'ceb20c4d253e85d8e389dc02bbcc70909ad561c17ea33b572ea107c651da0dde',
    'tables/what_each_is_to_anthropic.tsv': 'd0a762f219045286da0a64bc3db84676cf77b757f2e721e483fc73ec8fc1524f',
    'tables/what_else_they_say.tsv': '00b4698d22456794dae242ee30b53ca215223c8dfa64d53efda77544e3f64738',
    'build/house-answer.png': '60d114d81fada59bb017564887a1ae73b28117841cbbf981c2c828b31fc397e8',
}


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def full_day(iso):
    d = date.fromisoformat(iso)
    return f'{d:%B} {d.day}, {d.year}'


def verify_inputs(papers):
    people, ties, context, sources = tables()
    facts = rows(TAB/'facts.tsv')
    f = prepare.validate(facts)
    for path, sha in PINS.items():
        assert digest(ROOT/path) == sha, 'changed source or value in '+path
    assert len(people) == len({p['who'] for p in people}) == 7
    assert [int(p['no']) for p in people] == list(range(1,len(people)+1))
    assert {p['who'] for p in people} == {t['who'] for t in ties}
    assert rows(TAB/'speakers.tsv') == prepare.speakers(f), 'speaker derivation'
    urls = {s['source_id']:s['address'] for s in sources}
    assert len(urls) == len(sources) == 22
    assert all(t['source'] in urls for t in facts)
    for t in people+ties+context:
        assert urls[t['source_id']] == t['address'], t['source_id']
    print(len(people), 'people,',len(ties),'ties,',len(context),'context passages,',len(facts),'extracted facts')
    print(f["first_sum"],"+",f["second_sum"],"=",f["total"],"announced")
    if papers:
        expected, crop = prepare.read_papers(papers)
        assert facts == expected, 'paper extraction'
        with Image.open(ROOT/'build/house-answer.png') as saved:
            assert crop.size == saved.size and ImageChops.difference(crop,saved).getbbox() is None, 'PDF detail'
        print('Independent re-extraction of dates, amounts, other facts and House page crop matches.')
    return people, context, urls, f


def verify_text(people, context, urls, f):
    page = (ROOT/'README.md').read_text()
    limits = (ROOT/'LIMITS.md').read_text()
    head = art.data()['head']
    assert page.startswith('# '+head[0]+' '+''.join(head[1:])+'\n')
    for r in people+context:
        quote = r.get('the_sentence_whole',r.get('words'))
        assert any(line.startswith(f"| {full_day(r['day'])} | {r['who']} |") and quote in line
                   and r['address'] in line for line in page.splitlines()), 'README row for '+r['who']
    for link in re.findall(r'\]\(([^)]+)\)',page):
        assert link in urls.values() if link.startswith('http') else (ROOT/link).is_file(), link
    for doc in [page,limits]:
        assert art.money(f) in doc, 'funding statement or restriction'
        assert 'Each spoke for themself.' in doc
        assert 'both infeasible and undesirable' in doc
        assert '28:42' in doc
    assert 'That Anthropic told anybody what to say' in limits
    assert 'That the seven agreed on it' in limits
    assert 'partial pause' in limits and 'Speaker 2' in limits


def verify_card():
    card = art.Card()
    im = card.draw()
    a = card.a
    f = a['facts']
    alt = (ROOT/'ALT.txt').read_text().strip()
    assert len(alt)<=1000
    copy = ' '.join(card.copy)
    heading = a['head'][0]+' '+''.join(a['head'][1:])
    assert alt.startswith(heading) and heading.startswith('Seven ')
    assert im.width==3000 and im.width<=im.height<=im.width*1.25
    assert len(a['people'])==7 and len(a['season'])==6
    assert [s['day'] for s in a['season']] == sorted(s['day'] for s in a['season'])
    assert a['season'][0]['day']==f['essay'] and a['season'][-1]['day']==f['show']
    assert a['people'][-1]['day']==f['heading'] and f['heading'][:4]<f['job'].split()[-1]
    # The BBC excerpt uses straight double quotes in the data. The nested
    # quotation in the LessWrong heading uses single quotes on the card.
    def canonical(t):
        return t.replace('‘partial pause’','“partial pause”').replace('“','"').replace('”','"')
    for r in a['people']:
        assert r['who'] in alt and r['who'] in copy, r['who']
        assert r['mark'] in copy and art.fmt(r['day'],True) in copy, r['who']
        assert canonical(r['quote']) in canonical(copy), r['who']
    for part in (a['alone'],a['advantage'],a['against'],a['move'],a['wait'],f['round'],f['disclosure'],f['total'],a['then']):
        assert part in copy, part
    for doc in [copy,alt]:
        assert 'Each spoke for themself.' in doc and f['round'] in doc
        assert art.money(f) in doc and f['stamp'] in doc and a['then'] in doc
    outputs = {'CARD.png':im}
    for size in (390,1000):
        outputs[f'preview{size}.png']=im.resize((size,round(im.height*size/im.width)),Image.Resampling.LANCZOS)
    for name, expected in outputs.items():
        with Image.open(ROOT/name) as saved:
            assert saved.mode == 'RGB' and saved.size == expected.size, name
            assert ImageChops.difference(saved,expected).getbbox() is None, 'changed pixels in '+name
    print('CARD.png', im.size, 'and both previews, 0 pixels differ')


def verify_manifest():
    listed = set()
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        sha, name = line.split('  ',1)
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        assert name not in listed and digest(ROOT/name)==sha, 'manifest mismatch '+name
        listed.add(name)
    required = set(PINS)|{'build/count.py','build/draw_card.py','build/prepare.py','README.md','LIMITS.md',
                          'ALT.txt','CARD.png','preview390.png','preview1000.png'}
    assert required<=listed, required-listed
    print(len(listed),'manifest digests match')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='run all offline checks (default)')
    parser.add_argument('--papers',type=Path,help='directory containing the saved sources')
    args = parser.parse_args()
    try:
        verify_text(*verify_inputs(args.papers))
        verify_card()
        verify_manifest()
    except Exception as exc:
        import traceback
        frame = traceback.extract_tb(exc.__traceback__)[-1]
        print('FAULT',Path(frame.filename).name,frame.lineno,str(exc) or frame.line)
        print('count: FAIL')
        sys.exit(1)
    print('count: PASS')
