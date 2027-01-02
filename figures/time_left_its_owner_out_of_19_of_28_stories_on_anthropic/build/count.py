"""Check the tables, the page, the card and all pixels. --papers FOLDER counts the 28 saved stories and all 548 opened pages again, in a second way, and finds every quotation."""
import argparse
import csv
import hashlib
import html
import re
import sys
import tarfile
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
import draw_card__v2
ROOT = Path(__file__).resolve().parent.parent
TITLE = "TIME left its owner out of 19 of 28 stories on Anthropic"
N, V = 'times Anthropic is named', 'what the reader is told'
YES, HALF, NO = 'Salesforce is an investor in Anthropic', 'only that the owner runs Salesforce', 'nothing'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


class Reader(HTMLParser):
    """the words inside each article element, without scripts; a second way beside the one that made the table"""
    def __init__(self):
        super().__init__()
        self.deep, self.skip, self.all, self.now, self.page = 0, 0, [], [], []

    def handle_starttag(self, tag, attrs):
        if tag == 'article':
            self.deep += 1
        elif tag in ('script', 'style', 'noscript', 'svg'):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag == 'article' and self.deep:
            self.deep -= 1
            if not self.deep:
                self.all.append(''.join(self.now))
                self.now = []
        elif tag in ('script', 'style', 'noscript', 'svg') and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.page.append(data)
            if self.deep:
                self.now.append(data)


def read(p):
    return parse(p.read_text(encoding='utf-8', errors='replace'))


def parse(s):
    r = Reader()
    r.feed(s)
    return max(r.all, key=len) if r.all else ''.join(r.page), ''.join(r.page)


def check(args):
    R, S, X, TA, TO = [draw_card.table(n) for n in ('the_28_stories', 'the_sentences', 'the_wider_look', 'anthropic_ten_times_or_more', 'openai_ten_times_or_more')]
    K, O = 'the deal with OpenAI: told or not', 'times OpenAI is named'
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(R), len(S)) == (28, 26) and len({r['address'] for r in R}) == 28, 'a row is missing')
    kinds = [sum(r[V] == v for r in R) for v in (NO, HALF, YES)]
    need(kinds == [19, 1, 8], 'what the readers are told')
    need(all(bool(r['the note, word for word']) == (r[V] != NO) for r in R), 'a note')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    body = page.split('](CARD.png)', 1)[1]
    count = lambda k, v=None: sum(int(r[N]) >= k and v in (None, r[V]) for r in R)
    need((count(3), count(3, NO)) == (22, 13), 'three times or more')
    need((len(TA), sum(r['told or not'] == 'told' for r in TA), sum(r['among the 28'] == 'yes' for r in TA)) == (13, 5, 11), 'Anthropic ten times or more')
    need((len(TO), sum(r[K] == 'told' for r in TO)) == (20, 5), 'OpenAI ten times or more')
    need(all((r['told or not'] == 'told') == bool(r['the note, word for word']) for r in TA) and all((r[K] == 'told') == bool(r['the note, word for word']) for r in TO), 'a note, ten times or more')
    need({(r['address'], r[N], r['told or not'] == 'told') for r in TA} == {(r['address'], r[N], r['tells of the investment'] == 'yes') for r in X if int(r[N]) >= 10}, 'the 13 and the wider look')
    need(all(x in body for x in ('**28** stories', '**8** tell', '**1** says', '**19** say nothing', '13 of them name Anthropic ten times or more, and 5 tell of the investment', '20 name OpenAI ten times or more. 5 tell of the deal, 15 don', 'Three times or more: 22 stories, 13 say nothing')), 'a number on the page')
    show = {NO: 'nothing', HALF: HALF, YES: '**the investment**'}
    need(all(f"| {r['day']} | [{r['headline']}]({r['address']}) | {r[N]} | {show[r[V]]} |" in body for r in R), 'a story on the page')
    need(all(f"{r['headline'].rstrip('.')} ({r[N]} times), {r['told or not']}." in alt for r in TA), 'a story in the description')
    tell = [r for r in X if r['tells of the investment'] == 'yes']
    need(f"{len(X)} of these stories name Anthropic at least once, and {len(tell)} of them tell" in body, 'the wider look')
    need({r['address'] for r in X if r['among the 28'] == 'yes'} == {r['address'] for r in R}, 'the 28 inside the wider look')
    need(all(r[N] == {x['address']: x[N] for x in X}[r['address']] and (r[V] == YES) == (r['address'] in {x['address'] for x in tell}) for r in R), 'the two tables differ')
    said = [flat(r['the words']) for r in S]+[flat(r['headline']) for r in R+TA]
    for name, words in (('the page', body.replace(chr(10), ' ')), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(quoted in ('anthropic', 'claude', 'amodei', 'ai', 'chatbot', 'data center', 'TIME owner', 'TIME co-chair', 'Where relevant') or any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    for name, words in (('the page', page), ('the description', alt), ('the card', (ROOT/'build/draw_card.py').read_text(encoding='utf-8'))):
        for bad in ('hid ', 'broke its', 'promise', 'ordered', 'Salesforce owns TIME'):
            need(bad not in words, name+' says: '+bad)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        with (args.papers/'time_addresses_2026.tsv').open(encoding='utf-8') as f:
            every = [x.rstrip('\n').split('\t') for x in f][1:]
        need(len(every) == 6302 and len({d for d, _ in every}) == 364 and '6,302 addresses' in body, 'the addresses of the year')
        need({a for _, a in every if any(w in a for w in ('anthropic', 'claude', 'amodei'))} == {r['address'] for r in R}, 'the 28 addresses')
        for r in R:
            t, whole = read(args.papers/'time'/r['saved file'])
            need(t.count('Anthropic') == int(r[N]), 'times named: '+r['headline'])
            need(('Benioff' in whole) == (r[V] != NO) and flat(r['the note, word for word']) in flat(t), 'the note: '+r['headline'])
            need((r[V] == YES) == bool(re.search(r'invest', r['the note, word for word'], re.I)), 'the kind of note: '+r['headline'])
            need(r[V] != NO or not re.search(r"TIME(?:[’']s)? (?:co-chair|owner)|Salesforce", whole), 'another word on the owner: '+r['headline'])
        # every opened page of 2026, by the second reader
        A2, O2, seen, known = {}, {}, 0, {hashlib.md5(a.encode()).hexdigest()+'.html': a for _, a in every}
        with tarfile.open(args.papers/'time_pages_wider.tgz') as z:
            for m in z:
                a = known.get(m.name.rsplit('/', 1)[-1])
                if not a:
                    continue
                seen += 1
                s = z.extractfile(m).read().decode('utf-8', 'replace')
                if s.count('Anthropic') < 10 and s.count('OpenAI')+s.count('Open AI') < 10:
                    continue
                t, whole = parse(s)
                n, o = t.count('Anthropic'), t.count('OpenAI')+t.count('Open AI')
                if n >= 10:
                    A2[a] = (str(n), 'told' if 'Benioff' in whole else 'not told')
                if o >= 10:
                    O2[a] = (str(o), 'told' if re.search('licensing', whole, re.I) and 'agreement' in whole and 'TIME' in whole else 'not told')
        need(seen == 548, 'the opened pages')
        need(A2 == {r['address']: (r[N], r['told or not']) for r in TA}, 'counted again: Anthropic ten times or more')
        need(O2 == {r['address']: (r[O], r[K]) for r in TO}, 'counted again: OpenAI ten times or more')
        for r in TA+TO:
            need(flat(r['the note, word for word']) in flat(read(args.papers/'time'/r['saved file'])[0]), 'the note: '+r['headline'])
        for r in S:
            p = args.papers/'time'/r['saved file']
            p = p if p.exists() else args.papers/r['saved file']
            t = read(p)[1] if p.suffix == '.html' else p.read_text(encoding='utf-8')
            need(flat(r['the words']) in flat(t), 'quotation: '+r['the words'][:60])
            need('thebenioffsaskedforthisstory' not in flat(t), 'the control was found')
    # the second card: its sums, its words, its pixels
    total = {v: sum(int(r[N]) for r in R if r[V] == v) for v in (NO, HALF, YES)}
    need(total == {NO: 182, HALF: 4, YES: 234}, 'Anthropic in the silent and in the telling stories')
    need(sorted((int(r[N]) for r in R if r[V] == YES), reverse=True)[:2] == [99, 87] and '**182** times in all' in body and '**234** times, and 186 of those' in body, 'the second card: a number on the page')
    title, under, bars, foot = draw_card__v2.content()
    alt2 = f'{title}. {under} One bar a story, as long as the story names Anthropic often: '+'; '.join(f'{a} {n}' for a, n in bars)+f'. {foot}'
    need((ROOT/'ALT__v2.txt').read_text(encoding='utf-8') == alt2+'\n' and f'![{alt2}](CARD__v2.png)' in page, 'the second card in words')
    need(draw_card__v2.same(), 'pixels: CARD__v2.png')
    for n, p in draw_card.pictures():
        with Image.open(ROOT/n) as im:
            need(im.size == p.size and ImageChops.difference(im.convert('RGB'), p).getbbox() is None, 'pixels: '+n)


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--check', action='store_true')
    a.add_argument('--papers', type=Path)
    try:
        check(a.parse_args())
        print('count: PASS')
    except Exception as e:
        print('count: FAIL', e)
        sys.exit(1)
