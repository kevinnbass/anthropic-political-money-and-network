# Independent read of card 1 v2 ("$76.3 million in political money"), full and short variants

Auditor: an independent read (it did not build the card), 2026-11-30. Inputs were re-derived from the primary tables (donor_gifts, donor_other_federal, donor_state, rankings, card_totals, donors, network/anthropac_gifts, lobbyists/lob_named, outside/company_read), Anthropic's raw LD-2 JSON, lake.lda_filings (2023), the saved Anthropic pages and the TEC filer export. Input sha256 values match the builder's inputs.tsv. Recomputation script: recompute.py (this folder).

## Counts by verdict (42 rows)
confirmed 19 · wording 17 · wrong 3 · not supported 1 · cannot check 2. Six of these rows are BLOCKING and 17 are POLISH.

## Blocking findings, most serious first
1. **Duplicate FEC lines in the people part (wrong).** donor_other_federal.tsv holds 43 transactions twice: the same recipient_id, tran_id and file number, once from the FEC bulk file and once from e-filing. The excess is $128,802 if the larger copy is kept, and $169,410 if the net copy is kept. The net copy is correct for the four ONE TEAM SENATE MAJORITY lines, because their e-file copies also carry $40,604 of member shares that are already counted. Fix: dedupe on recipient_id plus tran_id before summing. The people part becomes $18.1M, gifts $26.4M, other joint committees $425K-$465K, and the total $76.1M-$76.2M. This is a defect in the primary table (scripts/donor_full.py), so donors_full and every other consumer need the same fix. The two shares do not move.
2. **2023 lobbying double-counts a subcontractor (not supported).** Tower 19 files its client as "Aquia Group on behalf of Anthropic", so Aquia was paying it. Its $80K is most likely already inside Aquia's $200K from Anthropic. Fix: count $200K for 2023. Lobbying becomes $9.7M and the company's other money $49.7M; with fix 1, the headline is $76.1M. From 2024 on there is no double count: Anthropic's own LD-2 expenses, which already include its outside firms, are used alone, and the 2025 Q2 amendment ($920K) is the one taken.
3. **"$15,000 to each national party committee" (wrong, full variant).** AnthroPAC gave to the DSCC, DCCC, NRSC and NRCC only, not the DNC or RNC. Fix: "each of the four Hill committees".
4. **Kicker "ALL OF ITS POLITICAL MONEY" (wording).** It calls the employees' and lobbyists' own $18.9M "its", which contradicts the card's footer ("a gift is the person's own money ... nothing shows the company directed any gift"). Fix: a neutral kicker, e.g. "The political money around Anthropic".
5. **"Not gifts" over the $40M (wording).** Anthropic itself calls the $40M donations, and the short card's own body says "its gifts to Public First Action". Fix: "not campaign gifts" or "not gifts to candidates or committees".
6. **"$1.7M Party committees" (wrong, small).** It includes $74K that members' joint committees passed to leadership PACs (Equality PAC, Last Frontier, America One, Citizens for a Stronger Nation, Ohio Flyer). The party figure alone is $1.6M. Fix: move the $74K to Other PACs ($463K) or relabel the node "Party and other committees".

## Polish findings
- **"124 people"** is 124 keys. Three name pairs are left unproven and kept apart (G318; Sohl-Dickstein/"Sohldicks" is almost surely one person), so the true count is 121-124. Say so.
- **"Counted: employer as filed"**: $94K of member lines carry no Anthropic employer. They are counted through the same person's other lines.
- **The $40M**: 52% of the "political money" is money Anthropic says cannot be used in elections. The limit is on the card, but not near the headline. Without it, the shares would be 87% and 40%.
- **"Its lobbyists"**: accurate. All 498 lines were verified against the lobbyist ids on Anthropic's LD-2 for the quarter of each gift; the 2023 lines were checked in the lake. But the card does not state that rule, that most of these lobbyists also work for other clients, or that only gifts to members are counted.
- **The 94% / 19% windows**: they hold under the stated rule (93.84% / 19.16%; after the fixes 93.9% / 19.2%). With lobbying dated at quarter end the 3-month share is 20%. Q4 lobbying and lobbyists' gifts from H2 are not yet filed, so 19% is a floor, and neither card says so.
- **Design at phone width**:
  - The broken $40M bar is drawn shorter than the $9.8M bar, and the company node is drawn only about 1.3x the people node although it is 3.1x as large. The caption "Width = dollars" needs its exception, and the break needs to be stronger.
  - The card shows two different "$6.9M" figures (the company's state gifts, and the state-and-local-races node).
  - "Governors', AGs' groups" omits the DLCC and RSLC ($450K).
  - $1.25M is printed as $1.2M while $320,750 is printed as $321K (inconsistent rounding).
  - The company's $3.1M in state races includes $612K paid into its own state PACs.
  - AnthroPAC's $5K of refunds is not netted.
  - "Lobbying" means federal lobbying only.
  - The sources date should read Nov. 26-30.
  - The "$200 or less" wording is loose.
  - The short variant drops two limits: that the Texas PAC's funder is unknown, and that only people who gave to a member or candidate are counted.
- **Cannot check**:
  - The July 21 date of the second announcement: neither saved page carries a date (February is supported).
  - Two possible duplicate state gift pairs (Krieger to Becerra, $39,200; Bowman to Wiener, $1,000). At most $40,200, and no printed figure changes.

## Confirmed
- Company $6,890,400 (its own duplicates handled correctly).
- PACs $785,750. The Texas PAC is TEC filer 00091213, "Anthropic PBC Political Action Committee - Texas"; its treasurer, Jared Powell, is Anthropic's in-house registered lobbyist, which supports "in its name". No AnthroPAC or company line funds it.
- Lobbyists $640,993.02 (30 people).
- Lobbying by year for 2024-2026, and the $40M with its quotation.
- No overlap between member lines and other federal lines (0 of 796).
- AnthroPAC's $210,519 is excluded.
- Leads are excluded on every non-member route (identity class "firm" with Anthropic filed as employer only).
- Congress counts: 310 (78 senators, 232 House), 98, 212 (62/150), 321.
- $5.5M / $752K / $911K.
- Every node and stream sum.
- Timeline months, Sept. 2026 at $8.0M, and $1.1M before 2025.
- FEC limit, Dec. 3 report date, Nov. 3 election day.
- Fairness lines; no private names or addresses.

## Retold in three sentences
Anthropic, its PACs, the lobbyists named on its filings and the 124 people who list it as employer account for about $76 million in political money on the record: $26.5M in gifts, plus the company's $9.8M of lobbying and the $40M it announced for the nonprofit Public First Action. Almost all of it is dated in the year before the 2026 election. The employees' own gifts are the largest giving stream; they reached 212 members of Congress, while the company gave $6.9M in state politics. Each gift is the giver's own money, nothing shows the company directed any of it, and Anthropic says its $40M cannot be used to influence any election.
The card can be retold this way, so the story holds once the numbers are fixed.

## Not checked
- The D/R/I splits of the member and party bars were not recomputed from the roster party by party (only the I totals were cross-checked).
- No FEC filing was re-opened line by line beyond the tables' own pointers.
- The ballot and 527 recipient lines were not re-read against their state filings.
- Card 2 was not checked.
- The builder's checks were not used.

ready to post: no (6 blocking)

audit: complete
