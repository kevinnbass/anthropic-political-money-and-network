# Confirm-only check, v4 cards (2026-11-30, about 23:30Z)

Files: Downloads/anthropic-congress-one-card-v4/ (six PNGs; sha256 equal build/card-*.png). Scripts here: recompute.py (money, from the current shared tables), grants.py (network grants), mk.py (writes confirm.tsv).

Counts: 80 rows, 76 confirmed, 4 not confirmed (2 money, 2 network).

## Not confirmed

1. money, all three variants: "Public First Action reported giving $30.3M to 6 political committees (their FEC reports ...)". Verdict: wrong (the subject is wrong). The 24 lines are receipts on the six recipients' own reports: 22 are in bulk indiv26, 2 are on saved e-filings 2020829 and 2009185. PFA's own FEC filings (Form 9) do not report these gifts. The count, the recipients, the sum ($30,334,052.67) and the dates are right. Correction: "Six political committees reported $30.3M from Public First Action (their FEC reports, Dec. 24, 2025-Sept. 16, 2026); no filing shows whose money paid for what."
2. money, all three variants: a refunded gift is still in the sum. AnthroPAC is summed gross at $320,750. Recipients refunded $5,000 of it (Rudy for Indiana -$1,000; American Security PAC -$4,000), while refunds are netted in the people part. Tall says this; short and square do not. Correction: net the refunds. That gives AnthroPAC $316K, "PACs in its name" $781K and House AnthroPAC $128,250. The total stays $75.6M ($75,643,990.99), gifts stay $26.0M and the House node stays $3.7M. Or print "before $5,000 refunded" on short and square too.
3. network, tall: "Checked ... (41,415 rows; 87,410 held)". This differs from the current story/data.json, rebuilt at 23:08:36Z: 41,381 confirmed and 87,444 held. Correction: rebuild with the current figures, or give the table time beside the old ones.
4. network, tall vs short and square: the definition of the network is worded differently. Tall: "the grantmakers they fund; and the groups those fund that work on Congress". Short and square: "their grantees and the groups those fund that work on Congress". Correction: use one wording, PLAN 1.1/1.1a (T4 and T6), in all three.

## Confirmed (summary)
- A: every finding of read-v3-money (M1-M11, plus the polish rows) and read-v3-network (N1, N2, W3-W11) is fixed in every variant that carries the text. P1 was left as optional. donor_full --check now exits 0, so the PROVISIONAL label on the people figure is resolved: the inputs' sha256 equal the current files.
- B: grand total $75,648,990.99 and all seven parts were recomputed independently. 94.1% falls in the year to Nov. 2, 2026, and 87.5% without the $40M. Every flow node and group subtotal matches, as do Sept. 2026 at $7,954,416.69, $1.1M before 2025, 124 names, 310 (78 S, 232 H) and 98 / $7.1M / 212 (62 S, 150 H). donor_full --check: exit 0, 22 controls, 0 problems. PFA's 24 lines, 6 recipients, $30.3M and the dates match the bulk file and saved e-filings. Anthropic's limit is word for word on the saved page. "Names no donor but Anthropic" is supported by the saved Reuters and Mission Local pages.
- C: $930,987,108 (910 rows), 268 grantees, 250 others at $202,458,302, $63.7M / $867.3M, 70 grants / $21,133,888 / 17 groups, CAIS Action Fund 8 grants of $6,034,000 from Tallinn (2023-2025), 73 / 40 / 63-5-5, Hastings $1,020,500 with $373,500 before 2025-05-28 (appointment post publishedOn 2025-05-28), $3.2M, $349K / 134, $1.8M / 356 and $1.3M / 304, 184, and 457 / 341 / 116 / 76 (dots S 88/10/2, H 253/106/74).
- D: shared numbers are identical across each card's three files. Nothing is cut off or overlapping. The limits are kept on short and square, except the AnthroPAC refund note (row 2).

ready to post: no (4)

audit: complete
