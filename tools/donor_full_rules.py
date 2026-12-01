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




# v8: the project's first-name variant rule, verbatim from scripts/donor_full.py (SHORT and first_variant), for check X14 (donor_full.py sha256 fe6368ad09a423a691bfe683695bbdb5d9026a6ed349cfeb3b5519a9d05eb781, read 2026-12-01)
SHORT = {"TIMOTHY": ["TIM"], "THOMAS": ["TOM"], "MATTHEW": ["MATT"], "MATT": ["MATTHEW"], "MICHAEL": ["MIKE"], "MIKE": ["MICHAEL"], "NICHOLAS": ["NICK"], "SAMUEL": ["SAM"],
         "WILLIAM": ["WILL", "BILL"], "BENJAMIN": ["BEN"], "DANIEL": ["DAN"], "ANDREW": ["ANDY", "DREW"], "JACOB": ["JAKE"], "CHRISTOPHER": ["CHRIS"], "ROBERT": ["ROB", "BOB"],
         "ELIZABETH": ["LIZ", "BETH"], "KATHERINE": ["KATE", "KATIE"], "ALEXANDER": ["ALEX"], "JEFFREY": ["JEFF"], "DAVID": ["DAVE"], "JOSEPH": ["JOE"], "STEVEN": ["STEVE"],
         "MONTGOMERY": ["MONTY"], "MONTY": ["MONTGOMERY"], "NATHANIEL": ["NATE", "NATHAN"], "JONATHAN": ["JON"], "EDWIN": ["ED"], "RAPHAEL": ["RAFE"],
         "HENRY": ["HANK"]}      # HENRY/HANK added 2026-11-30 (round 4: Cal-Access files "Dempsey, Hank", Anthropic PBC; the giver is DEMPSEY,HENRY)


def first_variant(a, b):
    """Two filed first names that are one name: equal letters, a short form of SHORT, or one letter apart (6+ letters, same initial:
    Nicolas / Nicholas)."""
    a, b = re.sub(r"[^A-Z]", "", (a or "").upper()), re.sub(r"[^A-Z]", "", (b or "").upper())
    if not a or not b:
        return False
    if a == b or b in SHORT.get(a, []) or a in SHORT.get(b, []):
        return True
    if min(len(a), len(b)) >= 6 and a[0] == b[0] and abs(len(a) - len(b)) <= 1:
        if len(a) == len(b):
            return sum(x != y for x, y in zip(a, b)) == 1
        s_, l_ = (a, b) if len(a) < len(b) else (b, a)
        return any(l_[:i] + l_[i + 1:] == s_ for i in range(len(l_)))
    return False
