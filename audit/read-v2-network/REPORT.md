# Independent read: card 2 v2, "Anthropic's network and Congress" (full and short)

Read 2026-11-30 (UTC) by an auditor who did not build the card. Read only, apart from this folder. Every number was re-derived from the pack's own tables (grants.csv with grant_causes.csv and case.json roles; members_network.csv; hard_money.csv; travel.csv with testimony_from_statements.csv; revolving_door.csv; super_pac_c4.csv; X13 roster_assessment.csv; PG16 effect.json). None was taken from the builder's tables. Scripts are in the session scratchpad (aud/*.py).

## Counts
37 elements: 20 confirmed, 14 wording, 2 wrong, 1 not supported, 0 cannot check. 10 BLOCKING, 7 POLISH among the non-confirmed (three confirmed rows also carry a POLISH note).

Pack state: `verification_conformance.py` run today gives evidence rows 41,415; G1 PASS 41,415/41,415; G2, G3, G4 and G5 PASS; G6 10/10. Every count on the card rests on counted (evidence) rows that have a document check. The join was rebuilt at 21:56Z, after the card's input hash, and every member count is unchanged. Outside spending (G76 part three) is still under correction.

## Blocking (most serious first, with proposed wording)
1. **"73 witnesses" is wrong.** The rows hold 73 appearances by 40 distinct witnesses, 2018-2026 (CSET 19, CNAS 17, FAI 12, RAND 7, Anthropic 5 ...). Write "73 appearances by network witnesses before Congress".
2. **"26 people sent to work on the Hill".** All 26 are Horizon fellows (revolving_door.csv, network->hill). The pack says "each fellow and office choose each other" and that the programmes have other funders. Write "26 fellows placed in Hill offices by a network-funded fellowship". (26 vs 25: both are right. 26 is figure 05, including one fellow placed at GAO; 25 is figure 24's roster-only count. 26 is the right number here.)
3. **"for AI work".** The $931M class is AI, technology, biosecurity and catastrophic risk, and at least $64M of it (keyword floor) is biosecurity or pandemic work. The card's own box says "AI, biosecurity and related". Write "for AI, biosecurity and related work".
4. **The flow drawing implies the grants pay for what reaches Congress.** Funders -> grantees -> "What reaches Congress" puts lobbyists' own gifts, network people's own gifts, bills and travel under a grant arrow, and none of them is paid from those grants. Add "The boxes below are separate streams, each with its own payer; none is shown to be paid from the grants above", or drop the second arrow.
5. **Subtitle "Anthropic's own gifts ... are not drawn".** The 241 (people) and 193 (PACs) bars, and the 457/341 bar, include Anthropic employees' $6.03M and AnthroPAC's $225,750 to 90 members. For 43 members the only direct money tie is that Anthropic money. Write "The $ boxes leave out Anthropic's employees, its PAC and its lobbying spend; the member counts below include them."
6. **"$3.2M from network people other than Anthropic's".** The arithmetic is right: $9,254,704 less $6,029,682 = $3,225,022. But it includes $1,020,500 from Reed Hastings, an Anthropic director (T3). Write "other than Anthropic employees (incl. $1.0M from Anthropic director Reed Hastings)".
7. **"Hill programmes, advocacy: 24 grants".** 24 is grantee-funder pairs. The rows are 70 grants, $21.1M, to 20 groups. Write "70 grants ($21.1M) to 20 groups; largest $6.0M, CAIS Action Fund".
8. **Lobbyists' gifts show only measure A.** PLAN §1.3 (Kevin: "give both alternatives") requires both measures wherever type 4b is drawn. Measure B is $1.3M to 304. The definition's example ("a lobbyist who also works for a network client") describes B while the number is A. Write "to 356 members (firm rule); $1.3M to 304 counting only lobbyists named for the client; indirect".
9. **"McCaleb" named as a funder in the network.** He is not on the roster: no entities.csv row, not in PLAN or README. He is a minor SFF round co-funder ($586K, 2020-21). Drop the name ("... Schmidt funds and SFF round co-funders").
10. **Short definition, "its investors".** Amazon and Google, the largest investors, are context, not network (T1 covers people and their vehicles). Write "Anthropic, people who invested in it at scale and the main AI-safety funders (with their foundations)". The full card's "people and funds that invest in it" is POLISH: say "people ... and their foundations".

## Polish
- $931M includes $63.7M of SFF recommendations with no payment record ($867M without them). Owner question K18 Q1 is still open. The footnote says "recommended" but gives no amount: add it.
- "Hill offices": the hosts include committees, the National Security Commission on Emerging Biotechnology and GAO, and all 26 came from one group (Horizon).
- 42 travel or events: 5 of the 42 rest on issuer or member pages, not travel filings.
- 184 outside spending: the committees reaching the most members are MoveOn, LCV Victory Fund and House Majority PAC, mainstream super PACs that took network money. "Network-funded groups" suggests AI-safety groups. G76 part three can still move the count.
- $3.2M "2012-2026" includes gifts made before the giver's tie: $552K before 2021, and Hastings $398K before he joined the board.
- Horizon $11.9M: the pack says Horizon has funders outside the network.
- The short variant shows 8 of 11 kinds without saying so.
- Across the two cards: card 2 uses the pack's $6.03M (89 givers) for Anthropic employees, while card 1 prints $7.1M (124 people).
- Phone width: no collisions or clipping. Body and footnote text are about 7-8 pt at 390 pt width, and the grey footnote is low in contrast.

## Confirmed (sources and status)
- $931M: $930,987,108 across 910 counted grant rows, 2015-2026 (seven largest funders $930,768,108). Coefficient Giving holds 72%. The documents tie the funders to Anthropic as follows: Moskovitz a Series A participant and board observer, Tallinn led Series A, Schmidt a Series A participant; Coefficient Giving is T2 on Good Ventures money; FLI is T4.
- 269 grantees. CSET $107.75M, Epoch $93.3M, RAND $84.5M (network line only). Horizon $11.94M (2 rows). CAIS Action Fund $6.03M (8 Tallinn rows, 2023-25).
- ARI PAC: $349,000 to 134 members (2025-03-27 to 2026-09-30).
- $1.8M to 356 (measure A).
- 457/341/116/76. All eleven bars and their D/R splits. The kinds distribution 76/127/106/97/75/32/20.
- 38, 42, 37, 86; 41,415 and 87,410. The "no grant reaches an office" sentence, the Action Fund footnote and the fairness lines.

Retold in three sentences by a stranger: "Funders tied to Anthropic gave about $931 million in grants for AI and related work, mostly to research groups like CSET, Epoch and RAND. Through those groups, people and money reach Congress: fellows placed in offices, witness appearances, PAC and personal gifts, lobbyists' gifts and outside spending. Almost every member, 457 of 533, has at least one documented tie, though for 116 the only ties are indirect." What they would wrongly conclude from the card as it stands: that the network sent 26 staffers and put 73 different people in the witness chair; that the grants paid for the gifts and lobbying shown beneath them; that the member counts leave out Anthropic's own money; that the $931M is all AI; and that Amazon and Google are part of "the network". The top definitions work for "tie" and "indirect". "Network" needs the fixes in items 9 and 10.

## Not checked
- I did not re-read saved originals (990s, SFF pages, witness lists) row by row. I relied on the pack's evidence roles and today's G1 PASS.
- Distinct witnesses were counted by surname and checked by eye (no two different people shared a surname). Biosecurity's share of the $931M is a keyword floor, not a classification.
- I did not open card 1, except for the cross-card basis.
- I did not render the HTML builds. I read the delivered PNGs only.

ready to post: no (10 blocking)

audit: complete
