"""Small helpers: read a table, hash a file."""
import csv
import hashlib
from pathlib import Path

BUILD = Path(__file__).resolve().parent
ROOT = BUILD.parent
T = ROOT / 'tables'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def table(name):
    return rows(T / (name + '.tsv'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
