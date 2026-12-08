"""Replace the network card's pack objects in the input snapshot with the congress pack as it stands (first used for v11).

This runs only where the pack is (the author's machine); a clone never needs it. scripts/vendor_inputs.py made the snapshot the
cards of v5 to v10 were built from, and for the network card it kept the values v5 read. From v11 the network card reads the pack
as it stood when this script ran. Nothing of the money card's inputs is touched (the money trace tables, the three-chairmen
tables, the lake results, the saved sources). Usage:

    python3 scripts/refresh_network_inputs.py PROJECTS EFFECT_JSON RELEASE

PROJECTS     the folder that holds the congress pack (congress/)
EFFECT_JSON  the grants measure computed on that pack: the pack's figure functions with and without the recommendation rows that
             have no payment record (the output of the pack's PG16 effect.py, run on the pack as it stands; docs/ROUNDS.md says how)
RELEASE      words that name the pack's state, written into the manifest (for example: "the pack's release of 2026-12-08, public
             commit c8b3e2b")

Replaces under data/inputs/congress/: story/data.json, research/members_network.csv, the six figure pages, the PG16 effect file,
the README excerpt, the extracts of the gated tables (entities, travel, testimony_from_statements, member_statements,
revolving_door, grants, grants_dba_names, super_pac_c4, hard_money, grant_payment_unproven), research/grant_causes.csv and case_roles.tsv; and
the rows of data/inputs/MANIFEST.tsv of those whose bytes changed. Every other manifest row is kept byte for byte. The extract rules are the ones of
scripts/vendor_inputs.py, section 5."""
import csv, datetime, hashlib, os, re, shutil, sys
from pathlib import Path

csv.field_size_limit(10 ** 9)
ROOT = Path(__file__).resolve().parents[1]
PROJ, EFFECT, RELEASE = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3]
CONG = PROJ / 'congress'
INP = ROOT / 'data' / 'inputs'
NEW = {}


def sha(b): return hashlib.sha256(b).hexdigest()
def ftime(p): return datetime.datetime.fromtimestamp(p.stat().st_mtime, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def manifest(dest, orig, what, producer, status, note='', orig_time=None):
    b = dest.read_bytes()
    NEW[dest.relative_to(ROOT).as_posix()] = {
        'path': dest.relative_to(ROOT).as_posix(), 'original_path': orig if isinstance(orig, str) else orig.relative_to(PROJ).as_posix(),
        'sha256': sha(b), 'bytes': len(b), 'what': what, 'producer': producer,
        'original_file_time_utc': orig_time or ftime(orig), 'v5_file_time_utc': '', 'status': status, 'note': note}


WHOLE = f'replaced for v11: the file as it stood in {RELEASE}'
WORK = f"replaced for v11: the pack's working file at {RELEASE}"   # round 14: the public copy's member table is a later build of the same day; story/data.json is not in it
PART = f'replaced for v11: from {RELEASE}'


def copy(src, dest_rel, what, producer, note='', status=None):
    dest = INP / dest_rel; dest.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, dest)
    manifest(dest, src, what, producer, status or WHOLE, note)


# ---- the pack's computed objects, the member join, the figure pages
copy(CONG / 'story/data.json', 'congress/story/data.json', "the pack's computed objects (story/data.json) the network card reads", 'congress pack, scripts/story_data.py',
     'whole, as the pack wrote it (v5 to v10 held a file with four fields set back to the values v5 read)', status=WORK + '; not part of the public copy')
copy(CONG / 'research/members_network.csv', 'congress/research/members_network.csv', 'the pack member join: one row per member, the evidence row ids of each kind of tie',
     'congress pack, scripts/build_join.py', 'the card prints the file time of this table (original_file_time_utc)',
     status=WORK + '; the public copy holds the same rows in a later build of the same day (its build stamp differs)')
for g in sorted(CONG.glob('figures/congress-*.html')):
    if re.match(r'congress-(01|05|21|24|25|26)-', g.name):
        copy(g, f'congress/figures/{g.name}', 'a pack figure page the network card reads numbers from', 'congress pack figure builders')

# ---- the grants measure
dest = INP / 'congress/research/gap-sweep-20261127/promotion/PG16-20261128/effect.json'
shutil.copyfile(EFFECT, dest)
manifest(dest, 'computed for this repository: the pack\'s research/gap-sweep-20261127/promotion/PG16-20261128/effect.py run on a copy, on ' + RELEASE,
         'grants for AI and related work with and without SFF recommendations that have no payment record', 'congress pack, promotion PG16 (its script, run again)',
         f'recomputed for v11 on {RELEASE}',
         "the pack's own effect.json is of 2026-11-28 and was not rewritten; the script's two forms were emptied for the run, because the pack already holds them "
         "(docs/ROUNDS.md, round 12)", orig_time=ftime(EFFECT))

# ---- the README excerpt (two sentences the build tests)
def collapse(t): return re.sub(r'\s+', ' ', t)


src = CONG / 'README.md'; raw = src.read_bytes(); t = collapse(raw.decode('utf-8', errors='replace'))
spans = []
for n in ['The headline stays 457 of 533.', 'each fellow and office choose each other']:
    i = t.find(n)
    if i < 0: raise SystemExit(f'needle not found in {src}: {n!r}')
    spans.append([max(0, i - 300), min(len(t), i + len(n) + 300)])
spans.sort(); merged = []
for a, b in spans:
    if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
    else: merged.append([a, b])
dest = INP / 'congress/README.md'
dest.write_text(f'EXCERPT, not the whole page.\nsource: congress pack README.md\nsaved copy: congress/README.md sha256 {sha(raw)} bytes {len(raw)} (file time {ftime(src)})\n'
                f'passages: each passage a card quotes or the build or a check reads, with context; passages are separated by a line […]\n====\n'
                + '\n[…]\n'.join(t[a:b] for a, b in merged) + '\n', encoding='utf-8')
manifest(dest, src, 'the pack README: two sentences the build tests', 'congress pack', 'excerpt; ' + PART,
         'the lines the build or a check reads; the whole file is not part of this repository')

# ---- extracts of the pack's gated tables (the rows and columns tools/build_tables2_v3.py reads; rules of vendor_inputs.py section 5)
sys.path.insert(0, str(CONG / 'scripts')); os.chdir(CONG)
import build_figures as bf  # noqa: E402
import build_figures2 as b2  # noqa: E402
SJ = [r for r in csv.DictReader(l for l in open(CONG / 'research/members_network.csv', encoding='utf-8') if not l.startswith('#')) if r['cohort'] == 'sitting']
ids = lambda col: {i for r in SJ for i in (r[col] or '').split()}


def extract(name, rows, cols, why):
    dest = INP / 'congress/research' / f'{name}.csv'
    with open(dest, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols, extrasaction='ignore', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    manifest(dest, CONG / 'research' / f'{name}.csv', why, 'congress pack (gated rows)', 'extract; ' + PART,
             f'{len(rows)} rows; columns {", ".join(cols)} (the rest of the table is not read)')
    return {r['row_id'] for r in rows if 'row_id' in r}


keep = set()
keep |= extract('entities', b2.EN, ['row_id', 'name'], 'roster entities: row id and name (witness capacity; one roster name test)')
t9 = ids('t9_ids'); keep |= extract('travel', [r for r in b2.TV if (r['event'] or '').startswith('hearing testimony') or r['row_id'] in t9],
                                    ['row_id', 'event', 'entity_id', 'traveler', 'date', 'source_type'], 'hearing testimony rows, and the travel rows members_network.csv cites')
TS = bf.load('testimony_from_statements'); extract('testimony_from_statements', TS, list(TS[0].keys()), 'testimony found in member statements')
tsid = {r['row_id'] for r in TS}
keep |= extract('member_statements', [r for r in b2.MS if r['row_id'] in tsid], ['row_id', 'date', 'speaker'], 'the statement rows testimony_from_statements cites')
keep |= extract('revolving_door', [r for r in b2.RD if r['direction'] == 'network->hill'], ['row_id', 'direction', 'prior_org', 'person', 'org_now'], 'moves from network groups to Hill offices')
GRX = [dict(r, note=r['note'] if '990_group=approved_future' in (r['note'] or '') else '') for r in b2.GR if bf.ev(r) and bf.amt(r['amount_usd']) > 0]
keep |= extract('grants', GRX, ['row_id', 'payer', 'payee', 'payee_id', 'amount_usd', 'date', 'fiscal_year', 'purpose', 'program', 'member_facing_function', 'note'],
                'network funders’ grants bound as evidence with a positive amount (the only ones the build counts); note kept only where it holds '
                '990_group=approved_future, the one text the build tests')
t3b = ids('t3b_ids'); keep |= extract('super_pac_c4', [r for r in b2.SP if r['row_id'] in t3b], ['row_id', 'payer'], 'outside-spending rows members_network.csv cites (payer only)')
t1 = ids('t1_ids'); keep |= extract('hard_money', [r for r in b2.HM if r['row_id'] in t1], ['row_id', 'payer', 'amount_usd', 'date'], 'gifts of network people that members_network.csv cites')
DBA = [r for r in b2.GR if re.search(r'\(dba\s', r['payee'] or '', re.I)]
dest = INP / 'congress/research/grants_dba_names.csv'
with open(dest, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, ['row_id', 'payee'], extrasaction='ignore', lineterminator='\n'); w.writeheader(); w.writerows(DBA)
manifest(dest, CONG / 'research/grants.csv', "grant rows of any role whose recipient cell states a second name of the organisation ('dba'): the build counts the two "
         "names as one organisation, whether or not the row's money is counted", 'congress pack (gated rows)', 'extract; ' + PART,
         f'{len(DBA)} rows; columns row_id, payee (the rest of the table is not read)')
GPU = bf.load('grant_payment_unproven'); extract('grant_payment_unproven', GPU, list(GPU[0].keys()), 'grant payments that may restate an award (not added)')
shutil.copyfile(CONG / 'research/grant_causes.csv', INP / 'congress/research/grant_causes.csv')
manifest(INP / 'congress/research/grant_causes.csv', CONG / 'research/grant_causes.csv', 'one cause class per grant row', 'congress pack, lane C158', WHOLE)
dest = INP / 'congress/case_roles.tsv'
with open(dest, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['row_id', 'role'])
    for rid in sorted(keep): w.writerow([rid, bf.ROLE.get(rid, '')])
manifest(dest, CONG / 'case.json', "each extracted row's binding role in the pack's case.json (evidence or other; empty if unbound)", 'congress pack, case.json',
         'extract; ' + PART, 'the role of every row in the extracts above; case.json itself (93 MB) is not part of this repository')

# ---- the manifest: the rows above replaced, every other row as it was
man = INP / 'MANIFEST.tsv'
lines = man.read_text(encoding='utf-8').split('\n')
cols = lines[0].split('\t')
assert cols == ['path', 'original_path', 'sha256', 'bytes', 'what', 'producer', 'original_file_time_utc', 'v5_file_time_utc', 'status', 'note'], cols
import io  # noqa: E402
seen = set(); changed = same = 0
for i, l in enumerate(lines[1:], 1):
    p = l.split('\t', 1)[0]
    if p in NEW:
        seen.add(p)
        old = next(csv.DictReader(io.StringIO(lines[0] + '\n' + l), delimiter='\t'))
        if old['sha256'] == NEW[p]['sha256']:      # the snapshot already held these bytes: its row stays as it was
            same += 1
            continue
        buf = io.StringIO(); csv.DictWriter(buf, cols, delimiter='\t', lineterminator='').writerow(NEW[p])
        lines[i] = buf.getvalue(); changed += 1
missing = sorted(set(NEW) - seen)
ADD = {'data/inputs/congress/research/grants_dba_names.csv'}          # the one input added since the snapshot was made (v11)
if set(missing) - ADD: raise SystemExit(f'not in the manifest (this script replaces; it adds only {sorted(ADD)}): {missing}')
body = lines[1:-1] if lines[-1] == '' else lines[1:]
for p in missing:
    buf = io.StringIO(); csv.DictWriter(buf, cols, delimiter='\t', lineterminator='').writerow(NEW[p])
    body.append(buf.getvalue()); changed += 1
body.sort(key=lambda l: l.split('\t', 1)[0])                          # the manifest is kept sorted by path
man.write_text('\n'.join([lines[0]] + body) + ('\n' if lines[-1] == '' else ''), encoding='utf-8')
print(f'written {len(NEW)} inputs: {changed} with new bytes (manifest rows replaced), {same} with the bytes the snapshot held (rows kept); other rows untouched {len(body) - len(NEW)}')
