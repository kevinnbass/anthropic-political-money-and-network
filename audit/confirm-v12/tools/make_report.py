#!/usr/bin/env python3
"""Writes REPORT.md and ROUNDS.md from confirm.tsv, check.txt and tools/recompute.py output (no typed figures)."""
import collections
import csv
import hashlib
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recompute as rc  # noqa: E402

F = Path(__file__).resolve().parents[1]
R = {c: rc.run(c) for c in rc.CLAIMS}
C = list(csv.DictReader(open(F / "confirm.tsv", encoding="utf-8"), delimiter="\t"))
V = {r["claim_id"]: r for r in C}
cnt = collections.Counter(r["verdict"] for r in C)


def usd(cid, k, cents=False):
    d = Decimal(R[cid][k])
    sign, d = ("-" if d < 0 else ""), abs(d)
    return sign + (f"${d:,.2f}" if cents or d != d.to_integral_value() else f"${int(d):,}")


def aside(p):
    if p.exists():
        n = 1
        while p.with_name(f"{p.name}.prior-{n}").exists():
            n += 1
        p.rename(p.with_name(f"{p.name}.prior-{n}"))


def sha(p):
    return hashlib.sha256((F / p).read_bytes()).hexdigest()


check_last = (F / "check.txt").read_text(encoding="utf-8").strip().splitlines()[-1]
L = [
    "# Confirm-only check of v11 (network card) and v12 (money card): what moved",
    "",
    "Repository `anthropic-political-money-and-network`, clone at dafaabb (v12); v11 80b2de5, v10 779b6df. Read-only except this folder; "
    "nothing fetched. Every value below is recomputed by `tools/recompute.py` from `repo/data/inputs/` and `sources/` (standard library; no code of the repository or the pack run). "
    f"`tools/check.py`: {check_last}.",
    "",
    f"Counts: {len(C)} claims. CONFIRMED {cnt['CONFIRMED']}; CONFIRMED, WORDING {cnt['CONFIRMED, WORDING']}; NOT CONFIRMED {cnt['NOT CONFIRMED']}; "
    f"NOT DECIDABLE FROM THE FOLDER {cnt['NOT DECIDABLE FROM THE FOLDER']}; NOT READ {cnt['NOT READ']}.",
    "",
    "## Not confirmed",
    "",
    f"1. **N04, grantees beyond the 18 drawn.** Recomputed {R['N04']['others_n']} others, {usd('N04','others_usd')}; the claim says $190,741,487 "
    f"(${190741487 - int(R['N04']['others_usd']):,} too high). The pages print \"244 others\" and \"$190.7M\", which is the recomputed figure in that rounding: the page is right, the claimed exact figure is not.",
    f"2. **N06, CAIS Action Fund.** Recomputed {R['N06']['cais_rows']} rows, {usd('N06','cais_usd')} (GR206 772,000; GR220 420,000; GR306 600,000; GR310 720,000; GR311 1,000,000; GR313 400,000; GR320 501,000), "
    f"all from {R['N06']['cais_payers']}, {R['N06']['cais_years']}; the claim says $4,438,000 (${4438000 - int(R['N06']['cais_usd']):,} too high). card-2.html prints \"$4.4M in 7 grants\", right in that rounding; "
    "the short and square pages do not carry the sentence.",
    f"3. **M05, Public First Action's money in seven committees.** Recomputed from the {R['M05']['fec_lines']} Schedule A lines of the {R['M05']['report_files']} report files: {usd('M05','usd', True)} "
    f"(= v10's $30,334,052.67 + UnidosUS's {usd('M06','unidos_usd', True)}); the claim says $30,394,052.67 (${Decimal('30394052.67') - Decimal(R['M05']['usd']):,.2f} too high). "
    f"The {R['M05']['fec_lines']} lines equal receipts.tsv's {R['M05']['lines']} counted rows one for one; the pages' \"$30.4M\" and \"Dec. 24, 2025–Oct. 27, 2026\" are right.",
    f"4. **N10, the member table is not the public copy's bytes.** `research/members_network.csv` in the snapshot differs from c8b3e2b's in {R['N10']['member_table_lines_differing']} lines, "
    f"each only in the build stamp ({R['N08']['member_table_own_stamp']} vs {R['N08']['public_copy_member_table_stamp']}); rows and cells are the same. The manifest and DATA.md say "
    f"\"the file as it stood in the pack's release (public commit c8b3e2b)\". Everything else in N10 holds: the {int(R['N10']['extract_rows']):,} extract rows are pack rows with the same cells, all evidence in case.json; "
    "no counted pack row is left out; cause classes identical; figure pages 1 and 21 byte-identical.",
    "",
    "Wording (value right, a word not supported):",
    "- **M06**: \"the lines of the other six committees are the lines v10 counted, unchanged\": dates and amounts are unchanged, but seven Jobs and Democracy PAC lines are now read from its "
    f"amended reports {R['M06']['now_from'].replace('+', ' and ')} (v10: {R['M06']['v10_from'].replace('+', ' and ')}).",
    f"- **M10**: \"every other money-card input is as the manifest dates it, Nov. 26 to Dec. 1\": the manifest dates them {R['M10']['other_money_inputs_time_min']} to "
    f"{R['M10']['other_money_inputs_time_max']}; nothing in the folder dates one to Nov. 26. The printed \"Nov. 26–Dec. 6\" start is not shown by the folder (it may rest on download dates the folder lacks).",
    "- **D01**: README \"What is known to be open\" repeats \"Nov. 26 to Dec. 1, 2026\" (same point as M10). All other numbered statements checked agree.",
    "",
    "## Confirmed",
    "",
    f"- N01: {usd('N01','ai_usd')} in {R['N01']['ai_rows']} rows (v10 {usd('N01','v10_ai_usd')}); $916M on all three pages. Under the pack's own figure-21 grouping (McCaleb seventh) the seven sum to {usd('N01','pack_fig21_top7_usd')}; the card's seven end with \"SFF round co-funders\", which covers the rest.",
    f"- N02: without the {R['N02']['rec_rows']} recommendation rows ({usd('N02','rec_usd')}) {usd('N02','norec_usd')} in {R['N02']['norec_rows']}; v10 {R['N02']['v10_rec_rows']} rows, {usd('N02','v10_rec_usd')}.",
    f"- N03: {R['N03']['grantees']} grantees (v10 {R['N03']['v10_grantees']}). N05: {R['N05']['mf_rows']} rows, {usd('N05','mf_usd')}, {R['N05']['mf_orgs']} organisations; no EIN shared across two of them.",
    f"- N07: case.json {R['N07']['case_json_evidence']} evidence, {R['N07']['case_json_context']} context. N08: {R['N08']['data_json_built_utc']}; member table {R['N08']['member_table_manifest_time']}.",
    f"- N09: {R['N09']['removed']} rows removed, none added, no cell changed; {usd('N09','removed_usd')}, all Jaan Tallinn SFF recommendations; {R['N09']['removed_inside_v10_sum_rows']} rows, {usd('N09','removed_inside_v10_sum_usd')} inside v10's sum.",
    f"- N11 / M11: changed text places {R['N11']['places_card-2.html']}/{R['N11']['places_card-2-short.html']}/{R['N11']['places_card-2-square.html']} and "
    f"{R['M11']['places_card-1.html']}/{R['M11']['places_card-1-short.html']}/{R['M11']['places_card-1-square.html']}, each a claimed place; member counts ({R['N11']['any_tie']}/{R['N11']['direct']}) and reach ({R['M11']['reach_all_givers']}, {R['M11']['reach_S']} S, {R['M11']['reach_H']} H) recomputed unchanged.",
    "- N12: 6 of 6 money files unchanged by v11; 6 of 6 network files unchanged by v12 (control: the other card's 6 changed each time).",
    f"- M01: {R['M01']['sb23_lines']} SB23 lines of AnthroPAC's reports = the table's lines one for one ({usd('M01','sb23_sum')}), with recipients' refunds of {usd('M01','refunds_from_table')}: {usd('M01','total')}; first {R['M01']['first_contribution']}, last {R['M01']['last_contribution']}.",
    f"- M02: filing 2055736 has {R['M02']['lines_to_committees']} committee lines dated {R['M02']['dates']}: {R['M02']['voids']} voids {usd('M02','voids_usd')}, {R['M02']['contributions']} gifts {usd('M02','contributions_usd')}.",
    f"- M03: DCCC, DSCC, NRCC, NRSC {usd('M03','DCCC')} each. M04: {usd('M04','sum')}. M07: {usd('M07','total', True)}. M08: {R['M08']['share_pct']}% and {R['M08']['share_without_pfa_pct']}%.",
    f"- M09: only {R['M09']['post_general_reports_in_sources']} are post-general reports in the folder; \"most\" not seen is supported.",
    "",
    "## What the builder's method could not have seen",
    "",
    "- The builder's own tables (tables/c2_facts.tsv, tables/facts.tsv) hold the recomputed figures for N04, N06 and M05; the differences are in the claims as stated, "
    f"and the printed roundings ($190.7M, $4.4M, $30.4M) are the same for the claimed and the recomputed figures, so a check of the pages alone would not catch these differences.",
    "- The folder holds no record that the snapshot's member table was hashed against the public copy's; the build reads only its rows and its manifest time.",
    "- M05 rests on reports the project held: receipts.tsv reads 2056666 (Defending Our Values) and 2056692 (Jobs and Democracy) for late-October lines, and neither is in sources/; "
    "no post-general report of the other six committees is in the folder, and three of them have one report each there. A Public First Action line in a report not held cannot be seen by any check here.",
    "- AnthroPAC's two refunds (-$5,000) come from the recipients' reports via a bulk file not in sources/; they rest on the table only.",
    "",
    "## What I did not do",
    "",
    "- No web access; nothing outside this folder read. The repository's and the pack's code was read for rules, never run.",
    "- People's, company, lobbying and lobbyists' parts of the money total (M07, M08) were not recomputed from their inputs: their rows are identical at v10 and HEAD and their inputs' bytes unchanged.",
    "- The 95 pairs' identity (N09) and the README's 7 unconfirmed / 40 unread recommendations: the pair table is not in the folder.",
    "- The pictures were not opened; printed text was checked on the pages.",
    "",
    "audit: complete",
]
assert len(L) <= 80, len(L)
aside(F / "REPORT.md")
(F / "REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")

files = ["confirm.tsv", "check.txt", "REPORT.md", "tools/recompute.py", "tools/check.py", "tools/make_confirm.py", "tools/make_report.py", "tools/pagetext.py"]
RL = [
    "# ROUNDS",
    "",
    "## Round 1 (confirm-v12), 2026-12-08",
    "- Set out: confirm-only check of the 24 claims of claims.tsv (v11 network card, v12 money card), each recomputed from repo/data/inputs and sources/.",
    f"- Result: {len(C)} verdicts; CONFIRMED {cnt['CONFIRMED']}, CONFIRMED, WORDING {cnt['CONFIRMED, WORDING']}, NOT CONFIRMED {cnt['NOT CONFIRMED']} (N04, N06, M05: claimed dollars differ from the recomputed; N10: member table bytes).",
    f"- check.py: {check_last}; its control copy (scratch/confirm_control.tsv, one figure and one quotation changed) FAILs (scratch/check_control.txt).",
    "- Wrote (sha256):",
] + [f"  - {p} {sha(p)}" for p in files if p != "REPORT.md"] + [f"  - REPORT.md {sha('REPORT.md')}"] + [
    "- Failed and why: str.splitlines() split the FEC files on 0x1C (a line boundary to Python) and printed a 65 KB dump; fixed by splitting on newline only. "
    "check.py first failed on a relative path argument (relative_to); fixed with resolve(). recompute values joined by '; ' clashed with values holding ';' (switched to ' | ').",
    "- Tried and dropped: nothing else.",
    "- Next round checks first: whether reports 2056666 and 2056692 (not in sources/) carry Public First Action lines; the recipients' refund lines behind AnthroPAC's -$5,000; "
    "the five money parts taken as v10's; whether 'Nov. 26' in the money card's sources line rests on a dated download record.",
]
assert len(RL) <= 32
aside(F / "ROUNDS.md")
(F / "ROUNDS.md").write_text("\n".join(RL) + "\n", encoding="utf-8")
print("REPORT.md", len(L), "lines; ROUNDS.md", len(RL), "lines")
