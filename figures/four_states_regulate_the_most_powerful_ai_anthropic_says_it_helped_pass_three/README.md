# Four states regulate the strongest AI. Anthropic says it helped pass three.

![Five signed bills in four states. Anthropic names California, New York and Illinois. We found no paper on its part in Connecticut.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

## How to read the figure

1. **Five signatures in four states.** Each bar segment is one [bill](tables/the_bills.tsv). Green marks signatures, stripes a veto and gray all other outcomes. The states with laws come first, then the others. Each group runs from most bills to fewest. Within a state, signed bills come first, followed by any veto, committee bills, introductions, substitutions and bills that failed. The inset dates are governor actions in month/day/year order. [New York’s first test](tables/previous_law.tsv) explains why the two New York signatures count as one state. Rust marks the three states in Anthropic’s account.
2. **The shared test.** Yellow marks the dollar phrase in each [statutory definition](tables/the_four_laws.tsv). The two bars share a zero baseline. [Anthropic’s revenue](tables/revenue.tsv) comes from the Revenue column of the Frontier Ledger company comparison, source S12. The measure for a model concerns computing operations. Revenue by itself cannot show which models qualify.
3. **The company’s words.** The four [image strips](tables/report_lines.tsv) reproduce Q1 from the [quotations](tables/quotations.tsv). The sentence crosses a page break. We moved the end of a long line to the next line and added yellow over the words about working with lawmakers. The dotted underlines are in the report.
4. **The two companies describe support for the same three laws.** The [positions](tables/who_stood_where.tsv) show support (+) or opposition (−) at the time of the statement. The two asterisks mean opposition unless amended. A blank leaves the position open. The companies name the RAISE Act without distinguishing the two versions. The matrix records positions on the bills as a whole, which could change before passage.

<details>
<summary>Full text description of the chart and timeline</summary>

Each of 55 bills on frontier AI in 19 states from 2024 through December 27, 2026 has a labelled mark. Green marks show five signed bills. Black stripes show California’s veto of SB 1047. The other 49 are gray. The count lacks texts for another 232 bills.

Rust names the three states in Anthropic’s account. New York had 11 bills, California 9 and Illinois 8. Connecticut had 1. No paper was found on Anthropic’s role in Connecticut. New Jersey had 4 bills and Missouri 3. Arizona, Massachusetts, Minnesota, Pennsylvania, Rhode Island and Tennessee had 2 each. Colorado, Louisiana, Michigan, Nebraska, North Carolina, Texas and Utah had 1 each.

California vetoed SB 1047 on September 29, 2024. It signed SB 53 exactly a year later, requiring large frontier developers to publish safety plans. New York signed S 6953 on December 19, 2025. Its test used more than $100 million in computing costs. On March 27, 2026, New York signed S 8828 to replace that law with a version using revenue. Connecticut signed SB 5 on May 27, 2026, requiring anonymous reporting for employees. Illinois signed SB 315 on July 6, 2026, with annual outside audits from 2028.

All four laws use more than $500 million in annual gross revenue to define a large frontier developer. Training also has to exceed 10 to the 26th power operations. The Frontier Ledger reports $4.6 billion in revenue for Anthropic in 2025. That comparison alone cannot establish coverage.

The highlighted sentence spans pages 8 and 9 of Anthropic’s 2026 Public Benefit Report. “In 2025 and 2026, we worked with lawmakers to strengthen and pass California’s SB 53, New York’s RAISE Act, and Illinois’s SB 315.” This is Anthropic’s own claim.

OpenAI says it supported the same three. TechNet and CCIA opposed California’s bill unless amended. All four trade groups opposed the Illinois bill. CCIA, NetChoice and Chamber of Progress opposed Connecticut’s bill. A blank shows no position here.

</details>

## What the companies said

"Helped pass" is Anthropic's own account. Its report for 2026 says "In 2025 and 2026, we worked with lawmakers to strengthen and pass California's SB 53, New York's RAISE Act, and Illinois's SB 315." ([pages 8 and 9](https://assets.claude.com/a9ceec76a54d28d27affffcdab6faf7c142cd587.pdf)). The sentence begins at the foot of page 8 and ends on page 9.

On page 8 the report also says "We believe the practices described in this report should be backstopped by law." Its report describes support for binding rules. It gives no measure of its influence on passage.

The fourth law is Connecticut's. We found no paper on Anthropic and that law, neither for nor against. Anthropic's [page on policy](https://www.anthropic.com/policy) names the same three U.S. state laws as the report.

OpenAI says it backed the same three. Its statement includes the words "OpenAI has supported California's SB 53, New York's RAISE Act, Illinois's SB 315" ([September 9, 2026](https://openai.com/index/ai-policy-window/)).

## The number that all four laws share

Each law uses $500 million a year in revenue as the threshold for a “large frontier developer.” Each also specifies how much computing power goes into training a model.

| State | Law | The revenue line in the law's own words | The second line | What the revenue line decides |
| --- | --- | --- | --- | --- |
| California | [SB 53](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260SB53) | “Large frontier developer” means a frontier developer that together with its affiliates collectively had annual gross revenues in excess of five hundred million dollars ($500,000,000) in the preceding calendar year. | greater than 10^26 integer or floating-point operations | Large developers must write and publish a safety framework, and send the state summaries of risk assessments. Reports of new models and of incidents are owed below it, too. |
| New York | [S 8828](https://legislation.nysenate.gov/pdf/bills/2025/S8828) | "Large frontier developer" means a frontier developer that together with its affiliates collectively had annual gross revenues in excess of five hundred million dollars in the preceding calendar year. | greater than 10^26 integer or floating-point operations | Large developers must write and publish a safety framework, send the state summaries of risk assessments, and file a disclosure statement. Reports of new models and of incidents are owed below it, too. |
| Illinois | [SB 315](https://ilga.gov/Documents/Legislation/PublicActs/104/PDF/104-0538.pdf) | "Large frontier developer" means a frontier developer that, together with its affiliates, collectively had annual gross revenues in excess of $500,000,000 in the preceding calendar year. | greater than 10^26 integer or floating-point operations | Large developers must write and publish a safety framework, send the state summaries of risk assessments, file a disclosure statement, and from 2028 have an outside audit each year. Reports of new models and of incidents are owed below it, too. |
| Connecticut | [SB 5](https://www.cga.ct.gov/2026/ACT/PA/PDF/2026PA-00015-R00SB-00005-PA.PDF) | "Large frontier developer" means any frontier developer who together with all persons who either directly or indirectly through one or more intermediaries control, are controlled by or are under common control with such frontier developer had annual gross revenues in excess of five hundred million dollars for the most recently completed calendar year; | greater than ten to the twenty-sixth power integer or floating-point operations | Large developers must keep a way for employees to report dangers without giving a name. The ban on punishing those employees holds below it, too. |

New York's first law, [S 6953-B](https://legislation.nysenate.gov/pdf/bills/2025/S6953B), signed on December 19, 2025, used a threshold of more than $100 million spent on computing. The law signed on March 27, 2026 provides for repeal of that text and puts the revenue line in its place.

New York’s replacement text takes effect on January 1, 2027 (S3, §§ 2, 3 and 5). California’s law took effect January 1, 2026 (S12). Connecticut’s § 2 took effect October 1, 2026, with an anonymous reporting process due by January 1, 2027 (S6, § 2(c)(1)). Connecticut’s definition also covers intended training above the threshold. Illinois’s act takes effect on January 1, 2027 (S5, § 99); its duty to publish a safety plan and the yearly audit begin on January 1, 2028.

The Frontier Ledger reports that Anthropic had [$4.6 billion](https://github.com/kevinnbass/frontier-ledger/blob/ed85d2edca2e6c0870fa26dec70ee72ad8dc550d/docs/analysis/what-ai-safety-laws-make-companies-publish.html) in revenue in 2025. When it endorsed California's bill, it wrote "The bill also appropriately focuses on large companies developing the most powerful AI systems, while providing exemptions for startups and smaller companies that are less likely to develop powerful models and should not bear unnecessary regulatory burdens." ([September 8, 2025](https://www.anthropic.com/news/anthropic-is-endorsing-sb-53)).

## 55 bills in 19 states

**The rule.** A state bill counts if its last text, in the part that would become law, does at least one of three things. It uses the word frontier for AI models or their developers. It sets a line in computing power or in training cost for AI models. Or it tests for mass harm from AI using catastrophic risk or harm, critical risk or harm, or a critical safety incident. Budgets and other acts on very many subjects don't count, nor do resolutions, drafts and amendments to another bill. Separate House and Senate bill numbers count separately.

The oldest bill that counts is California's SB 1047 of February 2024, the newest were on file on December 27, 2026. Five were signed, one was vetoed. New York's two signed bills are one law today.

| State | Bills | Signed |
| --- | ---: | ---: |
| New York | 11 | 2 |
| California | 9 | 1 |
| Illinois | 8 | 1 |
| New Jersey | 4 |  |
| Missouri | 3 |  |
| Arizona | 2 |  |
| Massachusetts | 2 |  |
| Minnesota | 2 |  |
| Pennsylvania | 2 |  |
| Rhode Island | 2 |  |
| Tennessee | 2 |  |
| Colorado | 1 |  |
| Connecticut | 1 | 1 |
| Louisiana | 1 |  |
| Michigan | 1 |  |
| Nebraska | 1 |  |
| North Carolina | 1 |  |
| Texas | 1 |  |
| Utah | 1 |  |

The [Frontier Ledger](https://github.com/kevinnbass/frontier-ledger/blob/ed85d2edca2e6c0870fa26dec70ee72ad8dc550d/docs/analysis/state-ai-laws.html) lists 56 bills in 20 states under the subject "the most capable AI models". 45 of them pass the rule. 10 others pass it, too, and seven of those were introduced in California on December 7, 2026. [What was left out, and why](tables/left_out.tsv).

**No fifth state in this count.** An earlier version of Washington’s bill on AI content labels used a computing threshold. [The law as signed](https://lawfilesext.leg.wa.gov/biennium/2025-26/Pdf/Bills/Session%20Laws/House/1170-S2.SL.pdf) counts monthly users instead.

## Who stood where

| Who | What | Law | Side | Paper |
| --- | --- | --- | --- | --- |
| Anthropic | AI company | SB 53, the RAISE Act and SB 315 | for | [2026 report](https://assets.claude.com/a9ceec76a54d28d27affffcdab6faf7c142cd587.pdf) |
| Anthropic | AI company | SB 53 | for | [2025-09-08](https://www.anthropic.com/news/anthropic-is-endorsing-sb-53) |
| OpenAI | AI company | SB 53, the RAISE Act and SB 315 | for | [2026-09-09](https://openai.com/index/ai-policy-window/) |
| OpenAI and Anthropic | AI companies | SB 315 | for | [2026-07-06](https://capitolnewsillinois.com/news/pritzker-signs-landmark-ai-regulation-bill-that-aims-to-mitigate-risks/) |
| Encode, Secure AI Project and Economic Security California Action | AI safety and policy groups | SB 53 | for, as co-sources | [2025-09-09](https://leginfo.legislature.ca.gov/faces/billAnalysisClient.xhtml?bill_id=202520260SB53) |
| TechNet | trade group | SB 53 | against, unless amended | [2025-09-10](https://leginfo.legislature.ca.gov/faces/billAnalysisClient.xhtml?bill_id=202520260SB53) |
| Computer & Communications Industry Association | trade group | SB 53 | against, unless amended | [2025-09-10](https://leginfo.legislature.ca.gov/faces/billAnalysisClient.xhtml?bill_id=202520260SB53) |
| Computer & Communications Industry Association | trade group | SB 315 | against | [2026-05-22](https://ccianet.org/wp-content/uploads/2026/05/CCIA-Comments-on-Illinois-SB-315.pdf) |
| NetChoice | trade group | SB 315 | against | [2026-05-26](https://netchoice.org/wp-content/uploads/2026/05/NC-Testimony-opposing-Illinois-SB-315-Tyler-Fields.pdf) |
| Computer & Communications Industry Association | trade group | SB 5 | against | [2026-03-04](https://www.cga.ct.gov/2026/gldata/TMY/2026SB-00005-R000304-Sepe,%20Kyle,%20State%20Policy%20Manager-CCIA-Opposes-TMY.PDF) |
| TechNet | trade group | SB 315 | against | [2026-05-26](https://www.ilga.gov/Legislation/BillStatus/ExportWitnessSlips?legdocid=197587&legislationname=SB0315) |
| Chamber of Progress | trade group | SB 315 | against | [2026-05-13](https://www.ilga.gov/Legislation/BillStatus/ExportWitnessSlips?legdocid=210927&legislationname=SB0315) |
| Chamber of Progress | trade group | SB 5 | against | [2026-03-04](https://www.cga.ct.gov/2026/gldata/TMY/2026SB-00005-R000304-January,%20Brianna-Chamber%20of%20Progress-Opposes-TMY.PDF) |
| NetChoice | trade group | SB 5 | against | [2026-03-04](https://www.cga.ct.gov/2026/gldata/TMY/2026SB-00005-R000304-Hedger,%20Patrick,%20Director%20of%20Policy-NetChoice-Opposes-TMY.PDF) |

The date column uses the hearing date for Connecticut. The NetChoice letter itself is dated March 3, 2026, a day before the hearing. CCIA stands for the Computer & Communications Industry Association.

In its May 26 testimony in Illinois, NetChoice said "we write in opposition to Senate Bill 315."

## What the records establish

- **Anthropic wasn't alone.** OpenAI says that it supported the same three laws. Three outside groups, among them Encode and the Secure AI Project, stand in the Legislature's analysis as co-sources of California's bill.
- **Authorship remains unproved.** Lawmakers introduced, changed and passed the bills. No document here establishes which text Anthropic proposed or changed.
- **Anthropic exceeds the revenue test.** It describes its own framework under California’s law (S12). Whether individual models qualify also depends on training. The Ledger found no public figure for its newest models.
- **The duties differ by size.** Anthropic praised exemptions for smaller companies in its California endorsement. Some duties also apply below the revenue threshold.
- **Connecticut's law does less.** Its section on these companies protects employees who report a danger.

## The tables and the sources

- **Data** · [the four laws](tables/the_four_laws.tsv), [the 55 bills](tables/the_bills.tsv), [left out](tables/left_out.tsv), [who stood where](tables/who_stood_where.tsv), [quotations](tables/quotations.tsv).
- **Source register** · [sources.tsv](sources.tsv), with addresses and SHA-256.
- **Scope** · [LIMITS.md](LIMITS.md).

### Evidence for the dates and excerpts

| Detail | Source |
| --- | --- |
| Totals, individual bill numbers, veto and signing dates | [Bill list with a link per bill](tables/the_bills.tsv), [scope](tables/scope.tsv) and [state abbreviations](tables/states.tsv) |
| California revenue and safety framework | S2 § 22757.11(j) and § 22757.12, also S7 and S12 |
| First New York test, then replacement | S4 § 1420(9), S3 § 2 and new § 1420(10) |
| Illinois revenue and audit | S5 § 5 and its audit provision, S12 and CCIA’s May 22 testimony on the bill |
| Connecticut revenue and employee reports | S6 § 2(a)(8)–(9) and § 2(c)(1) |
| Companies and trade groups | Q1, Q4, Q5 and the dated papers in the positions table above |

The [reopened papers](tables/paper_checks.tsv) record the text checked for this page and the hashes of the files used. S numbers refer to the source register. W numbers refer to data rows in the positions table, starting with 1. The two Ledger hashes cover the HTML files in the cited revision. They exclude the surrounding file viewer.

## How to check it

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
```

The check recounts the rows, reconciles the two New York bills, checks the excerpts and compares each pixel of all three images. It ends with `count: PASS`. Run `python3 -IB build/draw_card.py --write` to regenerate them offline. The fonts and the report crops are included.

[The selection program](data/the_rule.py) needs the original SQLite database and its saved bill texts. They are outside this entry. The count here starts at the supplied bill table.

For the optional source checks, put the files under the names in the reopened papers table in a separate folder. With Poppler installed, `python3 -IB data/check_sources.py FOLDER` checks the 15 reopened documents. [The extraction program](data/extract.py) takes that folder and the text of the post as arguments to recreate the crops and derived tables. To test the earlier set of original papers by their original hashes, use `python3 -IB build/count.py --papers FOLDER`. The renderer and the checks run offline once dependencies are installed.
