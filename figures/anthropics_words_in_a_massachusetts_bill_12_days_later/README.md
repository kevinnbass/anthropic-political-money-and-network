# Anthropic’s words. A Massachusetts bill. 12 days apart.

![Four pairs of printed passages side by side, on the left Anthropic’s framework of June 10, 2026, on the right the Massachusetts bill H.5527 of June 22, 2026, with the matching words marked. Below, passages that were new in Anthropic’s paper, by bill: none in the older Massachusetts bill, 16 in H.5527, 7 in the Senate’s version, 15 in a Missouri bill. Then six days from June 10 to July 30.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

On June 10, 2026 Anthropic published [its framework for AI laws](https://www-cdn.anthropic.com/files/4zrzovbb/website/0a58d567024a8b448ff15158ebc3625328dfcc1f.pdf), 19 pages. Pages 7 and 8 are about outside testers of AI. On June 22 a committee of the Massachusetts legislature reported [H.5527](https://malegislature.gov/Bills/194/H5527.pdf), a bill on economic development with a new chapter on AI in section 106. Its section 4 is about outside testers, too, and nine steps of Anthropic’s pages stand in it, many in the same words. The clearest are the four steps for growing the testers: the same four, in the same order.

## The four steps

| Anthropic, June 2026, page 8 | H.5527, lines 1460 to 1467 |
| --- | --- |
| "developing and publishing standards for evaluators;" | "(A) Developing and publishing standards for the qualification of qualified independent evaluators;" |
| "exploring a licensing system to qualify evaluators;" | "(B) Exploring a licensing system to qualify evaluators;" |
| "providing government funding or arranging pooled funding so that evaluators can do their work while remaining financially independent of any given developer; and" | "(C) Subject to government appropriation, providing government funding or arranging pooled funding so that qualified independent evaluators can conduct their evaluations while remaining financially independent of any given developer; and" |
| "providing resources and funding for nascent organizations seeking to become evaluators." | "(D) Providing resources and funding for nascent organizations seeking to become evaluators." |

## All nine steps

| | About | Anthropic | H.5527 | line |
| --- | --- | --- | --- | --- |
| 1 | hire an outside tester | "regularly engage at least one qualified independent evaluator to examine the relevant covered models" | "shall engage at least one qualified independent evaluator to conduct an independent evaluation of the developer’s frontier models" | 1410 |
| 2 | what the tester gets to see | "access to an unredacted version of the developer’s most recent risk report and system cards, access to the developer’s most capable models" | "all unredacted versions of materials published pursuant to this chapter and the frontier developer’s most capable frontier models" | 1429 |
| 3 | what the tester may ask | "the opportunity to ask and receive reasonable responses to relevant questions about models, likelihood of catastrophic risks, and safeguards." | "the opportunity to ask and receive reasonable responses to relevant questions about the frontier developer’s frontier models, likelihood of catastrophic risks, and related safeguards." | 1431 |
| 4 | what the tester writes about | "the appropriateness and materiality of any redactions made to the public version; and whether the evaluator disagrees with any of the report’s key claims, especially its overall assessment of the level of risk for each Enumerated Risk category." | "the appropriateness and materiality of any redactions made to the publicly available version of the risk report; and (iv) whether the qualified independent evaluator disagrees with any of the report’s claims, including the overall assessment of the level of risk for each catastrophic risk." | 1424 |
| 5 | the tester certifies its independence | "Require evaluators to certify their independence from AI developers as a condition of qualification or licensure." | "As a condition of qualification or licensure, the independent evaluator shall certify in writing" | 1448 |
| 6 | what has to be told | "This may include providing information regarding funding and remuneration" | "The certification may include the evaluator’s sources of funding and remuneration for the engagement" | 1450 |
| 7 | no job at the company right after | "post-employment cooling-off periods" | "within one year following the publication of the evaluation report." | 1456 |
| 8 | grow the testers, four steps in one order | "developing and publishing standards for evaluators; exploring a licensing system to qualify evaluators; providing government funding or arranging pooled funding so that evaluators can do their work while remaining financially independent of any given developer; and providing resources and funding for nascent organizations seeking to become evaluators." | "Developing and publishing standards for the qualification of qualified independent evaluators; (B) Exploring a licensing system to qualify evaluators; (C) Subject to government appropriation, providing government funding or arranging pooled funding so that qualified independent evaluators can conduct their evaluations while remaining financially independent of any given developer; and (D) Providing resources and funding for nascent organizations seeking to become evaluators." | 1460-1467 |
| 9 | grade the testers | "rate evaluators based on predefined criteria such as rigor of public reasoning." | "a rating system for qualified independent evaluators based on predefined criteria, including the rigor and quality of the evaluator’s published reasoning and analysis" | 1468 |

[The whole table](tables/nine_steps_side_by_side.tsv) has the page and the line.

## The count

A program took every run of six words or more that Anthropic’s framework shares with a bill, and left out each run that also stands in one of [ten older texts](tables/the_ten_older_texts.tsv): the AI laws or bills of California, Illinois, Nebraska, Utah, Louisiana and Tennessee, the older Massachusetts bill, and Anthropic’s own paper of July 2025.

Without that rule Anthropic’s framework and H.5527 share 23 runs. Seven of them are older: they are definitions and one line on redactions, all seven stand in California’s law SB 53 of September 2025 and in the older Massachusetts bill S.2630. So the 0 of S.2630 below means none of the new ones, and it does share those seven. The other 16 stand in none of the ten older texts. We then looked for the 16 in 13,378 bills and papers and found nothing older.

| Bill | Day | Passages | Longest |
| --- | --- | ---: | ---: |
| [Massachusetts, S.2630, the older AI bill, on Sen. Barry Finegold’s petition](https://malegislature.gov/Bills/194/S2630) | 2025-10-16 | 0 | 0 words |
| [Massachusetts, H.5527, section 106](https://malegislature.gov/Bills/194/H5527.pdf) | 2026-06-22 | 16 | 12 words |
| [Massachusetts, S.3228, the Senate’s version](https://malegislature.gov/Bills/194/S3228.pdf) | 2026-07-24 | 7 | 10 words |
| [Missouri, HB 539](https://documents.house.mo.gov/billtracking/bills271/hlrbillspdf/0737H.01I.pdf) | 2026-12-14 | 15 | 38 words |

**Then the 16 were looked up in a store of 13,378 texts,** 13,262 texts of bills from all states and Congress, most of them on AI and some only on chip exports, and 116 papers of companies, groups and officials. Each of the 16 stands in Anthropic’s framework, in H.5527, and otherwise only in bills that came later: the Senate’s, two in Missouri, one in California. [Passage by passage, with the days](tables/the_16_passages_in_13378_bills_and_papers.tsv).

[Every passage](tables/every_shared_passage.tsv). Five of the 16 in H.5527 stand in other parts of the chapter, the rest in section 4. Some are ordinary language, like "in system cards and risk reports". The Senate’s version has the four steps in other words and a fifth one.

## The days

- **October 16, 2025:** [S.2630](https://malegislature.gov/Bills/194/S2630), the older bill on AI, reported by a Senate committee on Sen. Barry Finegold’s petition. It asks companies to say how far third parties assess their risks. It requires no outside tester.
- **June 10, 2026:** Anthropic’s framework, "June 2026", comes out with [an essay by Dario Amodei](https://darioamodei.com/post/policy-on-the-ai-exponential). It says: "We encourage policymakers to tailor them to their jurisdiction’s capacity and authority."
- **June 22:** the committee of Finegold and Rep. Carole Fiola reports H.5527, [18 votes to 0](https://malegislature.gov/Bills/194/H5527/Committee), two reserved. On July 2 a second committee recommends the same text, 18 to 0, two reserved.
- **June 26:** Anthropic endorses the bill and thanks both ([Boston Globe](https://www.bostonglobe.com/2026/06/26/business/anthropic-massachusetts-ai-regulations-bill/)). The Globe also says that Anthropic hired a lobbying firm in Boston earlier in the year. It doesn’t say that words of Anthropic’s stand in the bill.
- **July 8:** the House passes [its bill](https://malegislature.gov/Bills/194/H5576.pdf) without the AI rules. **July 16:** the Senate’s Committee on Ways and Means puts AI rules back, without outside testers. **July 23:** the Senate adopts amendment 471 with the testers, reworded, and a day later it passes [S.3228](https://malegislature.gov/Bills/194/S3228.pdf). **July 30:** six negotiators. The legislature ends on January 5, 2027.
- **December 14:** [Missouri’s HB 539](https://documents.house.mo.gov/billtracking/bills271/hlrbillspdf/0737H.01I.pdf), page 13, has the four steps, too. Another Missouri bill, SB 543, had them on December 2 in fewer of the same words. California’s AB 1 of December 7 has two of the 16 passages, on what a tester writes about.

What people who work at Anthropic gave to politicians in Massachusetts is on [another page](../it_looks_like_one_list_anthropics_people_gave_massachusetts_democrats_211000_dollars/). The gifts to the lawmakers who handled this bill came later, from August on, and no paper ties them to these words.

## What speaks against a big reading

1. **Nothing here says who put the words into the bill.** Staff of a committee can take them from a public paper, and that is ordinary.
2. **A third text is possible** that both took them from. None of the 13,378 texts is one. Anthropic’s own Responsible Scaling Policy, version 3.1 of April 2, 2026, already had the tester’s list in other words: is the information adequate, how rigorous is the analysis, does the reviewer disagree with a key claim, what was redacted.
3. **Much of the chapter comes from elsewhere:** from S.2630 and from Illinois’s law.
4. **The rules would bind Anthropic itself,** and cost it money. The bill asks for more than the framework: an outside test at least every 180 days. In places it asks for less: it lets the company pay its tester if no other money has been set up, and it has no power to block a model.
5. **It isn’t law.**

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved papers, `--papers FOLDER` counts all passages again and finds every quotation (PDF files need `pdftotext`). [Addresses, dates and file hashes](sources.tsv). The prints on the card are whole lines of the two PDF files; the red marks are ours.
