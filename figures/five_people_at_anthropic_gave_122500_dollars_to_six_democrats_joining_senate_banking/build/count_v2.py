"""The newer card, CARD__v2.png: its bars against the tables of this page, its words, and every pixel drawn again. build/count.py calls it."""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageChops
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError('CARD_V2: '+what)


def table(name):
    with (ROOT/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def check():
    d = json.loads((ROOT/'build/card_v2.json').read_text(encoding='utf-8'))
    d['title'] = d['title'].replace('*', '')
    P = table('map/tables/the_people.tsv')
    G = table('tables/the_ten_people_and_their_gifts.tsv')
    need(round(sum(float(g['dollars']) for g in G), 2) == round(sum(float(p['dollars']) for p in P), 2) == 362500 and '$362,500' in d['title'], 'the sum of the ten')
    need(len(P) == 10 and len({g['to'] for g in G}) == 12 and sum(p['group'] == 'Anthropic' for p in P) == 5, 'ten people, twelve Democrats, five at Anthropic')
    need((min(g['day'] for g in G), max(g['day'] for g in G)) == ('2026-04-30', '2026-10-13'), 'the days')
    want = sorted((('No employer' if p['employer_on_the_latest_gifts'] == 'none' else p['employer_on_the_latest_gifts'], f"${float(p['dollars']):,.0f}") for p in P))
    need(sorted((r['name'], r['label']) for r in d['bars']['rows']) == want, 'a bar is not in the tables')
    need(all(float(r['label'].split()[0].strip('$').replace(',', '')) == r['value'] for r in d['bars']['rows']), 'a bar is longer or shorter than its label')
    need('!['+d['title']+'](CARD__v2.png)' in (ROOT/'README.md').read_text(encoding='utf-8'), 'the picture on the page')
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([sys.executable, '-B', str(ROOT/'build/bigcard.py'), str(ROOT/'build/card_v2.json'), t+'/CARD.png'], capture_output=True, text=True)
        need(r.returncode == 0, 'the program: '+r.stdout[-200:]+r.stderr[-200:])
        for new, old in (('CARD.png', 'CARD__v2.png'), ('CARD_390.png', 'preview390_V2.png'), ('CARD_1000.png', 'preview1000_V2.png')):
            with Image.open(Path(t)/new) as a, Image.open(ROOT/old) as b:
                need(a.size == b.size and ImageChops.difference(a.convert('RGB'), b.convert('RGB')).getbbox() is None, 'image differs: '+old)
        need((Path(t)/'ALT.txt').read_text(encoding='utf-8') == (ROOT/'ALT_V2.txt').read_text(encoding='utf-8'), 'its words')
    print('The newer card: its bars are in the tables, and drawn again it is the same.')
