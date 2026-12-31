# 54 of 100 senators have an ex-aide lobbying for AI or tech.

![All senators paired by state, former aides by company, senator counts for three groups and two job descriptions](CARD.png)

In the Senate of December 2026, 54 of 100 senators have at least one former aide on the lobbying reports of the 20 AI and tech companies that spent the most on lobbying in July to September 2026. For the 20 drugmakers that spent the most it's 43. Going from the Senate to a lobbying firm is legal and common.

[Text description](ALT.txt) · [Small preview](preview390.png) · [Larger preview](preview1000.png) · [What this page does not show](LIMITS.md)

## How to read the card

1. **Both senators in 15 states.** The [December roster](tables/the_100_senators.tsv) runs down each column by postal abbreviation. A rust circle gives the number of former aides who lobbied for AI or tech. An open zero means no match in these records. The 54 include 30 Republicans, 23 Democrats and one independent, Bernie Sanders. The [Senate list and dates](sources.tsv) identify the roster. [Dates on the card](tables/dates.tsv) refer to the reporting quarter and the roster date.
2. **Google leads with 19 former aides.** Each bar counts a person once per client. Read down each industry’s left column first. The [company counts](tables/by_company.tsv) use [former jobs and clients](tables/aides.tsv), excluding committee rows. The existing [company ranking](tables/companies.tsv) has a separate column for senators. For Google that number is 16. HPE means Hewlett Packard Enterprise. TikTok and ByteDance count as one group, and Roche includes Genentech.
3. **54 of 100 senators for AI and tech, 43 of 100 for drugmakers.** The [comparison](tables/comparison.tsv) counts each person once within a group. The starred firms are the subset marked in the original company table. Together they account for 42 senators. No seven of the 20 drugmakers reach more than 35 senators, by every combination in [the table of former aides](tables/aides.tsv). Thirteen of the 20 reach all 43. The best seven of the 20 AI and tech companies would reach 50. They are included in the full AI and tech count.
4. **Two former jobs.** The [transcribed passages](tables/passages.tsv) appear on the [Oracle report](https://lda.gov/filings/public/filing/3f899f14-b56c-4489-a4b1-ffd26eafdd82/print/) and the [OpenAI report](https://lda.gov/filings/public/filing/5134c182-7a89-41db-805e-afe6f927adbd/print/), both posted October 20, 2026. Yellow marks the senator and years. The reports name past employers and give no evidence of contact with them.

| Group | Senators | Distinct former aides |
| --- | ---: | ---: |
| 20 AI and tech companies | 54 | 112 |
| 7 starred companies alone | 42 | 66 |
| 20 drugmakers | 43 | 62 |

The 112 former aides in tech account for 124 senator–aide pairs and 152 company–aide pairs. Drugmakers account for 147 company–aide pairs. The two industries share 21 former aides. Adding the rows would count people more than once.

## Who has the most

8 for Chuck Schumer, 6 for Kirsten E. Gillibrand, 6 for Amy Klobuchar, 5 for Marsha Blackburn, 5 for John Cornyn, 5 for Mitch McConnell, 5 for Patty Murray, 5 for Roger F. Wicker, 4 for Maria Cantwell, 4 for John Thune, 4 for Mark R. Warner. Every senator is in [the table](tables/the_100_senators.tsv).

## The one rule for a company

A company counts as AI or tech when its own main business is AI models, chips, computers, software or online services. Subsidiaries count with their owner. Then the 20 that reported the most lobbying money for the quarter are taken. The same goes for makers of medicines. TikTok’s American joint venture and ByteDance count as one group, although ByteDance keeps only 19.9% of the venture (S6). Counted as two companies they’d make it [53 senators](LIMITS.md).

- **AI and tech**  ·  Meta, Amazon, Google, Apple, Oracle, Microsoft, Nvidia, TikTok (ByteDance), Palantir, Anthropic, OpenAI, Dell, Qualcomm, Salesforce, Cisco, Intel, Hewlett Packard Enterprise, HP, AMD and Samsung.
- **Drugmakers**  ·  Pfizer, Amgen, Bristol Myers Squibb, Roche (Genentech), Eli Lilly, Merck, Gilead, Johnson & Johnson, Novo Nordisk, Bayer, GSK, Takeda, Sanofi, Vertex, AbbVie, Boehringer Ingelheim, Alkermes, Neurocrine, Biogen and Novartis.

Trade groups, investors, phone and cable companies, and makers of rockets and weapons aren't in. The sums and the companies just below the line are in [the table of companies](tables/companies.tsv).

## The rule for a former aide

- The lobbyist is named on a report of one of these companies for July to September 2026.
- A lobbying form gives a job for the senator by name in a personal office in either chamber or a leadership office.
- Internships and fellowships don't count, and neither does somebody lent to the senator by another office.
- Committee staff under a senator's chair don't count. With them it would be 56 senators for AI and tech and 43 for drugs.

Where the current report omits a former job, the study also uses earlier reports with the same lobbyist number. In 2 of the 132 AI and tech rows the job comes from another firm’s report with the same full lobbyist name. Each row says which.

## The tables and the sources

[Source list with saved-file hashes](sources.tsv) · [Filings by client](tables/reports.tsv) · [Excluded matches](tables/left_out.tsv)

The Senate list is S3. S1 contains the quarter’s filings. S2, S4 and S5 supply additional employment records. S6 is the TikTok venture’s own notice. The report links in the original aide table can point to another client of the same firm. For example, the Schumer director entry links to another filing for the old job. The same words appear on Oracle’s own filing, checked directly.

## How to check it

With Python 3.11 or later and the Pillow version in [requirements](build/requirements.txt), run from this folder.

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

To check all roster entries, job matches, client links, filing details and quotations against the original saved files, append `--papers FOLDER` to the Python command. The six files in [sources.tsv](sources.tsv) must be in that folder. The default check works offline with the entry alone. Both compare rebuilt tables and every pixel of all three images. Success ends with `count: PASS`.

To regenerate the derived tables and images after an intentional change, run `python3 -IB build/make_tables.py --write` and then `python3 -IB build/draw_card.py --write`. Refresh the manifest after review.
