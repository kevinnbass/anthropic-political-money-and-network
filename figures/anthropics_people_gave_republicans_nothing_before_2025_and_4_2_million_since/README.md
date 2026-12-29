# Anthropic's people gave Republicans $0 before 2025. Since then: $4.2 million.

![A card with two columns on one line, under the title: Anthropic's people gave Republicans $0 before 2025. Since then: $4.2 million. Left, 2021 to 2024: $0, and no column, with $118,000 to all others. Right, 2025 and 2026, to November 23: a tall red column, $4.2 million. Below: Gifts to Republican candidates, their funds and the party, from people who list Anthropic as their employer. It's their own money, not the company's. Democrats got $7.1 million since 2025. Source: Federal Election Commission, every itemized gift.](CARD.png)

From 2021 to the end of 2024 about 90 people who list Anthropic as their employer gave to federal politics. [The FEC's own search](https://www.fec.gov/data/receipts/individual-contributions/?contributor_employer=Anthropic&two_year_transaction_period=2022) has 333 lines from them for [the elections of 2022 and 2024](https://www.fec.gov/data/receipts/individual-contributions/?contributor_employer=Anthropic&two_year_transaction_period=2024). They come to about $118,000 without gifts passed on by ActBlue. None goes to a Republican candidate, a Republican's fund or a Republican Party committee.

The first gift to a Republican is of March 9, 2025: [$7,000 to the Josh Hawley Victory Committee](https://docquery.fec.gov/dcdev/posted/1886539.fec). By November 22, 2026 it was $4,173,601. In the same time Democrats got $7,053,350, so Republicans got 37 cents of every dollar that went to one of the two parties.

| Year | Republicans | Democrats |
| --- | ---: | ---: |
| 2025 | $141,824 | $753,345 |
| 2026 | $4,031,777 | $6,300,005 |
| Both | $4,173,601 | $7,053,350 |

- **44 givers** account for all of the Republican money, ten of them for $3,017,434. Two of the 44 have the same name in two cities and can be one person.
- **88 Republicans in Congress** got some of it. With the party's own, 141 committees share the money.
- The Senate Republicans' campaign committee, the NRSC, got $167,900 straight from them.

## The rule

- **Who counts:** a gift counts when the filing names Anthropic as the giver's employer. A few filings have it in the box for the occupation, and four such gifts to one campaign are in.
- **What's a gift to Republicans:** a gift to a Republican's campaign, joint fund or leadership PAC, or to a Republican Party committee. The same goes for Democrats.
- **Joint funds count for the party they belong to.** [One Team Senate Majority](https://docquery.fec.gov/dcdev/posted/2024256.fec), a joint fund of the NRSC and Republican senators, has $208,393 that no campaign has listed by giver. It's in.
- **Money that was paid back is taken off.** A gift that stands in two reports counts once.
- **Super PACs and other PACs aren't in either sum.** With them the Republican side would be larger: $250,000 went to SLF PAC, the super PAC of the Senate Republicans, and $105,000 to Defending Our Values PAC.

## Counted twice

1. **Report by report:** the lines of the [Frontier Ledger](https://github.com/kevinnbass/frontier-ledger/blob/ed85d2edca2e6c0870fa26dec70ee72ad8dc550d/docs/data/frontier-ledger.sqlite), each with its FEC report: $4,173,601.
2. **By who got the money first:** the FEC's bulk file of December 20, 2026, and the later reports read one by one, refunds off: $4,166,594.

The two are $7,007 apart, less than two tenths of a percent. Both make $4.2 million.

## What speaks against a big reading

- **Anthropic was small before 2025.** Without gifts passed on by ActBlue, all lines of those four years come to about $118,000.
- **Some had given to Republicans before they listed Anthropic.** We looked for all 373 names in the FEC's files of 2013 to 2024. Three people who later listed Anthropic had given Republicans $13,000: one of them, now on Anthropic's board, [$10,000 to the NRSC](https://docquery.fec.gov/cgi-bin/fecimg/?13020462320) and [$1,000 to Ben Sasse](https://docquery.fec.gov/cgi-bin/fecimg/?14020181916), one [$1,500](https://docquery.fec.gov/dcdev/posted/1564269.fec), one [$500](https://docquery.fec.gov/dcdev/posted/1639589.fec). A fourth, probably the same person, gave $2,000 while at Uber ([$500](https://docquery.fec.gov/dcdev/posted/1688641.fec), [$500](https://docquery.fec.gov/dcdev/posted/1652940.fec), [$1,000](https://docquery.fec.gov/dcdev/posted/1748078.fec)).
- **$11,000 before 2025 went to two PACs that gave to both parties:** $10,000 to Responsible Innovation PAC and $1,000 to Guarding Against Pandemics PAC. Those gifts weren't to a Republican, but a part of such money can reach one.
- **Democrats still get more, but not in Congress.** Members of Congress got $3,729,492 on the Republican side and $3,696,928 on the Democratic side. Kevin Bass counted about the same on December 8, 2026: $3.77 million for each. The rest went to candidates who don't sit in Congress and to party committees. Of the members' money, Democrats got $1,720,619 and Republicans $857,524 straight to their campaigns. Through joint funds it was $1,265,309 and $2,579,635.
- **It's each person's own money.** Nothing here says that Anthropic asked for a gift.

## The tables and the sources

- [Every line before 2025](tables/gifts_before_2025.tsv), [every line since](tables/gifts_since_2025.tsv), [which side each committee is on, and why](tables/which_side_each_committee_is_on.tsv), [the gifts from before Anthropic](tables/same_people_from_earlier_jobs.tsv). Each row has the address of its paper. Givers have a number instead of a name.
- [sources.tsv](sources.tsv), with addresses and SHA-256.
- [LIMITS.md](LIMITS.md): what this page does not show.

## How to check it

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
```

It adds the tables up again, holds the page against them, draws the card again and compares every pixel. The last line is `count: PASS`.
