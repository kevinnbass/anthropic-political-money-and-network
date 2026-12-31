"""Counts every number of the page from its tables, looks up the quotations in the papers and draws the card again."""
import argparse
import csv
import hashlib
import html
import re
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
T = ROOT/'tables'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    s = html.unescape(re.sub('<[^>]*>', ' ', s))
    for a, b in (('’', "'"), ('“', '"'), ('”', '"')):
        s = s.replace(a, b)
    return ' '.join(s.split()).lower()


def total(rs, key='dollars'):
    return sum((Decimal(r[key]) for r in rs), Decimal(0))


def reports(folder):
    """the gifts once more, straight out of the reports: committee number, day, dollars"""
    out = set()
    for p in folder.glob('[0-9]*.fec'):
        for line in p.read_text(encoding='latin-1').replace('\r', '').split('\n'):
            r = line.split(chr(28))
            if r[0].startswith('SA') and r[6].lower().startswith('public first action'):
                d = r[19]
                out.add((f'{d[:4]}-{d[4:6]}-{d[6:]}', Decimal(r[20]), p.stem))
    return out


def check(args):
    gifts, ads, firm = rows(T/'gifts_to_committees.tsv'), rows(T/'its_own_ads.tsv'), rows(T/'the_ad_firm.tsv')
    fund, books, claims = rows(T/'the_funds_gifts.tsv'), rows(T/'committees_of_the_two_treasurers.tsv'), rows(T/'claims.tsv')
    n = {}
    all_, dem = total(gifts), total(r for r in gifts if r['side'] == 'Democratic side')
    to = lambda name: total(r for r in gifts if r['committee'] == name)
    n['31'], n['dem'], n['jd'], n['dov'] = all_, dem, to('Jobs and Democracy PAC'), to('Defending Our Values PAC')
    outside = [r for r in gifts if r['in_its_network'] == 'no']
    need(len(gifts) == 26 and all_ == Decimal('30909052.67'), f'gifts {len(gifts)} {all_}')
    need(dem == Decimal('21973985.04') and round(100*dem/all_, 1) == Decimal('71.1'), f'Democratic side {dem}')
    need(n['jd'] == Decimal('15398985.04') and max(r['day'] for r in gifts if r['committee'] == 'Jobs and Democracy PAC') == '2026-06-30', 'Jobs and Democracy PAC')
    need(n['dov'] == Decimal('7935067.63') and to('Public First') == 1000000, 'the other two')
    need(total(outside) == 6575000 and len({r['committee'] for r in outside}) == 5 and {r['side'] for r in outside} == {'Democratic side'}, 'the five outside')
    need(to('Latino Victory Fund') == 2000000 and to('UnidosUS Action PAC') == 50000, 'two of the five')
    traced = [r for r in ads if r['member_named'] and not r['where_the_row_comes_from'].startswith('press')]
    low = lambda party: total((r for r in traced if r['party'] == party), 'dollars_low')
    share = 100*low('R')/(low('R')+low('D'))
    need(4700000 <= low('R')+low('D') < 4800000 and round(share) == 97, f'ads {share}')
    every = [r for r in ads if r['member_named']]
    need(Counter(dict((r['member_named'], r['party']) for r in every).values()) == {'R': 18, 'D': 2}, 'members')
    wide = 100*low('R')/total(every, 'dollars_low')
    need(round(wide) == 95, f'with the press {wide}')
    need(total(firm) == Decimal('19068111.49') and total(r for r in firm if r['candidate'] == 'Alexander Bores') == Decimal('15034048.24'), 'the ad firm')
    need(Counter(r['party_in_the_file'] for r in books) == {'none given': 62, 'DEM': 21, 'OTH': 1, 'IND': 1}, 'the 85 committees')
    side, lobby = [total(r for r in fund if (r['counted_as'] == 'Democratic side') == x) for x in (True, False)]
    need(side == 48731143 and total(r for r in fund if r['to'].startswith('ACCOUNTABLE')) == 46150000, f'the fund {side}')
    need(lobby == 12729600 and round(100*lobby/(5235582+10111501)) == 83, f'the lobbying group {lobby}')
    race, films = rows(T/'its_democratic_super_pac_by_race.tsv'), rows(T/'what_its_ads_ask.tsv')
    need(total(race) == Decimal('18417061.49') and total(r for r in race if r['election'].startswith('primary')) == Decimal('17817616.49'), 'the races')
    need(len({r['member'] for r in films if r['party'] == 'R'}) == 17 and {r['praises_the_member'] for r in films} == {'yes'}, 'the films')
    early = total(r for r in gifts if r['committee'] == 'Defending Our Values PAC' and r['day'] < '2026-07-11')
    asserted = {'4935067.63': early, '30909052.67': all_, '15398985.04': n['jd'], '7935067.63': n['dov'], '6575000.00': total(outside), '48731143': side, '19068111.49': total(firm), '85': len(books)}
    for r in claims:
        if r['number'] in asserted:
            need(Decimal(r['number']) == asserted[r['number']], 'claim '+r['number'])
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(limits.startswith('# What this page does not show\n') and len(alt) < 1000, 'limits or alt')
    for r in claims:
        need(plain(r['claim_in_the_text']) in plain(page), 'claim not on the page: '+r['claim_in_the_text'])
    for s in ('$30,909,052.67', '$21,973,985.04', '71.1%', '$17,817,616.49 of $18,417,061.49', '$4,935,067.63', '$6,575,000.00', '25.7%', '3.2%', "can't be used to influence elections", 'no filing says whose money paid for the ads'):
        need(s in page, 'not on the page: '+s)
    if args.papers:
        for r in rows(ROOT/'sources.tsv'):
            need(digest(args.papers/r['file']) == r['sha256'], 'fingerprint of '+r['file'])
        for r in claims:
            if r['words']:
                need(plain(r['words']) in plain((args.papers/r['paper_or_table']).read_text(encoding='utf-8', errors='replace')), 'not in its paper: '+r['words'])
        mine = {(r['day'], Decimal(r['dollars']), r['report']) for r in gifts if r['report'].isdigit()}
        need(mine == reports(args.papers), 'the gifts in the reports differ')
        for year, sum_ in (('2024', 5235582), ('2025', 10111501)):
            need(f'>{sum_}<' in (args.papers/f'ari_990_{year}.xml').read_text(encoding='utf-8'), 'gifts of the lobbying group '+year)
        spent = Counter()
        for p in {r['report'] for r in race}:
            for line in (args.papers/(p+'.fec')).read_text(encoding='latin-1').replace('\r', '').split('\n'):
                r = line.split(chr(28))
                if r[0] == 'SE':
                    spent[p, r[17][0] == 'G'] += Decimal(r[20])
        for (p, general), v in spent.items():
            need(v == total(r for r in race if r['report'] == p and (r['election'] == 'general election') == general and not r['for_or_against'].startswith('refund')), 'races in report '+p)
        shown = {(r['member'], r['closing_words_that_ask']) for r in rows(args.papers/'the_groups_films.tsv')}
        need(all((r['member'], r['the_words_that_ask']) in shown for r in films), 'words of the films')
        print('Every fingerprint, quotation and gift agrees with its paper.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'image differs: '+name)
    listed = set()
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, name = line.split('  ', 1)
        listed.add(name)
        need(digest(ROOT/name) == h, 'manifest '+name)
    there = {str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts}-{'MANIFEST.sha256'}
    need(there == listed, 'files and manifest '+str(there ^ listed))
    print(f'{len(gifts)} gifts, ${all_:,}: {100*dem/all_:.1f} percent to the Democratic side.')
    print(f'Ads: 18 of 20 members are Republicans, {share:.1f} percent of the dollars.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, FileNotFoundError) as exc:
        sys.exit('count: FAIL: '+str(exc))
