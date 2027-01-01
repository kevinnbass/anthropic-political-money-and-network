#!/usr/bin/env python3
"""Adds up every line again and holds the tables, the page and the card's words against it.
  python3 -B build/count.py --check            the lines against the tables and the words
  python3 -B build/count.py --papers FOLDER    the same, and each line against your own copies of the reports (NUMBER.fec, addresses in tables/the_lines.tsv)"""
import csv, hashlib, re, sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
KIND = ('employees', 'PAC', 'lobbyists')
def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f, delimiter='\t'))
def usd(v): return f'${v:,.0f}'
def need(ok, what):
    if not ok: sys.exit('count: FAIL: '+what)
def numbers():
    S, L = table('the_23_senators'), table('the_lines'); T = defaultdict(D)
    for r in L: T[r['senator'], r['kind of giver']] += D(r['dollars'])
    need(len(S) == 23 and {k[0] for k in T} <= {r['senator'] for r in S}, 'the 23')
    for r in S:
        v = [T[r['senator'], k] for k in KIND]
        need([D(r[k]) for k in KIND] == v and D(r['all three']) == sum(v), 'the lines give another sum: '+r['senator'])
    need([D(r['all three']) for r in S] == sorted((D(r['all three']) for r in S), reverse=True), 'the order')
    day = lambda a: sum(D(r['dollars']) for r in L if r['day of the gift'] >= a)
    n = {k: (sum(D(r[k]) for r in S), sum(D(r[k]) > 0 for r in S)) for k in KIND}
    n['all'] = (sum(D(r['all three']) for r in S), sum(D(r['all three']) > 0 for r in S)); n['year'] = day('2025-12-03'); n['2025'] = day('2025-01-01')
    n['since 2025'] = sum(sum(D(r['dollars']) for r in L if r['senator'] == s['senator'] and r['day of the gift'] >= '2025-01-01') > 0 for s in S)
    need(all(r['day of the gift'] <= '2026-11-23' for r in L), 'a gift after the reports end'); return S, L, n
def papers(L, folder):
    name = re.compile(r'(^|[^A-Z])ANTHROPIC(?! ?(FOUND|PHIL|PRIN))'); got = 0; seen = set()
    for r in L:
        if not r['report'].isdigit(): continue
        need((r['report'], r['line in the report']) not in seen, 'a line twice'); seen.add((r['report'], r['line in the report']))
        q = (folder/(r['report']+'.fec')).read_bytes().split(b'\n')[int(r['line in the report'])-1].decode('latin1').replace('"', '').split('\x1c')
        who = 'C00946111' if r['kind of giver'] == 'PAC' else r['committee']; sign = -1 if r['how'] == 'paid back' else 1
        need(q[1].upper() == who and sign*D(q[20]) == D(r['dollars']) and q[19] == r['day of the gift'].replace('-', ''), 'the report says something else: '+r['report']+' line '+r['line in the report'])
        if r['kind of giver'] == 'employees' and sign == 1: need(name.search((q[23]+'|'+q[24]).upper()), 'no Anthropic in the line')
        if r['kind of giver'] == 'PAC': need(r['committee'] in q, 'another receiver')
        got += 1
    print(got, 'lines found again in the reports')
def check():
    S, L, n = numbers(); page = (ROOT/'README.md').read_text(encoding='utf-8'); alt = (ROOT/'ALT.txt').read_text(encoding='utf-8'); lim = (ROOT/'LIMITS.md').read_text(encoding='utf-8')
    for r in S:
        need(f"| {r['senator']} | {r['party']}-{r['state']} | {usd(D(r['all three']))} | {usd(D(r['employees']))} | {usd(D(r['PAC']))} | {usd(D(r['lobbyists']))} |" in page, 'a senator on the page: '+r['senator'])
        need(f"{r['senator']} {usd(D(r['all three']))}" in alt, 'a senator in the description: '+r['senator'])
    for w in (f"{n['all'][1]} of the 23", usd(n['all'][0]), *(usd(n[k][0]) for k in KIND), *(f'to {n[k][1]} of them' for k in KIND), f"{100*n['year']/n['all'][0]:.0f}%", usd(n['2025']), f"{n['since 2025']} senators"): need(w in page, 'not on the page: '+w)
    F = table('not_in_the_count')
    for r in F: need(f"| {r['who']} | {usd(D(r['dollars']))} |" in page, 'what is not in the count: '+r['who'])
    known = {usd(D(r[k])) for r in S for k in ('all three', *KIND)} | {usd(D(r['dollars'])) for r in F} | {usd(n[k][0]) for k in (*KIND, 'all')} | {usd(n['2025']), '$200'} | {usd(D(r[k])) for r in table('joint_funds') for k in ('gifts from people at Anthropic', 'counted')} | {usd(D(r['dollars'])) for r in table('paid_back')}
    less = {s: sum(D(r['dollars']) for r in L if r['senator'] == s and r['committee'] not in ('C00823930', 'C00772228', 'TEAM KATIE')) for s in ('Katie Britt', 'Kevin Cramer')}
    need(f"Britt has {usd(less['Katie Britt'])} and Cramer {usd(less['Kevin Cramer'])}" in lim and f"Each of the {len(L)} lines" in page, 'without the two funds, or how many lines'); known |= {usd(v) for v in less.values()}
    for where, t in (('README', page), ('ALT', alt), ('LIMITS', lim)):
        for x in re.findall(r'\$\d[\d,]*', t): need(x.rstrip(',') in known, where+' has a sum that is in no table: '+x)
    for r in table('paid_back'): need(-sum(D(x['dollars']) for x in L if x['senator'] == r['who'] and x['how'] in ('paid back', 'check voided') and x['kind of giver'] == r['kind of giver']) == D(r['dollars']), 'paid back: '+r['who'])
    for r in table('joint_funds'):
        if r['lines']: need(sum(D(x['dollars']) for x in L if x['senator'] == r['senator'] and x['kind of giver'] == 'employees' and x['how'].startswith(r['lines'])) == D(r['counted']), 'a joint fund: '+r['senator'])
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1); need(hashlib.sha256((ROOT/k).read_bytes()).hexdigest() == a, 'another file: '+k)
    return L
if __name__ == '__main__':
    L = check()
    if '--papers' in sys.argv: papers(L, Path(sys.argv[sys.argv.index('--papers')+1]))
    print('count: PASS')
