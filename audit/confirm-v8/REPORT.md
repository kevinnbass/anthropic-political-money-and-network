# Confirm-only check of the v8 money card (three files)

Files checked: ~/Downloads/anthropic-congress-one-card-v8/anthropic-political-money-{tall,tall-short,square}.png, byte-identical to the repository figures at HEAD 1319f13. Shared tables as on disk; every vendored input is byte-identical to the live table. Read-only except this folder; scratch in <scratch>/congress/confirm-v8-audit/.

Counts: 25 claims in confirm.tsv. 17 are confirmed. 8 are not, and they come down to 6 distinct findings: the A2 and A3 rows point to rows 2 and 3. One of the 6 is in the README only. All 111 new company lines were opened on the saved filings (new_rows_read.tsv: 26 of $5,000 or more, a seeded 15 with seed 20261201, and the other 70): 109 confirmed, 2 wrong.

## Not confirmed

1. **Double count of $5,900 (Cervantes, California).** The late report shows the company's one $5,900 gift of July 23, 2026 (S497 line 1377475, transaction IDT67). company_read.tsv line 36 already counts it. The new table counts it again as the Schedule A's IDT67 $2,000 plus IDT71 $3,900. No printed figure moves. METHOD's "No line is counted from both" is false until the two lines are dropped.
2. **"11 states searchable in full by employer": the number holds, but the list is wrong.** By the table's own rule:
   - North Dakota fails: its employer box is filled on 19% of individual lines of $200 or more (962 of 4,938).
   - Georgia passes: the PeachFile quarters, read whole from Jan. 2025 to Nov. 25, 2026, carry the employer on 99% of itemized individual lines.
   - Applied one way, the list is AK, AR, CA, CO, GA, IL, MN, NM, PA, TX, WV. That is still 11, so the card stands. The table, METHOD and check X6 need correcting.
3. **Tall-short and square footer: "Counted: people who gave to a member or candidate".** This contradicts the not-counted line. Robin Larson ($14,000 to two House candidates) and Michael Breen ($1,000) gave to candidates and are not counted. It should read "a member, Wiener or El-Sayed".
4. **Tall and square: "gave to no member, Wiener or El-Sayed".** Two of the 35 did give: Schiefer to Sen. Blunt Rochester and Hernandez Stewart to Wiener. Both gifts were returned. Say "kept no gift" or "no counted gift". The $154,695, the 49 lines and the 35 people all recompute.
5. **Georgia's four "not decidable" lines.**
   - Sam for Georgia's $3,177.67 is decidable. It is the Georgia PAC's $3,300 payment to Samuel Park the same day, net of a processing fee. No count change.
   - The other three ($16,600, Oct. 21-22) are not undecided in effect. The PAC's own reports show one receipt, the company's $82,000, and exactly $82,000 paid out net by Oct. 19. So these three are the company's money unless the PAC had another funder, and none is on file.
   - Counted, company state gifts read $7.4M instead of $7.3M. The card does not say they are left out.
6. **README:** "timeline … from 2025 to the election" is wrong. The timeline now runs to Nov. 17. Nothing else in the README is false about v8, and it no longer says the total is low.

## Reconciliation

- **Illinois:** 49 lines, $249,900, confirmed. The two Raoul lines are one gift: both A-1 reports show an aggregate of $14,600, where a second gift would show $29,200, and two gifts would also break the one-election limit. The two misspelled lines ("Antropic PBC" $1,500, "Antrhopic" $4,000) are the company's own. My v7 count of 48 lines and $259,000 included the repeat and missed the misspellings.
- **Maryland:** 17 lines, $34,962.77, confirmed. That is my 16 lines plus Clarence Lam's ("PBC Anthropic", $1,000).
- **Arkansas:** 6 lines, $52,500, confirmed.
- **California:** 39 lines, $121,000, all opened. Each is the company's gift to a state candidate or PAC, filed by the recipient (37 on Schedule A, 2 on late reports of Oct. 30). Two refunds are netted. None is a ballot measure, a federal gift, a gift to the company's own committee, or a payment for services. Cervantes is the one double count, so the genuinely new California money is $115,100.

## Confirmed (summary)

- **Grand total:** recomputed independently as $76,768,299.07 from the tables as they stand, and all seven parts match.
- **Changed figures:** every figure the builder lists as changed recomputes. The bars by recipient class sum to the $11.8M states group, and every first-bar recipient of $10,000 or more belongs in its class.
- **Year share:** 94% and 87% in the year to Nov. 17, and $68,300 dated after election day, all company money.
- **Text and layout:** no "Nov. 2" remains; no label is cut off; the three files agree except the footer in row 3.
- **Findings 4-8 of v7:** fixed, checked on the tables and the cards.
- **Checks run:** `donor_full.py --check` reported 0 problems. The repository's `build.py --check` on a clean clone printed "PASS 77 FAIL 0 (controls caught 77 of 77) … CHECK PASSED".

**Recomputed grand total:** $76,768,299.07 from the tables as they stand. With the double count removed it is $76,762,399.07, and $76,778,999.07 if the three Georgia lines are counted. All of these print as $76.8M.

ready to publish: no (6)

audit: complete
