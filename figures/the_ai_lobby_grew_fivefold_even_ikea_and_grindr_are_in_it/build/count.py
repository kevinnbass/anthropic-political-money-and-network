"""Check the tables, the page, the card and all pixels. --papers FOLDER counts again from the list of reports and finds every quotation."""
import argparse
import collections
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    return re.sub(r'\s+', ' ', s)


def paper(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def check(args):
    C, E, G, T, U, W, O = [draw_card.table(n) for n in ('clients_by_quarter', 'every_client_every_quarter', 'safety_groups_by_quarter', 'ten_nobody_expects', 'ai_against_other_subjects', 'who_was_lobbying_before', 'three_parents_groups')]
    all_, few, wide = list(C[0])[1:]
    need(len(C) == 23 and len({(r['quarter'], r['client']) for r in E}) == len(E), 'one row a client and quarter')
    n = collections.Counter(r['quarter'] for r in E)
    for r in C:
        q = r['quarter']
        need(n[q] == int(r[all_]), 'organizations in '+q)
        need(sum(g[q] == 'yes' for g in G if g['class'] != 'doubtful') == int(r[few]), 'safety groups in '+q)
        need(sum(g[q] == 'yes' for g in G) == int(r[wide]), 'with the doubtful ones in '+q)
    need((n['Q1 2023'], n['Q4 2025'], n['Q3 2026']) == (113, 542, 614), 'the three careful numbers')
    for g in G:
        need(g[list(g)[2]].startswith(next(q['quarter'] for q in C if g[q['quarter']] == 'yes')), 'first quarter of '+g['group'])
    for r in U:
        need(f"{int(r['clients Q4 2025'])/int(r['clients Q1 2023']):.1f}" == r['times'], 'times of '+r['subject'])
    before = [sum(r[k] == 'yes' for r in W) for k in list(W[0])[1:]]
    need((len(W), *before) == (566, 455, 81) and int(U[0]['clients Q4 2025']) == 566, 'who was there before')
    page, limits = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md')]
    need(page.startswith('# The AI lobby grew fivefold. Even IKEA and Grindr are in it.\n') and len((ROOT/'ALT.txt').read_text(encoding='utf-8')) < 1000, 'headline or ALT')
    words = 'words of its report, July to September 2026'
    need(all('"'+r[words]+'"' in page for r in T), 'the ten quotations on the page')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        listed = list(csv.DictReader(f, delimiter='\t'))
    for r in listed:
        if r['address'].startswith('tables/'):
            need(digest(ROOT/r['address']) == r['sha256'], r['file'])
        elif args.papers:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        nice = lambda q: f'Q{q[5]} {q[:4]}'
        S = collections.defaultdict(set)
        for r in paper(args.papers/'ai_reports_2021_to_2026q3.tsv'):
            S[nice(r['quarter'])].add(r['organisation_key'])
        need({q: len(v) for q, v in S.items()} == dict(n), 'the quarters, counted again')
        A = paper(args.papers/'all_clients_2023q1_and_2025q4.tsv')
        for r, k in zip(U, ('names artificial intelligence', 'names tariffs', 'names crypto', 'names China', '')):
            for q, c in (('2023Q1', 'clients Q1 2023'), ('2025Q4', 'clients Q4 2025')):
                need(sum(a['quarter'] == q and (not k or a[k] == 'x') for a in A) == int(r[c]), 'counted again: '+r['subject'])
        old = {a['client_key'] for a in A if a['quarter'] == '2023Q1'}
        need(sum(a['quarter'] == '2025Q4' and a['names artificial intelligence'] == 'x' and a['client_key'] in old for a in A) == before[0], 'who was there before, counted again')
        for r in T:
            d = json.loads((args.papers/'reports_2026q3'/r['saved file']).read_text(encoding='utf-8'))
            text = [flat(a['words'] or '') for a in d['activities']]
            need(any(r[words] in x for x in text) and not any(r[words]+'zz' in x for x in text) and d['address'] == r['address'], 'quotation of '+r['name'])
        plain = lambda s: re.sub(r'[^a-z0-9]+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s)).lower()).strip()
        for r in draw_card.table('safety_groups_in_their_own_words'):
            need(plain(r['words']) in plain((args.papers/'groups'/r['saved file']).read_text(encoding='utf-8', errors='replace')), 'own words of '+r['group'])
        for r in O:
            f = args.papers/'parents_2026q3'/(r['group'].lower().replace(' ', '_')+'.json')
            text = ' '.join(a['words'] for a in json.loads(f.read_text(encoding='utf-8'))[0]['activities'])
            need(not re.search(r'artificial\s+intelligence', text, re.I), r['group'])
            need(bool(re.search(r'\bAI\b|chatbot', text)) == (r['its report of July to September 2026 names AI or chatbots'] == 'yes'), r['group'])
        need('November 30, 2022' in (args.papers/'openai_chatgpt.html').read_text(encoding='utf-8'), 'the day of ChatGPT')
        print(len(T)+11, 'quotations found in their reports, 23 quarters counted again.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, x = line.split('  ', 1)
        need(digest(ROOT/x) == a, x)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
