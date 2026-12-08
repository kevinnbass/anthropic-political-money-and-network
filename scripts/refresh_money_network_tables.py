"""Replace three of the money card's inputs with the congress project's tables as they stand (first used for v12).

This runs only where the project is (the author's machine); a clone never needs it. The three tables are the project's reading
of committees' own FEC reports: AnthroPAC's gifts, the receipts of the committees Public First Action funded, and the per-member
summary of outside spending by network committees. The project read them again on 2026-12-06 (AnthroPAC's post-general report
among the new filings). Nothing else of the snapshot is touched: people's gifts, the company's gifts, the lobbying tables and the
network card's inputs stay as they are. Usage:

    python3 scripts/refresh_money_network_tables.py PROJECTS RELEASE

PROJECTS  the folder that holds the congress pack (congress/)
RELEASE   words that name the tables' state, written into the manifest (for example: "the project's tables of 2026-12-06")

Replaces data/inputs/congress/research/money-trace-20261126/network/{anthropac_gifts,members_summary,receipts}.tsv and their
rows of data/inputs/MANIFEST.tsv; a file whose bytes did not change keeps its row. Every other manifest row is kept byte for byte."""
import csv, datetime, hashlib, io, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJ, RELEASE = Path(sys.argv[1]).resolve(), sys.argv[2]
MT = PROJ / 'congress' / 'research' / 'money-trace-20261126'
INP = ROOT / 'data' / 'inputs'
def sha(b): return hashlib.sha256(b).hexdigest()
def ftime(p): return datetime.datetime.fromtimestamp(p.stat().st_mtime, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
man = INP / 'MANIFEST.tsv'
lines = man.read_text(encoding='utf-8').split('\n')
cols = lines[0].split('\t')
assert cols == ['path', 'original_path', 'sha256', 'bytes', 'what', 'producer', 'original_file_time_utc', 'v5_file_time_utc', 'status', 'note'], cols
changed = same = 0
for name in ('anthropac_gifts.tsv', 'members_summary.tsv', 'receipts.tsv'):
    src = MT / 'network' / name
    rel = f'data/inputs/congress/research/money-trace-20261126/network/{name}'
    idx = [i for i, l in enumerate(lines) if l.split('\t', 1)[0] == rel]
    assert len(idx) == 1, (rel, idx)
    old = next(csv.DictReader(io.StringIO(lines[0] + '\n' + lines[idx[0]]), delimiter='\t'))
    b = src.read_bytes()
    if sha(b) == old['sha256']:
        same += 1
        continue
    shutil.copyfile(src, ROOT / rel)
    new = dict(old, sha256=sha(b), bytes=len(b), original_file_time_utc=ftime(src), v5_file_time_utc='',
               status=f'replaced for v12: the file as it stood in {RELEASE}', note='v5 to v11 held the file as v5 read it (2026-11-30)')
    buf = io.StringIO(); csv.DictWriter(buf, cols, delimiter='\t', lineterminator='').writerow(new)
    lines[idx[0]] = buf.getvalue(); changed += 1
man.write_text('\n'.join(lines), encoding='utf-8')
print(f'three tables: {changed} with new bytes (manifest rows replaced), {same} with the bytes the snapshot held (rows kept)')
