# Independent read, round 2: card 2 v3, "Anthropic's network and Congress" (tall, tall-short, square)

Read 2026-11-30 by an auditor who did not build the card and did not do the first read. Read-only apart from this folder. The delivered PNGs in ~/Downloads/anthropic-congress-one-card-v3/ are byte-identical to build/card-2*.png (cmp). The marks were counted from the SVG in build/card-2*.html. Every number was recomputed from the pack's own rows: grants.csv with grant_causes.csv and case.json roles, members_network.csv, hard_money.csv, lobbyist_contributions.csv with lb_4b_measures.csv, super_pac_c4.csv, travel.csv with testimony_from_statements.csv and member_statements.csv, revolving_door.csv, entities.csv, and PG16 kinds.csv. Builder tables were used only to compare. My scripts are in the session scratchpad (a3/*.py).

## First-round findings: are they fixed in all three variants?
| # | first-round finding | verdict | what the card prints now |
|---|---|---|---|
| 1 | "73 witnesses" | fixed (new wording issue, B2 below) | "73 appearances before Congress by 40 of its witnesses"; box "appearances ... by 40 witnesses, 2018–2026" |
| 2 | "26 people sent to the Hill" | fixed | "26 fellows placed on the Hill by a fellowship it funds"; box names Horizon, the hosts (offices, committees, a commission, GAO) and "fellow and office choose each other" / "both sides choose" |
| 3 | "for AI work" | fixed | "for AI, biosecurity and related work" in the headline and the strip caption, all three |
| 4 | arrow implies grants pay for what reaches Congress | fixed | arrow gone; "No grant in the record reaches a member's office. Below are separate channels, each with its own payer; none is shown paid from the grants." |
| 5 | "Anthropic's own gifts not drawn" | fixed | "dollar figures leave out / omit ... employees, AnthroPAC, lobbying; the member counts include them" |
| 6 | $3.2M "other than Anthropic's" | fixed | "not listing Anthropic as employer ... $1.0M from Anthropic director Reed Hastings; gifts before a tie count" (pre-tie amount for Hastings still missing, P7) |
| 7 | "24 grants" | partly | "70 grants, $21.1M, to 20 member-facing groups": 70 and $21.1M are right, but 20 is payee keys (17 organisations, P4). The tall variant's new "Largest member-facing grant: $6.0M" is wrong (B1) |
| 8 | lobbyists: one measure only | fixed | both: $1.8M to 356 (firm rule); $1.3M to 304 named for a client |
| 9 | McCaleb named | fixed | "SFF round co-funders" / "SFF co-funders" |
| 10 | "its investors" | fixed | the roster rule in plain words; Amazon and Google excluded by name |
| P | $63.7M recommendations | fixed | all three: "$63.7M ... no payment record (open; without it $867.3M)" |
| P | "network-funded groups" (184) | fixed | "super PACs that took network money", top three named; the short and square variants drop "network's share not stated" (P9) |
| P | short shows 8 of 11 kinds | fixed | "the 8 largest of 11 kinds" (the square variant has no kinds line) |
| P | type and contrast | fixed on tall and short | contrast 7.6 to 13.9:1; square fine print is small at phone width (P11) |
| P | member table time | fixed | "member table 21:59 UTC" on all three; file time confirmed |
| P | travel basis | fixed | filings 37, event pages 5 |
| P | Horizon has other funders | fixed | "(it has other funders too)" |
| P | employees basis | fixed on tall | "the pack's gated count" (tall only) |
| P | party splits omit independents | fixed | tall (only tall has splits) |

## Counts
39 elements checked: 24 confirmed, 2 BLOCKING, 13 POLISH. 0 could not be checked.

All three variants print the same numbers wherever a number appears in more than one.

## Blocking
**B1 (tall only). "Largest member-facing grant: $6.0M, CAIS Action Fund, from Jaan Tallinn" is wrong.** $6,034,000 is the sum of eight grants to the CAIS Action Fund, 2023–2025. The largest single member-facing grant is $1,621,000 (GR213, Tallinn to the CAIS Action Fund, 2024). Proposed words: "Largest member-facing grantee: CAIS Action Fund, $6.0M in 8 grants from Jaan Tallinn, 2023–2025."

**B2 (all three). The headline "73 appearances before Congress by 40 of its witnesses" overclaims.**
- The 73 appearances by 40 people are right, and the pack's dating rule holds for every one.
- By capacity:
  - 63 are by witnesses the record lists for T4 groups the network funds: CSET 19, CNAS 17, FAI 12, RAND 7, ARI 2, and one each for Carnegie, IFP, Apollo, METR, AI Futures and SeedAI.
  - 5 are Anthropic's own, by three people.
  - 5 are Eric Schmidt's and Yll Bajraktari's for SCSP or Schmidt Futures (T1/T2).
- The pack's rule (PLAN §1.1a, amendment 2026-09-26 from X18) counts a witness when the congressional record lists the person in a network organisation's capacity. That is a tie through funding of the organisation. It does not make these people the network's own witnesses.
- "Anthropic's network ... its witnesses" reads as Anthropic-linked people. For example, FAI's Hammond, Lips and Ball would be "Anthropic's network's witnesses".
- Proposed words: "73 appearances before Congress by 40 witnesses from groups it funds (5 by Anthropic's own)".

## Polish
- **P1. "a fellowship it funds"** is true, but it reads as sole funding. The network gave Horizon $11.94M in 2022–23. The record also shows other funders, mostly donor-advised funds whose donors are not attributed. Write "a fellowship it helps fund".
- **P2. "Horizon Institute $11.9M: fellowships".** Both grants are filed as general support ($11.84M from Good Ventures) and project support ($100K from the OP Action Fund). Write "$11.9M, general support (it runs the fellowships; it has other funders too)".
- **P3. "269 grantees" and "251 others".** 269 is figure 21's count over all years ($931.77M, including 22 rows from 2009–2014). Within the card's stated 2015–2026 there are 268 grantees and 250 others. The others region is to scale ($202.5M, 84 px) but unfilled, so it reads as empty. Fill it dimly and print "$202M".
- **P4. "20 member-facing groups"** counts 20 payee keys. They are 17 organisations: CAIS appears under three spellings and Encode under two. The swatch width (8.81 px = $21.13M) is right. Write "to 17 groups".
- **P5.** Amber marks both Horizon and the member-facing swatch, but Horizon is not among the 70 member-facing grants. Both are labelled, so colour is not the only carrier of meaning, but the shared colour suggests membership. Use another fill, or add "(Horizon not among them)".
- **P6. Indirect on the short and square variants.** "A hop the network did not direct" states a negative the record cannot show. Write "a second hop with its own payer: a lobbyist's own gift, or spending by a super PAC that took network money". As printed, with "other payers, their own money" and "lobbyists' own gifts", a reader is unlikely to take lobbyists' gifts as the network's. So this is POLISH, not blocking.
- **P7. Hastings.** His directorship rests on a saved primary page: anthropic.com/company, saved 2026-09-16, lists him on the board. The start date is the appointment post dated 2025-05-28 in the saved newsroom listings (research/primary/C70c-.../issuer-anthropic-news.html). $373,500 of his $1,020,500 predates that date. The tall note "$552K predates 2021" does not cover this, and the short and square variants give no amount. Write "incl. $1.0M from Reed Hastings, an Anthropic director since May 2025 ($374K of it given before)". (The first read said $398K. I get $373,500 for gifts dated before 2025-05-28.)
- **P8.** The short variant uses "*" for both the funders list and "indirect". Use a dagger or the word.
- **P9.** The short and square variants drop "the network's share is not stated" from the 184 row. LCV, MoveOn and HMP are mainstream committees, so restore it.
- **P10.** The short and square variants drop "members serving Nov. 26, 2026".
- **P11.** The masthead in the tall and short variants runs together: "ANTHROPIC'S NETWORK & CONGRESS FUNDERS, GROUPS, CONGRESS". The square variant is fine. Also, the square's fine print (8.6–9.6 css px on a 720 px canvas) comes out at about 5 pt at phone width. Tall and short are about 8–9 pt and read without zoom.

## Other answers to the brief
- **Chamber marks.** The SVG has 533 circles: Senate 88 filled, 10 rings, 2 dots; House 253, 106, 74. That totals 341 / 116 / 76, the same in all three variants and equal to the join. The marks are sorted by status, then by number of kinds. There are no labels, ids or titles, so no member can be identified.
- **Funders' ties.** The definition paraphrases PLAN §1.1a T1-a and T1-b, T2 and T4 accurately. No drawing implies control or coordination, or that the grants paid for the gifts.
- **Variants.** The square drops the kinds bars, the largest-grant line (good, given B1), the $552K note, the share-not-stated limit and the serving date. The short drops the same limits. Only "network's share not stated" (P9) is a limit a reader needs.
- **457 versus 460.** The join's own any_connection column reads 460, because three members (Allen, Murphy, Subramanyam) hold only context rows. 457 is the evidence count and is the pack's number.

## Not checked
- I did not re-read saved originals (990s, SFF pages, witness lists) row by row. I relied on the evidence roles in case.json.
- I did not re-run verification_conformance.py. 41,415 and 87,410 are from story/data.json.
- Distinct witnesses were counted by surname, with collisions checked by eye.
- The Horizon outside funders are context rows. I did not attribute them.
- I did not check card 1. I did not render the HTML; I read the PNGs and the HTML's SVG source.

ready to post: no (2 blocking)

audit: complete
