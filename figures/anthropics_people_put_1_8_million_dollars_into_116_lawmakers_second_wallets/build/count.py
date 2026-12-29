"""Check the ranking, the 120 PACs, the committee, the months, the quotations, the page, the papers and all image pixels."""
import argparse
import csv
import hashlib
import html
import re
import sys
import xml.etree.ElementTree as XML
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent


def equal(a, b, what):
    if a != b:
        raise ValueError(f'{what}: {str(a)[:160]} / {str(b)[:160]}')


def rows(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(args):
    E, Q, M, C, T, R = rows('employers_of_the_givers'), rows('every_leadership_PAC'), rows('by_month'), rows('the_committee'), rows('the_24_democrats'), rows('deborah_ross')
    equal((len(Q), round(sum(float(r['dollars_from_people_at_Anthropic']) for r in Q)), round(sum(int(r['dollars']) for r in M), -1)), (120, 1822381, 1822380), 'the sum')
    equal([float(r['dollars']) for r in E], sorted((float(r['dollars']) for r in E), reverse=True), 'the order')
    equal((E[0]['employer'], E[0]['people'], E[0]['leadership_PACs'], E[0]['members_of_Congress'], len(E)), ('Anthropic', '56', '120', '116', 35), 'Anthropic')
    equal(max(int(r['Democrats_on_Energy_and_Commerce_of_24']) for r in E[1:]), 4, 'the best of the others')
    equal([(r['Democrats_on_Energy_and_Commerce'], r['other_House_Democrats']) for r in C[:3]], [('14', '24'), ('10', '20'), ('22', '137')], 'the committee')
    equal((len(T), sum(r['gift_to_the_leadership_PAC'] == 'yes' for r in T)), (24, 14), 'the 24')
    equal(sorted(r['politician'] for r in Q if r['on_Energy_and_Commerce'] == 'yes' and r['party'] == 'Democrat'), sorted(r['member'] for r in T if r['gift_to_the_leadership_PAC'] == 'yes'), 'the 14')
    equal(len({r['politician'] for r in Q if r['on_Energy_and_Commerce'] == 'yes' and r['party'] == 'Republican'}), 7, 'seven Republicans')
    m = [r for r in Q if r['chamber'] in ('House', 'Senate')]
    equal((len(m), len({r['politician'] for r in m}), round(sum(float(r['dollars_from_people_at_Anthropic']) for r in m))), (118, 116, 1767381), 'members')
    equal([(r['party'], r['members']) for r in rows('by_party')], [('Democrat', '62'), ('Republican', '53'), ('Independent', '1')], 'the parties')
    equal({r['month']: (r['dollars'], r['people'], r['leadership_PACs']) for r in M}['2026-09'], ('640000', '34', '48'), 'September')
    for r in Q:
        equal(round(100*float(r['dollars_from_people_at_Anthropic'])/float(r['dollars_from_all_named_people'])), int(r['percent']), r['leadership_PAC'])
    equal(({r['month']: r['of_it_from_one_person'] for r in M}['2026-02'], sum(int(r['of_it_from_one_person']) for r in M)), ('145000', 230000), 'one person')
    equal((R[0]['of_them_from_people_who_list_Anthropic'], R[1]['their_dollars'], R[1]['dollars']), ('0', '35000', '66500'), 'Ross')
    page, limits, alt = [(ROOT/x).read_text(encoding='utf-8') for x in ('README.md', 'LIMITS.md', 'ALT.txt')]
    equal(page.splitlines()[0], '# Anthropic’s people put $1.8 million into 116 lawmakers’ second wallets.', 'headline')
    equal((limits.startswith('# What this page does not show\n'), len(alt) < 1000, 'no paper found says why somebody gave' in alt), (True,)*3, 'page, limits, alt')
    if args.papers:
        tree = XML.parse(args.papers/'MemberData_20261223.xml').getroot()
        d = {m.findtext('member-info/official-name') for m in tree.find('members') if m.findtext('member-info/party') == 'D'}
        e = {m.findtext('member-info/official-name') for m in tree.find('members') if m.findtext('member-info/party') == 'D' and any(z.get('comcode') == 'IF00' for z in m.find('committee-assignments'))}
        equal((len(e), len(d)-len(e)), (24, 192), 'the Clerk’s list')
    for r in rows_of(ROOT/'sources.tsv'):
        if r['address'].startswith('tables/'):
            equal(digest(ROOT/r['address']), r['sha256'], r['file'])
        elif args.papers and r['file']:
            equal(digest(args.papers/r['file']), r['sha256'], r['file'])
    if args.papers:
        read = lambda f: ' '.join(html.unescape(re.sub('<[^>]*>', ' ', (args.papers/f).read_text(encoding='utf-8', errors='replace'))).split())
        for f, w in (('fec_types.html', 'Members of Congress and other political leaders often establish'), ('fec_types.html', 'to support candidates for various federal and nonfederal offices'), ('fec_limits.html', 'Individual $3,500* per election $5,000 per year'),
                     ('BILLSTATUS-119hr9925.xml', 'Referred to the Committee on Energy and Commerce'), ('nextgov_dec17.html', 'when Democrats take control of both chambers in January')):
            equal(w in read(f), True, f+': '+w)
        print('Papers match.')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        equal((ROOT/link).is_file(), True, 'local link '+link)
    import draw_card
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            equal(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, True, 'image '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, f = line.split('  ', 1)
        equal(digest(ROOT/f), h, f)
    print('$1,822,381 from more than 50 people to 120 leadership PACs.')
    print('Card, previews and manifest match.')
    print('count: PASS')


def rows_of(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, AttributeError) as exc:
        sys.exit('count: FAIL — '+str(exc))
