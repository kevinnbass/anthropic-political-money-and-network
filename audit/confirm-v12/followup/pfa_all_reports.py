#!/usr/bin/env python3
"""The other direction of claim M05, which the confirm lane could not decide from its folder: over EVERY report file the project
holds for the seven committees that report money from Public First Action (not only the 14 files the card's table cites), list
each report (form, report code, coverage, filed) and every Schedule A line whose contributor is Public First Action, then compare
the lines with the 25 the card counts. Read-only. Arguments: 1 the project's filings folder; 2 the repository's tables/pfa_gave.tsv.
A line found in an original report and again in its amendment is one line (same committee, date, amount, transaction id)."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

FIL, GAVE = Path(sys.argv[1]), Path(sys.argv[2])
gave = list(csv.DictReader(GAVE.open(encoding="utf-8"), delimiter="\t"))
committees = sorted({r["recipient_id"] for r in gave})
counted = defaultdict(list)
for r in gave:
    counted[r["recipient_id"]].append((r["date"].replace("-", ""), f'{float(r["amount"]):.2f}', r["file"]))


def records(path):
    raw = path.read_bytes().decode("latin-1")
    sep = "\x1c" if "\x1c" in raw else ","
    for line in raw.split("\n"):
        line = line.rstrip("\r")
        if line:
            yield next(csv.reader([line])) if sep == "," else line.split(sep)


seen = defaultdict(dict)       # committee -> (date, amount, tran) -> [files]
post_general = defaultdict(list)
n_files = 0
for c in committees:
    for f in sorted((FIL / c).glob("*.fec")):
        n_files += 1
        head = None
        for rec in records(f):
            form = rec[0].strip('"')
            if head is None and form.startswith("F3"):
                head = rec
                code = rec[9] if len(rec) > 9 else ""
                if code == "30G":
                    post_general[c].append((f.stem, form, rec[13], rec[14]))
            if form.startswith("SA"):
                name = " ".join(x for x in rec[5:12]).upper()
                if "PUBLIC FIRST ACTION" in name:
                    key = (rec[19], f"{float(rec[20]):.2f}", rec[2])
                    seen[c].setdefault(key, []).append(f.stem)
print("committees", len(committees), "| report files read", n_files)
missing = extra = 0
for c in committees:
    lines = seen[c]
    have = {(d, a) for d, a, _ in counted[c]}
    found = {(d, a) for d, a, _ in lines}
    not_counted = sorted(found - have)
    not_found = sorted(have - found)
    missing += len(not_counted)
    extra += len(not_found)
    tot = sum(float(a) for _, a, _ in lines)
    print(f"{c}: lines in the reports held {len(lines)} (${tot:,.2f}); counted on the card {len(counted[c])} (${sum(float(a) for _, a, _ in counted[c]):,.2f}); "
          f"in a report but not counted {len(not_counted)} {not_counted[:4]}; counted but in no report held {len(not_found)} {not_found[:4]}; "
          f"post-general reports held {post_general[c] or 'none'}")
print("control: the search finds the line of UnidosUS Action PAC:", ("20261027", "50000.00") in {(d, a) for d, a, _ in seen["C00684258"]})
print("RESULT lines in a report held but not counted:", missing, "| counted but in no report held:", extra)
