# Anthropic's people passed Google's in gifts to state candidates. In one year.

![Seven lines, 2021 to 2026, and two bars for 2026: gifts to state candidates from people at seven companies.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

In 2026, people who list Anthropic as their employer gave **$2,282,231** to the campaigns of candidates for state office. People who list Google gave **$602,730**. In 2025 it was **$6,736** against **$309,939**. The six other companies together come to **$973,028** in 2026, less than half of Anthropic's sum. It is the employees' own money, and giving is legal.

Counted are the gifts reported so far in ten states: California, Colorado, Illinois, Massachusetts, Michigan, Minnesota, New Mexico, New York, Texas and Virginia. Every company is counted by the same rule in the same files.

## By company and year

| They list | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | Givers in 2026 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Anthropic | $4,900 | $1,300 | $1,450 | $10,782 | $6,736 | $2,282,231 | 57 |
| Google | $407,116 | $265,105 | $196,542 | $141,565 | $309,939 | $602,730 | 402 |
| Nvidia | $11,048 | $20,077 | $8,752 | $13,372 | $86,032 | $120,439 | 74 |
| Meta | $113,002 | $125,290 | $28,084 | $40,650 | $113,045 | $111,780 | 142 |
| Microsoft | $58,306 | $114,880 | $160,649 | $23,937 | $59,436 | $68,730 | 151 |
| OpenAI | $5,900 | $46,299 | $8,200 | $8,362 | $6,250 | $69,349 | 25 |
| Andreessen Horowitz | $0 | $12,150 | $0 | $4,500 | $3,000 | $0 | 0 |

Dollars after money paid back. Google includes YouTube and DeepMind, Meta includes Facebook, Instagram and WhatsApp. Waymo, LinkedIn and GitHub are kept apart: $11,004, $50,059 and $2,054 in 2026.

## What speaks against a big reading

1. **Outside groups, parties and PACs are not in these sums, and there Google's people are far ahead.** In 2026 they gave those $137,189,963, Anthropic's people $2,294,100. $132 million of Google's sum went to one California committee, Building a Better California. Of Anthropic's sum, $1,027,000 went to the company's Texas PAC.
2. **One such group sounds like a campaign.** Three people who list Google gave $2,050,000 to "Deliver for California - Matt Mahan for Governor 2026". Its filings are those of an outside group: it was formed for one race, it isn't registered as controlled by the candidate, and it reported independent spending. Whoever counts it as a candidate has Google first in 2026, with $2,652,730. The same rule keeps $950,000 from six people at Anthropic to the DGA Victory Fund, a fund of the Democratic governors, out of their sum. That fund reports in Minnesota and in Michigan, and one gift of $200,000 stands in both files. It counts once.
3. **A few people gave most of it.** At Anthropic, five of 57 givers gave $1,220,323, at Google five of 402 gave $321,613. 23 people at Anthropic gave $10,000 or more, 7 at Google. Without the largest giver of each it is $1,882,231 against $485,130.
4. **Google has seven times as many givers**, 402 against 57.
5. **2026 was a big election year.** Nine of the ten states elected a governor in [2026](https://en.wikipedia.org/wiki/2026_United_States_gubernatorial_elections), all but Virginia. The same nine did in [2022](https://en.wikipedia.org/wiki/2022_United_States_gubernatorial_elections): Anthropic $1,300, Google $265,105. New York's file names no employers in 2021 and 2022, so those two years are nine states.
6. **California carries much of it.** Without California it is $1,153,007 against $205,206 in 2026.
7. **Ten states are not the country.** They are the ones whose whole files are on hand. Another page, on Anthropic alone, covers 18 states and has more than $3 million for 2026. For the same ten states both pages have the same sum.

## Tables

- [By company and year](tables/by_company_and_year.tsv), with the number of givers, the largest and the five largest
- [By state](tables/by_state.tsv)
- [Every gift](tables/every_gift.tsv), 8,929 lines with day, dollars, money paid back, receiver, report and line number. A code stands for each giver, never a name.
- [Every candidate of 2026](tables/every_candidate_2026.tsv)
- [What was left out in 2026](tables/left_out_2026.tsv): parties, PACs, outside groups, ballot committees, conduits, local candidates, a candidate's own money
- [Virginia: lines of reports that a newer version has replaced](tables/virginia_replaced.tsv), 619 lines, not counted
- [Waymo, LinkedIn and GitHub](tables/kept_apart_waymo_linkedin_github.tsv)
- [The states' files, with their addresses](sources.tsv)

## How it was counted

The employer box of every gift was searched for each company's name with its misspellings, "Athropic", "Goggle" and "Msft" among them. Where the box for the job held the company's name and the box for the employer held the job, the two were read the right way round. A report and its amendment count once, the newest. In California a late notice counts only for days that no report covers yet. A gift that stands in two reports counts once. Michigan prints a split gift as its total and again as its parts; only the total counts. Judges below a state's highest courts are local candidates here.

A second count with another program agrees within half a percent for Google in 2022, 2024, 2025 and 2026. For Anthropic it is the same in 2022, 2024 and 2025. In 2026 ours is 1.1% lower: a line with a company as the giver is out here, two misspelled lines are in, and the file of Massachusetts is newer.

## How to check it

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
```

It adds up every gift again, compares all tables, this page and the description with them, looks for a Virginia report counted twice, draws the card again and compares every pixel. The last line is `count: PASS`.
