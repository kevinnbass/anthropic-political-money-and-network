# 17 people at Anthropic. One attorney general who was writing AI rules.

![17 people at Anthropic. One attorney general who was writing AI rules. One row a politician, one letter a person, one dot a gift, by day.](CARD.png)

[The picture in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

From August 21 to September 3, 2026 seventeen people who list Anthropic gave $23,400 to Phil Weiser, Colorado's attorney general, who was writing rules for AI and running for governor. The map shows everybody else we found with gifts from two or more of the 17 in those days, and one gift to Weiser from a person who lists OpenAI.

**On the map: 18 people, 17 of them list Anthropic, 42 gifts, $106,814.30.** Each letter is one person with that person's own money. An employer line says where a person works, not who paid.

## Who got it

| Who | What matters | From these people | Gifts | People | Days | Everybody else on the map, from the first to the last of these days | Everybody else, first to last day |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| Phil Weiser | wrote AI rules, ran for governor | $23,900 | 18 | 18 | August 21 to September 3, 2026 | 1324 people, $235,434 | not counted |
| Lori Trahan | leadership PAC, House Energy and Commerce | $30,000 | 6 | 6 | August 26 to September 2, 2026 | 0 people, $0 | 0 people, $0 |
| Jennifer Gong-Gershowitz | leads AI working group, Illinois | $17,700 | 3 | 3 | August 29, 2026 | 0 people, $0 | not counted |
| Russell Fry | House Energy and Commerce | $14,000 | 2 | 2 | August 31 to September 3, 2026 | 2 people, $14,000 | at least 2 people, $14,000 |
| Brett Guthrie | chairs House Energy and Commerce | $7,000 | 2 | 2 | September 1, 2026 | 3 people, $5,000 | at least 3 people, $5,000 |
| Rebecca Cooke | ran for Congress in Wisconsin | $7,000 | 2 | 2 | August 27 to August 29, 2026 | 374 people, $116,355 | at least 378 people, $124,592 |
| Tricia Farley-Bouvier | chairs AI committee, Massachusetts House | $3,928.58 | 5 | 5 | August 26, 2026 | 2 people, $2,000 | not counted |
| Michael Moore | chairs AI committee, Massachusetts Senate | $3,285.72 | 4 | 4 | August 21, 2026 | 4 people, $1,893 | not counted |

The map counts everybody else from the first to the last of these days, less money paid back. The last column counts these days a second time, out of the Federal Election Commission's file, which has no state races, drops some small givers and doesn't take off money paid back.

## Where they work

The employer on each person's latest gifts. What every single gift prints stands in [the table of the gifts](tables/every_gift_on_the_map.tsv).

| Group | People |
| --- | --- |
| Anthropic | B: Anthropic, C: Anthropic, D: Anthropic, E: Anthropic, F: Anthropic, G: Anthropic, H: Anthropic, I: Anthropic, J: Anthropic, K: Anthropic, L: Anthropic, M: Anthropic, N: Anthropic, O: Anthropic, P: Anthropic, Q: Anthropic, R: Anthropic |
| AI company | S: OpenAI |

## What stands out

- **The 17 gave seven other politicians $82,914 in the same two weeks.** Six of them gave $5,000 each to the political committee of Rep. Lori Trahan. From the first to the last of those six gifts its report lists no other person. The day after, one more person who lists Anthropic gave it $5,000.

## What happened when

- **2026-08-11** [Weiser's office files draft rules for AI](https://coag.gov/ai/)
- **2026-09-01** [Primary in Massachusetts](https://www.fec.gov/resources/cms-content/documents/2026pdates.pdf)
- **2026-09-04** [Last day for comments on the next draft](https://coag.gov/app/uploads/2026/08/2026.08.11-Notice-of-Hearing.docx)
- **2026-10-06** [The next draft comes out](https://coag.gov/ai/)
- **2026-11-03** [Weiser is elected governor](https://www.coloradopolitics.com/2026/11/03/phil-weiser-victor-marx-colorado-governor-election-results/)
- **2026-11-19** [The rules are adopted](https://coag.gov/ai/)

## What speaks against a big reading

1. **Weiser was heavily favored to win**, and 1,324 other people gave from August 21 to September 3, 2026.
2. **Outside Anthropic almost nobody of this circle gave to Weiser**, one gift of $500 lists OpenAI.
3. **It is legal, and it is their own money.**

## The tables and the reports

- [Every gift on the map](tables/every_gift_on_the_map.tsv) · [The people, by letter](tables/the_people.tsv) · [Who got it](tables/who_got_it.tsv) · [What happened when](tables/what_happened_when.tsv)
- Report [TRACER 20255047944](https://tracer.sos.colorado.gov/PublicSite/Docs/BulkDataDownloads/2026_ContributionData.csv.zip) to the Colorado Secretary of State: Phil Weiser
- Report [2026957](https://docquery.fec.gov/dcdev/posted/2026957.fec) to the Federal Election Commission: Lori Trahan
- Report [ISBE 34008](https://www.elections.il.gov/campaigndisclosuredatafiles/Receipts.txt) to the Illinois State Board of Elections: Jennifer Gong-Gershowitz
- Report [2023512](https://docquery.fec.gov/dcdev/posted/2023512.fec) to the Federal Election Commission: Russell Fry
- Report [2027623](https://docquery.fec.gov/dcdev/posted/2027623.fec) to the Federal Election Commission: Brett Guthrie
- Report [2027874](https://docquery.fec.gov/dcdev/posted/2027874.fec) to the Federal Election Commission: Rebecca Cooke
- Report [OCPF 15376](https://ocpf2.blob.core.windows.net/downloads/data2/ocpf-2026-reports.zip) to the Massachusetts Office of Campaign and Political Finance, in its file of all reports of 2026: Tricia Farley-Bouvier
- Report [OCPF 14776](https://ocpf2.blob.core.windows.net/downloads/data2/ocpf-2026-reports.zip) to the Massachusetts Office of Campaign and Political Finance, in its file of all reports of 2026: Michael Moore

The count was made in the files of the three states and in the raw reports to the Federal Election Commission. The reports print the givers' names and addresses. This page doesn't: it shows letters.

## How to check it

Python 3.11 or later with [Pillow](build/requirements.txt), from this folder:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The first line adds up every dot, compares the sums with the tables and this page, and draws the picture again. To check a gift, open the report by its number and look for the receiver, the day and the sum.
