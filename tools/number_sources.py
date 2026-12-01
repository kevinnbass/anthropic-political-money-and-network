"""Write build/number_sources.tsv and story.tsv from the final build (build/card_numbers.tsv, build/headlines.tsv), so no file
disagrees with the cards. Earlier rounds' story rows are kept in story-v1.tsv and story-v2.tsv."""
import csv
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import B  # noqa: E402
H = B
N = list(csv.DictReader(open(B / 'card_numbers.tsv'), delimiter='\t'))
NAME = {'1': 'anthropic-political-money', '2': 'anthropic-network-and-congress'}
VAR = {'full': 'tall', '-short': 'tall-short', '-square': 'square'}
with open(B / 'number_sources.tsv', 'w', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['file', 'part', 'printed', 'kind', 'source'])
    for r in N:
        src = {'fact': 'tables/facts.tsv', 'fact1': 'tables/facts.tsv', 'cell': 'table cell', 'sum': 'sum of facts', 'literal': 'literal'}.get(r['kind'], r['kind'])
        if r['card'] == '2' and r['kind'] == 'fact': src = 'tables/c2_facts.tsv'
        w.writerow([f"{NAME[r['card']]}-{VAR[r['variant']]}.png", r['part'], r['printed'], r['kind'], f"{src} [{r['ref']}]"])
HD = {r['card']: r['headline'] for r in csv.DictReader(open(B / 'headlines.tsv'), delimiter='\t')}
ROWS = [
 ('v3', '1', 'chosen', HD['1'], "owner 2026-11-30: grand total and past-year share only (no three-month share); four kinds of giver named (reader M4); share without the $40M in the sub-line (reader M5)"),
 ('v3', '1', 'rejected', 'the v2 headline with the three-month share', 'owner 2026-11-30: "don\'t need to do mention past 3 months"'),
 ('v3', '1', 'rejected', 'a headline naming Anthropic first as the giver of the whole sum', 'reader M4: reads as the company\'s money; the people\'s and lobbyists\' money is their own'),
 ('v3', '2', 'chosen', HD['2'], 'reader N1-N3: appearances by distinct witnesses; fellows placed by a network-funded fellowship; AI, biosecurity and related work'),
 ('v3', '2', 'rejected', "Anthropic's network: $931 million ...; 26 people sent to work on the Hill, 73 witnesses before Congress", 'reader N1-N3: 73 is appearances (40 people); "sent" not supported; the class is wider than AI'),
 ('v3', '2', 'rejected', '457 of 533 members have at least one tie to Anthropic\'s network', 'kept as the Congress panel numeral; needs the definitions before it'),
]
with open(H / 'story.tsv', 'w', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['round', 'card', 'status', 'headline', 'why']); w.writerows(ROWS)
print(len(N), 'numbers;', len(ROWS), 'story rows')
