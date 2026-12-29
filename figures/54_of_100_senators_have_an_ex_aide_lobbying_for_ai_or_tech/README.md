# 54 of 100 senators have an ex-aide lobbying for AI or tech.

![A card. Title: 54 of 100 senators have an ex-aide lobbying for AI or tech. Below it a half circle of 100 seats, 54 of them filled in red and 46 empty, with the number 54 of 100 in the middle. Under the drawing: Drugmakers, counted the same way: 43 of 100. At the foot: Senate of December 2026. Lobbying reports, July to September 2026: the 20 biggest spenders on lobbying in each industry. Without interns and fellows. Not on the card: the filled seats show how many, not who sits where.](CARD.png)

In the Senate of December 2026, 54 of 100 senators have at least one former aide on the lobbying reports of the 20 AI and tech companies that spent the most on lobbying in July to September 2026. They're 30 Republicans, 23 Democrats and one independent, Bernie Sanders. The 54 have 112 former aides there.

| Counted the same way | Senators |
| --- | ---: |
| The 20 AI and tech companies | 54 of 100 |
| Only Anthropic, OpenAI, Meta, Google, Microsoft, Nvidia and Amazon | 42 senators |
| The 20 drugmakers that spent the most | 43 of 100 |

So seven AI and tech companies reach about as many senators as all 20 drugmakers.

## Who has the most

8 for Chuck Schumer, 6 for Kirsten E. Gillibrand, 6 for Amy Klobuchar, 5 for Marsha Blackburn, 5 for John Cornyn, 5 for Mitch McConnell, 5 for Patty Murray, 5 for Roger F. Wicker, 4 for Maria Cantwell, 4 for John Thune, 4 for Mark R. Warner. Every senator is in [the table](tables/the_100_senators.tsv).

## The one rule for a company

A company counts as AI or tech when its own main business is AI models, chips, computers, software or online services. Subsidiaries count with their owner. Then the 20 that reported the most lobbying money for the quarter are taken. The same goes for makers of medicines.

- **AI and tech:** Meta, Amazon, Google, Apple, Oracle, Microsoft, Nvidia, TikTok (ByteDance), Palantir, Anthropic, OpenAI, Dell, Qualcomm, Salesforce, Cisco, Intel, Hewlett Packard Enterprise, HP, AMD and Samsung.
- **Drugmakers:** Pfizer, Amgen, Bristol Myers Squibb, Roche (Genentech), Eli Lilly, Merck, Gilead, Johnson & Johnson, Novo Nordisk, Bayer, GSK, Takeda, Sanofi, Vertex, AbbVie, Boehringer Ingelheim, Alkermes, Neurocrine, Biogen and Novartis.

Trade groups, investors, phone and cable companies, and makers of rockets and weapons aren't in. The sums and the companies just below the line are in [the table of companies](tables/companies.tsv).

## The rule for a former aide

- The lobbyist is named on a report of one of these companies for July to September 2026.
- A lobbying form gives a job for the senator by name: in the senator's own office, in the House or the Senate, or in a leadership office.
- Internships and fellowships don't count, and neither does somebody lent to the senator by another office.
- Committee staff under a senator's chair don't count. With them it would be 56 senators for AI and tech and 43 for drugs.

The form carries the former jobs mostly when a lobbyist is new to a client. So the jobs were also taken from earlier reports with the same lobbyist number. In 2 of the 132 AI and tech rows the job comes from a report of another firm with the same full name. Each row says which.

## The tables and the sources

- [The 100 senators](tables/the_100_senators.tsv), with the names of the former aides.
- [Every former aide](tables/aides.tsv), with the job as filed and the addresses of both reports.
- [The companies](tables/companies.tsv) and [every report used](tables/reports.tsv).
- [Matches that were left out](tables/left_out.tsv): interns, and rows where the form has another person's jobs.
- [The sources](sources.tsv).
- **What this page does not show:** [LIMITS.md](LIMITS.md).

## How to check it

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
```

It counts again from the tables, draws the card again and compares every pixel. The last line is `count: PASS`.
