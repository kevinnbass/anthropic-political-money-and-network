# New week, new Democrats, the same eight people. Six list Anthropic.

![Twenty-one rows, one for each Democrat, and eleven columns, one for each week from July 20 to October 5, 2026. The dots, lettered A to H, run down the picture like a staircase: Chung and Flanagan, then Villegas and Jayapal, then Pappas, Talarico and Cooper, then Biss, then Casar, then seven names in the week of August 24, then Schiff, Turek, Jackson and Andrews, then Khanna. Below: of 164,282 people who gave to at least one of 41 campaigns, eight gave $3,500 or more to 14 or more of them, and six of the eight list Anthropic.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

From July 20 to October 5, 2026 the reports of 41 campaigns for Congress name 164,282 people who gave to at least one of them, joint funds left out. **[Eight people gave $3,500 or more to 14 or more of the 41.](tables/how_many_of_the_41.tsv)** Six of the eight list Anthropic as their employer, one lists Trajectory Labs, and one lists no job. Everybody else stops at 13.

$3,500 is [the most that one person may give a candidate for one election](https://www.fec.gov/help-candidates-and-committees/candidate-taking-receipts/contribution-limits/).

**No paper found says who picked the names, or if anybody did.**

## The calendar

21 Democrats got gifts from at least three of the eight, $444,500 in 131 gifts. The names came week by week:

| Week of, 2026 | Most of the eight's gifts to these names came in this week |
| --- | --- |
| July 20 | Eric Chung, Peggy Flanagan |
| July 27 | Randy Villegas, Pramila Jayapal |
| August 3 | Chris Pappas, James Talarico, Roy Cooper |
| August 10 | Daniel Biss |
| August 17 | Greg Casar |
| August 24 | Mark Kelly, Rebecca Cooke, Steven Horsford, Gabe Vasquez, Kristen McDonald Rivet, Maxwell Frost, Darren Soto |
| August 31 | Adam Schiff, Josh Turek, Troy Jackson, Annie Andrews |
| September 14 | Ro Khanna |

"Most" means more than in any other week. At Darren Soto it is one gift in each of three weeks, and the first counts. [Every gift by day](tables/every_gift_of_the_eight.tsv), by letter and without names. That table also has the gifts of the eight to others of the 41, two Republicans among them.

**A first gift, seven weeks in a row.** 15 of the 21 campaigns had got nothing from any of the eight since January 2025. In each week from July 20 to September 6 at least one of these 15 got its first gift from them. [First and earlier gifts](tables/first_gifts_to_the_21.tsv).

**Two weren't on the ballot in 2026.** The gifts to Mark Kelly are booked for the primary of 2028, those to Adam Schiff for the primary of 2030.

## The eight

| Person | Employer as printed | Campaigns with $3,500 or more | Dollars to the 41 |
| --- | --- | ---: | ---: |
| A | Anthropic | 19 | $75,500 |
| B | no job listed | 19 | $73,500 |
| C | Anthropic | 18 | $72,500 |
| D | Anthropic | 18 | $66,500 |
| E | Anthropic | 16 | $56,000 |
| F | Anthropic | 15 | $56,000 |
| G | Trajectory Labs | 14 | $66,500 |
| H | Anthropic | 14 | $58,000 |

[The table](tables/the_eight_people.tsv). 62 of the 131 gifts to the 21, $206,500, came as tech help and not as money. They went through the PAC Zinc Collective, and the campaigns book them as "In-Kind". [The page on that PAC](https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/anthropics_people_paid_320500_dollars_for_tech_help_for_democrats). The others came through ActBlue, as far as the reports name a service.

## Everybody else

| Campaigns with $3,500 or more from one person | People | They list Anthropic |
| --- | ---: | ---: |
| 18 to 19 | 4 | 3 |
| 14 to 16 | 4 | 3 |
| 13 | 4 | 0 |
| 11 to 12 | 11 | 2 |
| 8 to 10 | 30 | 3 |
| 1 to 7 | 3,046 | 38 |
| none | 161,183 | 7 |

## What speaks against a big reading

1. **We set the list by Anthropic's people.** The [41 campaigns](tables/the_41_campaigns.tsv) are all campaigns for Congress with gifts of $500 or more from four or more people who list Anthropic in these weeks. That favors them. Another list would have other people at the top. We set the weeks and the line of 14 after we had seen the gifts, too.
2. **With joint funds one more person comes to 14.** The campaigns also print what reached them through joint funds. With these shares one person from outside comes to 14. The eight stand between 14 and 20.
3. **Advice for donors is ordinary.** Parties, groups and services tell people where to give, and some do it week by week.
4. **People who work together talk to each other.** That needs no organizer.
5. **The months before an election are full of gifts.** The election was on November 3.
6. **It is their own money,** and such gifts are legal.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The numbers of the 82 reports stand in [the table of the 41](tables/the_41_campaigns.tsv). A report is at `https://docquery.fec.gov/dcdev/posted/NUMBER.fec`. They hold names and home addresses and aren’t copied here. Success ends with `count: PASS`. [Addresses, dates and file hashes](sources.tsv).
