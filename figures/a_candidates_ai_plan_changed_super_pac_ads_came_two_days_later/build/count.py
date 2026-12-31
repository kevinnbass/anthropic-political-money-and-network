"""Check the two paragraphs, the ads, the quotations, the page and all image pixels."""
import argparse
import csv
import hashlib
import html
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(p, sep='\t'):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter=sep))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    return ' '.join(s.replace('’', "'").replace('“', '"').replace('”', '"').replace('\u200b', '').split())


def words(p):
    if p.suffix == '.pdf':
        return plain(subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout)
    s = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', p.read_text(encoding='utf-8', errors='replace'))
    return re.sub(r' ([.,])', r'\1', plain(html.unescape(re.sub(r'<[^>]*>', ' ', s))))


def check(args):
    para, ads, quotes, sources = [rows(ROOT/n) for n in ('tables/the_paragraph.tsv', 'tables/the_ads.tsv', 'tables/the_quotations.tsv', 'sources.tsv')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    first = sum(int(r['dollars']) for r in ads if r['first_shown'] == '2026-02-26')
    total = sum(int(r['dollars']) for r in ads)
    need(f'${first:,}' in page and f'${total:,}' in page and f'${first:,}' in alt and f'${total-first:,}' in page, 'dollars')
    said = plain(page+limits)
    for r in para:
        need('> '+r['words'] in page and r['words'] in alt and 'dated '+r['version'] in page, 'paragraph '+r['version'])
    for r in quotes:
        need(plain(r['words']).rstrip('.') in said, 'not on the page: '+r['words'])
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    if args.papers:
        for r in sources:
            need(digest(args.papers/r['file']) == r['sha256'], 'other bytes: '+r['file'])
        for r in quotes:
            need(plain(r['words']) in words(args.papers/r['file']), 'not in its document: '+r['words'])
        old, new = [words(args.papers/r['file']) for r in para]
        need(old != new and old.count(para[0]['words']) == 1 and old.replace(para[0]['words'], para[1]['words']) == new, 'more than one paragraph differs')
        for n, day in ((1, 'Wed, 18 Feb 2026 19:38:21 GMT'), (2, 'Tue, 24 Feb 2026 22:06:23 GMT')):
            need('last-modified: '+day in (args.papers/f'file_{n}_header.txt').read_text(), 'date of file '+str(n))
        mon = {'FEB': '02', 'MAY': '05'}
        day = lambda s: f'20{s[7:]}-{mon[s[3:6]]}-{s[:2]}'
        fec = sorted((r['file_num'], r['tran_id'], r['pur'], day(r['exp_date']), day(r['dissem_dt']), day(r['receipt_dat']), r['exp_amo'], r['pay']) for r in rows(args.papers/'fec_rows.csv', ','))
        need(fec == sorted(tuple(r.values()) for r in ads), 'the FEC lines')
        need(rows(args.papers/'google_films.tsv')[0]['first_day'] == '2026-02-26', 'Google')
        print('One paragraph differs, all other words are the same. Every quotation is in its document.')
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(digest(ROOT/n) == h, n)
    print(f'${first:,} from February 26, ${total:,} in both rounds.')
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL: '+str(exc))
