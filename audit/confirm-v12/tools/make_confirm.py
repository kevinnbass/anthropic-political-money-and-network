#!/usr/bin/env python3
"""Writes confirm.tsv: verdict and prose per claim; every recomputed figure is taken from tools/recompute.py at run time."""
import csv
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recompute as rc  # noqa: E402

F = Path(__file__).resolve().parents[1]
R = {c: rc.run(c) for c in rc.CLAIMS}


def kv(cid, *keys):
    return " | ".join(f"{k}={R[cid][k]}" for k in keys)


def q(page, text):
    return f"{page}: «{text}»"


def usd(cid, k):
    v = R[cid][k]
    whole, _, cents = v.partition(".")
    return "$" + f"{int(whole):,}" + (("." + cents) if cents else "")


C2, C2S, C2Q = "card-2.html", "card-2-short.html", "card-2-square.html"
C1, C1S, C1Q = "card-1.html", "card-1-short.html", "card-1-square.html"
FIG21 = ("rule: sources/pack-c8b3e2b/scripts/build_figures2.py fig21 l.1014-1021 ('rows = [r for r in GR if ev(r) and amt(r[\"amount_usd\"]) > 0 and "
         "\"990_group=approved_future\" not in (r[\"note\"] or \"\")]', unproven rows set apart), l.1038 ('ai_rows = [r for r in rows if cause_of(r) == "
         "\"ai_tech_biosecurity_gcr\"]'), l.1041 year = (date or fiscal_year)[:4]; roles: build_figures.py l.34-46")
INP = "repo/data/inputs/congress/research/grants.csv, case_roles.tsv, grant_causes.csv, grant_payment_unproven.csv"

rows = []


def add(cid, short, verdict, keys, source, printed, other, correction=""):
    rows.append([cid, short, verdict, kv(cid, *keys), source, " | ".join(printed), other, correction])


add("N01", "AI grants 2015-2026: $915,808,108, 862 rows", "CONFIRMED",
    ["ai_usd", "ai_rows", "v10_ai_usd", "v10_ai_rows", "pack_fig21_top7_usd", "pack_fig21_top7_rows", "payers_outside_pack_top7"],
    f"{INP}; {FIG21}; rows added one by one (effect.json sums not used)",
    [q(C2, "$916 million in grants for AI, biosecurity and related work"), q(C2, "granted $916M for AI, biosecurity and related work, 2015–2026, by its 7 largest funders"),
     q(C2, "the $916M includes $48.6M"), q(C2S, "$916 million in grants"), q(C2S, "$916M for AI, biosecurity and related work, 2015–2026, by its 7 largest funders*"),
     q(C2Q, "$916 million in grants"), q(C2Q, "$916M for AI, biosecurity and related work, 2015–2026, by its 7 largest funders*")],
    f"Every extract row is counted by the rule (see N10: no evidence row of the pack's table with a positive amount is missing from the extract). Grouping: "
    f"the pack's figure-21 funder() names Jed McCaleb as its seventh funder; under that grouping the seven sum to {usd('N01','pack_fig21_top7_usd')} in "
    f"{R['N01']['pack_fig21_top7_rows']} rows and two payers fall outside ({R['N01']['payers_outside_pack_top7']}). The card's own seven names end with "
    "'SFF round co-funders' (McCaleb, SAF and Borgeson rows all have source_layout 'SFF recommendation table' in kinds.csv), under which the seven cover the whole sum; "
    "both round to $916M. Nothing counted that the rule excludes.")
add("N02", "without SFF recs with no payment record $867,252,108 / 737; recs $48,556,000 / 125", "CONFIRMED",
    ["norec_usd", "norec_rows", "rec_usd", "rec_rows", "v10_rec_usd", "v10_rec_rows", "v10_norec_usd", "rec_layouts"],
    f"{INP}; sources/pack-pg16/kinds.csv kind=='recommendation' (effect.py l.258 'sff_recs = ev_after(lambda rid, k: k[\"kind\"] == \"recommendation\")'); {FIG21}",
    [q(C2, "the $916M includes $48.6M that SFF recommended with no payment record on file (an open question; without it $867.3M)"),
     q(C2S, "Incl. $48.6M SFF recommended with no payment record (open; without it $867.3M)"),
     q(C2Q, "Incl. $48.6M SFF recommended with no payment record (open; without it $867.3M)")],
    "The 125 rows are all from the SFF recommendation table; payers as filed include Jed McCaleb, SAF, Blake Borgeson and FLI rows as well as Jaan Tallinn/SFF DAF "
    "(round co-funders), which the wording 'SFF recommended' covers. Every AI row of kind 'recommendation' is in the 125 (control: 173 found at v10).")
add("N03", "grantees 262 (v10 268)", "CONFIRMED", ["grantees", "v10_grantees"],
    f"{INP}; grantee key gkey() of fig21 l.1063-1064", [q(C2, "to 262 grantees"), q(C2S, "to 262 grantees;"), q(C2Q, "to 262 grantees;")],
    "The pack's figure 21 page prints 263 for all years (its ranking is not limited to 2015-2026); the card's 262 is the 2015-2026 count. No two keys found that "
    "are one organisation among the top 18 (the 18th is " + usd("N04","rank18_usd") + ", the 19th " + usd("N04","rank19_usd") + ").")
add("N04", "beyond the 18 drawn: 244 others, $190,741,487", "NOT CONFIRMED",
    ["others_n", "others_usd", "v10_others_n", "v10_others_usd", "rank18_usd", "rank19_usd"],
    f"{INP}; {FIG21}; bg.most_common(18) as fig21 l.1068",
    [q(C2, "244 others"), q(C2, "$190.7M"), q(C2S, "244 others"), q(C2S, "$190.7M"), q(C2Q, "244 others"), q(C2Q, "$190.7M")],
    "The pages print $190.7M, which is the recomputed figure in that rounding; only the claimed exact dollars differ. No tie at rank 18.",
    f"244 others, {usd('N04','others_usd')} (claimed $190,741,487: ${190741487 - int(R['N04']['others_usd']):,} too high). v10 values recomputed as claimed ({R['N04']['v10_others_n']}, {usd('N04','v10_others_usd')}).")
add("N05", "member-facing: 65 rows, $17,371,888, 17 groups", "CONFIRMED",
    ["mf_rows", "mf_usd", "mf_orgs", "v10_mf_rows", "v10_mf_usd", "orgs_sharing_an_ein", "unproven_rows_member_facing"],
    "grants.csv member_facing_function non-empty, evidence, amount > 0, no approved_future (fig21 l.1070); organisations folded by trailing (ABBR) and dba lines of "
    "grants_dba_names.csv (any role)",
    [q(C2, "65 grants, $17.4M, to 17 member-facing groups (any cause; not Horizon)"), q(C2S, "65 grants, $17.4M, to 17 member-facing groups (any cause, year)"),
     q(C2Q, "65 grants, $17.4M, to 17 member-facing groups (any cause, year)")],
    "Two-names check: no EIN is shared by two of the 17 organisations; Lincoln Network and Foundation for American Innovation are folded (dba line GR222). "
    "Future of Life Institute and Future of Life Institute Europe, March On Foundation and March on Maryland stay apart (no filing line in the folder states one organisation). "
    "No member-facing row is a grant_payment_unproven row.")
add("N06", "largest member-facing: CAIS Action Fund 7 rows, $4,438,000, Tallinn, 2023-2025", "NOT CONFIRMED",
    ["largest_org", "cais_rows", "cais_usd", "cais_payers", "cais_years", "v10_cais_rows", "v10_cais_usd"],
    "grants.csv member-facing rows of Center for AI Safety Action Fund (EIN 93-2442608): GR206 772000, GR220 420000, GR306 600000, GR310 720000, GR311 1000000, GR313 400000, GR320 501000",
    [q(C2, "Largest member-facing grantee: CAIS Action Fund, $4.4M in 7 grants from Jaan Tallinn, 2023–2025.")],
    "Printed only on card-2.html (short and square do not carry the sentence; not found there). $4.4M on the page is the recomputed figure in that rounding. "
    "Other direction: no CAIS Action Fund row of the extract is left out of the member-facing set.",
    f"CAIS Action Fund: {R['N06']['cais_rows']} rows, {usd('N06','cais_usd')} (claimed $4,438,000: ${4438000 - int(R['N06']['cais_usd']):,} too high); v10 {R['N06']['v10_cais_rows']} rows, {usd('N06','v10_cais_usd')}.")
add("N07", "record 41,237 confirmed; 87,607 held", "CONFIRMED",
    ["case_json_evidence", "case_json_context", "case_json_negative", "data_json_confirmed", "data_json_held"],
    "sources/pack-c8b3e2b/case.json roles (evidence/context, roles() rule) counted independently of story/data.json record",
    [q(C2, "a member counts only on a row confirmed against the original document (41,237 rows; 87,607 held and not counted; pack tables of Dec. 8, 17:24 UTC)")],
    f"Printed only on card-2.html (short and square omit the record line; not found there). Rows with role 'negative' ({R['N07']['case_json_negative']}) are neither, as data.json's none_found.")
add("N08", "dates: tables 17:24:56Z; member table 17:10 UTC; built Dec. 8", "CONFIRMED",
    ["data_json_built_utc", "member_table_manifest_time", "member_table_own_stamp", "public_copy_member_table_stamp", "v11_commit_date"],
    "story/data.json built_utc; MANIFEST.tsv original_file_time_utc; first line of members_network.csv (build_join.py stamp); git log 80b2de5",
    [q(C2, "pack tables of Dec. 8, 17:24 UTC"), q(C2, "Pack tables of Dec. 8, 2026, member table 17:10 UTC"), q(C2, "Built Dec. 8, 2026"),
     q(C2S, "Pack tables of Dec. 8, 2026, member table 17:10 UTC"), q(C2S, "Built Dec. 8, 2026"),
     q(C2Q, "Pack tables of Dec. 8, 2026, member table 17:10 UTC"), q(C2Q, "Built Dec. 8, 2026")],
    f"The snapshot's member table states its own build as {R['N08']['member_table_own_stamp']}; the public copy c8b3e2b's member table states "
    f"{R['N08']['public_copy_member_table_stamp']} (see N10). So 17:10 UTC is the time of the snapshot's file, not of the release's.")
add("N09", "v10->v11: 95 rows removed, $27,790,000, 48 rows / $15,179,000 inside N01", "CONFIRMED",
    ["removed", "added", "remaining_rows_with_a_changed_cell", "removed_usd", "removed_payers", "removed_kinds", "removed_inside_v10_sum_rows",
     "removed_inside_v10_sum_usd", "v10_minus_v11_sum", "removed_role_v10", "removed_role_now", "other_role_rows_changed"],
    "git show 779b6df vs HEAD of grants.csv and case_roles.tsv; sources/pack-pg16/kinds.csv",
    [q("docs/ROUNDS.md", "over all causes and years 95 rows, $27,790,000"), q("docs/ROUNDS.md", "$15,179,000 of the printed $930,987,108, in 48 rows")],
    "The 95 removed rows leave case_roles.tsv too (absent now, evidence at v10); no other role changed. Not decidable here: whether each is the same money as a "
    "ledger payment (the pair table is not in the folder).")
add("N10", "v11 inputs are c8b3e2b's: member table and pages 1, 21 same bytes; extract rows = pack rows", "NOT CONFIRMED",
    ["extract_rows", "extract_rows_in_pack", "extract_cells_differing", "extract_rows_evidence_in_case_json", "pack_evidence_positive_rows_not_in_extract",
     "role_extract_disagreements", "cause_classes_differing", "member_table_same_bytes", "member_table_lines_differing", "member_table_same_after_stamp",
     "fig01_same_bytes", "fig21_same_bytes", "data_json_in_public_copy"],
    "sha256 of snapshot files vs sources/pack-c8b3e2b; cell-by-cell compare of the extract with research/grants.csv; roles from case.json",
    ["(not printed)"],
    "Other direction: no evidence row of the pack's grants table with a positive amount is left out of the extract; the cause classes are identical; the role extract agrees with case.json for all its rows.",
    f"The member table does not have the public copy's bytes: {R['N10']['member_table_lines_differing']} lines differ, all only in the build stamp "
    f"({R['N08']['member_table_own_stamp']} in the snapshot, {R['N08']['public_copy_member_table_stamp']} in c8b3e2b); rows and cells are the same. Supported wording: "
    "'the member table is an earlier build of the same day with the same rows as the public copy's'. Figure pages 1 and 21 do have the public copy's bytes.")
add("N11", "other network text runs are v10's: 8/5/5 changed places; unchanged sentences still true", "CONFIRMED",
    ["places_card-2.html", "places_card-2-short.html", "places_card-2-square.html", "members", "any_tie", "direct", "only_indirect", "none", "kinds_equal_v10",
     "data_json_keys_changed_v10"],
    "text runs outside style/script of build/card-2*.html at 779b6df and HEAD, difflib opcodes; members_network.csv t*_n columns (sitting cohort)",
    [q(C2, "457 of 533 members have at least one tie; 341 a direct one"), q(C2, "2023–2025"), q(C2, "26 fellows placed on the Hill"),
     q(C2, "73 appearances before committees by 40 witnesses"), q(C2S, "457 of 533 members have at least one tie"), q(C2Q, "457 of 533 members have at least one tie")],
    "Every changed place is one of N01-N08. The member table's rows are unchanged from v10 apart from stamps; the figure pages for fellows and witnesses (05, 24, 26) are not replaced. "
    "'7 largest funders': see N01 (true under the card's own grouping). Control: the same diff finds the 6/4/4 changes of the money pages (M11).")
add("N12", "v11 changed no money picture/page; v12 no network picture/page", "CONFIRMED",
    ["money_v11_equals_v10", "network_v12_equals_v11", "money_v12_differs_v11", "network_v11_differs_v10"],
    "git rev-parse <commit>:<path> for the 3 PNGs and 3 pages of each card at 779b6df, 80b2de5, dafaabb", ["(not printed)"],
    "Control: the same comparison finds all 6 money files changed in v12 and all 6 network files changed in v11.")
add("M01", "AnthroPAC $310,000; first 2026-06-29, last 2026-10-21", "CONFIRMED",
    ["total", "sb23_lines", "sb23_sum", "refunds_from_table", "refund_lines", "first_contribution", "last_contribution", "fec_lines_not_in_table",
     "table_lines_not_in_fec", "lines_mismatched", "other_sb_lines", "other_sb_lines_to_a_committee", "report_files"],
    "sources/fec/C00946111/*.fec Schedule B lines (field 0x1C; date f19, amount f20, recipient id f24) vs anthropac_gifts.tsv by file+transaction; rule: build_tables.py l.267",
    [q(C1, "AnthroPAC, Anthropic’s federal PAC, gave $310,000 in June–October 2026"), q(C1, "AnthroPAC, federal $310K"), q(C1S, "$310K"), q(C1Q, "$310K")],
    "Every SB23 line of the eight reports is in the table with the same date, amount and recipient, and the table has none that the reports lack; the 9 other SB lines are "
    "PayPal fees (no committee). The two refunds (-$5,000: Rudy for Indiana, American Security PAC) come from the recipients' reports, which are not in sources/: they rest on the table only. "
    "No AnthroPAC report is an amendment (all F3XN).")
add("M02", "2055736: 9 lines Oct. 21; 5 voids -$13,250, 4 gifts +$7,500; net -$5,750", "CONFIRMED",
    ["lines_to_committees", "dates", "voids", "voids_usd", "contributions", "contributions_usd", "net", "table_rows_removed_since_v10", "table_rows_added_since_v10",
     "added_rows_counted_in_total_not_from_2055736", "added_rows_not_counted", "v10_total", "v12_total"],
    "sources/fec/C00946111/2055736.fec SB23 lines; anthropac_gifts.tsv at 779b6df and HEAD",
    [q("docs/ROUNDS.md", "voids five gifts ($13,250) and adds four ($7,500), all dated Oct. 21, 2026")],
    "The two other added table rows are PayPal fees (not counted). No row removed.")
add("M03", "$15,000 to each of DCCC, DSCC, NRCC, NRSC", "CONFIRMED", ["DCCC", "DSCC", "NRCC", "NRSC"],
    "SB23 lines to C00000935, C00042366, C00075820, C00027466 in AnthroPAC's reports, net of voids and recipient refunds in the table",
    [q(C1, "including $15,000 to each of the four party committees for Senate and House races (DCCC, DSCC, NRCC, NRSC)")],
    "One line each, no void or refund. Printed only on card-1.html (not found on short and square).")
add("M04", "PACs in its name: $310,000 + $465,000 = $775,000", "CONFIRMED", ["anthropac", "texas_pac", "texas_pac_lines", "sum"],
    "M01; outside/company_read.tsv lines of channel 'paid out by its state PACs (Texas)' (rule: build_tables.py l.588 giver_group AnthroPAC -> txpac)",
    [q(C1, "$775K"), q(C1S, "$775K"), q(C1Q, "$775K")], "company_read.tsv is unchanged since v10 (manifest: same bytes as v5 read).")
add("M05", "7 committees, $30,394,052.67 from Public First Action, 2025-12-24 to 2026-10-27", "NOT CONFIRMED",
    ["committees", "usd", "lines", "first", "last", "report_files", "fec_lines", "fec_usd", "fec_lines_not_in_receipts", "receipts_lines_not_in_fec", "same_date_amount_twice_in_fec"],
    f"every Schedule A line naming Public First Action in the {R['M05']['report_files']} report files of the seven committees vs receipts.tsv rows with donor C30003586",
    [q(C1, "Seven political committees reported $30.4M from Public First Action (their FEC reports, Dec. 24, 2025–Oct. 27, 2026)"),
     q(C1S, "Seven political committees reported $30.4M from Public First Action (their FEC reports, Dec. 24, 2025–Oct. 27, 2026)"),
     q(C1Q, "Seven political committees reported $30.4M from Public First Action (their FEC reports, Dec. 24, 2025–Oct. 27, 2026)")],
    "The 25 lines of the report files equal the 25 counted rows one for one; no line twice across original and amended reports; lines from the separate PAC 'PUBLIC FIRST' "
    "(C00930503) are not counted as Public First Action. Not decidable from the folder: reports 2056666 (Defending Our Values) and 2056692 (Jobs and Democracy), which "
    "receipts.tsv reads for lines dated Oct. 21-26, 2026, are not in sources/; no post-general report of the other six committees is in sources/, and Latino Victory Fund (June only), Public First (Q1 only) and Commonwealth Together (12P only) have one report each there; a Public First Action line in a report not held could not be seen. "
    "The pages' $30.4M is the recomputed figure in that rounding.",
    f"{usd('M05','usd')} in {R['M05']['lines']} lines (claimed $30,394,052.67: ${Decimal('30394052.67') - Decimal(R['M05']['usd']):,.2f} too high; the builder's own v10 figure $30,334,052.67 plus UnidosUS's ${Decimal(R['M06']['unidos_usd']):,.2f} gives the recomputed sum).")
add("M06", "7th: UnidosUS Action PAC $50,000 Oct. 27, 2026 (2059224); other six unchanged", "CONFIRMED, WORDING",
    ["unidos_lines", "unidos_usd", "unidos_date", "unidos_file", "six_same_date_amount_as_v10", "lines_now_from_another_report", "now_from", "v10_from"],
    "sources/fec/C00684258/2059224.fec SA11AI; receipts.tsv at 779b6df and HEAD", ["(not printed on the card)"],
    "Seven lines of Jobs and Democracy PAC are now read from its amended reports 2056808 (12P) and 2056821 (Q2) instead of 1982850 and 1997879; dates, amounts and "
    "transaction ids are the same. The originals are not in sources/.",
    "Word 'unchanged' fails for the source report. Supported: 'the other six committees' lines have the dates and amounts v10 counted; seven of Jobs and Democracy PAC's "
    "are now read from its amended reports 2056808 and 2056821'.")
add("M07", "total $76,756,649.07 = seven parts", "CONFIRMED", ["anthropac_recomputed", "texas_pac_recomputed", "other_six_rows_equal_v10", "total", "v10_total"],
    "AnthroPAC part recomputed (M01); Texas PAC recomputed (M04); the other five parts' dollars are the table's (tables/grand_total_parts.tsv), identical at 779b6df and HEAD; their inputs' bytes are unchanged since v10 (git diff of data/inputs)",
    [q(C1, "$76.8 million in political money"), q(C1, "Every part of the $76.8M"), q(C1S, "$76.8 million"), q(C1Q, "$76.8 million")],
    "People, company, Public First Action announcements, lobbying and lobbyists were not recomputed from their inputs here; they are taken as v10's (confirm-v9 recomputed them at v9).")
add("M08", "past year $72,121,144.70 = 93.96% (94%); without PFA 87.39% (87%)", "CONFIRMED",
    ["anthropac_all_in_year", "past_year", "share_pct", "share_without_pfa_pct"],
    "AnthroPAC counted lines all dated 2025-11-18..2026-11-17 (recomputed); other parts' past_year from grand_total_parts.tsv (equal at v10 and HEAD)",
    [q(C1, "94% dated in the year to Nov. 17, 2026"), q(C1, "87% is dated in that year"), q(C1S, "94% dated"), q(C1S, "87%"), q(C1Q, "94% dated"), q(C1Q, "87%")],
    "Past-year dollars of the six other parts are the builder's, not recomputed here.")
add("M09", "'most post-election reports due Dec. 3, 2026' not seen", "CONFIRMED",
    ["post_general_reports_in_sources", "pfa_committees_without_a_30G_in_sources", "committees_receiving_people_gifts"],
    "report codes (F3X field 9) of every file in sources/fec; donor_gifts.tsv committee_id; manifest file times (people's tables Dec. 1)",
    [q(C1, "most post-election reports due Dec. 3, 2026"), q(C1S, "most reports due Dec. 3"), q(C1Q, "most reports due Dec. 3")],
    f"Two post-general reports are in the folder; the people's gifts alone went to {R['M09']['committees_receiving_people_gifts']} committees whose post-general reports the Dec. 1 tables cannot hold in full, so 'most' is supported "
    "and 'all' would not be. receipts.tsv also reads 2056666 and 2056692 (not in sources/), which carry late-October lines and may be post-general reports.")
add("M10", "sources 'on file Nov. 26–Dec. 6, 2026'; three tables = project's bytes of Dec. 6", "CONFIRMED, WORDING",
    ["three_tables_same_bytes_as_project", "three_tables_time_min", "three_tables_time_max", "other_money_inputs_time_min", "other_money_inputs_time_max", "v12_commit_date"],
    "sha256 vs sources/project-money-tables; MANIFEST.tsv original_file_time_utc of the money-card inputs (money-trace tables, lake, huang repository rows, PG57)",
    [q(C1, "Sources: FEC, state and lobbying filings on file Nov. 26–Dec. 6, 2026"), q(C1, "Built Dec. 8, 2026"),
     q(C1S, "Sources: filings on file Nov. 26–Dec. 6, 2026"), q(C1Q, "Sources: filings on file Nov. 26–Dec. 6, 2026")],
    "The Dec. 6 end and the three tables' bytes are as claimed. No money-card input in the manifest is dated Nov. 26: the earliest is 2026-11-27T19:18:08Z (outside/company_read.tsv).",
    "The claim's 'as the manifest dates it, Nov. 26 to Dec. 1' is not what the manifest shows (Nov. 27 to Dec. 1). Supported: 'tables of Nov. 27 to Dec. 1, 2026, three of Dec. 6' "
    "or keep Nov. 26 only with a dated record of the filings' download, which the folder lacks.")
add("M11", "other money text runs are v10's: 6/4/4 changed places; unchanged sentences still true", "CONFIRMED",
    ["places_card-1.html", "places_card-1-short.html", "places_card-1-square.html", "reach_all_givers", "reach_S", "reach_H", "reach_v10"],
    "text runs of build/card-1*.html at 779b6df and HEAD; reach = card_totals card_total > 0 or AnthroPAC net > 0 or lob_named, recomputed with v10 and v12 AnthroPAC tables",
    [q(C1, "All givers: 310 of 533 members (78 S, 232 H)"), q(C1, "$2.6M Senators 78 of 100 senators got some"), q(C1, "$3.7M House members 232 of 433 House members got some"),
     q(C1S, "310 of 533"), q(C1Q, "310 of 533")],
    "AnthroPAC's change ends its net gifts to three members (Blunt Rochester, Clark, Vasquez) and adds one (Susie Lee); all four have other counted money, so reach stays 310 (78 S, 232 H). "
    "The flow bars move by $5,750 at most (Senate, House, Congress, all gifts) and keep their printed rounding ($2.6M, $3.7M, $6.3M, $27.1M). members_summary.tsv's changes "
    "(members with ads by funded committees) are not printed on the money card.")
add("D01", "README, METHOD, CHANGES, ROUNDS 12-13, REPRODUCIBILITY agree with inputs and pages", "CONFIRMED, WORDING",
    ["open_items_in_sum", "open_items_usd", "readme_total"],
    "each numbered sentence of the five documents about v11/v12 compared with the recomputed values of N01-N12, M01-M11 and the pages",
    [q("README.md", "so AnthroPAC reads $310,000 where v10 read $315,750 and the total $76,756,649 where v10 read $76,762,399"),
     q("README.md", "Everything else on it is as on file Nov. 26 to Dec. 1, 2026"), q("docs/METHOD.md", "$915,808,108 for AI, biosecurity and related work, 2015 to 2026"),
     q("README.md", "by up to $12.54M")],
    "Checked and in agreement: the v12 paragraph; $27,790,000 / $15,179,000; GR2172 + GR2129/2130/2150 = $12.54M, all inside the $916M; METHOD's grants line; ROUNDS 12 moves (268->262, 250/$202.5M->244/$190.7M, "
    "70/$21.1M->65/$17.4M, $6.0M/8->$4.4M/7, 173->125 rows, record counts) and ROUNDS 13 moves. Not decidable from the folder: '7 more recommendations ($1,831,000)' and '40 ... not read' (the pair table is absent); "
    "Hastings's $200,000 (Form 8872 line not in the folder). DATA.md (not in this claim's list) repeats the manifest's 'the file as it stood in the pack's release' for the member table (see N10).",
    "README 'What is known to be open': 'as on file Nov. 26 to Dec. 1, 2026' and 'Nov. 26 to Dec. 1, 2026' of the inputs: the manifest dates the money-card inputs Nov. 27 to Dec. 1 (see M10). Supported: 'Nov. 27 to Dec. 1, 2026'.")

order = [l.split("\t")[0] for l in (F / "claims.tsv").read_text(encoding="utf-8").splitlines()[1:] if l.strip()]
by = {r[0]: r for r in rows}
assert sorted(order) == sorted(by), (order, list(by))
out = F / "confirm.tsv"
if out.exists():
    n = 1
    while (F / f"confirm.tsv.prior-{n}").exists():
        n += 1
    out.rename(F / f"confirm.tsv.prior-{n}")
with open(out, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    w.writerow(["claim_id", "claim", "verdict", "recomputed_value", "source", "printed_found", "other_direction", "correction"])
    for cid in order:
        w.writerow(by[cid])
print("wrote", out, len(order))
