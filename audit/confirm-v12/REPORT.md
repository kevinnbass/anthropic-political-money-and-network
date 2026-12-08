# Confirm-only check of v11 (network card) and v12 (money card): what moved

Repository `anthropic-political-money-and-network`, clone at dafaabb (v12); v11 80b2de5, v10 779b6df. Read-only except this folder; nothing fetched. Every value below is recomputed by `tools/recompute.py` from `repo/data/inputs/` and `sources/` (standard library; no code of the repository or the pack run). `tools/check.py`: PASS checks 269 failed 0 claims 24 control caught 2 of 2.

Counts: 24 claims. CONFIRMED 17; CONFIRMED, WORDING 3; NOT CONFIRMED 4; NOT DECIDABLE FROM THE FOLDER 0; NOT READ 0.

## Not confirmed

1. **N04, grantees beyond the 18 drawn.** Recomputed 244 others, $190,711,487; the claim says $190,741,487 ($30,000 too high). The pages print "244 others" and "$190.7M", which is the recomputed figure in that rounding: the page is right, the claimed exact figure is not.
2. **N06, CAIS Action Fund.** Recomputed 7 rows, $4,413,000 (GR206 772,000; GR220 420,000; GR306 600,000; GR310 720,000; GR311 1,000,000; GR313 400,000; GR320 501,000), all from Jaan Tallinn, 2023-2025; the claim says $4,438,000 ($25,000 too high). card-2.html prints "$4.4M in 7 grants", right in that rounding; the short and square pages do not carry the sentence.
3. **M05, Public First Action's money in seven committees.** Recomputed from the 25 Schedule A lines of the 14 report files: $30,384,052.67 (= v10's $30,334,052.67 + UnidosUS's $50,000.00); the claim says $30,394,052.67 ($10,000.00 too high). The 25 lines equal receipts.tsv's 25 counted rows one for one; the pages' "$30.4M" and "Dec. 24, 2025–Oct. 27, 2026" are right.
4. **N10, the member table is not the public copy's bytes.** `research/members_network.csv` in the snapshot differs from c8b3e2b's in 1086 lines, each only in the build stamp (2026-12-08T17:10:06Z vs 2026-12-08T17:33:39Z); rows and cells are the same. The manifest and DATA.md say "the file as it stood in the pack's release (public commit c8b3e2b)". Everything else in N10 holds: the 1,912 extract rows are pack rows with the same cells, all evidence in case.json; no counted pack row is left out; cause classes identical; figure pages 1 and 21 byte-identical.

Wording (value right, a word not supported):
- **M06**: "the lines of the other six committees are the lines v10 counted, unchanged": dates and amounts are unchanged, but seven Jobs and Democracy PAC lines are now read from its amended reports 2056808 and 2056821 (v10: 1982850 and 1997879).
- **M10**: "every other money-card input is as the manifest dates it, Nov. 26 to Dec. 1": the manifest dates them 2026-11-27T19:18:08Z to 2026-12-01T07:32:32Z; nothing in the folder dates one to Nov. 26. The printed "Nov. 26–Dec. 6" start is not shown by the folder (it may rest on download dates the folder lacks).
- **D01**: README "What is known to be open" repeats "Nov. 26 to Dec. 1, 2026" (same point as M10). All other numbered statements checked agree.

## Confirmed

- N01: $915,808,108 in 862 rows (v10 $930,987,108); $916M on all three pages. Under the pack's own figure-21 grouping (McCaleb seventh) the seven sum to $915,589,108; the card's seven end with "SFF round co-funders", which covers the rest.
- N02: without the 125 recommendation rows ($48,556,000) $867,252,108 in 737; v10 173 rows, $63,735,000.
- N03: 262 grantees (v10 268). N05: 65 rows, $17,371,888, 17 organisations; no EIN shared across two of them.
- N07: case.json 41237 evidence, 87607 context. N08: 2026-12-08T17:24:56Z; member table 2026-12-08T17:10:09Z.
- N09: 95 rows removed, none added, no cell changed; $27,790,000, all Jaan Tallinn SFF recommendations; 48 rows, $15,179,000 inside v10's sum.
- N11 / M11: changed text places 8/5/5 and 6/4/4, each a claimed place; member counts (457/341) and reach (310, 78 S, 232 H) recomputed unchanged.
- N12: 6 of 6 money files unchanged by v11; 6 of 6 network files unchanged by v12 (control: the other card's 6 changed each time).
- M01: 120 SB23 lines of AnthroPAC's reports = the table's lines one for one ($315,000), with recipients' refunds of -$5,000: $310,000; first 2026-06-29, last 2026-10-21.
- M02: filing 2055736 has 9 committee lines dated 20261021: 5 voids -$13,250, 4 gifts $7,500.
- M03: DCCC, DSCC, NRCC, NRSC $15,000 each. M04: $775,000. M07: $76,756,649.07. M08: 93.96% and 87.39%.
- M09: only 2055736(C00946111); 2059224(C00684258) are post-general reports in the folder; "most" not seen is supported.

## What the builder's method could not have seen

- The builder's own tables (tables/c2_facts.tsv, tables/facts.tsv) hold the recomputed figures for N04, N06 and M05; the differences are in the claims as stated, and the printed roundings ($190.7M, $4.4M, $30.4M) are the same for the claimed and the recomputed figures, so a check of the pages alone would not catch these differences.
- The folder holds no record that the snapshot's member table was hashed against the public copy's; the build reads only its rows and its manifest time.
- M05 rests on reports the project held: receipts.tsv reads 2056666 (Defending Our Values) and 2056692 (Jobs and Democracy) for late-October lines, and neither is in sources/; no post-general report of the other six committees is in the folder, and three of them have one report each there. A Public First Action line in a report not held cannot be seen by any check here.
- AnthroPAC's two refunds (-$5,000) come from the recipients' reports via a bulk file not in sources/; they rest on the table only.

## What I did not do

- No web access; nothing outside this folder read. The repository's and the pack's code was read for rules, never run.
- People's, company, lobbying and lobbyists' parts of the money total (M07, M08) were not recomputed from their inputs: their rows are identical at v10 and HEAD and their inputs' bytes unchanged.
- The 95 pairs' identity (N09) and the README's 7 unconfirmed / 40 unread recommendations: the pair table is not in the folder.
- The pictures were not opened; printed text was checked on the pages.

audit: complete
