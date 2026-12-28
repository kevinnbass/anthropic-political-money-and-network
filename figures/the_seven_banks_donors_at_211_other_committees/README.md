# Seven people on Jim Banks's donor report. 211 other committees list them at Anthropic

In September 2026 the campaign of Senator Jim Banks filed its report for April to June again, and the employer of seven donors changed from Anthropic to INFORMATION REQUESTED: [the 13 entries side by side](../jim_banks_donor_report_named_anthropic_13_times_then_zero/). This page asks what other committees print for the same seven people.

**211 other committees list at least one of the seven with Anthropic as the employer,** in 461 entries since January 1, 2025: [every committee](tables/the_seven_at_other_committees.tsv).

| Person | Other committees that list the person at Anthropic |
| --- | ---: |
| Peter Lofgren | 123 |
| Brian Chen | 47 |
| Jan Leike | 43 |
| Jacob Ehrlich | 42 |
| Daniel Ziegler | 33 |
| Trenton Bricken | 19 |
| Monty Evans | 11 |

**5 entries, at 5 committees, have no company:** [every one, with its report](tables/entries_without_the_company.tsv). They are four gifts, one of them printed by a joint fund and by the campaign behind it. All five stand in the first version of a report. In none of them was the name Anthropic taken out later.

## How it was counted

- **The file:** the Federal Election Commission's itemized receipts for 2025 and 2026, the newest version of each report, out of [the FEC's bulk files](https://www.fec.gov/data/browse-data/?tab=bulk-data).
- **The same person** means the same first and last name and the same five digits of the zip code as on Banks's report. Without the zip code the count is 267 committees, so 211 is the careful number.
- **Committees** are campaigns, party committees, PACs and joint funds. A joint fund and the campaign behind it count as two. ActBlue and WinRed, which pass gifts on, aren't counted, nor are Banks's campaign, joint fund and leadership PAC.
- **Entries** can hold one gift more than once, at a joint fund and again at the campaign that got a share. So the entries are not a number of gifts.
- **Refunds** are left out. A refund line on the FEC's form has no field for an employer.
- **The version** of each report without the company was read in the report itself: F3N and F3XN are first versions.

## What this page does not show

- **Why Banks's report changed.** No filing says so.
- **That a name and a zip code are always one person.** Two people can share both.
- **That Banks's campaign is the only one without the company.** The second table has the others. One of them, [Fong Victory Fund](https://docquery.fec.gov/dcdev/posted/2023926.fec), prints INFORMATION REQUESTED beside MEMBER OF TECHNICAL STAFF from the start, in a report made with the same filing program as Banks's.
- **Where the seven work today.** The reports print what they were told.
- **That any gift was forbidden.** They were legal.

## Check it

```sh
python3 -IB build/count.py
```

It adds up both tables and holds the numbers of this page against them. The last line is `count: PASS`. Each report can be opened at `https://docquery.fec.gov/dcdev/posted/NUMBER.fec`.
