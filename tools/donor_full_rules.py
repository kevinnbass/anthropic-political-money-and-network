"""The duplicate signatures the checks use (check C14/M1-type: no transaction listed twice), copied verbatim from the congress
project's scripts/donor_full.py (sha256 70bf7851e2c3f0e5635b1d7e14a030d3dfa12913954dbf5fabd1b120b80e5233, read 2026-12-01):
f2, tran_key, name_key, dup_problems. Nothing else of that script is used here."""
from __future__ import annotations
import collections, re


def f2(x):
    try:
        return float(str(x).replace("$", "").replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def tran_key(t):
    return re.sub(r"\s+", "", (t or "")).upper()


def name_key(n):
    return re.sub(r"\s+", " ", (n or "").upper().replace('"', "")).strip(" .,")


def dup_problems(rows, allowed=frozenset()):
    """Rows of one built table that are, by DUP_RULES R1 or R2, one transaction listed twice (the chain rule needs the e-filing index and is
    checked at the join). allowed: pairs listed as suspected in donor_other_federal_duplicates.tsv. -> list of descriptions."""
    out = []
    g = collections.defaultdict(list)
    for r in rows:
        g[(r.get("period", ""), r["recipient_id"], tran_key(r["tran_id"]), r["file_num"])].append(r)
    for k, v in g.items():
        if k[2] and len(v) > 1:
            out.append(f"R1 {k[1]} tran {k[2]} file {k[3]}: {len(v)} rows ({'; '.join(sorted({x['source'][:12] for x in v}))})")
    g1 = collections.defaultdict(list)      # the R1-amend signature: one committee and transaction id from the bulk file and from e-filing
    for r in rows:
        g1[(r.get("period", ""), r["recipient_id"], tran_key(r["tran_id"]))].append(r)
    for k, v in g1.items():
        srcs = {x["source"][:8] for x in v}
        if k[2] and len(v) > 1 and len({x["file_num"] for x in v}) > 1 and len(srcs) > 1 and (k[1], k[2], k[2]) not in allowed:
            out.append(f"R1-amend {k[1]} tran {k[2]} files {sorted({x['file_num'] for x in v})}: {len(v)} rows ({'; '.join(sorted(srcs))})")
    g2 = collections.defaultdict(list)
    for r in rows:
        g2[(r.get("period", ""), r["recipient_id"], r["date"], round(f2(r["gross_usd"]), 2), name_key(r["name_as_filed"]))].append(r)
    for k, v in g2.items():
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                a, b = tran_key(v[i]["tran_id"]), tran_key(v[j]["tran_id"])
                if a and b and a != b and (a in b or b in a) and (k[1], a, b) not in allowed and (k[1], b, a) not in allowed:
                    out.append(f"R2 {k[1]} {k[2]} {k[3]:.2f} trans {a} / {b}")
    return out


