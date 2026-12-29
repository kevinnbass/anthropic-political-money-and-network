# What this page does not show

## How far the zero reaches

The [report inventory](tables/reports.tsv) covers six FEC committees. A zero means no matching individual receipts or qualifying shares in the available reports. The daily archives begin in 2025. Later amendments supply the earlier campaign periods. The PAC and the joint funds of 2023 and 2024 were read in [21 older reports](tables/older_reports_2023_2024.tsv), straight from the FEC, with the same employer rule. A joint fund that never sent Ricketts a share would not be in this set.

| Committee | FEC ID | First day covered | Last day covered |
| --- | --- | --- | --- |
| Pete Ricketts for Senate | C00832436 | Jan. 1, 2023 | Nov. 23, 2026 |
| American Excellence PAC | C00832501 | Jan. 1, 2023 | Nov. 23, 2026 |
| Pete Ricketts Victory Fund | C00832949 | Jan. 1, 2023 | Nov. 23, 2026 |
| Ricketts-Schmitt Victory Fund | C00881003 | June 12, 2024 | Nov. 23, 2026 |
| Ricketts Victory | C00961375 | July 1, 2026 | Nov. 13, 2026 |
| Ricketts Hinson Victory | C00962159 | Sept. 23, 2026 | Nov. 20, 2026 |

The [recount](build/recount.py) takes the highest file number for each committee and coverage start in the index. Gift dates govern the comparison, including April 13 in the later period. Numbers in the line column count from the first line of the electronic filing. A receipt date alone cannot identify the payment method. A later amendment could change a total.

## Employer and identity

The search uses individual Schedule A entries. It ignores case, outer quotation marks and spaces at the ends. The employer field must begin with Anthropic, Google or DeepMind or Alphabet, Microsoft, Amazon or AWS, Nvidia, or Apple. Meta matches Meta alone, a prefix of “Meta Pl” or a prefix of “Facebook.” A prefix may include an unrelated firm. A blank employer or a different spelling can miss a gift. The comparison makes no inference from occupations, relatives or clients. No payroll verification is available. Nineteen entries that print "OPEN AI" are left out, because other reports name other employers for the same givers ([table](tables/openai_entries_left_out.tsv)). Corrected reports of this campaign changed the employer on hundreds of entries, so an employer in them can be wrong. The Anthropic entries read the same in every version we have.

The [codes](tables/all_companies_by_day.tsv) group a family name with the initial word of a given name within an employer group. Spelling changes can split a person. Shared spellings can merge people. Microsoft and Meta use independent codes. In the [separate PAC table](tables/through_the_ai_policy_networks_pac.tsv), P2 and P6 match under that rule. The six entries cover five distinct March matches and one April gift. One employer field repeating a personal name appears as “self-employed.” Individual earmarks identify the reported source and route. The reports cannot establish the ultimate origin of funds.

## What a joint fund receives

A direct gift in the [intake table](tables/gifts_of_people_at_anthropic.tsv) is an individual receipt outside the memo lines. At a joint fund bearing the senator’s name the count takes the full receipt. At a wider fund it takes only the campaign and PAC shares identified on Schedule A, line 12. A share matching a person and date already counted in a named victory fund stays out of the headline. Same-day gifts through unrelated funds could complicate that match.

The [receiving table](tables/what_reached_the_campaign_and_the_pac.tsv) includes $67,000 from the first victory fund, the $34,000 of One Team shares and the $500 direct gift. The $133,000 difference between $234,500 and $101,500 has no matching line here in either receiving account. Joint fund expenses and transfers cannot identify the use of an individual gift. The separate March gifts fall outside both numbers. No underlying receipt list for the $237,500 comparison appears in these sources.

## The wider comparison

The card uses the [178-committee table](tables/where_their_money_went_before_the_bill.tsv) as supplied, including the party field. Committees with a blank party field are not in the list of Republicans. “BRETT PAC” abbreviates Bringing Republican Excellence to Town PAC. The dollar labels use the whole amounts in the table.

The [independent screen](build/broader.py) takes the highest filing number per committee and coverage start among Forms 3, 3X and 3P ending in 2025 or later. It omits ActBlue and WinRed as receiving committees to avoid counting conduit records again. It takes individual Schedule A lines outside the memos, with an employer starting with Anthropic, including negative corrections, at least $500 in absolute value. It uses gift dates from January 1, 2025 through November 23, 2026. It includes receipts on line 17 as well as line 11. The report totals can mix different types of receipts. This is a check of the scale of giving, separate from the Ricketts count.

The [report sums](tables/broader_receipts.tsv) for the same 178 committees add to $2,262,422.52. Discarding cents at each committee reproduces all 178 amounts. Another three entries dated January 29, 2026 appear in reports covering July through September. The extra $1,538.47 consists of $512.82 in [2046541, line 862](https://docquery.fec.gov/dcdev/posted/2046541.fec), $512.83 in [2052440, line 2087](https://docquery.fec.gov/dcdev/posted/2052440.fec) and $512.82 in [2057560, line 1838](https://docquery.fec.gov/dcdev/posted/2057560.fec). The mismatch between transaction dates and coverage periods remains unresolved.

| Gift dates | Committees with positive sums | Net receipts including corrections |
| --- | ---: | ---: |
| January 1, 2025–April 12, 2026 | 181 | $2,263,960.99 |
| April 13–November 23, 2026 | 390 | $15,561,936.90 |

The later period includes one further committee with a negative $500 sum. The comparison is about 6.9 times as much across all recipients. Individual committees can receive less. The periods differ in length and in how close they are to the election.

## Politics and proof

The [April 3 Senate release](https://www.democrats.senate.gov/newsroom/press-releases/leader-schumer-and-senators-kim-ricketts-risch-introduce-match-act-to-level-the-global-playing-field-for-us-tech) came a day after [Ricketts's own](https://www.ricketts.senate.gov/news/press-releases/ricketts-kim-to-introduce-match-act-level-the-global-playing-field-for-u-s-tech/). The [SAFE Chips Act history](https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119s3374.xml) establishes earlier sponsorship. The bill of December is not the text of S. 4281, it is a package in which the House debate counts the MATCH Act. The list behind the Unusual Whales total isn't public as far as we know.

The [June letter](https://theaipn.org/wp-content/uploads/2026/06/AIPN-Coalition-Letter-on-MATCH-.pdf) supports MATCH. It supplies no lobbying registration. The [November essay](https://darioamodei.com/post/we-must-pace-the-frontier-part-2) describes a policy preference. Neither document explains a personal gift. Legal personal giving, campaign timing and agreement on policy can coexist. No source here decides compliance for any transaction, persuasion or the effect of a gift on legislation. The [December actions](https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119s6088.xml) show Senate unanimous consent without a recorded tally, a House vote and presentation to the president. The record ends there.
