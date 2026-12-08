#!/usr/bin/env python3
"""Tests confirm.tsv (or the file given): one allowed verdict per claim in claims.tsv's order; every quotation of printed_found
found in the page or document named; every key=value of recomputed_value recomputed again by calling tools/recompute.py.
Without an argument it also runs the control: a copy in scratch/ with one figure and one quotation changed must FAIL.
Last line: PASS or FAIL with counts."""
import csv
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recompute as rc  # noqa: E402

F = Path(__file__).resolve().parents[1]
VERDICTS = {"CONFIRMED", "CONFIRMED, WORDING", "NOT CONFIRMED", "NOT DECIDABLE FROM THE FOLDER", "NOT READ"}
_cache = {}


def target_text(name):
    if name not in _cache:
        if name.startswith("card-"):
            _cache[name] = rc.page_text((F / "repo/build" / name).read_text(encoding="utf-8"))
        else:
            _cache[name] = re.sub(r"\s+", " ", (F / "repo" / name).read_text(encoding="utf-8"))
    return _cache[name]


def check(path, recomputed):
    fails, n = [], 0
    order = [l.split("\t")[0] for l in (F / "claims.tsv").read_text(encoding="utf-8").splitlines()[1:] if l.strip()]
    rows = list(csv.DictReader(open(path, encoding="utf-8", newline=""), delimiter="\t"))
    n += 1
    if [r["claim_id"] for r in rows] != order:
        fails.append("claim order or set differs from claims.tsv")
    for r in rows:
        cid = r["claim_id"]
        n += 1
        if r["verdict"] not in VERDICTS:
            fails.append(f"{cid}: verdict {r['verdict']!r} not in the list")
        if r["verdict"] != "CONFIRMED" and not r["correction"].strip():
            fails.append(f"{cid}: no correction for a verdict other than CONFIRMED")
        for m in re.finditer(r"([\w./-]+): «(.*?)»", r["printed_found"]):
            n += 1
            if m.group(2) not in target_text(m.group(1)):
                fails.append(f"{cid}: quotation not found in {m.group(1)}: {m.group(2)[:60]!r}")
        if cid not in recomputed:
            recomputed[cid] = rc.run(cid)
        for item in r["recomputed_value"].split(" | "):
            k, _, v = item.partition("=")
            n += 1
            if recomputed[cid].get(k) != v:
                fails.append(f"{cid}: {k}={v!r} recomputed as {recomputed[cid].get(k)!r}")
    return n, fails


def main():
    path = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else F / "confirm.tsv"
    recomputed = {}
    n, fails = check(path, recomputed)
    print(f"run on {path.relative_to(F)}: {n} checks, {len(fails)} failed")
    for f in fails:
        print("  FAIL", f)
    control_ok = True
    if len(sys.argv) == 1:
        ctl = F / "scratch/confirm_control.tsv"
        if ctl.exists():
            k = 1
            while (F / f"scratch/confirm_control.tsv.prior-{k}").exists():
                k += 1
            ctl.rename(F / f"scratch/confirm_control.tsv.prior-{k}")
        shutil.copyfile(path, ctl)
        t = ctl.read_text(encoding="utf-8")
        a, b = "others_usd=190711487", "others_usd=190741487"
        c, d = "«$916 million in grants for AI", "«$917 million in grants for AI"
        assert t.count(a) == 1 and t.count(c) == 1
        ctl.write_text(t.replace(a, b).replace(c, d), encoding="utf-8")
        cn, cf = check(ctl, recomputed)
        print(f"control run on {ctl.relative_to(F)} (one figure: {a} -> {b}; one quotation: {c[1:]} -> {d[1:]}): {cn} checks, {len(cf)} failed")
        for f in cf:
            print("  control FAIL", f)
        control_ok = len(cf) == 2 and any("others_usd" in f for f in cf) and any("quotation" in f for f in cf)
        print("control:", "caught both changes (FAIL as required)" if control_ok else "NOT caught")
    ok = not fails and control_ok
    print(f"{'PASS' if ok else 'FAIL'} checks {n} failed {len(fails)} claims {n and len(recomputed)} control {'caught 2 of 2' if control_ok else 'not caught'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
