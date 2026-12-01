# ROUNDS

## Round 1 (2026-11-30, congress session d18de85a fork)
- Set out: one card of all Anthropic money in Congress; mid-round the owner widened it to two cards (card 1 Anthropic's own money, card 2 the wider network), Nvidia out.
- Changed: new folder special/one-card-congress (tools/build_tables.py, build_tables2.py, sources.py, build_cards.py, checks.py, measure.py, card_style.css copied from huang-hearings/all); tables/; pages/ (5 saved, 4 LDA JSON read in place); build/card-1, card-2 (full, 4314 and 4668 px) and -short (3294, 3201 px); 8 iterations in build/iterations/ with NOTES.tsv. Delivered to Downloads/anthropic-congress-one-card-v1/.
- Final PNG sha256: card-1 99ed4b9b..., card-1-short ab6f8e0e..., card-2 8c3fa43b..., card-2-short d06fc468...
- Failed and fixed: first build 2085 css tall (design: too many elements); SVGs wider than their box (defect); lake 2023 query matched "National Philanthropic Trust" via '%anthropic%' (defect, fixed: client starts with Anthropic or "on behalf of Anthropic"); "none of it Anthropic's" on card 2 was false (AnthroPAC and employees are in the bars; removed); funder rule paraphrase loose (restated from PLAN 1.1a clarification); story/data.json was rebuilt by the pack mid-round (only its build time changed; tables rebuilt; C10 guards it).
- Tried and dropped: per-member outside-spending dollars (under correction, G76); Public First committees' ads naming members in dollars (network/members_summary.tsv predates the G76 corrections).
- Checks: PASS 10 FAIL 0, controls caught 10 of 10, three runs on the final bytes.
- Next round must check first: the independent read (audit/SUBAGENT_PROMPT.txt) has not run; G76's close (then card 2 may print outside-spending dollars with the table date); the owner's choice between full and short variants; whether the Texas state PAC belongs under "Anthropic's PACs".

## Round 2 (v2), 2026-11-30
- Set out: coordinator items 1-14, then the owner's v1 words (A-G): grand total in the headline with past-year and past-three-month shares; cards stand alone; "five people" panel removed; timeline of all money by kind; side panels.
- Changed: tools/build_tables.py (v2 and v2b blocks: grand_total_parts.tsv, monthly_parts.tsv, monthly_all.tsv, people per route, windows), tools/build_tables2.py (c2_mech, c2_grantees, c2_memberfacing), tools/sources.py (TEC tx-filers.csv), tools/build_cards.py (rewritten; header in the scratchpad), tools/checks.py (C1 sums, C3 grand total = parts = figure = timeline, C6 TEC quote, C7 cross references, C8 parts printed, C11 one rounding, C12 windows a second way, C13 people per route a second way). Backups: tools-v1/, tables-v1/, build-v1/, story-v1.tsv.
- Grand total $76,311,233.99 = people 18,224,090.97 + company state 6,890,400 + PFA announced 40,000,000 + lobbying 9,770,000 + AnthroPAC 320,750 + Texas PAC 465,000 + lobbyists 640,993.02. End date 2026-11-02 (latest dated dollar); year 2025-11-03..2026-11-02 = 93.8%; three months 2026-08-03..2026-11-02 = 19.2%. Lobbying spread evenly by day over its quarter.
- Failed: a heredoc lost to the rm guard (round 1 body); "$200" eaten by an unquoted heredoc (caught by eye, fixed; add a check for "of 00"); mechanism text overflow (assert added).
- Checks: PASS 13 FAIL 0, controls 13 of 13, three runs on the final bytes. Sizes: 4785, 3258, 3618, 3285 px tall.
- Next round checks first: the coordinator's answers on open questions (Texas PAC funder, 26 vs 25 Horizon, card 2 big number/timeline), and the $40M is an announcement, not a filing.

## Round 3 (v3), 2026-11-30
- Set out: two independent reads (audit/read-v2-network, audit/read-v2-money: 10 + 6 blocking findings) and the owner's v2 words: no three-month share; a square of each card; the network card redesigned as one composed picture.
- Changed: tools/build_tables.py (dup detector only, no dedup of its own; 2023 lobbying prime firm only; shares without the $40M; refunds, party names, $94K employer lines), tools/build_tables2_v3.py (new: witnesses, fellows' hosts, recommendations without payment, member-facing grants, Hastings, travel basis, outside committees, per-member tie status), tools/sources.py (two dated anthropic.com pages), tools/build_cards.py (header in scratchpad build_cards_head.py + body onecard_body_v4.py; half-up rounding; square_page; network card redesign), tools/checks.py (N1-N15, M1-M12, squares in C1/C2/C9), tools/number_sources.py (new). Inputs: the shared federal table was rebuilt upstream twice during the round (22:11Z, 22:15Z); tables rebuilt after.
- Result: money $76,049,402.99, 94% in the year to Nov. 2, 2026 (87% without the $40M); network headline unchanged in numbers, words corrected. Six files in ~/Downloads/anthropic-congress-one-card-v3/. Checks PASS 40 FAIL 0, controls 40/40, three runs.
- Failed and why: an rm in a compound command was blocked by the guard, losing the edit in the same call (defect: my command; rule: never rm); square flex column shrank the SVG (defect, fixed with flex-shrink:0); network redesign first renders 1950 css tall (fixed over nine iterations).
- Next round checks first: G341 suspected pairs (not on the card), state duplicates G52, K18 (recommendations), the July 30 sentence in the old saved copy of the second announcement.

## Round 4 (v4), 2026-11-30
- Set out: second independent reads (read-v3-money: 1 blocking + polish; read-v3-network: 2 blocking + polish); coordinator additions (PFA's own giving, state-pair rulings, conduit-copy fix).
- Changed: build_tables.py (class "other" refund netted; PFA giving from network/receipts.tsv), build_tables2_v3.py (Hastings pre-seat; figure-21 grantee period counts; member-facing organisations; witnesses by capacity), builder body onecard_body_v5.py, checks.py (V1-V11, W1-W11; 62 checks).
- Inputs moved under the round three times (donor_state 22:43Z with the rulings; donor_other_federal 22:52Z, 22:55Z, 22:57Z during the conduit fix). The money card's people figures are PROVISIONAL: donor_full --check exit 1 at 22:58Z (one $5 2019 all-time line left).
- Checks PASS 62 FAIL 0, controls 62/62, three runs on the delivered bytes.
- Next round: rebuild when donor_full --check exits 0 and the note has its round-3 section; then rerun checks three times and redeliver the money card.

## Round 5 (v5), 2026-11-30
- Set out: the four not-confirmed rows of audit/confirm-v4 (76/80 confirmed); people's figures final (donor_full --check exit 0).
- Changed: build_tables.py (AnthroPAC refunds reported by recipients netted: Ak + 2 refund rows, asserted -$5,000); scratchpad build_cards_head_v5.py (formats word_cap, utc) and onecard_body_v6.py (PFA subject = recipients; tall refund note dropped; one NETDEF for all three; record line with pack-table time); checks.py (V3 reworded = X1, M8 now forbids the refund note, X2-X4 new; 65 checks). Backups tools-v4/, tables-v4/, story-v4.tsv, build/iterations/v4-final/.
- Moved: grand total $75,648,990.99 -> $75,643,990.99; AnthroPAC $321K -> $316K; PACs in its name $786K -> $781K; Congress group $6.4M -> $6.3M; House AnthroPAC 133,250 -> 128,250 (members reached by AnthroPAC 90 -> 89, not printed). Network: record 41,415/87,410 -> 41,381/87,444; member table time 21:59 -> 23:05 UTC; no other network number moved.
- Failed and why: definition first too long (short +1 line, square overflow 4 css; design), trimmed in all three alike; story/data.json rebuilt by the pack twice during the round (23:16Z, 23:26Z), C10/X3 caught it, one-pass chain scratchpad v5_chain.sh.
- Checks PASS 65 FAIL 0, controls 65/65, three runs plus one before delivery. Delivered ~/Downloads/anthropic-congress-one-card-v5/.
- Next round checks first: story/data.json built_utc against the printed time (the pack rebuilds it often).

## Round 6 (the public repository, 2026-12-01)
- Set out: a standalone repository for the two tall v5 figures, reproducible from vendored inputs with one command (coordinator, relaying the owner: "we need to get a standalone repo out for these two figures ... fully reproducible with data and instructions").
- Changed: the v5 builders with paths in tools/paths.py; tools/pack.py (pack rows from extracts instead of the pack's figure script); lake queries and Senate LDA responses saved; tools/donor_full_rules.py (verbatim copy); fonts vendored (OFL); build.py (--check: byte and pixel comparison, checks, documents current); scripts/vendor_inputs.py, build_docs.py, build_readme.py.
- Result: the six PNGs byte-identical to v5; the tables equal v5's except two "how" texts (the member-table time's source, and the name-pairs count now counted from its file); checks PASS 65 FAIL 0 with every control caught; clean clone in a sandbox (projects hidden, no network) passes; one input byte changed fails it.
- Inputs moved after v5: story/data.json was overwritten at 03:01Z with no copy kept; the repository holds the later file with its four differing values set back to what v5 read (manifest status "reconstructed"). Four figure pages, the member join, the pack README and the gated tables also changed after v5; their later bytes give v5's tables.
- Found, not fixed (cards must reproduce v5): "10 states searchable in full" counts rows of donor_state_coverage.tsv; Arkansas has two rows; nine distinct states. Next version: count distinct states, and look for other row-for-state counts.
- Next round checks first: the states count; any later change to an input means a new manifest row and a full build --check.
