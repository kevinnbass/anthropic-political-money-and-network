# Anthropic gave $1,976,000 to Democrats and nothing to Republicans in California. In Tennessee and Florida it gave $945,000 to Republicans and nothing to Democrats

![Three states, six bars on one scale. California, where Democrats run the state: $1,976,000 to Democrats, $0 to Republicans. Tennessee, where Republicans run the state: $0 to Democrats, $530,000 to Republicans. Florida, where Republicans run the state: $0 to Democrats, $415,000 to Republicans. Company gifts to parties and politicians reported by December 21, 2026.](CARD.png)

These are gifts of the company Anthropic, PBC to politicians and political parties, as the three states had them in their public registers by December 21, 2026. Democrats hold the governor's office and both chambers in California, and Republicans hold all three in Tennessee and in Florida. The gifts are legal and stand in public filings.

| State | Who runs it | To Democrats | To Republicans |
| --- | --- | ---: | ---: |
| California | Democrats | $1,976,000 | $0 |
| Tennessee | Republicans | $0 | $530,000 |
| Florida | Republicans | $0 | $415,000 |

**It is no rule for all states.** In Washington State, which Democrats run, it gave about the same to both parties, and in Illinois, Georgia and Arkansas both parties got money, too ([the list](tables/other_states.tsv)).

- **The tables:** [the three states](tables/by_state.tsv), [every gift in California](tables/california.tsv), [in Tennessee](tables/tennessee.tsv), [in Florida](tables/florida.tsv), [who runs each state](tables/who_runs_the_state.tsv).
- **Beside them:** [other companies in California](tables/companies_compared.tsv), [two votes on AI](tables/two_votes.tsv), [other states](tables/other_states.tsv), [Texas](tables/texas.tsv), [Congress](tables/congress_pac.tsv), [every passage quoted](tables/quotations.tsv).
- **The sources:** [sources.tsv](sources.tsv), with addresses and SHA-256.
- **What it does not show:** see [LIMITS.md](LIMITS.md).

## What the company says

Politico asked about its money in Florida. Anthropic said that it "supports policymakers and organizations across the political spectrum who champion AI safety and sensible industry guardrails." ([October 23, 2026](https://www.yahoo.com/news/politics/articles/tech-giants-target-spending-florida-090000821.html))

## California

| What | Dollars |
| --- | ---: |
| 55 lawmakers, all Democrats, 71 checks on June 2, July 23, August 4 and October 30 | $266,200 |
| Rob Bonta, the attorney general, July 23 | $9,800 |
| California Democratic Party, August 5, October 29 and November 2 | $1,475,000 |
| Five Democratic county parties, October 29 | $225,000 |
| **Together** | **$1,976,000** |

- **Two of these checks came back,** $12,800 together: Rob Bonta's on August 9, and $3,000 from Senator Sasha Renée Pérez on August 13. Both returns stand in the politicians' own filings.
- **Who could have got one:** on August 28, 2026 the legislature had 90 Democrats and 29 Republicans, and one seat was empty ([the list](tables/california_legislature_2026-08-28.tsv)). 55 of the Democrats have a check from Anthropic, and none of the Republicans.
- **Counted from both sides.** The politicians report what they get, and the company reports what it gives. From June to August both have the same $227,400 for lawmakers: $46,500 in the company's report as a donor (Form 461) and $180,900 in its report as an employer of lobbyists (Form 635).

**Other companies gave to both parties in the same legislature.** By their own reports for 2026:

| Company | Democrats | Republicans |
| --- | ---: | ---: |
| Google | 66 | 18 |
| Amazon | 53 | 21 |
| Meta | 30 | 12 |
| Microsoft | 7 | 2 |
| Anthropic | 55 | 0 |

## Tennessee

The company set up a PAC of its own there, paid $530,000 into it, and the PAC paid out all of it in twelve payments. All of them went to Republicans: $250,000 to the Tennessee Freedom Fund, which backed Marsha Blackburn's run for governor, $75,000 to the PAC of Speaker Cameron Sexton, $50,000 to each of the two Republican caucuses, and $105,000 to other Republican lawmakers and their PACs.

## Florida

Eleven checks between August 14 and September 22, all to Republicans: $100,000 each to the Republican Party of Florida and to the campaign committees of the Republicans in the Senate and in the House, and $115,000 to committees of five Republican lawmakers. Google gave to both of these Republican campaign committees and not to the Democratic Party. Amazon gave to both parties.

**Two pairs of checks look alike, and both checks of each pair are counted.** Panhandle Prosperity has two of $25,000 from August 17, and the Republican Party of Florida two of $25,000 from September 9. The committees' own totals include both: Panhandle Prosperity reported $72,500 for August 15 to 21, the sum of its five entries, and the party reported $115,417,950.98 for August 14 to October 29, the sum of its 423 entries.

## Two votes on AI

- **California, August 30, 2026, SB 813,** on independent organizations that verify AI systems. The Senate's analysis of that day lists Anthropic first among its supporters. **17 Republicans voted for it,** 9 in the Senate and 8 in the Assembly. On October 30 the company wrote ten more checks to California's lawmakers, all to Democrats.
- **Florida, April 28, 2026, SB 2-D, "Artificial Intelligence Bill of Rights".** The Senate passed it 37 to 1. **Every Democrat voted for it,** and the one vote against it was a Republican's. The next day it "Died in Information Technology Budget & Policy Subcommittee" of the House. The gifts to Florida's Republicans begin on August 14.

## Texas, Congress and other states

- **Texas.** This money is not the company's. Six people who work there filled the "Anthropic PBC Political Action Committee - Texas", and it paid out $465,000, all to Republicans, $200,000 of it to Governor Greg Abbott. Abbott lost the election of November 3 to Gina Hinojosa, a Democrat.
- **Congress.** Anthropic's federal PAC, which its employees fill, gave to 49 Republicans and 38 Democrats.
- **States where both parties got money from the company:** Illinois (Democrats $227,900, Republicans $22,000), Washington State ($68,800 and $65,500), Georgia ($13,300 and $42,200), Arkansas ($2,500 and $50,000) and Indiana ($1,250 and $8,000).
- **States where one party got it:** Maryland, $34,963 to Democrats, and Nebraska, $10,000 to the attorney general, a Republican. None of these states has as much as Florida.

## Check it

```sh
python3 -IB build/count.py --check
```

It adds up every table again, compares the company's reports with the politicians' filings, counts both votes and holds this page against the results. The last line is `count: PASS`. It needs Python 3 and nothing else.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The six bars are the dollars of `tables/by_state.tsv`, all on one scale from one line. Where a party has $0 there is no bar. Blue is for Democrats and red for Republicans.
