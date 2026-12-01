# Second independent read, card 1 v3 ("$76.0 million in political money"): tall, tall-short, square

Auditor: independent second read (did not build the card, did not do the first read), 2026-11-30. Files read: ~/Downloads/anthropic-congress-one-card-v3/anthropic-political-money-{tall,tall-short,square}.png (byte-identical to build/card-1.png, card-1-short.png, card-1-square.png; text compared from build/card-1*.html). Inputs: the shared tables' sha256 still match tables/inputs.tsv. Recomputed from the primary tables (donor_gifts, donor_other_federal (1,213 rows), donor_state, rankings, donors, network/anthropac_gifts, lobbyists/lob_named, outside/company_read, roster_serving.csv), Anthropic's raw LD-2 JSON, lake.lda_filings (2023), the saved anthropic.com pages and the saved PFA press copies. The builder's tables were not used. Scripts: rc.py, cg.py, df.py, dup.py, ov.py (this folder).

## First-round findings: are they fixed?
| # | finding | tall | short | square | what the card prints now |
|---|---|---|---|---|---|
| 1 | duplicate FEC lines | fixed | fixed | fixed | people $18.0M, gifts $26.4M, JFC $412K, total $76.0M; table has 0 repeated recipient+transaction ids |
| 2 | 2023 lobbying double count | fixed | fixed | fixed | $9.7M; 2023 $200K (Aquia); Tower 19's $80K "inside its firm's income" (tall, square) |
| 3 | "each national party committee" | fixed | n/a | n/a | "the four party committees for Senate and House races (DCCC, DSCC, NRCC, NRSC)" |
| 4 | kicker "all of its political money" | fixed | fixed | fixed | "Anthropic and politics / The money on the record" |
| 5 | "not gifts" over the $40M | fixed | fixed | fixed | "the company's other money"; "announced"; Anthropic's limit quoted; 87% without it |
| 6 | party node incl. leadership PACs | fixed | fixed | fixed | "$1.7M Party and other committees" |
| P | 124 people | fixed | partly | partly | short/square: "124 names" without the 3-pairs caveat |
| P | $94K employer lines | fixed | absent | absent | |
| P | lobbyists rule | fixed | partly | partly | short/square drop "named for the quarter; gifts to members only" |
| P | floors | fixed | partly | partly | short/square name only lobbying, not lobbyists' gifts after June 30 |
| P | Sankey sizing / breaks | fixed | fixed | fixed | "Width = dollars, except bars with a break" |
| P | two $6.9M | fixed | fixed | fixed | node relabelled and broken into people / company / TX PAC |
| P | governors/AGs | fixed | fixed | fixed | "Gov., AG, legislative groups" |
| P | rounding | fixed | fixed | fixed | half-up throughout |
| P | $612K into own PACs | fixed | absent | absent | |
| P | AnthroPAC refunds | fixed | n/a | n/a | |
| P | sources date | fixed | fixed | fixed | Nov. 26–30 |
| P | short-variant limits | n/a | fixed | fixed | who is counted; Texas PAC funder unknown |
| P | July 21 date | fixed | fixed | fixed | datePublished 2026-07-21 in the saved page |
| P | "$200" wording | partly | partly | partly | "under $200 a year to one committee"; FEC: $200 or less, per cycle for candidates |
| P | state duplicates (G52) | open | open | open | not read; at most $40,200; no printed figure moves |

All six first-round blocking findings are fixed in every variant.

## Counts (58 rows in findings.tsv)
confirmed 42 (20 first-round rows fixed, several only on the tall) · partly 1 · wrong 1 · wording 7 · layout 3 · omission 1 · minor 1 · note 1 · cannot check 1. **1 BLOCKING**, 12 POLISH, 1 upstream note.

## Recomputed (all confirmed)
- Grand total $76,048,890.99 (builder $76,049,402.99; the $512 gap is P9): people $18,041,747.97 (member lines $7,512,226.98, other federal $7,206,371.34, state $3,323,149.65); company state $6,890,400; AnthroPAC $320,750; Texas PAC $465,000; lobbyists $640,993.02 (30 people); PFA $40M announced ($20M Feb. 12, $20M July 21); lobbying $9,690,000 (2023 $200K, 2024 $720K, 2025 $3.13M, 2026 Q1–Q3 $5.64M).
- Nothing counted twice: 0 duplicate federal transactions; member-set lines left out of other federal; $197,727 into AnthroPAC left out; the $612K paid into the company's own TN/GA PACs counted once, and the TN PAC's payouts dropped; PFA not in the company part; no lobbyist among the 124 (control: self-match 124/124).
- 94%: 93.93% under the stated rule (93.2% to 94.3% under other ways of dating lobbying). 87% without the $40M: 87.19% (85.7% to 88.0%).
- Flow nodes and group subtotals ($6.4M, $5.0M, $4.4M, $10.7M, $49.7M, $56.6M) all match. Timeline: Sept. 2026 $7.95M is the largest month outside the two announcements; $1.06M before 2025.
- Congress: 310 (78 S, 232 H); 98 people gave $7.1M to 212 (62 S, 150 H); 321 got none; $5.5M / $752K / $911K match rankings.tsv.
- Cross-variant: every number that appears in more than one variant is identical.

## Non-confirmed findings, most serious first
1. **BLOCKING: "The group names no donors" (tall, square). This is wrong.** A PFA spokesperson told Reuters (Aug. 27) that its money "comes from a broad coalition of donors, declining to disclose the rest of them", and told Mission Local (Oct. 14) that Anthropic's $40M is "half of its total fundraising". The builder's own source row (pfa_funding AK-FU-08) says "No donor other than Anthropic is named." Proposed words: "The group names no donor but Anthropic; no filing shows whose money paid for any ad it funded."
2. POLISH P2 (short, square): the floors line leaves out lobbyists' gifts. Proposed: "Floors: lobbying after Sept. 30 and lobbyists' gifts after June 30 are not yet filed."
3. POLISH P3 (short, square): the lobbyists rule is dropped. Proposed tile: "its lobbyists, gifts to members". The omission understates rather than overstates.
4. POLISH P11 (square at phone size, 540 px): the footer limits and the timeline axis are about 5 px tall, the timeline legend is bigger than its chart, and an empty band sits under the tile row. Move the footer limits into that band at body size and put the legend on one line.
5. POLISH P5 (all): the flow group header "PARTIES, JOINT COMMITTEES, CANDIDATES · $5.0M" is cut off at the box edge, so its subtotal never shows. Shorten it or wrap it.
6. POLISH P4 (tall): the node label "$1.8M incl. Wiener, El-Sayed" has no noun. Proposed: "Candidates not in Congress (incl. Wiener, El-Sayed)".
7. POLISH P10 (all): the Nov. bar ($100K, dated Nov. 2) is drawn to the right of the "election day, Nov. 3" line, so it reads as money given after the election.
8. POLISH P12 (all): the card does not say that PFA itself has given $30.3M to six political committees (FEC, AK-FU-11). One line would explain why the $40M counts as political money despite Anthropic's limit. This omission favours Anthropic; it is not unfair to it.
9. POLISH P1 (headline): "from four kinds of giver" also covers $9.7M of lobbying spending and $40M that was announced but not shown paid. The sub-line and tiles separate them, so the headline is not false under a reasonable reading. Optional: "four kinds of source".
10. POLISH P6 (short, square): "$6.9M the company, state gifts" includes $612K paid into its own PACs.
11. POLISH P7 (tall, square): two "no report yet" figures appear ($1.0M in the node, $911K in the Congress box), and two "party and other" figures ($1.7M, $752K). They have different scopes, which the card does not say.
12. POLISH P8: "under $200 a year to one committee" should be "$200 or less", counted per election cycle for candidate committees.
13. POLISH P9: a −$512 refund (blank employer, identity firm) passes the netting rule but is left out of the total. No printed figure moves.
- Upstream note N1: the own / party / no-report columns in donor_gifts.tsv disagree with rankings.tsv for 10 members ($184,000 placed differently: Ricketts, Warner, Lawler and others). The card follows rankings, the round-close table. This is not a card defect, but the line table is stale.

## Headline and sub-line under each reading
- Fair to each kind of giver. The people's and lobbyists' money is called their own in the footer. "PACs in its name" holds: AnthroPAC is the company's federal PAC, and the Texas PAC is registered as "Anthropic PBC Political Action Committee - Texas" with its funder stated as unknown. "Its lobbyists" means people named on its LD-2 reports, and only their gifts to members are counted (stated on the tall card only).
- The square keeps the limits a reader needs: the $40M is "announced", with Anthropic's limit quoted and "no filing shows it paid"; "States, at least"; who is counted; the Texas PAC funder. It drops the lobbyists' rule and half of the floors line (P2, P3), and its footer limits are illegible at phone size (P11).

## Not checked
- The D/R/I splits of the party and no-report nodes, party by party (Senate and House were checked only for consistency with rankings).
- The state duplicate pairs (G52, G341).
- The ballot and 527 lines against the state and IRS filings (only the company_read verdicts were used).
- The 498 lobbyist lines against the LD-2 lobbyist lists (only the table's rule column was read).
- No FEC filing was reopened line by line.
- Card 2.

ready to post: no (1 blocking)

audit: complete
