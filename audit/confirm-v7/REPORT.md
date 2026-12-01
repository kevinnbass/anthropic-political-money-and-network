# Confirm-only check of the v7 money card (three files)

Files checked: ~/Downloads/anthropic-congress-one-card-v7/anthropic-political-money-{tall,tall-short,square}.png (byte-identical to the repository figures at HEAD 1753e35). Shared tables as on disk (donor_state.tsv sha256 784944cb..., the same bytes the repository vendored). Read-only except this folder; scratch in <scratch>/congress/confirm-v7-audit/.

Counts: 29 claims in confirm.tsv: 21 confirmed, 8 not confirmed (6 wrong, 1 wrong wording, 1 not supported; one of the 8 is in the repository docs, not on the card). 58 of 58 new state rows opened on the saved registers (new_rows_read.tsv: 12 of $5,000 or more, 15 seeded with 20261201, 31 more): 57 confirmed, 1 wrong.

## Not confirmed

1. **Company part omits the company's own Illinois, Arkansas and Maryland gifts. Printed figures change (all three files).** The Illinois register holds 48 lines from "Anthropic PBC" (Oct. 14 to Nov. 17, 2026, $259,000; two $14,600 lines to Raoul for Illinois may be one gift filed twice). The Arkansas bulk file holds 6 lines ($52,500, Sept. 2026). The Maryland lane rows hold 16 lines ($33,962.77, Oct. 2026). The project's lanes hold all of them as "shown". outside/company_read.tsv, the card's only company source, has none. donor_state_register_lines.tsv says the company's IL lines are counted in company_read, and they are not. This gap has been there since v1. Corrected, with rows 4 and 6: headline **$76.6M** ($76,640,799.07; $76.7M if the second Raoul line is a separate gift), company state gifts $7.2M, Anthropic PBC $56.9M, gifts to candidates, parties and committees $27.0M, states at least $11.6M, State and local bar $7.9M (company $3.5M). Unchanged: 94%, 88%, and Sept. 2026 at $8.1M. Georgia lines from "Anthropic PBC" (about $81,878) sum to about the $82,000 the company put into its Georgia PAC and may be that PAC's gifts out. I could not check this, so they are not added.
2. **"16 states searchable in full" is overstated.** Reading a file whole is not the same as searching a state in full. Wisconsin's files have no employer box. For Maryland, only 26 single-committee reports were read, and its statewide export has no employer column. Maine's file covers 2026 only. Under the card's own words the count is **13** (AK, AR, CA, CO, GA, IL, MI, MN, ND, NM, PA, TX, WV), or 12 if Georgia is held back (its lane rated it "partly"). The card should read "States: at least (13 states searchable in full)".
3. **Tall and square: "no gift to a member or federal candidate" is false for 2 of the 35 people.** Robin Larson gave $14,000 to Manny Rutinel and Alex Bores, and Michael Breen gave $1,000 to Tripp Adams. All three are federal candidates who are not members (FEC 2025-26 bulk lines, employer Anthropic). The $154,695, 49 lines and 35 people all recompute. None of the 35 is in the giver table under another spelling. Tall-short's wording is true.
4. **Tall "Not seen" line is incomplete.** People who gave only to other federal candidates are neither counted nor listed as not seen.
5. **Three Georgia gifts ($24,300) are dropped.** Their register lines name Anthropic as employer and are marked "counted", but the merged rows kept a blank employer, so the card's filter drops them. On its own this moves the $7.5M bar to **$7.6M**.
6. **Bleich's Colorado refund (-$1,450) is counted, but the refunded gift is dropped.** The scanner skips lines with Amended=Y. He should net $1,450 to Bennet, not $0. No printed figure moves.
7. **The bar label "State, local candidates, parties" is wrong.** That bar holds $950,000 of people's gifts to the DGA Victory Fund ($100,000 of it new in v7) and $112,900 of ballot-measure lines. The Texas PAC's $465,000 in the same bar includes $200,000 to a PAC. Meanwhile "Gov., AG, legislative groups" holds company money only.
8. **docs/METHOD.md (repository) says "v6 counts distinct states: 16".** v6 printed 9.

## Confirmed (summary)

- **Grand total (C5):** recomputed independently from the current tables as $76,284,186.30. The seven parts each match.
- **New rows (A):** 58 new rows, $1,155,195.31, and no before-row lost (B). Totals go from 293 rows / $3,489,473.03 to 351 rows / $4,644,668.34.
- **Thomas Brown:** each of his three Texas lines files Anthropic as employer, with San Francisco as the city. No other Brown, Thomas line was tied to him.
- **Joseph's DGA gift:** counted once.
- **Colorado Weiser lines:** no line is a pair reported as one, and no refunds were found.
- **Double counting (C1-C4):** the Texas PAC's $515,000, AnthroPAC's $197,727 and the $612,000 into the Georgia and Tennessee PACs are each counted once. People's DGA money and company DGA money are kept apart.
- **Texas PAC sentence (D):** confirmed line by line from the Texas Ethics Commission export. Receipts were $1,021,000 from six people, each filing Anthropic as employer, with no company line. Payouts were $465,000 to ten payees, through Oct. 25.
- **Other printed figures (G):** 124 names, 94%, 88%, and Sept. 2026 at $8.1M all check. The three files agree. "Built Nov. 30" is true in US Central time.
- **Checks run (H):** `donor_full.py --check` reported 0 problems. The repository's `build.py --check` on a clean clone printed "PASS 72 FAIL 0 (controls caught 72 of 72) ... CHECK PASSED".

Recomputed grand total from the tables as they stand: $76,284,186.30. With rows 1, 5 and 6 corrected: $76,640,799.07 documented (up to $76,655,399.07).

ready to publish: no (8)

audit: complete
