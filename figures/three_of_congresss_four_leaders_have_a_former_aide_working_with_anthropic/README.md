# Three of Congress's four leaders have a former aide working with Anthropic

![A card with the title: Three of Congress's four leaders have a former aide working with Anthropic. Four boxes, each with an official portrait. House Speaker Mike Johnson: Johnson's former national security adviser advises Anthropic. Senate Democratic leader Chuck Schumer: Schumer's former national security adviser advises Anthropic. Senate majority leader John Thune: Thune's former tax and trade adviser lobbies for Anthropic. House Democratic leader Hakeem Jeffries: a former Jeffries aide, none found. At the foot: Sources: Anthropic, Dec. 28, 2026; its lobbying report, Oct. 20, 2026; pay records of Congress.](CARD.png)

As of December 28, 2026, in the Congress that ends on January 3, 2027.

| Leader | Former aide | The old job | With Anthropic today |
| --- | --- | --- | --- |
| Mike Johnson, House Speaker | Josh Hodges | National security adviser, on the Speaker's [payroll until April 6, 2025](https://www.house.gov/sites/default/files/2025-08/APRIL-JUNE%202025%20SOD%20DETAIL%20GRID-FINAL.csv) | On its [advisory council](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| Chuck Schumer, Senate Democratic leader | Mike Kuiken | National security adviser, on the [Senate payroll until May 22, 2024](https://www.govinfo.gov/content/pkg/GPO-CDOC-118sdoc13/pdf/GPO-CDOC-118sdoc13.pdf) | On its [advisory council](https://www.anthropic.com/national-security-and-public-sector-advisory-council) |
| John Thune, Senate majority leader | James Williams | Senior policy, tax and trade adviser, by the [lobbying report](https://lda.gov/filings/public/filing/9389667a-a5ea-4572-bf77-a71207627990/print/); on Thune's own [payroll until September 17, 2023](https://www.govinfo.gov/content/pkg/GPO-CDOC-118sdoc8/pdf/GPO-CDOC-118sdoc8.pdf), then at the Senate Finance Committee, and with the firm [since 2026](https://fiercegr.com/our-team/) | Lobbyist, on the [newest report](https://lda.gov/filings/public/filing/2cc797fa-e091-4272-96a3-bc0f11dc1c3e/print/) |
| Hakeem Jeffries, House Democratic leader | None found | | |

Anthropic announced the council on [August 27, 2025](https://www.anthropic.com/news/introducing-the-anthropic-national-security-and-public-sector-advisory-council). It says that its members "help Anthropic support the U.S. government and closely allied democracies".

## Thune's own bill is on the list

Fierce Government Relations, the firm of James Williams, reported what it lobbied on for Anthropic in July through September 2026. One item is "Thune/Klobuchar Draft AI Safety Legislation". Six lobbyists stand under that list, and one of them is Thune's former adviser ([the report](https://lda.gov/filings/public/filing/2cc797fa-e091-4272-96a3-bc0f11dc1c3e/print/)). It doesn't say which of the six spoke with whom.

## Johnson and Schumer gave both advisers a public post

Johnson appointed Hodges to the U.S.-China Economic and Security Review Commission ([page](https://www.uscc.gov/commission-members/joshua-hodges)), and Schumer reappointed Kuiken ([page](https://www.uscc.gov/commission-members/michael-kuiken)). Both pages also name the seat on Anthropic's council.

## 20 members of Congress

Counting the council and the lobbyists on Anthropic's reports for July through September 2026, former aides of 20 sitting members work with Anthropic: 13 Republicans and 7 Democrats. They are 15 people. An internship doesn't count. [The table](tables/members_of_congress.tsv).

## The other companies, by the same rule

A leader counts when a paper names the leader as the old boss: a lobbying report for a person on the company's reports for July through September 2026, or the company's page for an advisory council. In the last column stand people whose reports say only "Speaker". The House pay records show them in the Speaker's office after Johnson took over on October 25, 2023.

| Company | Leaders | Which | One more, only by the pay records |
| --- | ---: | --- | --- |
| Anthropic | 3 | Chuck Schumer, John Thune, Mike Johnson | none |
| OpenAI | 2 | Chuck Schumer, John Thune | none |
| Amazon | 2 | Chuck Schumer, Hakeem Jeffries | none |
| Meta | 2 | Chuck Schumer, Hakeem Jeffries | Mike Johnson |
| Andreessen Horowitz | 1 | Chuck Schumer | none |
| Apple | 1 | John Thune | none |
| Cohere | 1 | Chuck Schumer | none |
| CoreWeave | 1 | Chuck Schumer | none |
| Microsoft | 1 | Chuck Schumer | Mike Johnson |
| Oracle | 1 | Chuck Schumer | none |
| Palantir | 1 | Hakeem Jeffries | none |
| Salesforce | 1 | Chuck Schumer | none |
| SpaceX | 1 | Mike Johnson | none |
| AMD | 0 | none | Mike Johnson |
| Google | 0 | none | none |
| Nvidia | 0 | none | none |

By lobbyists alone Anthropic reaches one of the four, and OpenAI, Amazon and Meta reach two. We know of no council like Anthropic's at the other companies, but we didn't search all of them.

## Tables, sources, limits

[The four leaders](tables/the_four_leaders.tsv), [former aides by company](tables/former_aides_by_company.tsv), [companies compared](tables/companies_compared.tsv), [members of Congress](tables/members_of_congress.tsv), [sources](sources.tsv), [what this page does not show](LIMITS.md).

## How to check it

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
```

It draws the card again, compares every pixel, and holds the page against its tables. The last line is `count: PASS`. With the saved papers in a folder, `python3 -IB build/count.py --papers FOLDER` looks up every old job in its paper.
