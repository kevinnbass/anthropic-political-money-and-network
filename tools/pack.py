"""The congress pack's rows and filters, as tools/build_tables2_v3.py uses them (in the project it imported
scripts/build_figures2.py, which loads every pack table). Here they come from extracts under data/inputs/congress/research/
(only the rows and columns that script reads; data/inputs/MANIFEST.tsv says which) and the evidence roles from
data/inputs/congress/case_roles.tsv (the extract of the pack's case.json: row id -> its binding role).
The functions are the pack's own: load (skips lines starting with #), ev (bound as evidence), amt, cause_of."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import PACK  # noqa: E402
R = PACK / 'research'


def load(name):
    with open(R / f'{name}.csv', encoding='utf-8', errors='replace', newline='') as fh:
        return list(csv.DictReader(l for l in fh if not l.startswith('#')))


with open(PACK / 'case_roles.tsv', encoding='utf-8', newline='') as _fh:
    ROLE = {r['row_id']: r['role'] for r in csv.DictReader(_fh, delimiter='\t')}
ev = lambda r: ROLE.get(r['row_id']) == 'evidence'  # noqa: E731


def amt(v):
    try:
        return float((v or '0').replace(',', '').replace('$', '') or 0)
    except ValueError:
        return 0.0


CAUSE = {r['row_id']: r['cause_class'] for r in csv.DictReader(l for l in open(R / 'grant_causes.csv', encoding='utf-8') if not l.startswith('#'))}


def cause_of(r):
    return CAUSE.get(r['row_id'], 'unclassified')


EN = load('entities'); TV = load('travel'); MS = load('member_statements'); RD = load('revolving_door')
GR = load('grants'); SP = load('super_pac_c4'); HM = load('hard_money')
