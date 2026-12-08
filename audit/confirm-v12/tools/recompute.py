#!/usr/bin/env python3
"""confirm-v12: independent recomputation of the 24 claims of claims.tsv from repo/data/inputs/ and sources/.

Standard library only. Reads the clone with `git show` (read-only). Runs nothing of the repository or the pack.
Rules learnt by reading code (quoted in confirm.tsv):
  grants (pack figure 21, sources/pack-c8b3e2b/scripts/build_figures2.py fig21, lines 1014-1021, 1038-1041, 1060-1062, 1068):
    rows = evidence and amount > 0 and note lacks '990_group=approved_future', less grant_payment_unproven rows;
    AI class = cause 'ai_tech_biosecurity_gcr'; year = (date or fiscal_year)[:4], 2015..2026; grantee key gkey();
    member-facing = member_facing_function non-empty.
  roles (sources/pack-c8b3e2b/scripts/build_figures.py roles(), lines 34-46): a row is evidence if any binding says so.
  'recommendation with no payment record' (sources/pack-pg16/effect.py line 258): kinds.csv kind == 'recommendation'.
Usage: python3 -I -B tools/recompute.py [claim_id ...]   (prints key=value lines)
"""
import csv
import collections
import glob
import hashlib
import html
import json
import re
import subprocess
import sys
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

F = Path(__file__).resolve().parents[1]
REPO = F / "repo"
INP = REPO / "data/inputs"
CON = INP / "congress"
MT = CON / "research/money-trace-20261126"
SRC = F / "sources"
PACK = SRC / "pack-c8b3e2b"
V10, V11, V12 = "779b6df", "80b2de5", "dafaabb"
ZERO = Decimal(0)


# ---------------------------------------------------------------- helpers
def git_show(commit, path):
    return subprocess.run(["git", "-C", str(REPO), "show", f"{commit}:{path}"], capture_output=True, check=True).stdout


def git_blob(commit, path):
    r = subprocess.run(["git", "-C", str(REPO), "rev-parse", f"{commit}:{path}"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def csv_rows(text):
    return list(csv.DictReader(l for l in text.splitlines(True) if not l.startswith("#")))


def tsv_rows(text):
    return list(csv.DictReader(text.splitlines(True), delimiter="\t"))


def rd(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def amt(v):
    try:
        return Decimal((v or "0").replace(",", "").replace("$", "") or 0)
    except Exception:
        return ZERO


def money(d):
    d = Decimal(d)
    return f"{d:.2f}" if d != d.to_integral_value() else str(int(d))


def page_text(raw):
    raw = re.sub(r"(?is)<(style|script)\b.*?</\1\s*>", " ", raw)
    raw = re.sub(r"(?s)<!--.*?-->", " ", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw)).strip()


def text_runs(raw):
    raw = re.sub(r"(?is)<(style|script)\b.*?</\1\s*>", " ", raw)
    raw = re.sub(r"(?s)<!--.*?-->", " ", raw)
    return [t for t in (re.sub(r"\s+", " ", html.unescape(x)).strip() for x in re.split(r"(?s)<[^>]+>", raw)) if t]


def changed_places(a, b, path):
    import difflib
    A = text_runs(git_show(a, path).decode("utf-8"))
    B = text_runs(git_show(b, path).decode("utf-8"))
    return sum(1 for o in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes() if o[0] != "equal")


# ---------------------------------------------------------------- grants
@lru_cache(None)
def pack_roles():
    case = json.loads(rd(PACK / "case.json"))
    out = {}
    for cl in case["claims"]:
        for el in cl.get("elements", []):
            for b in el.get("bindings", []):
                if out.get(b["row_id"]) != "evidence":
                    out[b["row_id"]] = b.get("role", "evidence")
    return out


@lru_cache(None)
def kinds():
    return {r["row_id"]: r for r in csv.DictReader(open(SRC / "pack-pg16/kinds.csv", encoding="utf-8", newline=""))}


@lru_cache(None)
def grant_state(commit):
    """grants extract, role extract, causes, unproven at a commit (None = working snapshot)."""
    def get(p):
        return git_show(commit, "data/inputs/congress/" + p).decode("utf-8") if commit else rd(CON / p)
    G = csv_rows(get("research/grants.csv"))
    roles = dict(l.split("\t") for l in get("case_roles.tsv").splitlines()[1:])
    C = {r["row_id"]: r["cause_class"] for r in csv_rows(get("research/grant_causes.csv"))}
    U = {r["row_id"] for r in csv_rows(get("research/grant_payment_unproven.csv"))}
    dba = [r["payee"] for r in csv_rows(get("research/grants_dba_names.csv"))] if (commit is None or commit != V10) else []
    return G, roles, C, U, dba


def yr(r):
    return (r["date"] or r["fiscal_year"] or "")[:4]


def gkey(v):
    return re.sub(r"(GROUP)?(AI)?$", "", re.sub(r"(INC|LLC|CORPORATION)$", "", re.sub(r"^THE", "", re.sub(r"[^A-Z0-9]", "", (v or "?").upper()))))


def counted(commit=None):
    G, roles, C, U, _ = grant_state(commit)
    base = [r for r in G if roles.get(r["row_id"]) == "evidence" and amt(r["amount_usd"]) > 0
            and "990_group=approved_future" not in (r["note"] or "")]
    rows = [r for r in base if r["row_id"] not in U]
    ai15 = [r for r in rows if C.get(r["row_id"], "unclassified") == "ai_tech_biosecurity_gcr" and "2015" <= yr(r) <= "2026"]
    return base, rows, ai15


def pack_funder(r):
    n = (r["payer"] or "").upper()
    if "TALLINN" in n or "SFF" in n or "SURVIVAL" in n:
        return "Jaan Tallinn / Survival and Flourishing Fund"
    if "COEFFICIENT" in n or "OPEN PHIL" in n and "ACTION" not in n:
        return "Coefficient Giving"
    if "OPEN PHILANTHROPY ACTION" in n:
        return "Open Philanthropy Action Fund"
    if "GOOD VENTURES" in n:
        return "Good Ventures Foundation"
    if "FUTURE OF LIFE" in n:
        return "Future of Life Institute"
    if "SCHMIDT" in n:
        return "Schmidt funds"
    if "MCCALEB" in n:
        return "Jed McCaleb"
    return r["payer"]


def s(rows):
    return sum((amt(r["amount_usd"]) for r in rows), ZERO)


def N01():
    _, _, ai = counted()
    _, _, ai10 = counted(V10)
    fs = collections.Counter()
    for r in ai:
        fs[pack_funder(r)] += amt(r["amount_usd"])
    top7 = [f for f, _ in fs.most_common(7)]
    outside = sorted((f, v) for f, v in fs.items() if f not in top7)
    return {"ai_usd": money(s(ai)), "ai_rows": len(ai), "v10_ai_usd": money(s(ai10)), "v10_ai_rows": len(ai10),
            "pack_fig21_top7_usd": money(sum(fs[f] for f in top7)),
            "pack_fig21_top7_rows": sum(1 for r in ai if pack_funder(r) in top7),
            "payers_outside_pack_top7": "; ".join(f"{f} {money(v)}" for f, v in outside)}


def _rec(commit):
    _, _, ai = counted(commit)
    K = kinds()
    rec = [r for r in ai if K.get(r["row_id"], {}).get("kind") == "recommendation"]
    return ai, rec


def N02():
    ai, rec = _rec(None)
    ai10, rec10 = _rec(V10)
    K = kinds()
    return {"norec_usd": money(s(ai) - s(rec)), "norec_rows": len(ai) - len(rec), "rec_usd": money(s(rec)), "rec_rows": len(rec),
            "v10_rec_usd": money(s(rec10)), "v10_rec_rows": len(rec10), "v10_norec_usd": money(s(ai10) - s(rec10)),
            "rec_layouts": "; ".join(sorted({K[r["row_id"]]["source_layout"] for r in rec}))}


def _grantees(commit):
    _, _, ai = counted(commit)
    bg = collections.Counter()
    for r in ai:
        bg[gkey(r["payee"])] += amt(r["amount_usd"])
    return bg


def N03():
    return {"grantees": len(_grantees(None)), "v10_grantees": len(_grantees(V10))}


def N04():
    out = {}
    for tag, c in (("", None), ("v10_", V10)):
        bg = _grantees(c)
        top = bg.most_common(18)
        out[tag + "others_n"] = len(bg) - 18
        out[tag + "others_usd"] = money(sum(bg.values()) - sum(v for _, v in top))
    bg = _grantees(None)
    vals = sorted(bg.values(), reverse=True)
    out["rank18_usd"] = money(vals[17])
    out["rank19_usd"] = money(vals[18])
    return out


def _mf(commit):
    base, rows, _ = counted(commit)
    _, _, _, _, dba = grant_state(commit)
    MF = [r for r in base if (r["member_facing_function"] or "").strip()]

    def okey(v):
        return gkey(re.sub(r"\s*\([A-Z]{2,6}\)\s*$", "", v or ""))
    alias = {}
    for p in [r["payee"] for r in MF] + dba:
        m = re.match(r"(.+?)\s*\(dba\s+(.+?)\)", p or "", re.I)
        if m:
            alias[okey(m.group(1))] = okey(m.group(2))
            alias[okey(p)] = okey(m.group(2))
    orgs = collections.defaultdict(list)
    for r in MF:
        orgs[alias.get(okey(r["payee"]), okey(r["payee"]))].append(r)
    ein = collections.defaultdict(set)
    for k, v in orgs.items():
        for r in v:
            if (r["payee_id"] or "").strip():
                ein[r["payee_id"].strip()].add(k)
    return MF, orgs, {e: ks for e, ks in ein.items() if len(ks) > 1}


def N05():
    MF, orgs, shared = _mf(None)
    MF10, orgs10, _ = _mf(V10)
    U = grant_state(None)[3]
    return {"mf_rows": len(MF), "mf_usd": money(s(MF)), "mf_orgs": len(orgs), "v10_mf_rows": len(MF10), "v10_mf_usd": money(s(MF10)),
            "v10_mf_orgs_without_dba_extract": len(orgs10), "orgs_sharing_an_ein": len(shared),
            "unproven_rows_member_facing": sum(1 for r in MF if r["row_id"] in U)}


def N06():
    out = {}
    for tag, c in (("", None), ("v10_", V10)):
        MF, orgs, _ = _mf(c)
        big = max(orgs.items(), key=lambda kv: s(kv[1]))
        cais = orgs.get("CENTERFORAISAFETYACTIONFUND", [])
        out[tag + "largest_org"] = big[0]
        out[tag + "cais_rows"] = len(cais)
        out[tag + "cais_usd"] = money(s(cais))
        if not tag:
            out["cais_payers"] = "; ".join(sorted({r["payer"] for r in cais}))
            out["cais_years"] = f"{min(yr(r) for r in cais)}-{max(yr(r) for r in cais)}"
    return out


def N07():
    c = collections.Counter(pack_roles().values())
    d = json.loads(rd(CON / "story/data.json"))["record"]
    return {"case_json_evidence": c["evidence"], "case_json_context": c["context"], "case_json_negative": c["negative"],
            "data_json_confirmed": d["confirmed"], "data_json_held": d["held"]}


def manifest():
    return {r["path"]: r for r in csv.DictReader(open(INP / "MANIFEST.tsv", encoding="utf-8"), delimiter="\t")}


def _stamp(path):
    m = re.search(r"build_join\.py (\S+Z);", rd(path).split("\n", 1)[0])
    return m.group(1) if m else ""


def N08():
    M = manifest()
    commit_day = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%cs", V11], capture_output=True, text=True).stdout.strip()
    return {"data_json_built_utc": json.loads(rd(CON / "story/data.json"))["built_utc"],
            "member_table_manifest_time": M["data/inputs/congress/research/members_network.csv"]["original_file_time_utc"],
            "member_table_own_stamp": _stamp(CON / "research/members_network.csv"),
            "public_copy_member_table_stamp": _stamp(PACK / "research/members_network.csv"),
            "v11_commit_date": commit_day}


def N09():
    new = {r["row_id"]: r for r in csv_rows(rd(CON / "research/grants.csv"))}
    old = {r["row_id"]: r for r in csv_rows(git_show(V10, "data/inputs/congress/research/grants.csv").decode())}
    gone = set(old) - set(new)
    K = kinds()
    G10, roles10, C, U, _ = grant_state(V10)
    _, _, ai10 = counted(V10)
    inside = [r for r in ai10 if r["row_id"] in gone]
    _, roles_now, _, _, _ = grant_state(None)
    return {"removed": len(gone), "added": len(set(new) - set(old)),
            "remaining_rows_with_a_changed_cell": sum(1 for k in new if k in old and new[k] != old[k]),
            "removed_usd": money(s(old[k] for k in gone)), "removed_payers": "; ".join(sorted({old[k]["payer"] for k in gone})),
            "removed_kinds": "; ".join(sorted({K[k]["kind"] + " / " + K[k]["source_layout"] for k in gone})),
            "removed_inside_v10_sum_rows": len(inside), "removed_inside_v10_sum_usd": money(s(inside)),
            "v10_minus_v11_sum": money(s(ai10) - s(counted()[2])),
            "removed_role_v10": "; ".join(sorted({roles10.get(k, "absent") for k in gone})),
            "removed_role_now": "; ".join(sorted({roles_now.get(k, "absent") for k in gone})),
            "other_role_rows_changed": sum(1 for k in set(roles10) | set(roles_now) if k not in gone and roles10.get(k) != roles_now.get(k))}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def N10():
    role = pack_roles()
    pg = {r["row_id"]: r for r in csv_rows(rd(PACK / "research/grants.csv"))}
    ex = csv_rows(rd(CON / "research/grants.csv"))
    cell_diffs = 0
    for r in ex:
        p = pg.get(r["row_id"])
        if p is None:
            continue
        for c, v in r.items():
            if c == "note":
                if v and v != p.get("note"):
                    cell_diffs += 1
            elif (p.get(c) or "") != v:
                cell_diffs += 1
    exid = {r["row_id"] for r in ex}
    left = [r for r in pg.values() if role.get(r["row_id"]) == "evidence" and amt(r["amount_usd"]) > 0 and r["row_id"] not in exid]
    cs = {r["row_id"]: r["cause_class"] for r in csv_rows(rd(CON / "research/grant_causes.csv"))}
    cp = {r["row_id"]: r["cause_class"] for r in csv_rows(rd(PACK / "research/grant_causes.csv"))}
    cr = dict(l.split("\t") for l in rd(CON / "case_roles.tsv").splitlines()[1:])
    a = (PACK / "research/members_network.csv").read_bytes()
    b = (CON / "research/members_network.csv").read_bytes()
    sa, sb = _stamp(PACK / "research/members_network.csv"), _stamp(CON / "research/members_network.csv")
    la, lb = a.split(b"\n"), b.split(b"\n")
    return {"extract_rows": len(ex), "extract_rows_in_pack": sum(1 for r in ex if r["row_id"] in pg), "extract_cells_differing": cell_diffs,
            "extract_rows_evidence_in_case_json": sum(1 for r in ex if role.get(r["row_id"]) == "evidence"),
            "pack_evidence_positive_rows_not_in_extract": len(left),
            "role_extract_disagreements": sum(1 for k, v in cr.items() if role.get(k, "") != v),
            "cause_classes_differing": sum(1 for k in set(cs) | set(cp) if cs.get(k) != cp.get(k)),
            "member_table_same_bytes": sha(PACK / "research/members_network.csv") == sha(CON / "research/members_network.csv"),
            "member_table_lines_differing": sum(1 for x, y in zip(la, lb) if x != y),
            "member_table_same_after_stamp": a.replace(sa.encode(), b"T") == b.replace(sb.encode(), b"T"),
            "fig01_same_bytes": sha(PACK / "figures/congress-01-connection-grid.html") == sha(CON / "figures/congress-01-connection-grid.html"),
            "fig21_same_bytes": sha(PACK / "figures/congress-21-grants-to-intermediaries.html") == sha(CON / "figures/congress-21-grants-to-intermediaries.html"),
            "data_json_in_public_copy": (PACK / "story/data.json").exists()}


def _members(text):
    R = [r for r in csv_rows(text) if r["cohort"] == "sitting"]
    ts = ["t1", "t2", "t3a", "t3b", "t4a", "t4b", "t5", "t6", "t7", "t8", "t9", "t10", "t11", "t12"]
    n = lambda r, t: int(r[t + "_n"] or 0)  # noqa: E731
    anyc = sum(1 for r in R if any(n(r, t) > 0 for t in ts))
    direct = sum(1 for r in R if any(n(r, t) > 0 for t in ts if t not in ("t3b", "t4b")))
    kinds_ = ",".join(f"{t}:{sum(1 for r in R if n(r, t) > 0)}" for t in ts)
    return len(R), anyc, direct, kinds_


def N11():
    out = {f"places_{p}": changed_places(V10, "HEAD", f"build/{p}") for p in ("card-2.html", "card-2-short.html", "card-2-square.html")}
    n, a, d, k = _members(rd(CON / "research/members_network.csv"))
    n0, a0, d0, k0 = _members(git_show(V10, "data/inputs/congress/research/members_network.csv").decode())
    out.update({"members": n, "any_tie": a, "direct": d, "only_indirect": a - d, "none": n - a, "kinds_equal_v10": k == k0 and (a, d) == (a0, d0)})
    J = json.loads(rd(CON / "story/data.json"))
    J0 = json.loads(git_show(V10, "data/inputs/congress/story/data.json"))
    out["data_json_keys_changed_v10"] = ",".join(sorted(x for x in J if J.get(x) != J0.get(x)))
    return out


def N12():
    money_ = ["figures/anthropic-political-money-tall.png", "figures/variants/anthropic-political-money-tall-short.png",
              "figures/variants/anthropic-political-money-square.png", "build/card-1.html", "build/card-1-short.html", "build/card-1-square.html"]
    net = ["figures/anthropic-network-and-congress-tall.png", "figures/variants/anthropic-network-and-congress-tall-short.png",
           "figures/variants/anthropic-network-and-congress-square.png", "build/card-2.html", "build/card-2-short.html", "build/card-2-square.html"]
    return {"money_v11_equals_v10": sum(git_blob(V11, p) == git_blob(V10, p) != "" for p in money_),
            "network_v12_equals_v11": sum(git_blob(V12, p) == git_blob(V11, p) != "" for p in net),
            "money_v12_differs_v11": sum(git_blob(V12, p) != git_blob(V11, p) for p in money_),
            "network_v11_differs_v10": sum(git_blob(V11, p) != git_blob(V10, p) for p in net)}


# ---------------------------------------------------------------- FEC
def fec_lines(path):
    for l in Path(path).read_bytes().decode("latin-1").replace("\r\n", "\n").split("\n"):
        if l:
            yield l.split("\x1c")


@lru_cache(None)
def anthropac_fec():
    out = []
    for f in sorted(glob.glob(str(SRC / "fec/C00946111/*.fec"))):
        for x in fec_lines(f):
            if x[0].upper().startswith("SB"):
                out.append({"file": Path(f).stem, "line": x[0], "tran": x[2], "date": x[19], "amount": Decimal(x[20]),
                            "recipient_id": x[24], "payee": x[6], "purpose": x[22]})
    return out


def apac_table(text):
    return tsv_rows(text)


def apac_counted(T):
    return [r for r in T if r["kind"] in ("contribution", "void") or r["kind"].startswith("refund")]


def M01():
    sb = [x for x in anthropac_fec() if x["line"] == "SB23"]
    T = apac_table(rd(MT / "network/anthropac_gifts.tsv"))
    tv = [r for r in T if r["kind"] in ("contribution", "void")]
    A = {(x["file"], x["tran"]): x for x in sb}
    B = {(r["file"], r["tran"]): r for r in tv}
    mism = sum(1 for k in set(A) & set(B) if A[k]["amount"] != amt(B[k]["amount"]) or A[k]["date"] != B[k]["date"].replace("-", "")
               or A[k]["recipient_id"] != B[k]["recipient_id"])
    ref = [r for r in T if r["kind"].startswith("refund")]
    contrib = [x for x in sb if x["amount"] > 0]
    other_sb = [x for x in anthropac_fec() if x["line"] != "SB23"]
    return {"total": money(sum(x["amount"] for x in sb) + s_amount(ref)), "sb23_lines": len(sb), "sb23_sum": money(sum(x["amount"] for x in sb)),
            "refunds_from_table": money(s_amount(ref)), "refund_lines": len(ref),
            "first_contribution": iso(min(x["date"] for x in contrib)), "last_contribution": iso(max(x["date"] for x in contrib)),
            "fec_lines_not_in_table": len(set(A) - set(B)), "table_lines_not_in_fec": len(set(B) - set(A)), "lines_mismatched": mism,
            "other_sb_lines": len(other_sb), "other_sb_lines_to_a_committee": sum(1 for x in other_sb if x["recipient_id"]),
            "report_files": len(glob.glob(str(SRC / "fec/C00946111/*.fec")))}


def s_amount(rows):
    return sum((amt(r["amount"]) for r in rows), ZERO)


def iso(d):
    return f"{d[:4]}-{d[4:6]}-{d[6:]}"


def M02():
    L = [x for x in anthropac_fec() if x["file"] == "2055736" and x["line"] == "SB23"]
    v = [x for x in L if x["amount"] < 0]
    c = [x for x in L if x["amount"] > 0]
    old = apac_table(git_show(V10, "data/inputs/congress/research/money-trace-20261126/network/anthropac_gifts.tsv").decode())
    new = apac_table(rd(MT / "network/anthropac_gifts.tsv"))
    ko = {tuple(r.values()) for r in old}
    kn = {tuple(r.values()) for r in new}
    added = [r for r in new if tuple(r.values()) not in ko]
    return {"lines_to_committees": len(L), "dates": ",".join(sorted({x["date"] for x in L})), "voids": len(v), "voids_usd": money(sum(x["amount"] for x in v)),
            "contributions": len(c), "contributions_usd": money(sum(x["amount"] for x in c)), "net": money(sum(x["amount"] for x in L)),
            "table_rows_removed_since_v10": len(ko - kn), "table_rows_added_since_v10": len(added),
            "added_rows_counted_in_total_not_from_2055736": sum(1 for r in apac_counted(added) if r["file"] != "2055736"),
            "added_rows_not_counted": "; ".join(sorted({r["kind"] for r in added if r not in apac_counted(added)})),
            "v10_total": money(s_amount(apac_counted(old))), "v12_total": money(s_amount(apac_counted(new)))}


def M03():
    sb = [x for x in anthropac_fec() if x["line"] == "SB23"]
    T = apac_table(rd(MT / "network/anthropac_gifts.tsv"))
    out = {}
    for name, cid in (("DCCC", "C00000935"), ("DSCC", "C00042366"), ("NRCC", "C00075820"), ("NRSC", "C00027466")):
        out[name] = money(sum(x["amount"] for x in sb if x["recipient_id"] == cid) + s_amount(r for r in T if r["kind"].startswith("refund") and r["recipient_id"] == cid))
    return out


def txpac():
    R = tsv_rows(rd(MT / "outside/company_read.tsv"))
    tx = [r for r in R if r["verdict"] in ("confirmed", "corrected", "qualified") and r["channel_as_read"] == "paid out by its state PACs (Texas)"]
    return tx


def M04():
    tx = txpac()
    a = Decimal(M01()["total"])
    t = sum((amt(r["amount_usd"]) for r in tx), ZERO)
    return {"anthropac": money(a), "texas_pac": money(t), "texas_pac_lines": len(tx), "sum": money(a + t)}


PFA_COMMITTEES = ["C00562777", "C00684258", "C00922229", "C00928374", "C00928390", "C00930503", "C00933564"]


@lru_cache(None)
def pfa_fec():
    out = []
    for cid in PFA_COMMITTEES:
        for f in sorted(glob.glob(str(SRC / f"fec/{cid}/*.fec"))):
            L = list(fec_lines(f))
            hdr = L[1]
            for x in L:
                if x[0].upper().startswith("SA") and "PUBLIC FIRST ACTION" in x[6].upper():
                    out.append({"cid": cid, "file": Path(f).stem, "form": hdr[0], "report": hdr[9], "from": hdr[13], "to": hdr[14],
                                "line": x[0], "tran": x[2], "date": iso(x[19]), "amount": Decimal(x[20])})
    return out


def receipts(text):
    return [r for r in tsv_rows(text) if r["donor"] == "C30003586"]


def M05():
    F_ = pfa_fec()
    R = receipts(rd(MT / "network/receipts.tsv"))
    Rc = [r for r in R if r["counted"] == "1"]
    kf = collections.Counter((x["cid"], x["date"], x["amount"]) for x in F_)
    kr = collections.Counter((r["recipient_id"], r["date"], amt(r["amount"])) for r in Rc)
    dup = sum(1 for k, v in kf.items() if v > 1)
    return {"committees": len({r["recipient_id"] for r in Rc}), "usd": money(s_amount(Rc)), "lines": len(Rc),
            "first": min(r["date"] for r in Rc), "last": max(r["date"] for r in Rc),
            "report_files": sum(len(glob.glob(str(SRC / f"fec/{c}/*.fec"))) for c in PFA_COMMITTEES), "fec_lines": len(F_), "fec_usd": money(sum(x["amount"] for x in F_)),
            "fec_lines_not_in_receipts": sum((kf - kr).values()), "receipts_lines_not_in_fec": sum((kr - kf).values()),
            "same_date_amount_twice_in_fec": dup, "receipts_rows_not_counted": len(R) - len(Rc)}


def M06():
    F_ = [x for x in pfa_fec() if x["cid"] == "C00684258"]
    old = [r for r in receipts(git_show(V10, "data/inputs/congress/research/money-trace-20261126/network/receipts.tsv").decode()) if r["counted"] == "1"]
    new = [r for r in receipts(rd(MT / "network/receipts.tsv")) if r["counted"] == "1"]
    k = lambda r: (r["recipient_id"], r["date"], r["amount"])  # noqa: E731
    six_new = sorted(k(r) for r in new if r["recipient_id"] != "C00684258")
    ko = {(k(r)): (r["file"], r["tran"]) for r in old}
    refiled = sorted({(r["file"]) for r in new if r["recipient_id"] != "C00684258" and ko.get(k(r)) and ko[k(r)][0] != r["file"]})
    refiled_from = sorted({ko[k(r)][0] for r in new if r["recipient_id"] != "C00684258" and ko.get(k(r)) and ko[k(r)][0] != r["file"]})
    return {"unidos_lines": len(F_), "unidos_usd": money(sum(x["amount"] for x in F_)), "unidos_date": ",".join(x["date"] for x in F_),
            "unidos_file": ",".join(x["file"] for x in F_),
            "six_same_date_amount_as_v10": six_new == sorted(k(r) for r in old),
            "lines_now_from_another_report": sum(1 for r in new if r["recipient_id"] != "C00684258" and ko.get(k(r)) and ko[k(r)][0] != r["file"]),
            "now_from": "+".join(refiled), "v10_from": "+".join(refiled_from)}


def gt_parts(commit=None):
    t = git_show(commit or "HEAD", "tables/grand_total_parts.tsv").decode()
    return {r["part"]: r for r in tsv_rows(t)}


def M07():
    a = Decimal(M01()["total"])
    p10 = gt_parts(V10)
    pnow = gt_parts()
    others = [k for k in p10 if k != "anthropac"]
    same = all(p10[k] == pnow[k] for k in others)
    tx = sum((amt(r["amount_usd"]) for r in txpac()), ZERO)
    total = a + sum(Decimal(p10[k]["usd"]) for k in others)
    return {"anthropac_recomputed": money(a), "texas_pac_recomputed": money(tx), "other_six_rows_equal_v10": same,
            "total": f"{total:.2f}", "v10_total": f"{sum(Decimal(p10[k]['usd']) for k in p10):.2f}"}


def M08():
    a = Decimal(M01()["total"])
    p10 = gt_parts(V10)
    T = apac_counted(apac_table(rd(MT / "network/anthropac_gifts.tsv")))
    in_year = all("2025-11-18" <= r["date"] <= "2026-11-17" for r in T)
    yr_ = a + sum(Decimal(p10[k]["past_year"]) for k in p10 if k != "anthropac")
    tot = Decimal(M07()["total"])
    return {"anthropac_all_in_year": in_year, "past_year": f"{yr_:.2f}", "share_pct": f"{yr_ / tot * 100:.2f}",
            "share_without_pfa_pct": f"{(yr_ - 40000000) / (tot - 40000000) * 100:.2f}"}


def M09():
    reports = {}
    for f in glob.glob(str(SRC / "fec/*/*.fec")):
        h = list(fec_lines(f))[1]
        reports[Path(f).stem] = (Path(f).parent.name, h[9])
    post = sorted(f"{k}({v[0]})" for k, v in reports.items() if v[1] == "30G")
    pfa_with_30g = {v[0] for v in reports.values() if v[1] == "30G" and v[0] in PFA_COMMITTEES}
    G = tsv_rows(rd(MT / "donor_gifts.tsv"))
    return {"post_general_reports_in_sources": "; ".join(post), "pfa_committees_without_a_30G_in_sources": len(set(PFA_COMMITTEES) - pfa_with_30g),
            "committees_receiving_people_gifts": len({r["committee_id"] for r in G if r["committee_id"]})}


def M10():
    M = manifest()
    names = ["anthropac_gifts", "members_summary", "receipts"]
    same = all(sha(MT / f"network/{n}.tsv") == sha(SRC / f"project-money-tables/{n}.tsv") for n in names)
    times = [M[f"data/inputs/congress/research/money-trace-20261126/network/{n}.tsv"]["original_file_time_utc"] for n in names]
    other = [r["original_file_time_utc"] for p, r in M.items()
             if (("money-trace-20261126" in p and "/network/" not in p) or "/lake/" in p or "huang-three-chairmen-ties" in p or "PG57" in p)]
    commit_day = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%cs", V12], capture_output=True, text=True).stdout.strip()
    return {"three_tables_same_bytes_as_project": same, "three_tables_time_min": min(times), "three_tables_time_max": max(times),
            "other_money_inputs_time_min": min(other), "other_money_inputs_time_max": max(other), "v12_commit_date": commit_day}


def reach(apac_text):
    roster = {r["key"]: r for r in tsv_rows(rd(MT / "card_totals.tsv"))}
    net = collections.Counter()
    for r in apac_counted(tsv_rows(apac_text)):
        if r["member_key"]:
            net[r["member_key"]] += amt(r["amount"])
    lob = {r["member_key"] for r in tsv_rows(rd(MT / "lobbyists/lob_named.tsv"))}
    got = {k for k, r in roster.items() if amt(r["card_total"]) > 0 or net.get(k, 0) > 0 or k in lob}
    return len(got), sum(1 for k in got if roster[k]["chamber"] == "S"), sum(1 for k in got if roster[k]["chamber"] == "H")


def M11():
    out = {f"places_{p}": changed_places(V10, "HEAD", f"build/{p}") for p in ("card-1.html", "card-1-short.html", "card-1-square.html")}
    n, sen, hou = reach(rd(MT / "network/anthropac_gifts.tsv"))
    n0, sen0, hou0 = reach(git_show(V10, "data/inputs/congress/research/money-trace-20261126/network/anthropac_gifts.tsv").decode())
    out.update({"reach_all_givers": n, "reach_S": sen, "reach_H": hou, "reach_v10": f"{n0}/{sen0}/{hou0}"})
    return out


def D01():
    _, _, ai = counted()
    ids = {"GR2172", "GR2129", "GR2130", "GR2150"}
    open_ = [r for r in ai if r["row_id"] in ids]
    return {"open_items_in_sum": len(open_), "open_items_usd": money(s(open_)),
            "readme_total": "76756649" if "$76,756,649" in rd(REPO / "README.md") else "absent"}


CLAIMS = ["N01", "N02", "N03", "N04", "N05", "N06", "N07", "N08", "N09", "N10", "N11", "N12",
          "M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08", "M09", "M10", "M11", "D01"]


def run(cid):
    return {k: str(v) for k, v in globals()[cid]().items()}


if __name__ == "__main__":
    for cid in (sys.argv[1:] or CLAIMS):
        for k, v in run(cid).items():
            print(f"{cid}\t{k}={v}")
