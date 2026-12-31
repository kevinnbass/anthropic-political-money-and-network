# One Anthropic researcher gave new House Democrats $511,000 in a single day, ten days after the election

![One Anthropic researcher gave new House Democrats $511,000 in a single day. Gifts of people who work at Anthropic to the 74 new House Democrats in 2026, one bar a month: January $28,546, February $7,100, March $40,510, April $30,880, May $126,100, June $75,599, July $26,000, August $202,150, September $69,908, October $118,734. November 1 to 12 (Election Day was November 3): $0. November 13, one AI researcher at Anthropic, $7,000 each to 73 of the 74: $511,000, the longest bar, in color.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

Election Day was November 3, 2026. On November 13 one person, an AI researcher at Anthropic, gave $7,000 each to 73 of the 74 new Democrats in the House. The one who isn't among them is Eric Jones of California. The [Clerk's list of December 17](https://clerk.house.gov/xml/lists/unofficial-120-member-elect-data.xml) has no day of swearing-in yet for any of the 74.

**What speaks against a big reading:** it is one person's own money, not the company's, and it is legal. The law allows [$3,500 for each election](https://www.fec.gov/help-candidates-and-committees/candidate-taking-receipts/contribution-limits/), and this was $3,500 for the primary and $3,500 for the general election of 2028. Money came before the election, too: from January to October 2026, 49 of the 74 got $725,527 from 73 people at Anthropic.

## The bars

Gifts of people who list Anthropic as their employer to the 74 new House Democrats, 2026:

| When | Dollars | Givers | New members who got something |
| --- | ---: | ---: | ---: |
| January | $28,546 | 5 | 29 |
| February | $7,100 | 2 | 2 |
| March | $40,510 | 8 | 4 |
| April | $30,880 | 11 | 4 |
| May | $126,100 | 23 | 5 |
| June | $75,599 | 18 | 6 |
| July | $26,000 | 6 | 7 |
| August | $202,150 | 17 | 39 |
| September | $69,908 | 14 | 19 |
| October | $118,734 | 22 | 21 |
| November 1 to 12 | $0 | 0 | 0 |
| November 13 | $511,000 | 1 | 73 |

The one day is more than two and a half times August, the best month before it. One other donor's gifts of November are left out, as the card says.

## $511,000 and $581,000

Both are right. That day the researcher gave to 83 House Democrats, $581,000 in all. The [report to the Federal Election Commission](https://docquery.fec.gov/pdf/221/202612029945827221/202612029945827221.pdf) has 166 lines of $3,500, each with the employer "Anthropic" and the occupation "AI Researcher".

| Who the 83 are | How many | Dollars |
| --- | ---: | ---: |
| New Democrats with a vote | 73 | $511,000 |
| Democrats who come back after a gap | 5 | $35,000 |
| Delegates without a vote | 3 | $21,000 |
| Democrats who came in by a special election before | 2 | $14,000 |

The gifts went through PAC for Good, the PAC of Rep. Sara Jacobs, which passed them on on November 16.

## The tables

- [The bars](tables/the_bars.tsv) · [every gift line behind them](tables/gift_lines.tsv), without names, with the number of each report
- [The 74 new Democrats](tables/the_74.tsv), what each got from January to October and on November 13
- [The 83](tables/the_83.tsv) · [the 166 lines of the report](tables/the_166_lines_of_the_report.tsv), without name and address
- [The sources](sources.tsv), with address, day and SHA-256

## How it was counted

"New" is a Democrat with no earlier Congress on the Clerk's list: 77, less the 3 delegates of Washington, D.C., Guam and the Virgin Islands. The gift lines are those of our page on [the people at four AI companies](https://github.com/kevinnbass/ai-companies-and-lawmakers-record/tree/main/figures/new_members_of_congress_and_the_people_at_four_ai_companies), which counts a gift once when it stands in two reports. A number such as g0057, the researcher, stands for one giver. The reports print the names of the givers. This page leaves them out.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
python3 -IB build/draw.py OUT.png
sha256sum -c MANIFEST.sha256
```

The first line counts every number of this page again from the tables, draws the card again and compares every pixel. Its last line is `count: PASS`. With the Clerk's list saved as `clerk_members_elect.xml` and the gift lines of the other page as `gift_lines.tsv` in one folder, `--papers FOLDER` compares the tables with them, too. The second line draws the card. The programs and this page were made with Claude, an AI model of Anthropic, the company where the researcher works.
