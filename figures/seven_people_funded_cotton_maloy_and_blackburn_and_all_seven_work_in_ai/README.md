# Seven people funded Cotton, Maloy and Blackburn. All seven work in AI.

![Seven rows, one for each person, with a dot for each day of giving. Five print Anthropic as their employer, one Redwood Research, one the AI Futures Project. The five at Anthropic gave in the same order: Tom Cotton between April 29 and May 20, Celeste Maloy on June 10 or 18, Marsha Blackburn on June 23, 24 or 25. Below: of 3,143 people who gave $500 or more to at least one of the three in 2026, seven gave to all three. Public First’s groups ran ads for the same three.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

Tom Cotton is a senator from Arkansas. Celeste Maloy sits in the House for Utah. Marsha Blackburn, a senator, [won the race for governor](https://www.nga.org/governors/election-results) of Tennessee. In 2026 3,143 people gave $500 or more to at least one of the three. **[Seven gave to all three.](tables/how_many_people_gave_to_the_three.tsv)** Five of them list Anthropic as their employer. The other two list [Redwood Research](https://www.redwoodresearch.org/), "a nonprofit AI safety and security research organization", and the AI Futures Project, whose people wrote [AI 2027](https://ai-2027.com/about).

**Nothing here says who asked the seven, or that anybody did.** It is their own money, and it is legal.

## The seven

| Person | Employer as printed | State | Cotton | Maloy | Blackburn | Order |
| --- | --- | --- | ---: | ---: | ---: | --- |
| A | Anthropic | California | $3,500 | $3,500 | $10,600 | Cotton, Maloy, Blackburn |
| B | Anthropic | New Hampshire | $3,500 | $3,500 | $5,300 | Cotton, Maloy, Blackburn |
| C | Anthropic | California | $3,500 | $3,500 | $10,600 | Cotton, Maloy, Blackburn |
| D | Anthropic | California | $3,500 | $3,500 | $10,600 | Cotton, Maloy, Blackburn |
| E | Anthropic | California | $8,500 | $3,500 | $10,600 | Cotton, Maloy, Blackburn |
| F | Redwood Research | California | $3,500 | $3,500 | $5,000 | Blackburn, Cotton, Maloy |
| G | AI Futures Project | California | $3,500 | $3,500 | $10,600 | Maloy, Blackburn, Cotton |

[The gifts by day](tables/every_gift_of_the_seven_2026.tsv) and [the seven](tables/the_seven_people.tsv), by letter and without names. $5,000 of E went to a joint fund of Cotton in July. Another $13,500 of E to that fund, on July 18, went to the party’s Senate committee and the PAC America One and isn’t counted.

## What the three have in common

**AI law.** Cotton filed the [Chip Security Act](https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119s1705.xml) in May 2025. Blackburn wrote the draft of a federal AI bill, the [TRUMP AMERICA AI Act](https://www.blackburn.senate.gov/2026/4/ai/what-they-are-saying-blackburn-announces-growing-momentum-for-trump-america-ai-act). Maloy is one of three authors of [the SAFE AI Act](https://beyer.house.gov/news/documentsingle.aspx?DocumentID=9319), whose draft came out in December 2026, half a year after these gifts.

**Ads.** The groups named Public First, led by Chris Stewart and Brad Carson, ran [ads for all three](tables/the_ads.tsv):

| Politician | Who | What | 2026 |
| --- | --- | --- | --- |
| Marsha Blackburn | Public First Action | [its first ad](https://publicfirstaction.us/news/public-first-action-and-defending-our-values-pac-launch-first-ads-supporting-responsible-ai-regulation) | February 12 |
| Celeste Maloy | Defending Our Values PAC | [$998,739 of ads and mailers](https://github.com/kevinnbass/ai-safety-nonprofits-funding-record/tree/main/figures/the_one_republican_author_of_the_safe_ai_act_and_the_ads) | May 26 to June 12 |
| Tom Cotton | Public First Action | [television ads](https://github.com/kevinnbass/anthropic-political-money-and-network/tree/main/figures/public_first_actions_cotton_ads_431035_anthropics_people_81500) | July 11 to 24 |

**Anthropic’s own money.** Anthropic itself gave [$250,000 to the Tennessee Freedom Fund](https://github.com/kevinnbass/anthropic-political-money-and-network/blob/main/figures/anthropic_state_money_by_party/tables/tennessee.tsv) on July 23, through the PAC that it set up and paid for in Tennessee. That fund backed Blackburn’s run for governor. No paper says what the $250,000 paid for.

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. It says that this money can't be used to influence elections. No filing says whose money paid for the ads.

## What speaks against a big reading

1. **People who work on AI give to lawmakers who work on AI.** That needs no organizer.
2. **We came to the three through these gifts.** We saw the same names at the three politicians and then counted the whole country. Another three would give another number.
3. **The seven gave to many others,** Republicans and Democrats. The five at Anthropic also gave to Senator Mike Rounds, each on the same day as to Cotton.
4. **Public First Action praised 20 members of Congress in ads,** not only these.
5. **Late June closes a quarter,** and the primaries were on June 23 in Utah and on August 6 in Tennessee.
6. **F and G gave in another order.**

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

The [federal reports](https://www.fec.gov/data/) and the [Tennessee register](https://apps.tn.gov/tncamp/public/ceresults.htm) hold names and home addresses and aren’t copied here. The number of the federal report stands beside each gift. Success ends with `count: PASS`. [Addresses, dates and file hashes](sources.tsv).
